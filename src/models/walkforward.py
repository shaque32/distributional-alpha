"""Expanding-window OLS walk-forward for nested models (spec section 7).

At each decision date (test origin) the restricted model (constant + baseline) and the unrestricted model
(constant + baseline + predictor terms) are fitted by OLS on every earlier origin whose target was realized before
the test origin: a training origin s is used only if s + horizon_months + embargo_days < test origin, and
src.asof.assert_embargo is called on the latest training origin at every step. Forecasting starts at the first
decision date for which `first_origin_rule(train, test_date)` returns True and continues at every later date.

Leave-one-cycle-out reruns the whole walk-forward (including the first-origin rule) with the origins of one
policy cycle from governance/policy_cycles.yaml deleted, and returns one row of results per cycle.

Holdout guard: the walk-forward refuses rows dated on or after holdout_start (governance/holdout.lock) and any
realized target whose window reaches holdout_start, unless allow_holdout=True, which in turn requires
approvals/gate_3.yaml to exist.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Sequence

import numpy as np
import pandas as pd
import yaml

from src.asof import LeakageError, assert_embargo
from src.evaluation.inference import clark_west, oos_r2

ROOT = Path(__file__).resolve().parents[2]
HOLDOUT_LOCK = ROOT / "governance" / "holdout.lock"
POLICY_CYCLES = ROOT / "governance" / "policy_cycles.yaml"
GATE_3 = ROOT / "approvals" / "gate_3.yaml"
SPEC_HOLDOUT_START = pd.Timestamp("2024-01-01")  # spec section 7; used only if the lock file is missing (fail closed)

FirstOriginRule = Callable[[pd.DataFrame, pd.Timestamp], bool]
FeatureFn = Callable[[pd.DataFrame, pd.DataFrame], "tuple[pd.DataFrame, pd.DataFrame]"]


class HoldoutError(LeakageError):
    pass


class NoForecastOrigins(ValueError):
    pass


# ---------------------------------------------------------------------------------------------------------------
# governance inputs (read only)
# ---------------------------------------------------------------------------------------------------------------
def holdout_start(path: Path = HOLDOUT_LOCK) -> pd.Timestamp:
    if not Path(path).exists():
        return SPEC_HOLDOUT_START
    lock = yaml.safe_load(Path(path).read_text())
    return pd.Timestamp(lock["holdout_start"])


def load_policy_cycles(path: Path = POLICY_CYCLES) -> list[dict]:
    cycles = yaml.safe_load(Path(path).read_text())["cycles"]
    return [{"name": c["name"], "start": pd.Timestamp(c["start"]), "end": pd.Timestamp(c["end"])} for c in cycles]


def assert_outside_holdout(index: pd.DatetimeIndex, target: pd.Series | None, horizon_months: int,
                           allow_holdout: bool = False) -> None:
    """Refuse holdout rows and realized targets whose window reaches holdout_start (governance/holdout.lock)."""
    if allow_holdout:
        if not GATE_3.exists():
            raise HoldoutError("allow_holdout=True requires approvals/gate_3.yaml")
        return
    hs = holdout_start()
    if len(index) and index.max() >= hs:
        raise HoldoutError(f"data contains decision dates on or after holdout_start {hs.date()}")
    if target is not None:
        realized = target.notna().to_numpy()
        ends = index + pd.DateOffset(months=int(horizon_months))
        if np.any(realized & (ends >= hs)):
            raise HoldoutError(f"a realized target window reaches holdout_start {hs.date()}")


# ---------------------------------------------------------------------------------------------------------------
# first-origin rules
# ---------------------------------------------------------------------------------------------------------------
def count_nonoverlapping(dates: Sequence[pd.Timestamp], horizon_months: int) -> int:
    """Largest number of origins whose horizon windows do not overlap (greedy in time, optimal for equal lengths)."""
    count, last_end = 0, None
    for d in sorted(pd.DatetimeIndex(dates)):
        if last_end is None or d >= last_end:
            count += 1
            last_end = d + pd.DateOffset(months=int(horizon_months))
    return count


def min_nonoverlapping_rule(n_min: int, horizon_months: int,
                            condition: Callable[[pd.DataFrame], pd.Series] | None = None) -> FirstOriginRule:
    """First-origin rule: the training window holds at least n_min non-overlapping origins (with realized targets,
    which every training row has by construction) satisfying `condition` (a boolean function of the training rows).

    Example for C1: min_nonoverlapping_rule(10, 12, condition=lambda tr: tr["C"] == 0).
    """
    def rule(train: pd.DataFrame, test_date: pd.Timestamp) -> bool:
        rows = train if condition is None else train[np.asarray(condition(train), dtype=bool)]
        return count_nonoverlapping(rows.index, horizon_months) >= n_min
    return rule


# ---------------------------------------------------------------------------------------------------------------
# walk-forward
# ---------------------------------------------------------------------------------------------------------------
@dataclass
class WalkForwardResult:
    predictions: pd.DataFrame          # per test origin: y, f_restricted, f_unrestricted, n_train, train_end, ranks
    coefs_unrestricted: pd.DataFrame   # per test origin
    coefs_restricted: pd.DataFrame
    first_origin: pd.Timestamp
    oos_r2: float
    clark_west: dict
    cw_lags: int
    n_test: int
    settings: dict = field(default_factory=dict)


def _design(df: pd.DataFrame, cols: list[str], constant: bool) -> np.ndarray:
    X = df[cols].to_numpy(dtype=float) if cols else np.empty((len(df), 0))
    if constant:
        X = np.column_stack([np.ones(len(df)), X])
    return X


def _fit(y: np.ndarray, X: np.ndarray) -> tuple[np.ndarray, int]:
    beta, _, rank, _ = np.linalg.lstsq(X, y, rcond=None)
    return beta, int(rank)


def _default_cw_lags(index: pd.DatetimeIndex, horizon_months: int) -> int:
    """ceil(1.5 * horizon in origin periods), the origin spacing taken as the median gap in months."""
    if len(index) < 2:
        return 0
    gaps = np.diff(index.year * 12 + index.month)
    spacing = max(float(np.median(gaps)), 1.0)
    return int(math.ceil(1.5 * horizon_months / spacing))


def walk_forward(data: pd.DataFrame, target: str, baseline: list[str], predictors: list[str], horizon_months: int,
                 first_origin_rule: FirstOriginRule, *, embargo_days: int = 0, cw_lags: int | None = None,
                 constant: bool = True, feature_fn: FeatureFn | None = None,
                 allow_holdout: bool = False) -> WalkForwardResult:
    """Expanding-window OLS walk-forward of baseline vs baseline + predictors.

    data: one row per decision date (sorted, unique DatetimeIndex) holding the target and point-in-time features.
    A NaN target means "not realized"; such rows are never used for training and are forecast but not scored.
    feature_fn(train, test) -> (train, test), optional: builds training-window-dependent features (for example a
    recursive Cochrane-Piazzesi factor). It receives only the embargoed training rows and the test row with the
    target column removed.
    cw_lags: Newey-West lags for Clark-West; default ceil(1.5 * horizon in origin periods).
    """
    if not isinstance(data.index, pd.DatetimeIndex):
        raise TypeError("data must be indexed by decision date (DatetimeIndex)")
    if not data.index.is_unique:
        raise ValueError("duplicate decision dates")
    df = data.sort_index()
    assert_outside_holdout(df.index, df[target], horizon_months, allow_holdout)
    overlap = set(baseline) & set(predictors)
    if overlap:
        raise ValueError(f"columns in both baseline and predictors: {sorted(overlap)}")
    cols_r = list(baseline)
    cols_u = list(baseline) + list(predictors)
    k_u = len(cols_u) + int(constant)
    realized_end = df.index + pd.DateOffset(months=int(horizon_months)) + pd.Timedelta(days=int(embargo_days))
    has_target = df[target].notna().to_numpy()
    y_all = df[target].to_numpy(dtype=float)
    if feature_fn is None:
        # fixed features: build the design matrices once; both models use the same complete training rows
        Xu_all = _design(df, cols_u, constant)
        Xr_all = _design(df, cols_r, constant)
        complete = has_target & np.all(np.isfinite(Xu_all), axis=1)

    rec, cu, cr = [], [], []
    first = None
    for i, test_date in enumerate(df.index):
        mask = has_target & (realized_end < test_date)
        if not mask.any():
            continue
        train_end = df.index[mask].max()
        assert_embargo(train_end, test_date, int(horizon_months), int(embargo_days))
        if first is None:
            if not first_origin_rule(df.loc[mask], test_date):
                continue
            first = test_date
        if feature_fn is None:
            rows = mask & complete
            n_tr = int(rows.sum())
            if n_tr < k_u + 1:
                raise ValueError(f"{test_date.date()}: {n_tr} complete training rows for {k_u} parameters")
            y_tr = y_all[rows]
            Xu_tr, Xr_tr = Xu_all[rows], Xr_all[rows]
            x_u, x_r = Xu_all[i], Xr_all[i]
            tr_end = df.index[rows].max()
        else:
            test = df.loc[[test_date]].drop(columns=[target])
            train, test = feature_fn(df.loc[mask].copy(), test.copy())
            if train.index.max() > train_end or len(test) != 1 or test.index[0] != test_date or target in test:
                raise LeakageError("feature_fn changed the training window or the test row")
            tr = train.dropna(subset=[target] + cols_u)
            n_tr = len(tr)
            if n_tr < k_u + 1:
                raise ValueError(f"{test_date.date()}: {n_tr} complete training rows for {k_u} parameters")
            y_tr = tr[target].to_numpy(dtype=float)
            Xu_tr, Xr_tr = _design(tr, cols_u, constant), _design(tr, cols_r, constant)
            x_u, x_r = _design(test, cols_u, constant)[0], _design(test, cols_r, constant)[0]
            tr_end = tr.index.max()
        b_u, rank_u = _fit(y_tr, Xu_tr)
        b_r, rank_r = _fit(y_tr, Xr_tr)
        rec.append({"date": test_date, "y": y_all[i], "f_restricted": float(x_r @ b_r),
                    "f_unrestricted": float(x_u @ b_u), "n_train": n_tr, "train_end": tr_end,
                    "rank_restricted": rank_r, "rank_unrestricted": rank_u})
        cu.append(b_u)
        cr.append(b_r)
    if first is None:
        raise NoForecastOrigins("the first-origin rule never held")
    pred = pd.DataFrame(rec).set_index("date")
    names = ["const"] if constant else []
    scored = pred.dropna(subset=["y", "f_restricted", "f_unrestricted"])
    lags = _default_cw_lags(df.index, horizon_months) if cw_lags is None else int(cw_lags)
    if len(scored) < 2:
        raise NoForecastOrigins("fewer than two scored forecasts")
    y, f0, f1 = (scored[c].to_numpy(dtype=float) for c in ("y", "f_restricted", "f_unrestricted"))
    return WalkForwardResult(
        predictions=pred,
        coefs_unrestricted=pd.DataFrame(np.vstack(cu), index=pred.index, columns=names + cols_u),
        coefs_restricted=pd.DataFrame(np.vstack(cr), index=pred.index, columns=names + cols_r),
        first_origin=first, oos_r2=oos_r2(y, f1, f0), clark_west=clark_west(y, f0, f1, lags), cw_lags=lags,
        n_test=len(scored),
        settings={"target": target, "baseline": cols_r, "predictors": list(predictors),
                  "horizon_months": int(horizon_months), "embargo_days": int(embargo_days), "constant": constant})


# ---------------------------------------------------------------------------------------------------------------
# leave-one-cycle-out
# ---------------------------------------------------------------------------------------------------------------
@dataclass
class LeaveOneCycleOutResult:
    table: pd.DataFrame                       # one row per cycle
    results: dict[str, WalkForwardResult]     # cycle name -> walk-forward result (cycles that produced forecasts)


def _full_sample_betas(df: pd.DataFrame, target: str, baseline: list[str], predictors: list[str],
                       constant: bool) -> dict:
    tr = df.dropna(subset=[target] + list(baseline) + list(predictors))
    cols = list(baseline) + list(predictors)
    if len(tr) <= len(cols) + int(constant):
        return {f"beta_{p}": float("nan") for p in predictors}
    b, _ = _fit(tr[target].to_numpy(dtype=float), _design(tr, cols, constant))
    off = int(constant) + len(baseline)
    return {f"beta_{p}": float(b[off + j]) for j, p in enumerate(predictors)}


def leave_one_cycle_out(data: pd.DataFrame, target: str, baseline: list[str], predictors: list[str],
                        horizon_months: int, first_origin_rule: FirstOriginRule, *, cycles: list[dict] | None = None,
                        drop: str = "origin", **kwargs) -> LeaveOneCycleOutResult:
    """Rerun the walk-forward once per policy cycle with that cycle's origins deleted.

    drop="origin" deletes decision dates inside [start, end]; drop="window" also deletes origins whose target window
    [t, t + horizon] intersects the cycle. Each row reports the walk-forward OOS R-squared and Clark-West result on the
    reduced data, and the full-sample OLS coefficient of each predictor on the reduced data (beta_<name>).
    """
    if cycles is None:
        cycles = load_policy_cycles()
    idx = data.index
    rows, results = [], {}
    for c in cycles:
        start, end = pd.Timestamp(c["start"]), pd.Timestamp(c["end"])
        if drop == "origin":
            out = (idx >= start) & (idx <= end)
        elif drop == "window":
            out = (idx <= end) & (idx + pd.DateOffset(months=int(horizon_months)) >= start)
        else:
            raise ValueError("drop must be 'origin' or 'window'")
        reduced = data.loc[~out]
        row = {"cycle": c["name"], "start": start, "end": end, "n_dropped": int(out.sum()),
               "n_remaining": int(len(reduced))}
        try:
            res = walk_forward(reduced, target, baseline, predictors, horizon_months, first_origin_rule, **kwargs)
        except NoForecastOrigins as exc:
            row.update({"status": f"no forecasts: {exc}", "first_origin": pd.NaT, "n_test": 0,
                        "oos_r2": float("nan"), "cw_stat": float("nan"), "cw_t": float("nan"),
                        "cw_p": float("nan")})
        else:
            results[c["name"]] = res
            row.update({"status": "ok", "first_origin": res.first_origin, "n_test": res.n_test,
                        "oos_r2": res.oos_r2, "cw_stat": res.clark_west["stat"], "cw_t": res.clark_west["t_stat"],
                        "cw_p": res.clark_west["p_value"]})
        row.update(_full_sample_betas(reduced, target, baseline, predictors, kwargs.get("constant", True)))
        rows.append(row)
    return LeaveOneCycleOutResult(table=pd.DataFrame(rows), results=results)
