"""Expanding-window OLS walk-forward for nested models (spec section 7).

At each decision date (test origin) t the restricted model (constant + baseline) and the unrestricted model
(constant + baseline + predictor terms) are fitted by OLS on every earlier origin s whose target was realized before
the test origin. The embargo rule is explicit and calendar-safe:

    s is a training origin for t  iff  target_end(s) + embargo_days < t   (strict, calendar days)

where target_end(s) is the date at which the target opened at s is realized (its window end). Callers that know the
decision calendar pass target_end explicitly (the pipeline passes the decision date `horizon` months later, the date
at which rx12 is read; src/features/calendar.shift_decision_date). Without it, calendar_target_end() is used: origin
plus horizon calendar months, rolled forward to the month end for month-end origins, which is never earlier than the
end on a last-business-day or a last-calendar-day calendar (30 April + 1 month is 31 May, not 30 May; 28 February
2019 + 12 months is 29 February 2020). src.asof.assert_embargo is still called on the latest training origin at every
step as a backstop: an explicit target_end that understates the window fails closed with LeakageError.
`embargo_days` has no default: every caller states it (the pipeline uses 7, experiments/*/config.yaml).

Forecasting starts at the first decision date for which `first_origin_rule(train, test_date)` returns True and
continues at every later date. design_from_dates() runs the same loop from dates alone (no target values) and returns
the first origin and the training-window size of every scored origin, so the minimum-detectable-effect simulation
(src.evaluation.inference) uses exactly the walk-forward's training windows.

Leave-one-cycle-out reruns the whole walk-forward (including the first-origin rule) with the origins of one
policy cycle from governance/policy_cycles.yaml deleted, and returns one row of results per cycle.

Holdout guard (fail closed): the holdout start is read from governance/holdout.lock and a missing lock raises. The
walk-forward refuses rows dated on or after holdout_start and any realized target whose window reaches it, unless
allow_holdout names the frozen hypothesis and approvals/gate_3.yaml exists, records decision "approved" and names
that hypothesis. (Provenance of the approval file is verified by the conductor, not here.)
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
    """holdout_start from governance/holdout.lock. Fails closed: a missing or unreadable lock raises HoldoutError."""
    p = Path(path)
    if not p.exists():
        raise HoldoutError(f"{p} is missing: refusing to run without the sealed holdout date")
    lock = yaml.safe_load(p.read_text())
    if not isinstance(lock, dict) or not lock.get("holdout_start"):
        raise HoldoutError(f"{p} has no holdout_start")
    return pd.Timestamp(lock["holdout_start"])


def load_policy_cycles(path: Path = POLICY_CYCLES) -> list[dict]:
    cycles = yaml.safe_load(Path(path).read_text())["cycles"]
    return [{"name": c["name"], "start": pd.Timestamp(c["start"]), "end": pd.Timestamp(c["end"])} for c in cycles]


def _check_gate_3(hypothesis_id) -> None:
    if hypothesis_id is True or not isinstance(hypothesis_id, str) or not hypothesis_id:
        raise HoldoutError("allow_holdout must name the frozen hypothesis id (approvals/gate_3.yaml names it)")
    if not GATE_3.exists():
        raise HoldoutError("allow_holdout requires approvals/gate_3.yaml")
    try:
        gate = yaml.safe_load(GATE_3.read_text())
    except yaml.YAMLError as exc:
        raise HoldoutError(f"approvals/gate_3.yaml is not valid YAML: {exc}") from exc
    if not isinstance(gate, dict) or str(gate.get("decision", "")).lower() != "approved":
        raise HoldoutError("approvals/gate_3.yaml does not record decision: approved")
    if hypothesis_id not in GATE_3.read_text():
        raise HoldoutError(f"approvals/gate_3.yaml does not name {hypothesis_id}")


# ---------------------------------------------------------------------------------------------------------------
# target windows and the embargo
# ---------------------------------------------------------------------------------------------------------------
def calendar_target_end(dates, horizon_months: int) -> pd.DatetimeIndex:
    """Calendar-safe realization date of an h-month target opened at each date (used when no explicit end is given).

    end = date + h calendar months (pandas DateOffset, which clips to the last day of a shorter month). For a
    month-end origin (no weekday follows it in its month: the last weekday or a later calendar day) the end is rolled
    forward to the last calendar day of the target month, because DateOffset does not roll forward (30 April + 1 month
    would be 30 May, before the 31 May month end). The result is never earlier than the target's end on a
    last-business-day or a last-calendar-day decision calendar, and equals date + h months for any other origin.
    """
    idx = pd.DatetimeIndex(dates)
    h = int(horizon_months)
    if h < 1:
        raise ValueError("horizon_months must be >= 1")
    if len(idx) == 0:
        return idx
    day = idx.normalize()
    tod = idx - day
    month_end = day + pd.offsets.MonthEnd(0)
    last_weekday = month_end - pd.to_timedelta(np.maximum(np.asarray(month_end.day_of_week) - 4, 0), unit="D")
    eom = np.asarray(day >= last_weekday)
    shifted = day + pd.DateOffset(months=h)
    rolled = shifted + pd.offsets.MonthEnd(0)
    end = pd.DatetimeIndex(np.where(eom, rolled.values, shifted.values))
    return end + tod


def target_end_dates(index, horizon_months: int, target_end=None) -> pd.DatetimeIndex:
    """Realization date of the target at each origin: the explicit `target_end` (a Series indexed by origin, or a
    sequence aligned with index) when given, else calendar_target_end(). Every end must be after its origin."""
    idx = pd.DatetimeIndex(index)
    if target_end is None:
        return calendar_target_end(idx, horizon_months)
    if isinstance(target_end, pd.Series):
        te = pd.DatetimeIndex(pd.to_datetime(target_end.reindex(idx)))
    else:
        te = pd.DatetimeIndex(pd.to_datetime(list(target_end)))
        if len(te) != len(idx):
            raise ValueError("target_end must have one date per origin")
    if te.isna().any():
        raise ValueError("target_end is missing for some decision dates")
    if np.any(np.asarray(te <= idx)):
        raise ValueError("a target ends on or before its origin")
    return te


def embargo_cutoff(ends: pd.DatetimeIndex, embargo_days: int) -> pd.DatetimeIndex:
    """Date that must be strictly before the test origin for a training origin with these target ends."""
    emb = int(embargo_days)
    if emb < 0:
        raise ValueError("embargo_days must be >= 0")
    return pd.DatetimeIndex(ends) + pd.Timedelta(days=emb)


def assert_outside_holdout(index: pd.DatetimeIndex, target: pd.Series | None, horizon_months: int,
                           allow_holdout: str | bool = False, target_end=None) -> None:
    """Refuse holdout rows and realized targets whose window reaches holdout_start (governance/holdout.lock)."""
    if allow_holdout:
        _check_gate_3(allow_holdout)
        return
    hs = holdout_start()
    if len(index) and index.max() >= hs:
        raise HoldoutError(f"data contains decision dates on or after holdout_start {hs.date()}")
    if target is not None and len(index):
        realized = target.notna().to_numpy()
        ends = target_end_dates(index, horizon_months, target_end)
        if np.any(realized & np.asarray(ends >= hs)):
            raise HoldoutError(f"a realized target window reaches holdout_start {hs.date()}")


# ---------------------------------------------------------------------------------------------------------------
# first-origin rules
# ---------------------------------------------------------------------------------------------------------------
def count_nonoverlapping(dates: Sequence[pd.Timestamp], horizon_months: int, target_end=None) -> int:
    """Largest number of origins whose target windows do not overlap (greedy in time, optimal for intervals).

    Origin d is non-overlapping with the previously selected origin s when d >= target_end(s) (windows that only
    touch at an endpoint do not overlap). target_end as in target_end_dates (explicit ends, or the calendar-safe
    default, which can only undercount)."""
    idx = pd.DatetimeIndex(dates).sort_values()
    if len(idx) == 0:
        return 0
    ends = target_end_dates(idx, horizon_months, target_end)
    count, last_end = 0, None
    for d, e in zip(idx, ends):
        if last_end is None or d >= last_end:
            count += 1
            last_end = e
    return count


def min_nonoverlapping_rule(n_min: int, horizon_months: int,
                            condition: Callable[[pd.DataFrame], pd.Series] | None = None,
                            target_end: pd.Series | None = None) -> FirstOriginRule:
    """First-origin rule: the training window holds at least n_min non-overlapping origins (with realized targets,
    which every training row has by construction) satisfying `condition` (a boolean function of the training rows).
    target_end: explicit target ends by origin date (pass the same Series as to walk_forward).

    Example for C1: min_nonoverlapping_rule(10, 12, condition=lambda tr: tr["C"] == 0, target_end=ends).
    """
    def rule(train: pd.DataFrame, test_date: pd.Timestamp) -> bool:
        rows = train if condition is None else train[np.asarray(condition(train), dtype=bool)]
        return count_nonoverlapping(rows.index, horizon_months, target_end) >= n_min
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


def _origin_spacing(index: pd.DatetimeIndex) -> float:
    if len(index) < 2:
        return 1.0
    gaps = np.diff(index.year * 12 + index.month)
    return max(float(np.median(gaps)), 1.0)


def _default_cw_lags(index: pd.DatetimeIndex, horizon_months: int) -> int:
    """ceil(1.5 * horizon in origin periods), the origin spacing taken as the median gap in months."""
    if len(index) < 2:
        return 0
    return int(math.ceil(1.5 * horizon_months / _origin_spacing(index)))


def origin_positions(index: pd.DatetimeIndex) -> np.ndarray | None:
    """Position of each decision date in origin periods (months since the first date / median spacing), so that
    Clark-West's HAC variance pairs forecasts by their distance in time and not by their rank in the scored list
    (gaps from unrealized targets or deleted cycles are not treated as adjacent). None if positions collide."""
    if len(index) == 0:
        return None
    ym = np.asarray(index.year * 12 + index.month, dtype=float)
    pos = np.rint((ym - ym[0]) / _origin_spacing(index)).astype(int)
    if np.any(np.diff(pos) <= 0):
        return None
    return pos


def _training_mask(has_target: np.ndarray, cutoff: pd.DatetimeIndex, test_date: pd.Timestamp) -> np.ndarray:
    return has_target & np.asarray(cutoff < test_date)


def walk_forward(data: pd.DataFrame, target: str, baseline: list[str], predictors: list[str], horizon_months: int,
                 first_origin_rule: FirstOriginRule, *, embargo_days: int, target_end=None,
                 cw_lags: int | None = None, constant: bool = True, feature_fn: FeatureFn | None = None,
                 allow_holdout: str | bool = False) -> WalkForwardResult:
    """Expanding-window OLS walk-forward of baseline vs baseline + predictors.

    data: one row per decision date (sorted, unique DatetimeIndex) holding the target and point-in-time features.
    A NaN target means "not realized"; such rows are never used for training and are forecast but not scored.
    embargo_days (required): training origin s is used for test origin t only if target_end(s) + embargo_days < t.
    target_end: realization date of each origin's target (Series indexed by decision date); default
    calendar_target_end(index, horizon_months).
    feature_fn(train, test) -> (train, test), optional: builds training-window-dependent features (for example a
    recursive Cochrane-Piazzesi factor). It receives only the embargoed training rows and the test row with the
    target column removed.
    cw_lags: Newey-West lags for Clark-West; default ceil(1.5 * horizon in origin periods). The HAC variance pairs
    scored forecasts by their distance in origin periods (origin_positions), so gaps are not treated as adjacent.
    """
    if not isinstance(data.index, pd.DatetimeIndex):
        raise TypeError("data must be indexed by decision date (DatetimeIndex)")
    if not data.index.is_unique:
        raise ValueError("duplicate decision dates")
    emb = int(embargo_days)
    df = data.sort_index()
    ends = target_end_dates(df.index, horizon_months, target_end)
    assert_outside_holdout(df.index, df[target], horizon_months, allow_holdout, target_end=ends)
    overlap = set(baseline) & set(predictors)
    if overlap:
        raise ValueError(f"columns in both baseline and predictors: {sorted(overlap)}")
    cols_r = list(baseline)
    cols_u = list(baseline) + list(predictors)
    k_u = len(cols_u) + int(constant)
    cutoff = embargo_cutoff(ends, emb)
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
        mask = _training_mask(has_target, cutoff, test_date)
        if not mask.any():
            continue
        last = int(np.flatnonzero(mask)[-1])
        train_end = df.index[last]
        assert_embargo(train_end, test_date, int(horizon_months), emb)    # src.asof backstop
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
                    "train_target_end": ends[df.index.get_loc(tr_end)],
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
    pos_all = origin_positions(df.index)
    positions = None if pos_all is None else pos_all[df.index.get_indexer(scored.index)]
    return WalkForwardResult(
        predictions=pred,
        coefs_unrestricted=pd.DataFrame(np.vstack(cu), index=pred.index, columns=names + cols_u),
        coefs_restricted=pd.DataFrame(np.vstack(cr), index=pred.index, columns=names + cols_r),
        first_origin=first, oos_r2=oos_r2(y, f1, f0),
        clark_west=clark_west(y, f0, f1, lags, positions=positions), cw_lags=lags,
        n_test=len(scored),
        settings={"target": target, "baseline": cols_r, "predictors": list(predictors),
                  "horizon_months": int(horizon_months), "embargo_days": emb, "constant": constant,
                  "embargo_rule": "training origin s used for test origin t iff target_end(s) + embargo_days < t",
                  "target_end_source": "calendar_target_end (calendar-safe default)" if target_end is None
                  else "explicit",
                  "oos_r2_benchmark": "restricted model (constant + baseline); the historical mean only when the "
                                      "baseline is empty",
                  "cw_hac_pairs": "by distance in origin periods" if positions is not None else "by scored rank"})


def design_from_dates(data: pd.DataFrame, realized, horizon_months: int, first_origin_rule: FirstOriginRule, *,
                      embargo_days: int, target_end=None, exclude=None) -> dict:
    """The walk-forward design fixed from dates and features alone (no target values).

    Runs walk_forward's own first-origin loop with `realized` (boolean per decision date: the target will be realized
    before the holdout) in place of the target. The origin grid is the realized origins of `data`; `exclude`
    (optional boolean per row of data, e.g. a deleted policy cycle) removes origins from training, scoring and the
    first-origin rule, as walk_forward on the reduced data does, while they keep their place on the grid. Returns
    n_origins (grid size), first_test (grid position of the first scored origin), train_sizes (training-prefix length
    on the grid of every scored origin, same embargo rule as walk_forward), included (None when nothing is excluded),
    first_origin (a decision date, possibly unrealized) and the settings. Pass n_origins, first_test, train_sizes and
    included to inference.WalkForwardDesign.
    """
    df = data.sort_index()
    has = pd.Series(realized).reindex(df.index).fillna(False).to_numpy(dtype=bool)
    if exclude is None:
        keep = np.ones(len(df), dtype=bool)
    elif isinstance(exclude, pd.Series):
        keep = ~exclude.reindex(df.index).fillna(False).to_numpy(dtype=bool)
    else:
        keep = ~np.asarray(exclude, dtype=bool)
        if keep.shape != (len(df),):
            raise ValueError("exclude needs one entry per row of data")
    ends = target_end_dates(df.index, horizon_months, target_end)
    if np.any(np.diff(ends.asi8) < 0):
        raise ValueError("target ends must not decrease with the origin date")
    cutoff = embargo_cutoff(ends, embargo_days)
    first = None
    for d in df.index[keep]:
        mask = _training_mask(has & keep, cutoff, d)
        if mask.any() and first_origin_rule(df.loc[mask], d):
            first = d
            break
    out = {"first_origin": first, "horizon_months": int(horizon_months), "embargo_days": int(embargo_days),
           "target_end_source": "explicit" if target_end is not None else "calendar_target_end"}
    rpos = np.flatnonzero(has)
    rdates = df.index[rpos]
    inc = keep[rpos]
    out.update({"n_origins": int(rpos.size), "first_test": None, "train_sizes": None,
                "included": None if inc.all() else tuple(int(v) for v in inc)})
    if first is None:
        return out
    scored = np.flatnonzero(np.asarray(rdates >= first) & inc)
    if scored.size == 0:
        return out
    rcut = cutoff[rpos]
    sizes = [int(np.sum(np.asarray(rcut < rdates[j]))) for j in scored]
    out.update({"first_test": int(scored[0]), "train_sizes": tuple(sizes), "first_scored_origin": rdates[scored[0]]})
    return out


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
                        horizon_months: int, first_origin_rule: FirstOriginRule, *, embargo_days: int,
                        cycles: list[dict] | None = None, drop: str = "window", target_end=None,
                        **kwargs) -> LeaveOneCycleOutResult:
    """Rerun the walk-forward once per policy cycle with that cycle's origins deleted.

    drop="window" (default) deletes every origin whose target window [t, target_end(t)] intersects the cycle, so no
    remaining training target was realized inside it; drop="origin" deletes only decision dates inside [start, end].
    Each row reports the walk-forward OOS R-squared and Clark-West result on the reduced data, and the full-sample
    OLS coefficient of each predictor on the reduced data (beta_<name>, in-sample, fixed columns only).
    """
    if cycles is None:
        cycles = load_policy_cycles()
    idx = data.index
    ends = target_end_dates(idx, horizon_months, target_end)
    rows, results = [], {}
    for c in cycles:
        start, end = pd.Timestamp(c["start"]), pd.Timestamp(c["end"])
        if drop == "origin":
            out = (idx >= start) & (idx <= end)
        elif drop == "window":
            out = np.asarray(idx <= end) & np.asarray(ends >= start)
        else:
            raise ValueError("drop must be 'origin' or 'window'")
        reduced = data.loc[~out]
        row = {"cycle": c["name"], "start": start, "end": end, "n_dropped": int(out.sum()),
               "n_remaining": int(len(reduced))}
        try:
            res = walk_forward(reduced, target, baseline, predictors, horizon_months, first_origin_rule,
                               embargo_days=embargo_days, target_end=target_end, **kwargs)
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
