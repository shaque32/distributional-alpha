"""Cross-checks of the hand-written estimators against statsmodels (same data, no new specification)."""
import json
import os

import numpy as np
import pandas as pd
import statsmodels.api as sm

import run_test as rt

HERE = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(HERE, "panel.csv"), parse_dates=["date", "target_date"])
df["tq"] = df["date"].dt.year * 4 + (df["date"].dt.month - 1) // 3
m = json.load(open(os.path.join(HERE, "metrics.json")))
cp = rt.cp_factor(df, df)
X = rt.design(df, cp, rt.BASE_MACRO, True)
y = df["rx12"].to_numpy()
out = {}

# Newey-West: statsmodels HAC, Bartlett, 6 lags, small-sample correction n/(n-k), t distribution
r = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": 6, "use_correction": True}, use_t=True)
out["nw_se_q_diff"] = float(abs(r.bse[-2] - m["inference"]["newey_west_6q"]["se_q"]))
out["nw_b_q_diff"] = float(abs(r.params[-2] - m["inference"]["newey_west_6q"]["b_q"]))

# January regression: classical OLS
jan = (df["date"].dt.month == 1).to_numpy()
rj = sm.OLS(y[jan], X[jan]).fit()
out["jan_se_q_diff"] = float(abs(rj.bse[-2] - m["inference"]["non_overlapping_january"]["se_q"]))
out["jan_p_q_diff"] = float(abs((rj.pvalues[-2] / 2 if rj.params[-2] > 0 else 1 - rj.pvalues[-2] / 2)
                                - m["inference"]["non_overlapping_january"]["p_one_sided_b_q_gt_0"]))

# Clark-West: regression of the adjusted loss differential on a constant with HAC(6)
f = pd.read_csv(os.path.join(HERE, "oos_forecasts.csv"))
adj = (f.y - f.f_base) ** 2 - ((f.y - f.f_aug) ** 2 - (f.f_base - f.f_aug) ** 2)
rc = sm.OLS(adj.to_numpy(), np.ones(len(adj))).fit(cov_type="HAC", cov_kwds={"maxlags": 6, "use_correction": False})
out["cw_stat_diff"] = float(abs(rc.tvalues[0] - m["clark_west_stat"]))
out["oos_r2_diff"] = float(abs(1 - ((f.y - f.f_aug) ** 2).sum() / ((f.y - f.f_base) ** 2).sum() - m["oos_r2"]))

# Hodrick scores add up to X'e = 0 by construction; the quarterly pieces add up to rx12
out["max_abs_piece_sum_minus_rx12"] = float((df[[f"piece{j}" for j in range(1, 5)]].sum(axis=1) - df["rx12"]).abs().max())
out["holdout_guard_max_target_date"] = str(df["target_date"].max().date())
out["all_checks_pass"] = bool(max(v for k, v in out.items() if k.endswith("_diff")) < 1e-8
                              and out["holdout_guard_max_target_date"] <= "2023-12-31")
json.dump(out, open(os.path.join(HERE, "verify.json"), "w"), indent=2)
print(json.dumps(out, indent=1))
