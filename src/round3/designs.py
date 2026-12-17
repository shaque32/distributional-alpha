"""Round 3 design builder: predictor panels and registered designs (round3/SPEC_R3.md section 4.2).

Reads ONLY data/store/round3/predictors.parquet. No outcome series is read here.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.round3.panel_power import PanelDesign

ROOT = Path(__file__).resolve().parents[2]
PRED = ROOT / "data" / "store" / "round3" / "predictors.parquet"

# Census divisions by state FIPS (US Census Bureau regions and divisions). Region = first digit of division code.
DIVISION = {
    "09": 11, "23": 11, "25": 11, "33": 11, "44": 11, "50": 11,
    "34": 12, "36": 12, "42": 12,
    "17": 23, "18": 23, "26": 23, "39": 23, "55": 23,
    "19": 24, "20": 24, "27": 24, "29": 24, "31": 24, "38": 24, "46": 24,
    "10": 35, "11": 35, "12": 35, "13": 35, "24": 35, "37": 35, "45": 35, "51": 35, "54": 35,
    "01": 36, "21": 36, "28": 36, "47": 36,
    "05": 37, "22": 37, "40": 37, "48": 37,
    "04": 48, "08": 48, "16": 48, "30": 48, "32": 48, "35": 48, "49": 48, "56": 48,
    "02": 49, "06": 49, "15": 49, "41": 49, "53": 49,
}
# CPI metro areas with rent published continuously from 1997-98 to 2023 (verified in build_metro), with division.
METRO_DIVISION = {"S11A": 11, "S12A": 12, "S12B": 12, "S23A": 23, "S23B": 23, "S35A": 35, "S35B": 35, "S35C": 35,
                  "S35E": 35, "S37A": 37, "S37B": 37, "S49A": 49, "S49B": 49, "S49D": 49}

COVID = (pd.Timestamp("2020-03-01"), pd.Timestamp("2021-06-01"))
DEV_END = pd.Timestamp("2023-12-01")      # last month whose value may enter a target (holdout starts 2024-01)


def load() -> pd.DataFrame:
    d = pd.read_parquet(PRED)
    return d.drop_duplicates(["series_id", "obs_date"])


def wide(d: pd.DataFrame, ids: dict) -> pd.DataFrame:
    """ids: column name -> series id. Monthly index."""
    out = {}
    for col, sid in ids.items():
        s = d[d.series_id == sid].set_index("obs_date")["value"].sort_index()
        if len(s):
            out[col] = s
    return pd.DataFrame(out).asfreq("MS")


def cycles_for(dates: pd.DatetimeIndex) -> tuple[list, list]:
    import yaml
    cy = yaml.safe_load(open(ROOT / "round2" / "policy_cycles_r2.yaml"))["cycles"]
    segs, names = [], []
    for c in cy:
        a, b = pd.Timestamp(c["start"]), pd.Timestamp(c["end"])
        if b < dates[0] or a > dates[-1]:
            continue
        i0 = int(dates.searchsorted(max(a, dates[0])))
        i1 = int(dates.searchsorted(min(b, dates[-1]), side="right"))
        if i1 > i0:
            segs.append((i0, i1))
            names.append(c["name"])
    return segs, names


def finalize(x: pd.DataFrame, h: int, units_div: list, sub_spans: list, sign: int, n_baseline: int,
             first_origin: str, last_origin: str) -> tuple[np.ndarray, PanelDesign, dict]:
    x = x.loc[first_origin:last_origin]
    dates = x.index
    # COVID window: drop origins whose target window touches it (t <= end and t + h >= start)
    tgt_end = dates + pd.DateOffset(months=h)
    covid = (dates <= COVID[1]) & (tgt_end >= COVID[0])
    x = x.copy()
    x.loc[covid] = np.nan
    v = x.values
    lo, hi = np.nanpercentile(v, [1, 99])
    v = np.clip(v, lo, hi)
    cyc, cyc_names = cycles_for(dates)
    subs = [(int(dates.searchsorted(pd.Timestamp(a))), int(dates.searchsorted(pd.Timestamp(b), side="right")))
            for a, b in sub_spans]
    d = PanelDesign(horizon=h, first_test=60, division=[int(u) for u in units_div],
                    region=[int(str(u)[0]) for u in units_div], n_baseline=n_baseline, cycles=tuple(cyc),
                    subperiods=tuple(subs), sign=sign)
    xv = v[np.isfinite(v)]
    lag = v[h:] * v[:-h]
    prov = {"origins": f"{dates[0].date()}..{dates[-1].date()}", "T": len(dates), "N": v.shape[1],
            "unit_months": int(np.isfinite(v).sum()), "covid_origins_excluded": int(covid.sum()),
            "winsor_1_99": [float(lo), float(hi)], "cycle_names": cyc_names, "subperiods": sub_spans,
            "predictor_lag_h_autocorr": float(np.nansum(lag) / np.nansum(v[h:] ** 2)) if np.isfinite(lag).any() else None,
            "first_scored_origin": str(dates[60].date()),
            "x_sha256": hashlib.sha256(np.nan_to_num(v, nan=-9e9).tobytes()).hexdigest(),
            "reads_outcomes": False}
    return v, d, prov


def state_units(d: pd.DataFrame) -> list[str]:
    return [s for s in sorted(DIVISION)]


def build_state_01(d: pd.DataFrame):
    sts = state_units(d)
    lh = wide(d, {s: f"SMS{s}000007000000001" for s in sts})
    tp = wide(d, {s: f"SMS{s}000000500000001" for s in sts})
    x = (np.log(lh).diff(3) - np.log(tp).diff(3))
    # spanning on the one non-outcome baseline term (relative total private growth), measured on the same origins
    tpg = np.log(tp).diff(3)
    v, des, prov = finalize(x[sts], 3, [DIVISION[s] for s in sts],
                            [("1990-04-01", "2001-12-01"), ("2002-01-01", "2011-12-01"), ("2012-01-01", "2023-09-01")],
                            sign=-1, n_baseline=3, first_origin="1990-04-01", last_origin="2023-09-01")
    prov["measured_spanning_nonoutcome_term"] = _span(v, tpg[sts].loc["1990-04-01":"2023-09-01"].values)
    return v, des, prov


def build_state_02(d: pd.DataFrame):
    sts = state_units(d)
    lh = wide(d, {s: f"SMS{s}000007000000001" for s in sts})
    tp = wide(d, {s: f"SMS{s}000000500000001" for s in sts})
    lha = wide(d, {s: f"SMU{s}000007000000003" for s in sts})
    tpa = wide(d, {s: f"SMU{s}000000500000003" for s in sts})
    cols = [s for s in sts if s in lha and s in tpa]
    lwb, twb = np.log(lh[cols] * lha[cols]), np.log(tp[cols] * tpa[cols])
    x = lwb.diff(12) - twb.diff(12)
    v, des, prov = finalize(x, 3, [DIVISION[s] for s in cols], [("2008-01-01", "2015-12-01"), ("2016-01-01", "2023-09-01")],
                            sign=1, n_baseline=3, first_origin="2008-01-01", last_origin="2023-09-01")
    span_terms = [twb.diff(12).loc["2008-01-01":"2023-09-01"].values, np.log(tp[cols]).diff(3).loc["2008-01-01":"2023-09-01"].values]
    prov["measured_spanning_nonoutcome_term"] = _span(v, *span_terms)
    prov["units_dropped_no_hourly_earnings"] = [s for s in sts if s not in cols]
    return v, des, prov


def build_metro_01(d: pd.DataFrame):
    ms = list(METRO_DIVISION)
    r = wide(d, {m: f"CUUR{m}SEHA" for m in ms + ["0000"]})
    g = np.log(r).diff(12)
    x = g[ms].sub(g["0000"], axis=0)
    v, des, prov = finalize(x, 6, [METRO_DIVISION[m] for m in ms], [("1998-01-01", "2010-12-01"), ("2011-01-01", "2023-06-01")],
                            sign=-1, n_baseline=2, first_origin="1998-01-01", last_origin="2023-06-01")
    prov["metros"] = ms
    prov["coverage_by_metro"] = {m: int(np.isfinite(v[:, j]).sum()) for j, m in enumerate(ms)}
    return v, des, prov


def _span(v: np.ndarray, *terms) -> float:
    """R-squared of the (demeaned) predictor on demeaned non-outcome baseline terms, pooled."""
    def dm(a):
        a = np.array(a, float)
        return a - np.nanmean(a, axis=1, keepdims=True)
    y = dm(v)
    X = [dm(t) for t in terms]
    m = np.isfinite(y)
    for t in X:
        m &= np.isfinite(t)
    Y = y[m]
    Z = np.column_stack([t[m] for t in X])
    beta = np.linalg.lstsq(Z, Y, rcond=None)[0]
    res = Y - Z @ beta
    return float(1 - res @ res / (Y @ Y))


BUILDERS = {"R3-state-01": build_state_01, "R3-state-02": build_state_02, "R3-metro-01": build_metro_01}
