"""Zero-coupon curve features and targets from the Board's GSW curve (store series GSW_<column>).

Yields are continuously compounded, in percent. Maturities between the published integer-year columns come from the
Svensson (1994) form fitted by the Board:
    y(n) = b0 + b1 L(n/t1) + b2 [L(n/t1) - exp(-n/t1)] + b3 [L(n/t2) - exp(-n/t2)],  L(x) = (1 - exp(-x)) / x,
with the b3 term absent when b3 or t2 is missing (the early sample is Nelson-Siegel). check_svensson() verifies this
formula and its units against the published SVENY columns before any value is used, and fails loudly if they disagree.

Features (point in time, through src.asof.as_of at decision_ts):
- e = latest curve date observable at decision_ts (with the reconstructed publication lag);
- slope_2y_3m = y(2) - y(0.25) at e;
- f1..f5: one-year forwards f_n = n y_n - (n-1) y_{n-1} (f_1 = y_1) at e, inputs of the recursive Cochrane-Piazzesi
  factor (src/features/design.py);
- lag_rx12: the 12-month excess return that ended at e: 2 y2(s) - y1(e) - y1(s), s the last curve date on or before
  e minus 12 months. Its window ends before the decision date, so it never overlaps the target window.

Targets (outcomes, latest vintage, end-of-day on decision dates; never used as features):
- rx12(t) = 2 y2(t) - y1(t+12m) - y1(t), t+12m the decision date twelve months later (frozen cards C1, C2);
- rx_n(t) = n y_n(t) - (n-1) y_{n-1}(t+12m) - y1(t), n = 2..5 (only to estimate the CP factor in training windows);
- r1q(t): the one-period (quarterly) excess return the engine's Hodrick 1B and IVX need (src/evaluation/inference.py:
  "r1[t] realized between t and t+1"). Holding one rx12 trade opened at t-j (j = 0..3) through quarter t earns
      p_j(t) = [m y_m(t) - (m - 1/4) y_{m-1/4}(t+1)] - [k y_k(t) - (k - 1/4) y_{k-1/4}(t+1)],  m = 2 - j/4, k = 1 - j/4,
  (the y_0 term is zero), and r1q(t) = (1/4) sum_j p_j(t), the quarterly return of holding the four live rx12 trades in
  equal parts. Relation to rx12, exactly: the four pieces of one trade telescope to its rx12,
      sum_{j=0..3} p_j(t+j) = 2 y2(t) - y1(t+4) - y1(t) = rx12(t),
  and the sum of r1q over [t, t+4) equals (1/4) sum over the pieces of the trades opened at t-3..t+3 that fall in that
  window, a triangular average of rx12 around t; over the whole sample sum_t r1q(t) = (1/4) sum_t rx12(t) up to edge
  terms. Quarter lengths are taken as 1/4 year, as in rx12 itself (whose 1-year leg is read at the next year's decision
  date). Hodrick 1B therefore tests the regression of this smoothed sum, an approximation to the rx12 regression; both
  are reported.
Holdout rule: any target whose window reaches holdout_start is NaN (not computed).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.features.calendar import decision_ts, shift_decision_date
from src.features.pit import PointInTime

PARAMS = ["BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2"]
TARGET_ROW_TOLERANCE_DAYS = 5      # target: curve row on the date or up to this many calendar days earlier
LAG_RX12_ROW_TOLERANCE_DAYS = 10   # lag_rx12: curve row within this many days of e minus 12 months


class CurveContractError(ValueError):
    pass


def _L(x):
    x = np.asarray(x, dtype=float)
    return np.where(np.abs(x) < 1e-12, 1.0, (1.0 - np.exp(-x)) / np.where(np.abs(x) < 1e-12, 1.0, x))


def svensson(p: dict | pd.Series, n) -> np.ndarray:
    n = np.asarray(n, dtype=float)
    b0, b1, b2, t1 = (float(p[k]) for k in ("BETA0", "BETA1", "BETA2", "TAU1"))
    x1 = n / t1
    y = b0 + b1 * _L(x1) + b2 * (_L(x1) - np.exp(-x1))
    b3, t2 = p.get("BETA3", np.nan), p.get("TAU2", np.nan)
    if b3 is not None and t2 is not None and np.isfinite(b3) and np.isfinite(t2) and t2 > 0:
        x2 = n / float(t2)
        y = y + float(b3) * (_L(x2) - np.exp(-x2))
    return y


def check_svensson(params: pd.DataFrame, yields: pd.DataFrame, tol: float = 0.005, max_share: float = 0.01) -> dict:
    """params: obs_date x PARAMS; yields: obs_date x {1: SVENY01, ...}. Fails if more than max_share of comparisons
    differ by more than tol percentage points."""
    common = params.index.intersection(yields.index)
    p = params.loc[common]
    p = p[p[["BETA0", "BETA1", "BETA2", "TAU1"]].notna().all(axis=1)]
    if p.empty:
        raise CurveContractError("no dates with Svensson parameters and published yields to compare")
    diffs = []
    for n in yields.columns:
        fitted = np.array([svensson(r, n) for _, r in p.iterrows()], dtype=float).reshape(-1)
        pub = yields.loc[p.index, n].to_numpy(dtype=float)
        ok = np.isfinite(pub)
        diffs.append(np.abs(fitted[ok] - pub[ok]))
    d = np.concatenate(diffs)
    out = {"n_compared": int(d.size), "max_abs_diff_pp": float(d.max()), "share_over_tol": float(np.mean(d > tol)),
           "tol_pp": tol}
    if out["share_over_tol"] > max_share:
        raise CurveContractError(f"Svensson formula or units disagree with published SVENY yields: {out}")
    return out


def _sveny(n: int) -> str:
    return f"GSW_SVENY{n:02d}"


def curve_frame(pit: PointInTime, ts: pd.Timestamp | None, maturities=(1, 2, 3, 4, 5),
                obs_from: pd.Timestamp | None = None) -> pd.DataFrame:
    """Curve observations (obs_date x [PARAMS, y1..y5]) as observable at ts (as_of), or the latest vintage if ts is None."""
    cols = {}
    for k in PARAMS:
        sid = f"GSW_{k}"
        cols[k] = pit.final(sid) if ts is None else pit.series(sid, ts, obs_from)
    for n in maturities:
        cols[n] = pit.final(_sveny(n)) if ts is None else pit.series(_sveny(n), ts, obs_from)
    df = pd.DataFrame(cols)
    if obs_from is not None and ts is None:
        df = df[df.index >= obs_from]
    need = ["BETA0", "BETA1", "BETA2", "TAU1"] + list(maturities)
    return df.dropna(subset=need)


def features_at(pit: PointInTime, date: pd.Timestamp, time_et: str = "16:00", lookback_days: int = 500) -> dict:
    ts = decision_ts(date, time_et)
    cf = curve_frame(pit, ts, obs_from=pd.Timestamp(date) - pd.Timedelta(days=lookback_days))
    out = {"curve_date": pd.NaT, "slope_2y_3m": np.nan, "lag_rx12": np.nan,
           **{f"f{n}": np.nan for n in range(1, 6)}}
    if cf.empty:
        return out
    e = cf.index.max()
    r = cf.loc[e]
    y = {n: float(r[n]) for n in range(1, 6)}
    out["curve_date"] = e
    out["slope_2y_3m"] = y[2] - float(svensson(r, 0.25))
    out["f1"] = y[1]
    for n in range(2, 6):
        out[f"f{n}"] = n * y[n] - (n - 1) * y[n - 1]
    prior = cf.index[cf.index <= e - pd.DateOffset(months=12)]
    if len(prior) and (e - pd.DateOffset(months=12) - prior.max()).days <= LAG_RX12_ROW_TOLERANCE_DAYS:
        s = prior.max()
        out["lag_rx12"] = 2 * float(cf.loc[s, 2]) - y[1] - float(cf.loc[s, 1])
    return out


def _on_or_before(cf: pd.DataFrame, d: pd.Timestamp, tol_days: int = TARGET_ROW_TOLERANCE_DAYS):
    idx = cf.index[(cf.index <= d) & (cf.index >= d - pd.Timedelta(days=tol_days))]
    return cf.loc[idx.max()] if len(idx) else None


def targets(pit: PointInTime, dates: pd.DatetimeIndex, holdout_start: pd.Timestamp, horizon_months: int = 12,
            step_months: int = 3) -> pd.DataFrame:
    """rx12, rx2..rx5 and r1q per decision date from the latest curve vintage, with the holdout rule."""
    cf = curve_frame(pit, None)
    recs = []
    for t in dates:
        t = pd.Timestamp(t)
        end = shift_decision_date(t, horizon_months)
        nxt = shift_decision_date(t, step_months)
        rec = {"date": t, "target_end": end, "rx12": np.nan, "r1q": np.nan,
               **{f"rx{n}": np.nan for n in range(2, 6)}}
        a = _on_or_before(cf, t)
        if a is not None and end < holdout_start:
            b = _on_or_before(cf, end)
            if b is not None:
                rec["rx12"] = 2 * a[2] - b[1] - a[1]
                for n in range(2, 6):
                    rec[f"rx{n}"] = n * a[n] - (n - 1) * b[n - 1] - a[1]
        if a is not None and nxt < holdout_start:
            b = _on_or_before(cf, nxt)
            if b is not None:
                rec["r1q"] = r1q_from_params(a, b)
        recs.append(rec)
    return pd.DataFrame(recs).set_index("date")


def piece(a: pd.Series, b: pd.Series, j: int) -> float:
    """Quarter return p_j of the rx12 trade opened j quarters before a's date (see module docstring)."""
    m, k = 2.0 - j / 4.0, 1.0 - j / 4.0
    long = m * float(svensson(a, m)) - (m - 0.25) * float(svensson(b, m - 0.25))
    short = k * float(svensson(a, k)) - ((k - 0.25) * float(svensson(b, k - 0.25)) if k - 0.25 > 1e-12 else 0.0)
    return long - short


def r1q_from_params(a: pd.Series, b: pd.Series) -> float:
    return 0.25 * sum(piece(a, b, j) for j in range(4))
