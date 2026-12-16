"""Exploratory H.15 par-yield variant of the curve features and target (card C1 exploratory_only: "H.15 par-yield
variant"). Constant-maturity Treasury yields (bond-equivalent par yields, percent) are used in place of zero-coupon
yields, which is an approximation stated in the variant's config. There is no 4-year CMT, so the forward set is
f1 = y1, f2 = 2 y2 - y1, f3 = 3 y3 - 2 y2, f5 = (5 y5 - 3 y3) / 2 (an average 3-to-5-year forward), and the CP training
targets are rx2 and rx3. No fractional maturities exist, so r1q (Hodrick 1B, IVX) is not computed for this variant.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.features.calendar import decision_ts, shift_decision_date
from src.features.curve import LAG_RX12_ROW_TOLERANCE_DAYS, TARGET_ROW_TOLERANCE_DAYS
from src.features.pit import PointInTime

SER = {"3m": "H15_CMT_3M", 1: "H15_CMT_1Y", 2: "H15_CMT_2Y", 3: "H15_CMT_3Y", 5: "H15_CMT_5Y"}


def _frame(pit: PointInTime, ts, obs_from=None) -> pd.DataFrame:
    cols = {k: (pit.final(s) if ts is None else pit.series(s, ts, obs_from)) for k, s in SER.items()}
    return pd.DataFrame(cols).dropna()


def features_at(pit: PointInTime, date: pd.Timestamp, time_et: str = "16:00", lookback_days: int = 500) -> dict:
    ts = decision_ts(date, time_et)
    cf = _frame(pit, ts, pd.Timestamp(date) - pd.Timedelta(days=lookback_days))
    out = {"curve_date": pd.NaT, "slope_2y_3m": np.nan, "lag_rx12": np.nan,
           **{f"f{n}": np.nan for n in range(1, 6)}}
    if cf.empty:
        return out
    e = cf.index.max()
    r = cf.loc[e]
    out.update({"curve_date": e, "slope_2y_3m": r[2] - r["3m"], "f1": r[1], "f2": 2 * r[2] - r[1],
                "f3": 3 * r[3] - 2 * r[2], "f5": (5 * r[5] - 3 * r[3]) / 2})
    prior = cf.index[cf.index <= e - pd.DateOffset(months=12)]
    if len(prior) and (e - pd.DateOffset(months=12) - prior.max()).days <= LAG_RX12_ROW_TOLERANCE_DAYS:
        s = prior.max()
        out["lag_rx12"] = 2 * cf.loc[s, 2] - r[1] - cf.loc[s, 1]
    return out


def targets(pit: PointInTime, dates: pd.DatetimeIndex, holdout_start: pd.Timestamp) -> pd.DataFrame:
    cf = _frame(pit, None)
    recs = []
    for t in dates:
        t = pd.Timestamp(t)
        end = shift_decision_date(t, 12)
        rec = {"date": t, "target_end": end, "rx12": np.nan, "rx2": np.nan, "rx3": np.nan, "rx4": np.nan,
               "rx5": np.nan, "r1q": np.nan}
        tol = pd.Timedelta(days=TARGET_ROW_TOLERANCE_DAYS)
        ia = cf.index[(cf.index <= t) & (cf.index >= t - tol)]
        ib = cf.index[(cf.index <= end) & (cf.index >= end - tol)]
        if len(ia) and len(ib) and end < holdout_start:
            a, b = cf.loc[ia.max()], cf.loc[ib.max()]
            rec["rx12"] = rec["rx2"] = 2 * a[2] - b[1] - a[1]
            rec["rx3"] = 3 * a[3] - 2 * b[2] - a[1]
        recs.append(rec)
    return pd.DataFrame(recs).set_index("date")
