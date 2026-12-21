"""Scorer. NOT RUN during development (blinding). Joins first-release Y(t) to frozen forecasts.

Refuses to run if a forecast file does not match its recorded SHA-256.
This is the only module allowed to call VintageStore.scorer_series.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from .asof import ROOT, SEAL, load_store, sha256_file

MODELS = ("carry", "median", "B", "C")
MIN_YEARS = 8
MIN_BATCHES = 8


class HashMismatch(Exception):
    """Frozen forecast file does not match its recorded hash."""


def verify_forecast_hash(out_dir: Path, mode: str) -> str:
    csv = Path(out_dir) / f"forecasts_{mode}.csv"
    hf = Path(out_dir) / f"forecasts_{mode}.sha256"
    if not csv.exists() or not hf.exists():
        raise HashMismatch(f"missing forecast file or hash for mode {mode}")
    recorded = hf.read_text().split()[0].strip().lower()
    actual = sha256_file(csv)
    if recorded != actual:
        raise HashMismatch(f"forecasts_{mode}.csv hash {actual} != recorded {recorded}")
    return actual


def manifest_ok(root: Path = ROOT) -> bool:
    """True if every file listed in freeze/MANIFEST.sha256 still matches (informational)."""
    mf = Path(root) / "freeze" / "MANIFEST.sha256"
    if not mf.exists():
        return False
    for line in mf.read_text().splitlines():
        if not line.strip():
            continue
        h, rel = line.split(None, 1)
        p = Path(root) / rel.strip()
        if not p.exists() or sha256_file(p) != h:
            return False
    return True


def _clean(v):
    if isinstance(v, (np.floating, float)):
        return None if (math.isnan(v) or math.isinf(v)) else float(v)
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.bool_,)):
        return bool(v)
    return v


def _gains(ae: pd.DataFrame, mask: np.ndarray) -> dict:
    """Paired MAE gains on the masked rows. Positive = C better."""
    if mask.sum() == 0:
        return dict(B_minus_C=np.nan, carry_minus_C=np.nan, median_minus_C=np.nan)
    sub = ae[mask]
    return dict(
        B_minus_C=float(sub["ae_B"].mean() - sub["ae_C"].mean()),
        carry_minus_C=float(sub["ae_carry"].mean() - sub["ae_C"].mean()),
        median_minus_C=float(sub["ae_median"].mean() - sub["ae_C"].mean()),
    )


def verdict(summary: dict) -> str:
    n_y, n_b = summary["n_years"], summary["n_batches"]
    if n_y < MIN_YEARS or n_b < MIN_BATCHES:
        return "inconclusive (fewer than 8 scored years or 8 release batches)"
    gains_pos = all(summary[k] > 0 for k in ("gain_B_minus_C", "gain_carry_minus_C", "gain_median_minus_C"))
    x_pos_majority = summary["x_positive_count"] > n_y / 2
    if not gains_pos or not x_pos_majority:
        return "no support (adequately measured; C does not beat all benchmarks or X sign is not positive in most refits)"
    loo = [summary[f"loyo_min_{k}"] for k in ("B_minus_C", "carry_minus_C", "median_minus_C")]
    lob = [summary[f"lobo_min_{k}"] for k in ("B_minus_C", "carry_minus_C", "median_minus_C")]
    if all(v > 0 for v in loo + lob):
        return "worth independent replication"
    return "inconclusive (concentrated evidence: a leave-one-year-out or leave-one-batch-out gain is not positive)"


def score_mode(mode: str, store, out_dir: Path = ROOT / "out", root: Path = ROOT) -> dict:
    out_dir = Path(out_dir)
    fhash = verify_forecast_hash(out_dir, mode)
    fc = pd.read_csv(out_dir / f"forecasts_{mode}.csv")

    # join first-release Y(t) via the rel vintage (the batch)
    actual, first_v = [], []
    cache = {}
    for t, v in zip(fc["year"], fc["batch"]):
        if v not in cache:
            cache[v] = store.scorer_series(v)
        ser = cache[v]
        actual.append(float(ser.loc[int(t)]) if int(t) in ser.index else np.nan)
        first_v.append(v)
    sc = pd.DataFrame(
        dict(
            year=fc["year"],
            forecast_date=fc["origin_date"],
            release_date=fc["rel_date"],
            days_gained=fc["days_gained"],
            batch=fc["batch"],
            n_train=fc["n_train"],
            carry=fc["carry"], median=fc["median"], B=fc["B"], C=fc["C"],
            actual=actual,
            X_coef_sign=fc["X_coef_sign"],
            x_dropped=fc["x_dropped"],
        )
    )
    if sc["actual"].isna().any():
        raise ValueError("first-release value missing for a forecast year")
    for m in MODELS:
        sc[f"ae_{m}"] = (sc[m] - sc["actual"]).abs()
    sc.to_csv(out_dir / f"scores_{mode}.csv", index=False, lineterminator="\n")

    n = len(sc)
    full = _gains(sc, np.ones(n, dtype=bool))
    summary = dict(
        mode=mode,
        forecast_sha256=fhash,
        manifest_ok=manifest_ok(root),
        n_years=n,
        n_batches=int(sc["batch"].nunique()),
    )
    for m in MODELS:
        summary[f"mae_{m}"] = float(sc[f"ae_{m}"].mean()) if n else np.nan
    summary["gain_B_minus_C"] = full["B_minus_C"]
    summary["gain_carry_minus_C"] = full["carry_minus_C"]
    summary["gain_median_minus_C"] = full["median_minus_C"]
    paired = sc["ae_B"] - sc["ae_C"]
    summary["median_paired_gain_B_vs_C"] = float(paired.median()) if n else np.nan
    summary["years_C_beats_B"] = int((sc["ae_C"] < sc["ae_B"]).sum())
    summary["years_B_beats_C"] = int((sc["ae_B"] < sc["ae_C"]).sum())
    summary["x_positive_count"] = int((sc["X_coef_sign"] > 0).sum())
    summary["x_negative_count"] = int((sc["X_coef_sign"] < 0).sum())
    summary["x_dropped_count"] = int(sc["x_dropped"].astype(bool).sum())

    years = sc["year"].to_numpy()
    batches = sc["batch"].to_numpy()
    loyo = {y: _gains(sc, years != y) for y in years}
    lobo = {b: _gains(sc, batches != b) for b in np.unique(batches)}
    for k in ("B_minus_C", "carry_minus_C", "median_minus_C"):
        summary[f"loyo_min_{k}"] = min((g[k] for g in loyo.values()), default=np.nan)
        summary[f"lobo_min_{k}"] = min((g[k] for g in lobo.values()), default=np.nan)
    # most influential year: largest absolute change in the B-C gain when dropped
    if n > 1:
        ch = {int(y): abs(loyo[y]["B_minus_C"] - full["B_minus_C"]) for y in years}
        yy = max(ch, key=ch.get)
        summary["most_influential_year"] = yy
        summary["most_influential_year_change"] = ch[yy]
        summary["most_influential_year_gain_without"] = loyo[yy]["B_minus_C"]
    else:
        summary["most_influential_year"] = None
        summary["most_influential_year_change"] = None
        summary["most_influential_year_gain_without"] = None
    summary["median_lead_days"] = float(sc["days_gained"].median()) if n else np.nan
    summary["verdict"] = verdict(summary)

    # revisions: first release vs latest pre-seal admitted vintage
    admitted = [v for v in store.vintage_ids() if store.is_admitted(v) and store.asof(v) < SEAL]
    admitted.sort(key=lambda v: (store.asof(v), store.info(v)["note"] is not None), reverse=True)
    rev = []
    for t, v in zip(sc["year"], sc["batch"]):
        first = float(cache[v].loc[int(t)])
        latest_v, latest = None, np.nan
        for av in admitted:
            s = store.scorer_series(av)
            if int(t) in s.index:
                latest_v, latest = av, float(s.loc[int(t)])
                break
        rev.append(
            dict(
                year=int(t),
                first_release_vintage=v,
                latest_vintage=latest_v,
                first_release=first,
                latest=latest,
                revision=latest - first,
                abs_revision=abs(latest - first),
            )
        )
    pd.DataFrame(rev).to_csv(out_dir / f"revisions_{mode}.csv", index=False, lineterminator="\n")

    clean = {k: _clean(v) for k, v in summary.items()}
    with open(out_dir / f"summary_{mode}.json", "w") as f:
        json.dump(clean, f, indent=2, sort_keys=True)
        f.write("\n")
    return clean


def main():
    store = load_store()
    for mode in ("primary", "S1", "S2"):
        score_mode(mode, store)


if __name__ == "__main__":
    main()
