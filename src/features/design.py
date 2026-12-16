"""Decision-date design for C1, C2 and their exploratory variants.

build_features(): one row per decision date, every column built through src.asof.as_of at decision_ts
(curve.features_at, labor.w_at, labor.labor_at, prices.cpi_at, prices.q_ce_at, prices.gap_at); then the regime
C (src/regimes/core_cpi.py; from core_g12_published, the one-decimal published figure formed in decimal arithmetic, or
from unrounded core_g12, per c_rounding(cfg)) and the predictor terms (W_1mC = W (1 - C); q_CE, q_x_K = q_CE K;
gap_x_K = gap K).

build_targets(): rx12, rx2..rx5 and r1q from the latest curve vintage (src/features/curve.py), NaN for any window that
reaches the holdout start.

The Cochrane-Piazzesi factor is recursive: make_cp_feature_fn() returns the walk-forward feature_fn that estimates
gamma by OLS of the average of rx2..rx5 on [1, f1..f5] over the embargoed training rows only and applies it to the
training rows and the test row (whose forwards are as-of features). It drops rx2..rx5 from both frames, so no realized
return of the test row can reach the model. full_sample_cp() is the in-sample version, used only for in-sample
coefficient inference and the leave-one-cycle-out coefficient column (both reported as in-sample).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.features import curve, curve_h15, labor, prices
from src.features.calendar import decision_ts
from src.features.pit import PointInTime
from src.regimes.core_cpi import regime_c

FWD = ["f1", "f2", "f3", "f4", "f5"]
AUX = ["rx2", "rx3", "rx4", "rx5"]


def build_features(pit: PointInTime, dates: pd.DatetimeIndex, cfg: dict, mapping: dict | None = None) -> pd.DataFrame:
    fc = cfg.get("features", {})
    time_et = cfg.get("decision", {}).get("time_et", "16:00")
    curve_src = cfg.get("target", {}).get("source", "gsw")
    wcfg = fc.get("W", {})
    rows = []
    for d in dates:
        ts = decision_ts(d, time_et)
        rec = {"date": pd.Timestamp(d), "decision_ts": ts}
        if curve_src == "gsw":
            rec.update(curve.features_at(pit, d, time_et))
        elif curve_src == "h15":
            rec.update(curve_h15.features_at(pit, d, time_et))
        else:
            raise ValueError(f"unknown curve source {curve_src}")
        rec.update(labor.w_at(pit, ts, float(wcfg.get("winsor_sd", 3.0)), int(wcfg.get("min_history_quarters", 8))))
        rec.update(labor.labor_at(pit, ts))
        rec.update(prices.cpi_at(pit, ts))
        if mapping is not None:
            rec.update(prices.q_ce_at(pit, ts, mapping))
            rec["gap"] = prices.gap_at(pit, ts, mapping)
            rec["energy_g12"] = labor.pct_change_12m(pit.series(mapping["energy_baseline"], ts))[0]
        rows.append(rec)
    df = pd.DataFrame(rows).set_index("date")
    thr = float(fc.get("C", {}).get("threshold_pct", 3.0))
    # one_decimal: the published one-decimal figure (half up, decimal arithmetic; src.features.prices.published_g12)
    core = df["core_g12_published" if c_rounding(cfg) == "one_decimal" else "core_g12"].astype(float)
    df["C"] = regime_c(core, thr)
    df["W_1mC"] = df["W"] * (1.0 - df["C"])
    if mapping is not None:
        df["K"] = df["C"]
        df["q_x_K"] = df["q_CE"] * df["K"]
        df["q_x_1mK"] = df["q_CE"] * (1.0 - df["K"])
        df["gap_x_K"] = df["gap"] * df["K"]
    return df


C_ROUNDING = ("none", "one_decimal")


def c_rounding(cfg: dict) -> str:
    """Reading of "latest published 12-month change" in the C (and K) rule: "one_decimal" = the change as BLS
    publishes it, rounded half up to one decimal in decimal arithmetic (director decisions 7 to 9; every config in
    experiments/ sets it, and src.run.preflight refuses a confirmatory config that does not); "none" = the change
    computed from NSA index levels, unrounded (a counted sensitivity reading; also the value when the setting is
    omitted). Recorded in metrics.json interpretations; anything else refuses."""
    v = str((cfg.get("features", {}).get("C", {}) or {}).get("rounding", "none"))
    if v not in C_ROUNDING:
        raise ValueError(f"features.C.rounding must be one of {C_ROUNDING}, got {v!r}")
    return v


def build_targets(pit: PointInTime, dates: pd.DatetimeIndex, cfg: dict, holdout_start: pd.Timestamp) -> pd.DataFrame:
    src = cfg.get("target", {}).get("source", "gsw")
    if src == "gsw":
        return curve.targets(pit, dates, holdout_start)
    if src == "h15":
        return curve_h15.targets(pit, dates, holdout_start)
    raise ValueError(src)


def realizable(pit: PointInTime, dates: pd.DatetimeIndex, cfg: dict, holdout_start: pd.Timestamp) -> pd.Series:
    """Whether the 12-month target of each date can be realized, from dates alone (curve observation dates near t
    and t+12m, window before the holdout). Used to fix the design (MDE, first origin) before target values are read."""
    from src.features.calendar import shift_decision_date
    sid = "GSW_SVENY01" if cfg.get("target", {}).get("source", "gsw") == "gsw" else "H15_CMT_1Y"
    obs = pd.DatetimeIndex(pit.rows(sid)["obs_date"].unique()).sort_values()

    def near(d):
        i = obs.searchsorted(d, side="right")
        return i > 0 and (d - obs[i - 1]).days <= 5

    out = []
    for t in dates:
        end = shift_decision_date(t, 12)
        out.append(bool(end < holdout_start and near(t) and near(end)))
    return pd.Series(out, index=dates)


def cp_gamma(train: pd.DataFrame, fwd=FWD, aux=AUX) -> np.ndarray:
    rows = train.dropna(subset=list(aux) + list(fwd))
    if len(rows) < len(fwd) + 2:
        return np.full(len(fwd) + 1, np.nan)
    y = rows[list(aux)].mean(axis=1).to_numpy(dtype=float)
    X = np.column_stack([np.ones(len(rows)), rows[list(fwd)].to_numpy(dtype=float)])
    return np.linalg.lstsq(X, y, rcond=None)[0]


def cp_apply(df: pd.DataFrame, gamma: np.ndarray, fwd=FWD) -> np.ndarray:
    X = np.column_stack([np.ones(len(df)), df[list(fwd)].to_numpy(dtype=float)])
    return X @ gamma


def make_cp_feature_fn(out: str = "cp", fwd=FWD, aux=AUX):
    def fn(train: pd.DataFrame, test: pd.DataFrame):
        g = cp_gamma(train, fwd, aux)
        train, test = train.copy(), test.copy()
        train[out] = cp_apply(train, g, fwd)
        test[out] = cp_apply(test, g, fwd)
        return (train.drop(columns=[c for c in aux if c in train.columns]),
                test.drop(columns=[c for c in aux if c in test.columns]))
    return fn


def full_sample_cp(df: pd.DataFrame, fwd=FWD, aux=AUX) -> pd.Series:
    return pd.Series(cp_apply(df, cp_gamma(df, fwd, aux), fwd), index=df.index)
