"""Target-free noise calibration for R4-L (Wave R3 task C). Uses NO exposure variable and tests nothing.

    python -m src.round4.r4l.calib

Refuses unless require_gate("G_cards", "R4-L") passes. For each base year 2005..2017 (base Q1 -> Q1 two years
later; all quarters <= 2019Q1 <= 2019Q4) builds the card's cells, residualises Y, P and D = Y - P on the core
baseline only (state FE, sector FE, RTI, log median wage, log base Emp(A03), log base Emp(A05+A06)), weighted as the
card weights, and estimates the residual dependence structure by weighted pair moments:

  c_unit  = cov over pairs in the same exposure unit, different state      (= unit + NAICS3 components)
  c_n3    = cov over pairs in the same NAICS3, different unit and state    (= NAICS3 component)
  c_state = cov over pairs in the same state, different NAICS3             (= state component after state FE)
  idio    = total variance - c_unit - c_state

for Y, P, D and the Y x P cross moments. Aggregates only go to round4/power/R4-L/calibration.json; cell-level
residuals (derived QWI values) go to gitignored data/cache/r4l/ for the power run.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from src.round4.common import root, sha256_file, utc_now
from src.round4.r4l.cells import build_window, concordance, design_matrix, exposure_units, load_extracts

BASE_YEARS = tuple(range(2005, 2018))
OUT = "round4/power/R4-L/calibration.json"
CACHE = "data/cache/r4l/calibration_residuals.parquet"
NO_EXPOSURE_COLS = ["unit", "NAICS_TITLE", "sector", "naics3", "emp_total", "rti", "log_wage"]


def wls_resid(X: np.ndarray, w: np.ndarray, Y: np.ndarray) -> np.ndarray:
    sw = np.sqrt(w)
    Xt = X * sw[:, None]
    beta = np.linalg.lstsq(Xt, Y * sw[:, None], rcond=None)[0]
    return Y - X @ beta


def _pair_sum(r, s, w, key):
    """sum over ordered pairs i != j with the same key of w_i w_j r_i s_j, and of w_i w_j."""
    k = pd.factorize(pd.Series(list(key)) if not isinstance(key, np.ndarray) else key)[0]
    wr, ws = np.bincount(k, w * r), np.bincount(k, w * s)
    num = (wr * ws).sum() - (w * w * r * s).sum()
    W = np.bincount(k, w)
    den = (W * W).sum() - (w * w).sum()
    return num, den


def pair_moments(r: np.ndarray, s: np.ndarray, w: np.ndarray, unit, state, n3) -> dict:
    unit, state, n3 = (np.asarray(a).astype(str) for a in (unit, state, n3))
    us = np.char.add(np.char.add(unit, "|"), state)
    ns = np.char.add(np.char.add(n3, "|"), state)
    P = {k: _pair_sum(r, s, w, v) for k, v in
         {"unit": unit, "state": state, "n3": n3, "unit_state": us, "n3_state": ns}.items()}

    def comb(plus, minus):
        num = sum(P[k][0] for k in plus) - sum(P[k][0] for k in minus)
        den = sum(P[k][1] for k in plus) - sum(P[k][1] for k in minus)
        return num / den if den > 0 else float("nan"), den

    c_unit, _ = comb(["unit"], ["unit_state"])
    c_n3, _ = comb(["n3", "unit_state"], ["unit", "n3_state"])
    c_state, _ = comb(["state"], ["n3_state"])
    tot = float((w * r * s).sum() / w.sum())
    return {"total": tot, "c_unit": c_unit, "c_n3": c_n3, "c_state": c_state,
            "unit_only": c_unit - c_n3, "idio": tot - c_unit - c_state}


def run() -> dict:
    from src.round4.gate import require_gate
    rt = root()
    gate = require_gate("G_cards", "R4-L", rt)
    units = exposure_units(rt)[NO_EXPOSURE_COLS]                      # exposure columns removed
    conc = concordance(rt)
    q = load_extracts(rt)
    wins, resid_rows = [], []
    for by in BASE_YEARS:
        cells, counts = build_window(q, by, units, conc)
        assert "x_std" not in cells and "exposure" not in cells
        c = cells[cells.end_ok].reset_index(drop=True)
        X, _ = design_matrix(c, with_exposure=False)
        w = c.w.to_numpy()
        R = wls_resid(X, w, c[["Y", "P", "D"]].to_numpy())
        rY, rP, rD = R.T
        mom = {"Y": pair_moments(rY, rY, w, c.unit, c.state, c.naics3),
               "P": pair_moments(rP, rP, w, c.unit, c.state, c.naics3),
               "D": pair_moments(rD, rD, w, c.unit, c.state, c.naics3),
               "YxP": pair_moments(rY, rP, w, c.unit, c.state, c.naics3)}
        wsd = lambda v: float(np.sqrt(np.average((v - np.average(v, weights=w)) ** 2, weights=w)))
        wins.append({**counts, "end_drop_rate": counts["cells_end_dropped"] / counts["cells_pass_base_filter"],
                     "weighted_sd_raw": {k: wsd(c[k].to_numpy()) for k in ("Y", "P", "D")},
                     "weighted_mean_raw": {k: float(np.average(c[k], weights=w)) for k in ("Y", "P", "D")},
                     "weighted_sd_resid": {"Y": wsd(rY), "P": wsd(rP), "D": wsd(rD)},
                     "corr_resid_YP": float(np.average(rY * rP, weights=w) /
                                            np.sqrt(np.average(rY ** 2, weights=w) * np.average(rP ** 2, weights=w))),
                     "moments": mom, "r2_baseline_Y": 1 - np.average(rY ** 2, weights=w) /
                     np.average((c.Y - np.average(c.Y, weights=w)) ** 2, weights=w)})
        resid_rows.append(pd.DataFrame({"base_year": by, "state": c.state, "industry": c.industry,
                                        "ind_level": c.ind_level, "unit": c.unit, "rY": rY, "rP": rP, "rD": rD}))
    res = pd.concat(resid_rows, ignore_index=True)
    cp = rt / CACHE
    cp.parent.mkdir(parents=True, exist_ok=True)
    res.to_parquet(cp, index=False)

    def avg(path):
        vals = []
        for wdw in wins:
            v = wdw
            for p in path:
                v = v[p]
            vals.append(v)
        return float(np.mean(vals))
    summ = {}
    for k in ("Y", "P", "D", "YxP"):
        m = {c: avg(["moments", k, c]) for c in ("total", "c_unit", "c_n3", "c_state", "unit_only", "idio")}
        m["shares_of_total"] = {c: m[c] / m["total"] for c in ("unit_only", "c_n3", "c_state", "idio")}
        summ[k] = m
    for lvl, key in (("total", "total"), ("unit_plus_n3", "c_unit"), ("n3", "c_n3"), ("state", "c_state")):
        summ.setdefault("corr_YP_by_level", {})[lvl] = (summ["YxP"][key] /
                                                         np.sqrt(abs(summ["Y"][key] * summ["P"][key]))
                                                         if summ["Y"][key] > 0 and summ["P"][key] > 0 else None)
    from src.round4.qwi.ingest import MANIFEST
    out = {"card": "R4-L", "design_version": 1, "kind": "target-free calibration read (no exposure; tests nothing; "
           "not a trial, not a design version)", "generated_utc": utc_now(), "gate": gate,
           "qwi_release": "R2026Q4 (latest vintage; post-2023 revisions to pre-2024 rows)",
           "qwi_manifest_sha256": sha256_file(rt / MANIFEST), "years_read": "2005Q1..2019Q4 only (stream-filtered)",
           "windows": wins, "mean_over_windows": summ,
           "residual_cache": {"path": CACHE, "sha256": sha256_file(cp), "committed": False},
           "method": __doc__.split("baseline only")[1].split("Aggregates only")[0].strip(),
           "note": "Moments are weighted (card weights) pair averages of baseline residuals; they are variance "
                   "components under an additive unit + NAICS3 + state + idiosyncratic model. A negative component "
                   "estimate means the pair covariance is below zero (e.g. state FE absorbing the state mean)."}
    (rt / OUT).write_text(json.dumps(out, indent=1, default=float) + "\n")
    return out


def main(argv=None) -> int:
    out = run()
    print(json.dumps({"windows": [{k: w[k] for k in ("base_year", "cells_pass_base_filter", "cells_end_dropped",
                                                      "states", "units")} | {"sdD": w["weighted_sd_resid"]["D"]}
                                  for w in out["windows"]], "mean": out["mean_over_windows"]}, indent=1,
                     default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main())
