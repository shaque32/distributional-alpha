"""Labour-market features, point in time (through src.asof.as_of at decision_ts).

W (frozen card C1): W_raw(Q) = -100 [ (ln D1(Q) - ln D1(Q-4)) - (ln M(Q) - ln M(Q-4)) ], D1 the first-decile and M the
median usual weekly earnings of full-time wage and salary workers 16+ (NSA, quarterly), Q the latest quarter
published before the decision date by historical release dates. W(t) standardizes W_raw(Q) recursively with the
expanding mean and standard deviation of every W_raw value known at the decision date (all quarters up to Q, as
published by then), then winsorizes at +-3 SD. Positive W means first-decile earnings growth below median growth.

Also: med_wage_g4 = 100 (ln M(Q) - ln M(Q-4)); payroll_g12 = 12-month percent change of total nonfarm payrolls in
the latest published month; ur = latest published unemployment rate.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.features.pit import PointInTime

D1, MED = "LE_D1_USUAL_WEEKLY_EARNINGS", "LE_MEDIAN_USUAL_WEEKLY_EARNINGS"
PAYROLLS, UR = "CES_TOTAL_NONFARM_SA", "CPS_UNEMPLOYMENT_RATE_SA"
W_MOMENTS_INCLUDE_CURRENT_QUARTER = True     # the standardizing mean and SD include W_raw(Q) itself (read by src.run)


def lagged(s: pd.Series, months: int) -> pd.Series:
    """Value of s at obs_date - months, aligned to obs_date (NaN where that observation does not exist)."""
    prev = s.copy()
    prev.index = prev.index + pd.DateOffset(months=months)
    return prev.reindex(s.index)


def w_history(d1: pd.Series, med: pd.Series) -> pd.DataFrame:
    df = pd.DataFrame({"d1": d1, "med": med}).dropna()
    df = df[(df["d1"] > 0) & (df["med"] > 0)]
    ld, lm = np.log(df["d1"]), np.log(df["med"])
    gd, gm = ld - lagged(ld, 12), lm - lagged(lm, 12)
    out = pd.DataFrame({"w_raw": -100.0 * (gd - gm), "med_g4": 100.0 * gm}).dropna()
    return out


def w_at(pit: PointInTime, ts: pd.Timestamp, winsor_sd: float = 3.0, min_history: int = 8) -> dict:
    hist = w_history(pit.series(D1, ts), pit.series(MED, ts))
    out = {"W": np.nan, "W_raw": np.nan, "W_quarter": pd.NaT, "med_wage_g4": np.nan, "W_n_history": len(hist)}
    if hist.empty:
        return out
    q = hist.index.max()
    out.update({"W_raw": float(hist.loc[q, "w_raw"]), "W_quarter": q, "med_wage_g4": float(hist.loc[q, "med_g4"])})
    if len(hist) >= min_history:
        ref = hist["w_raw"] if W_MOMENTS_INCLUDE_CURRENT_QUARTER else hist["w_raw"].drop(q)
        mu, sd = float(ref.mean()), float(ref.std(ddof=1))
        if sd > 0:
            out["W"] = float(np.clip((out["W_raw"] - mu) / sd, -winsor_sd, winsor_sd))
    return out


def pct_change_12m(s: pd.Series) -> tuple[float, pd.Timestamp | None]:
    """12-month percent change at the latest observation that has a value twelve months earlier."""
    if s.empty:
        return np.nan, None
    g = (100.0 * (s / lagged(s, 12) - 1.0)).dropna()
    if g.empty or g.index.max() != s.index.max():
        return np.nan, None
    return float(g.iloc[-1]), g.index.max()


def labor_at(pit: PointInTime, ts: pd.Timestamp) -> dict:
    out = {}
    out["payroll_g12"], out["payroll_month"] = pct_change_12m(pit.series(PAYROLLS, ts))
    u = pit.series(UR, ts)
    out["ur"] = float(u.iloc[-1]) if len(u) else np.nan
    out["ur_month"] = u.index.max() if len(u) else None
    return out
