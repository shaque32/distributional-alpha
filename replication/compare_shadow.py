"""Code comparison of each shadow replication with the original counted run (spec section 10: code, not an agent,
compares the results and reports deltas). Writes replication/shadow_<id>/delta.json.

Two levels: (1) headline metrics (sample, first origin, OOS R2, Clark-West p, coefficient of the registered term,
most conservative one-sided p, verdict); (2) feature-level agreement on the decision dates both implementations share
(max absolute difference and correlation per matched column), which separates engine or data differences from
design readings such as the sample start.
Usage: uv run python replication/compare_shadow.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

PAIRS = {
    "H-rates_front_end-01": {
        "exp": "C1",
        "metrics": {"n_decision_dates": ("design.n_decision_dates", "n_decision_dates"),
                    "first_oos_origin": ("walk_forward.first_origin", "first_oos_origin"),
                    "n_oos": ("walk_forward.n_test", "n_oos"),
                    "oos_r2": ("walk_forward.oos_r2", "oos_r2"),
                    "clark_west_p": ("walk_forward.clark_west.p_value", "clark_west_p"),
                    "b_registered_term": ("coefficients.ols_beta.W_1mC", "b_hat"),
                    "most_conservative_p": ("threshold.clauses.sign_W_1mC.value", "p_b_one_sided_most_conservative")},
        "panel": "panel.csv", "date_col": "date",
        "features": {"lag_rx12": "lag_rx12", "slope_2y_3m": "slope_2y_3m", "payroll_g12": "pay12", "ur": "unrate",
                     "cpi_g12": "head12", "core_g12": "core12", "core_g12_published": "core12_pub", "C": "C",
                     "med_wage_g4": "med_g4", "W_raw": "W_raw", "W": "z", "rx12": "rx12"},
    },
    "H-fiscal_inflation-02": {
        "exp": "C2",
        "metrics": {"n_decision_dates": ("design.n_decision_dates", "n_decision_dates"),
                    "first_oos_origin": ("walk_forward.first_origin", "first_oos_origin"),
                    "n_oos": ("walk_forward.n_test", "n_oos"),
                    "oos_r2": ("walk_forward.oos_r2", "oos_r2"),
                    "clark_west_p": ("walk_forward.clark_west.p_value", "clark_west_p"),
                    "b_registered_term": ("coefficients.ols_beta.q_CE", "coefficients.b_q"),
                    "b_interaction": ("coefficients.ols_beta.q_x_K", "coefficients.b_qK")},
        "panel": "panel.csv", "date_col": "date",
        "features": {"lag_rx12": "lag_rx12", "slope_2y_3m": "slope_2y_3m", "payroll_g12": "payroll_12m",
                     "ur": "unemp", "cpi_g12": "cpi_headline_12m", "core_g12": "cpi_core_12m",
                     "energy_g12": "cpi_energy_12m", "K": "K", "med_wage_g4": "median_earn_4q", "q_CE": "q",
                     "rx12": "rx12"},
    },
}


def dig(d, path):
    for k in path.split("."):
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


def latest_run(exp: str) -> Path:
    runs = sorted((ROOT / "experiments" / exp / "runs").glob("*/metrics.json"))
    if not runs:
        raise SystemExit(f"no run for {exp}")
    return runs[-1].parent


def compare(hyp: str, spec: dict) -> dict:
    run = latest_run(spec["exp"])
    om = json.loads((run / "metrics.json").read_text())
    sdir = ROOT / "replication" / f"shadow_{hyp}"
    sm = json.loads((sdir / "metrics.json").read_text())
    out = {"hypothesis_id": hyp, "original_run": str(run.relative_to(ROOT)), "shadow": str(sdir.relative_to(ROOT)),
           "metrics": {}, "features": {}}
    for name, (op, sp) in spec["metrics"].items():
        o, s = dig(om, op), dig(sm, sp)
        row = {"original": o, "shadow": s}
        if isinstance(o, (int, float)) and isinstance(s, (int, float)) and not isinstance(o, bool):
            row["delta"] = float(s) - float(o)
            row["same_sign"] = bool(np.sign(s) == np.sign(o))
        out["metrics"][name] = row
    of = pd.read_parquet(run / "features.parquet")
    of.index = pd.to_datetime(of.index).normalize()
    sp = pd.read_csv(sdir / spec["panel"])
    sp.index = pd.to_datetime(sp[spec["date_col"]]).dt.normalize()
    common = of.index.intersection(sp.index)
    out["common_dates"] = {"n": int(len(common)), "first": str(common.min().date()) if len(common) else None,
                           "last": str(common.max().date()) if len(common) else None,
                           "original_first": str(of.index.min().date()), "shadow_first": str(sp.index.min().date())}
    for oc, sc in spec["features"].items():
        if oc not in of.columns or sc not in sp.columns:
            out["features"][oc] = {"status": "missing", "original": oc in of.columns, "shadow": sc in sp.columns}
            continue
        a = pd.to_numeric(of.loc[common, oc], errors="coerce")
        b = pd.to_numeric(sp.loc[common, sc], errors="coerce")
        ok = a.notna() & b.notna()
        if ok.sum() == 0:
            out["features"][oc] = {"status": "no overlap"}
            continue
        d = (a[ok] - b[ok]).abs()
        out["features"][oc] = {"n": int(ok.sum()), "max_abs_diff": float(d.max()), "mean_abs_diff": float(d.mean()),
                               "n_diff_gt_1e-6": int((d > 1e-6).sum()),
                               "corr": float(np.corrcoef(a[ok], b[ok])[0, 1]) if ok.sum() > 2 and a[ok].std() > 0
                               and b[ok].std() > 0 else None,
                               "first_dates_differing": [str(x.date()) for x in d[d > 1e-6].index[:5]]}
    return out


def curve_attribution(res: dict, spec: dict) -> dict:
    """Recompute the original's curve features with its own formulas (src.features.curve) on the curve row dated on or
    before the decision date itself, ignoring publication lag, and compare with the shadow. If these agree, the
    original-vs-shadow curve deltas come from the original's as-of rule (the newest curve published by the decision
    time), not from the formulas. Diagnostic only; nothing here enters a counted result."""
    from src.features import curve as CV
    from src.features.pit import PointInTime
    run = ROOT / res["original_run"]
    of = pd.read_parquet(run / "features.parquet")
    of.index = pd.to_datetime(of.index).normalize()
    sdir = ROOT / res["shadow"]
    sp = pd.read_csv(sdir / spec["panel"])
    sp.index = pd.to_datetime(sp[spec["date_col"]]).dt.normalize()
    common = of.index.intersection(sp.index)
    pit = PointInTime(pd.read_parquet(ROOT / "data" / "store" / "store.parquet"))
    cf = CV.curve_frame(pit, None)
    rows = []
    for d in common:
        sub = cf[cf.index <= d]
        e = sub.index.max()
        r = sub.loc[e]
        slope = float(r[2]) - float(CV.svensson(r, 0.25))
        prior = sub.index[sub.index <= e - pd.DateOffset(months=12)]
        lag = (2 * float(sub.loc[prior.max(), 2]) - float(r[1]) - float(sub.loc[prior.max(), 1])) if len(prior) else np.nan
        rows.append({"date": d, "slope_at_decision_date": slope, "lag_rx12_at_decision_date": lag,
                     "original_curve_lag_days": int((d - pd.Timestamp(of.loc[d, "curve_date"]).normalize()).days)})
    a = pd.DataFrame(rows).set_index("date")
    out = {"rule": "original formulas (src.features.curve) on the curve row dated on or before the decision date, publication lag ignored"}
    for col, sc in (("slope_at_decision_date", spec["features"]["slope_2y_3m"]),
                    ("lag_rx12_at_decision_date", spec["features"]["lag_rx12"])):
        dd = (a[col] - pd.to_numeric(sp.loc[a.index, sc], errors="coerce")).abs().dropna()
        out[col + "_vs_shadow"] = {"n": int(len(dd)), "max_abs_diff": float(dd.max()), "n_diff_gt_1e-6": int((dd > 1e-6).sum())}
    lagd = a["original_curve_lag_days"]
    out["original_curve_age_days"] = {"min": int(lagd.min()), "median": float(lagd.median()), "max": int(lagd.max())}
    return out


def main() -> int:
    for hyp, spec in PAIRS.items():
        res = compare(hyp, spec)
        res["curve_attribution"] = curve_attribution(res, spec)
        p = ROOT / "replication" / f"shadow_{hyp}" / "delta.json"
        p.write_text(json.dumps(res, indent=2, default=str))
        print(json.dumps({"hypothesis": hyp, "delta": str(p.relative_to(ROOT))}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
