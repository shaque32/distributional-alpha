"""Round 2 pre-target checks (spec v4 sections 4, 5.3 and 5.6). None of these functions reads target values.

- closed_hypothesis_check: refuses a card whose (predictor concept, target concept, horizon) equals a closed test's,
  and flags any card that shares a closed test's predictor concept or target concept for the adversaries.
- spanning: R-squared of the predictor on the core and full baselines over the development decision dates.
- composition: correlation of a wage or income predictor with low-wage employment change and the unemployment rate.
- regime_support: non-overlapping development observations and distinct episodes per regime.
- timing_check: the information-timing table (publication lag of each predictor against the aggregate releases).
- touched_target_windows: from Round 1 run directories, the span of target windows any run has loaded.
"""
from __future__ import annotations

import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from src.conductor.common import ROOT

CLOSED_FILE = ROOT / "round2/closed_hypotheses.yaml"
SPANNING_MAX_FULL_R2 = 0.5
COMPOSITION_FLAG_ABS_CORR = 0.3
REGIME_MIN_NONOVERLAP = 10
REGIME_MIN_EPISODES = 2


# ---------------------------------------------------------------------------------------------------------------
def load_closed(path: Path = CLOSED_FILE) -> list[dict]:
    return yaml.safe_load(path.read_text())["closed"]


def closed_hypothesis_check(card: dict, closed: list[dict] | None = None) -> dict:
    """card needs round2.predictor_concept, round2.target_concept, round2.horizon_months (and, when it shares a
    concept with a closed test, round2.reparameterisation_statement). Returns refused, flags and reasons."""
    closed = load_closed() if closed is None else closed
    r2 = card.get("round2") or {}
    pc, tc, h = r2.get("predictor_concept"), r2.get("target_concept"), r2.get("horizon_months")
    out = {"refused": False, "flags": [], "reasons": []}
    if not (pc and tc and h):
        out["refused"] = True
        out["reasons"].append("round2.predictor_concept, target_concept and horizon_months are required")
        return out
    for c in closed:
        concept_match = pc == c["predictor_concept"] or pc in c.get("related_predictor_concepts", [])
        same_p, same_t, same_h = concept_match, tc == c["target_concept"], int(h) == int(c["horizon_months"])
        sgn, csgn = str(r2.get("sign") or "").strip().lower(), str(c.get("sign") or "").strip().lower()
        reversed_of_this = (str(r2.get("reversed_sign_of") or "") == "H-rates_front_end-01" == str(c["id"]).split(" ")[0]
                            and {sgn, csgn} == {"positive", "negative"})
        if same_p and same_t and same_h and not reversed_of_this:
            out["refused"] = True
            out["reasons"].append(f"re-parameterisation of closed test {c['id']} (same predictor concept, target "
                                  "concept and horizon)")
        elif same_p:
            out["flags"].append(f"shares the predictor concept of closed test {c['id']}: adversaries must rule on "
                                "re-parameterisation")
        elif same_t and same_h:
            out["flags"].append(f"same target and horizon as closed test {c['id']}")
    if out["flags"] and not r2.get("reparameterisation_statement"):
        out["refused"] = True
        out["reasons"].append("flagged against a closed test but round2.reparameterisation_statement is empty")
    if r2.get("reversed_sign_of"):
        if r2.get("reversed_sign_of") != "H-rates_front_end-01":
            out["refused"] = True
            out["reasons"].append("spec v4 section 4 allows a reversed-sign card only for C1 (H-rates_front_end-01)")
        if not r2.get("author_informed"):
            out["refused"] = True
            out["reasons"].append("a reversed-sign version of a closed test must be labelled author_informed")
        if r2.get("confirmatory_candidate"):
            # ruling R0-1 addendum: the untouched segment is not "unseen" in the sense of spec section 4, so a
            # reversed-sign card can only be confirmed on forward data; in Round 2 it is always exploratory
            out["refused"] = True
            out["reasons"].append("reversed-sign card is capped at exploratory: only forward data counts as unseen "
                                  "(ruling R0-1 addendum)")
    return out


# ---------------------------------------------------------------------------------------------------------------
def _r2(y: np.ndarray, X: np.ndarray) -> float:
    X = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    u = y - X @ b
    return float(1 - u @ u / np.sum((y - y.mean()) ** 2))


def spanning(pred: pd.Series, core: pd.DataFrame, full: pd.DataFrame | None = None,
             target_derived: tuple = ("lag_target", "lag_rx", "rx", "lag_y")) -> dict:
    """R-squared of the predictor on the NON-TARGET core (and full) baseline terms over common development decision
    dates. Full-baseline R-squared above 0.5 requires a registered residualised predictor (spec v4 section 5.3).
    Target-derived columns (the lagged target) are refused: regressing on them would read realized returns,
    including the untouched segment, before the test (audit R0 finding 4)."""
    for df in (core, full):
        if df is None:
            continue
        bad = [c for c in df.columns if str(c).startswith(tuple(target_derived))]
        if bad:
            raise ValueError(f"spanning: target-derived baseline columns refused: {bad}")
    df = pd.concat([pred.rename("_x"), core.add_prefix("core_")], axis=1).dropna()
    out = {"n": int(len(df)), "core_terms": list(core.columns),
           "core_r2": _r2(df["_x"].to_numpy(), df.filter(like="core_").to_numpy())}
    if full is not None:
        dff = pd.concat([pred.rename("_x"), full.add_prefix("full_")], axis=1).dropna()
        out.update({"full_terms": list(full.columns), "n_full": int(len(dff)),
                    "full_r2": _r2(dff["_x"].to_numpy(), dff.filter(like="full_").to_numpy())})
    rmax = max(out["core_r2"], out.get("full_r2", 0.0))
    out["max_r2"] = rmax
    out["requires_residualised_predictor"] = bool(rmax > SPANNING_MAX_FULL_R2)
    out["rule"] = f"full (or core) baseline R-squared > {SPANNING_MAX_FULL_R2} requires a residualised predictor"
    return out


def composition(pred: pd.Series, low_wage_emp_change: pd.Series, unemployment: pd.Series,
                employed_only: bool, periods_per_year: int = 12) -> dict:
    """Correlations of the predictor with low-wage employment change and with the unemployment rate (level and
    12-month change). Flag a mechanical cycle effect when the measure covers only the employed and any |corr| > 0.3."""
    df = pd.concat([pred.rename("x"), low_wage_emp_change.rename("lw_emp"), unemployment.rename("ur")], axis=1)
    df["d_ur"] = df["ur"].diff(periods_per_year)          # 12-month change at any frequency
    df = df.dropna()
    c = {k: float(df["x"].corr(df[k])) for k in ("lw_emp", "ur", "d_ur")}
    flag = employed_only and any(abs(v) > COMPOSITION_FLAG_ABS_CORR for v in c.values())
    return {"n": int(len(df)), "corr": c, "employed_only": employed_only, "mechanical_cycle_flag": bool(flag),
            "rule": f"employed-only measure with |corr| > {COMPOSITION_FLAG_ABS_CORR} must use a composition-robust "
                    "alternative or justify why not"}


def regime_support(regime: pd.Series, horizon_months: int) -> dict:
    """Non-overlapping observations (one origin per horizon) and distinct contiguous episodes per regime value.
    A regime may enter as an interaction only with >= 10 non-overlapping observations in >= 2 episodes."""
    from src.models.walkforward import count_nonoverlapping
    r = regime.dropna().sort_index()
    out = {}
    for v in sorted(r.unique()):
        idx = r.index[r == v]
        isv = (r == v).to_numpy()
        ep = int(np.sum(isv & ~np.concatenate([[False], isv[:-1]])))
        nn = count_nonoverlapping(idx, horizon_months)
        out[str(v)] = {"n_origins": int(len(idx)), "n_nonoverlapping": int(nn), "episodes": ep,
                       "interaction_allowed": bool(nn >= REGIME_MIN_NONOVERLAP and ep >= REGIME_MIN_EPISODES)}
    return {"by_value": out, "interaction_allowed": all(v["interaction_allowed"] for v in out.values())}


def timing_check(table: list[dict]) -> dict:
    """table rows: {series, typical_release_lag_days (after period end), aggregate, aggregate_release_lag_days,
    advantage_explanation}. A predictor published after the aggregate it predicts needs an explanation."""
    rows, ok = [], True
    for r in table:
        later = float(r["typical_release_lag_days"]) > float(r["aggregate_release_lag_days"])
        need = later and not str(r.get("advantage_explanation") or "").strip()
        ok &= not need
        rows.append({**r, "published_after_aggregate": later, "rejected_for_missing_explanation": need})
    return {"rows": rows, "pass": bool(ok)}


# ---------------------------------------------------------------------------------------------------------------
def touched_target_windows(root: Path = ROOT) -> dict:
    """Span of Treasury target windows loaded by any Round 1 run or replication: every features.parquet and every
    CSV under experiments/, replication/ and risk/ with a target column (rx*). For each row with a non-missing target
    the window is [origin, origin + horizon]; a lagged-target column reaches back one horizon more."""
    rows = []
    files = sorted(set(glob.glob(str(root / "experiments/**/*.parquet"), recursive=True)
                       + glob.glob(str(root / "experiments/**/*.csv"), recursive=True)
                       + glob.glob(str(root / "replication/**/*.csv"), recursive=True)
                       + glob.glob(str(root / "replication/**/*.parquet"), recursive=True)
                       + glob.glob(str(root / "risk/**/*.csv"), recursive=True)
                       + glob.glob(str(root / "risk/**/*.parquet"), recursive=True)))
    for f in files:
        try:
            df = pd.read_parquet(f) if f.endswith(".parquet") else pd.read_csv(f)
        except Exception:
            continue
        tcols = [c for c in df.columns if str(c).startswith(("rx", "lag_rx", "arx", "avg_rx"))]
        if not tcols:
            continue
        if "date" in df.columns:
            idx = pd.to_datetime(df["date"], errors="coerce")
        elif isinstance(df.index, pd.DatetimeIndex):
            idx = df.index.to_series()
        else:
            continue
        idx = pd.DatetimeIndex(idx)
        h = 12
        for c in tcols:
            hh = h          # Round 1 targets were all 12-month returns (rx2..rx5 name maturities, not horizons)
            ok = df[c].notna().to_numpy()
            if not ok.any():
                continue
            d0, d1 = idx[ok].min(), idx[ok].max()
            back = hh if (str(c).startswith("lag_") or str(c).endswith("_lag")) else 0
            rows.append({"file": str(Path(f).relative_to(root)), "column": str(c), "first_origin": str(d0.date()),
                         "last_origin": str(d1.date()), "horizon_months": hh,
                         "window_start": str((d0 - pd.DateOffset(months=back)).date()),
                         "window_end": str((d1 + pd.DateOffset(months=0 if back else hh)).date())})
    reg = yaml.safe_load((root / "round2/round1_target_loads.yaml").read_text())["loads"]
    counted = [x for x in reg if not str(x.get("level", "")).startswith("computed_in_memory_only")]
    memory_only = [x for x in reg if str(x.get("level", "")).startswith("computed_in_memory_only")]
    starts = [r["window_start"] for r in rows] + [str(x["earliest_window_start"]) for x in counted]
    return {"rows": rows, "register": reg, "earliest_window_start": min(starts),
            "computed_in_memory_only_from": min((str(x["earliest_window_start"]) for x in memory_only), default=None),
            "ruling": "round2/decisions/R0_untouched_segment_ruling.md",
            "latest_window_end": max((r["window_end"] for r in rows), default=None), "files_scanned": len(files),
            "note": "rx<n> columns in Round 1 features are 12-month returns at maturity n; the register covers loads "
                    "that saved files do not show"}


def untouched_segment_ok(card_segment_end: str, root: Path = ROOT) -> dict:
    """A card's registered untouched segment must end before every Round 1 target window."""
    t = touched_target_windows(root)
    ok = t["earliest_window_start"] is None or pd.Timestamp(card_segment_end) < pd.Timestamp(t["earliest_window_start"])
    return {"pass": bool(ok), "segment_end": card_segment_end, "touched": t}
