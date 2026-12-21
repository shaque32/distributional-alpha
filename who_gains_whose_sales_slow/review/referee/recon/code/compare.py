#!/usr/bin/env python3
"""Referee reconstruction, step 6.3: comparison with the developer's results (run only AFTER recon_results.json and its
sha256 were written). Also computes supplementary section-5 quantities (equal-category, margin story, H slopes) with own code;
these supplementary values were computed after the developer's results.json had been opened and are labelled so.
Usage: python3 -I compare.py <root> <recon outdir>
"""
import sys, json, hashlib
import numpy as np
import pandas as pd

ROOT, OUT = sys.argv[1], sys.argv[2]
TOL = 1e-9
mine = json.load(open(f"{OUT}/recon_results.json"))
h = hashlib.sha256(open(f"{OUT}/recon_results.json", "rb").read()).hexdigest()
assert open(f"{OUT}/recon_results.json.sha256").read().split()[0] == h, "recon_results.json changed after it was hashed"
dev = json.load(open(f"{ROOT}/model/out/score/results.json"))
table = []


def cmp(name, a, b, exact=False):
    if a is None or b is None:
        ok = a is None and b is None; diff = None
    else:
        diff = abs(a - b); ok = (diff == 0) if exact else (diff <= TOL)
    table.append(dict(quantity=name, referee=a, developer=b, abs_diff=diff, agree=bool(ok)))


cmp("primary", mine["primary"], dev["primary"])
cmp("MAE reference", mine["mae_reference"], dev["MAE_ref"])
cmp("MAE B", mine["mae_B"], dev["MAE_B"])
cmp("MAE C", mine["mae_C"], dev["MAE_C"])
cmp("pct reduction", mine["pct_reduction"], dev["pct_reduction_B_to_C"])
cmp("share quarters positive", mine["share_quarters_positive"], dev["share_quarters_positive"], exact=True)
for q, v in mine["quarter_means"].items():
    cmp(f"quarter mean {q}", v, dev["quarter_means_d"].get(q))
cmp("interval 2.5", mine["interval_2.5"], dev["bootstrap"]["p2_5"])
cmp("interval 97.5", mine["interval_97.5"], dev["bootstrap"]["p97_5"])
for y, v in mine["leave_one_year_out"].items():
    cmp(f"leave-one-year-out {y}", v, dev["leave_one_year_out"].get(y))
assert set(mine["leave_one_category_out"]) == set(dev["leave_one_category_out"])
for c, v in mine["leave_one_category_out"].items():
    cmp(f"leave-one-category-out {c}", v, dev["leave_one_category_out"].get(c))
cmp("D x H positive refits", mine["DxH_positive_refits"], dev["dxh_positive_refits"], exact=True)
cmp("D x H negative refits", mine["DxH_negative_refits"], dev["dxh_negative_refits"], exact=True)
for r in dev["dxh_by_refit"]:
    cmp(f"D x H coefficient {r['refit']}", mine["DxH_own_refit"]["coef_orig_by_refit"][r["refit"]], r["DxH_coef_orig"])
cmp("prediction rows", mine["row_counts"]["prediction_rows"], dev["n_predicted"], exact=True)
cmp("scored rows", mine["scored_rows"], dev["n_scored"], exact=True)
cmp("scored issuers", mine["scored_issuers"], dev["n_scored_issuers"], exact=True)
cmp("scored categories", mine["scored_categories"], dev["n_scored_categories"], exact=True)
cmp("scored quarters", mine["quarters_nonmissing"], dev["n_scored_quarters"], exact=True)
for k, v in mine["label_status_counts_eval_rows"].items():
    cmp(f"label status {k}", v, dev["label_status_counts"].get(k), exact=True)
for c, v in mine["contribution_by_category"].items():
    cmp(f"contribution {c}", v, dev["contribution_by_category"].get(c))
decision_same = mine["decision"] == dev["decision"]

# row-level comparison with the developer's scored rows
mr = pd.read_csv(f"{OUT}/recon_rows.csv", dtype={"adsh": str})
dr = pd.read_csv(f"{ROOT}/model/out/score/rows.csv", dtype={"adsh": str})
ds = dr[dr.scored.astype(str).str.lower() == "true"]
j = mr.merge(ds, on=["cik", "adsh"], how="outer", suffixes=("", "_dev"), indicator=True)
rowcmp = {"rows_only_referee": int((j._merge == "left_only").sum()), "rows_only_developer": int((j._merge == "right_only").sum()),
          "max_abs_Y_diff": float((j.Y - j.Y_dev).abs().max()), "max_abs_d_diff": float((j.d - j.d_dev).abs().max()),
          "note": "developer rows.csv stores 12 significant digits"}

# ---- supplementary section-5 quantities (own code, computed after opening the developer's results)
sup = {}
mr["T"] = pd.to_datetime(mr["T"])
o = pd.read_csv(f"{ROOT}/acct/origins.csv", dtype={"adsh": str}, usecols=["cik", "adsh", "g0", "dm"])
mr = mr.merge(o, on=["cik", "adsh"], how="left")
nq = mr.Tq.nunique()
iq = mr.groupby(["Tq", "cik"]).agg(d=("d", "mean"), category=("category", "first"), H=("H", "first"), D=("D", "mean"),
                                   sB=("B", lambda s: 0.0)).reset_index()
sgn = mr.assign(sB=mr.B - mr.Y).groupby(["Tq", "cik"]).sB.mean().reset_index()
iq["sB"] = sgn.sB.values
# equal-category: issuer means -> category mean within quarter -> across categories -> across quarters
sup["equal_category_issuer_means_first"] = float(iq.groupby(["Tq", "category"]).d.mean().groupby(level="Tq").mean().mean())
sup["equal_category_row_means"] = float(mr.groupby(["Tq", "category"]).d.mean().groupby(level="Tq").mean().mean())
cmp("equal-category (issuer means first) [supplementary]", sup["equal_category_issuer_means_first"], dev["equal_category"])
# margin story: rows with dm > 0 and g0 <= 0, contribution to the primary sum
w = 1.0 / (mr.groupby(["Tq", "cik"]).d.transform("size") * mr.groupby("Tq").cik.transform("nunique") * nq)
assert abs((mr.d * w).sum() - mine["primary"]) < 1e-12
ms = (mr.dm > 0) & (mr.g0 <= 0)
sup["margin_story_rows"] = int(ms.sum()); sup["margin_story_contribution"] = float((mr.d * w)[ms].sum())
cmp("margin-story rows [supplementary]", sup["margin_story_rows"], dev["margin_story"]["n_rows"], exact=True)
cmp("margin-story contribution [supplementary]", sup["margin_story_contribution"], dev["margin_story"]["contribution_to_primary"])
# per quarter slope of B's signed error on H across issuers, and its correlation with the quarter's mean D
sl = []
for q, g in iq.groupby("Tq"):
    if g.H.nunique() >= 3:
        sl.append((q, float(np.polyfit(g.H.values, g.sB.values, 1)[0]), float(g.D.mean())))
sl = pd.DataFrame(sl, columns=["quarter", "slope", "mean_D"])
sup["corr_slope_with_meanD"] = float(np.corrcoef(sl.slope, sl.mean_D)[0, 1])
cmp("corr(slope of B error on H, mean D) [supplementary]", sup["corr_slope_with_meanD"], dev["corr_slope_with_meanD"])
dsl = {r["quarter"]: r["slope_eB_on_H"] for r in dev["slope_eB_on_H_by_quarter"]}
for q, s in zip(sl.quarter, sl.slope):
    cmp(f"slope {q} [supplementary]", s, dsl.get(q))

T = pd.DataFrame(table)
T.to_csv(f"{OUT}/comparison_table.csv", index=False)
bad = T[~T.agree]
out = {"recon_results_sha256": h, "developer_results_sha256": hashlib.sha256(open(f"{ROOT}/model/out/score/results.json", "rb").read()).hexdigest(),
       "tolerance": TOL, "quantities_compared": len(T), "disagreements": bad.to_dict("records"), "max_abs_diff": float(T.abs_diff.max()),
       "decision_referee": mine["decision"], "decision_developer": dev["decision"], "decision_same": decision_same,
       "row_level": rowcmp, "supplementary_own_values": sup}
json.dump(out, open(f"{OUT}/comparison.json", "w"), indent=1)
print(json.dumps(out, indent=1))
