"""Forecasts for the primary set, S1 and S2, written and hashed before any scoring.

Models (PROTOCOL.md section 4): carry = L(t); median of training outcomes;
B = ridge(Y ~ L, G); C = ridge(Y ~ L, G, X). Ridge minimises
(1/n) SSE + 0.1 * sum(standardised slopes^2), unpenalised intercept,
training-only standardisation with population sd, constant columns dropped.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from .asof import ROOT, load_mts, load_store, origin_date, sha256_file
from .build import MIN_TRAIN, coverage, feature_row, row_complete, training_rows

LAMBDA = 0.1
MODES = ("primary", "S1", "S2")


# ----------------------------------------------------------------- ridge
def _is_constant(col: np.ndarray) -> bool:
    return bool(np.ptp(col) == 0.0 or np.std(col, ddof=0) <= 1e-12 * (1.0 + abs(float(np.mean(col)))))


def ridge_fit(Xtr: np.ndarray, y: np.ndarray, lam: float = LAMBDA) -> dict:
    """Closed-form ridge on standardised columns. Returns a fit dict with
    mean, sd (population), keep mask, beta (standardised, length p, 0 for dropped), intercept."""
    Xtr = np.asarray(Xtr, dtype=float)
    y = np.asarray(y, dtype=float)
    n, p = Xtr.shape
    mu = Xtr.mean(axis=0)
    sd = Xtr.std(axis=0, ddof=0)
    keep = np.array([not _is_constant(Xtr[:, j]) for j in range(p)])
    ybar = float(y.mean())
    beta = np.zeros(p)
    if keep.any():
        Z = (Xtr[:, keep] - mu[keep]) / sd[keep]
        k = Z.shape[1]
        A = Z.T @ Z / n + lam * np.eye(k)
        b = np.linalg.solve(A, Z.T @ (y - ybar) / n)
        beta[keep] = b
    return dict(mu=mu, sd=sd, keep=keep, beta=beta, intercept=ybar)


def ridge_predict(fit: dict, xnew: np.ndarray) -> float:
    xnew = np.asarray(xnew, dtype=float)
    keep = fit["keep"]
    if not keep.any():
        return float(fit["intercept"])
    z = (xnew[keep] - fit["mu"][keep]) / fit["sd"][keep]
    return float(fit["intercept"] + z @ fit["beta"][keep])


# ------------------------------------------------------------ one origin
def forecast_at(store, mts, t: int, include_paper: bool = False) -> dict:
    """All four forecasts for origin t from information public at t only.
    Returns dict with ok=False and a reason if the origin cannot be forecast."""
    fr = feature_row(store, mts, t, include_paper)
    if not row_complete(fr):
        return dict(ok=False, reason="incomplete feature row", year=t)
    tr = training_rows(store, mts, t, include_paper)
    if len(tr) < MIN_TRAIN:
        return dict(ok=False, reason="fewer than 5 training rows", year=t, n_train=len(tr))
    df = pd.DataFrame(tr)
    y = df["y"].to_numpy(float)
    XB = df[["L", "G"]].to_numpy(float)
    XC = df[["L", "G", "X"]].to_numpy(float)
    xB = np.array([fr["L"], fr["G"]])
    xC = np.array([fr["L"], fr["G"], fr["X"]])
    fb = ridge_fit(XB, y)
    fc = ridge_fit(XC, y)
    x_dropped = not bool(fc["keep"][2])
    coef = float(fc["beta"][2])
    sign = 0 if x_dropped else int(np.sign(coef))
    return dict(
        ok=True,
        year=t,
        n_train=len(tr),
        L=fr["L"],
        G=fr["G"],
        X=fr["X"],
        L_year=fr["L_year"],
        L_vintage=fr["L_vintage"],
        carry=fr["L"],
        median=float(np.median(y)),
        B=ridge_predict(fb, xB),
        C=ridge_predict(fc, xC),
        X_coef_sign=sign,
        x_dropped=x_dropped,
        train_years=";".join(str(int(s)) for s in df["year"]),
    )


# ----------------------------------------------------------------- modes
COLUMNS = [
    "year", "origin_date", "rel_date", "days_gained", "batch", "n_train", "L", "G", "X",
    "carry", "median", "B", "C", "X_coef_sign", "x_dropped", "train_years",
    "tier", "L_year", "L_vintage", "rel_date_basis",
]


def run_mode(mode: str, store, mts, cov: pd.DataFrame) -> pd.DataFrame:
    flag = {"primary": "elig_primary", "S1": "elig_S1", "S2": "elig_S2"}[mode]
    rows = []
    for rec in cov[cov[flag]].to_dict("records"):
        t = int(rec["year"])
        f = forecast_at(store, mts, t, include_paper=(mode == "S2"))
        if not f["ok"]:
            raise RuntimeError(f"coverage says year {t} eligible for {mode} but forecast failed: {f['reason']}")
        n_cov = rec["n_train_s2"] if mode == "S2" else rec["n_train"]
        if f["n_train"] != n_cov:
            raise RuntimeError(f"n_train mismatch for {t} ({mode})")
        od = origin_date(t)
        rd = pd.Timestamp(rec["rel_date"]).date()
        rows.append(
            dict(
                year=t,
                origin_date=od.isoformat(),
                rel_date=rd.isoformat(),
                days_gained=(rd - od).days,
                batch=rec["batch"],
                n_train=f["n_train"],
                L=f["L"], G=f["G"], X=f["X"],
                carry=f["carry"], median=f["median"], B=f["B"], C=f["C"],
                X_coef_sign=f["X_coef_sign"], x_dropped=f["x_dropped"],
                train_years=f["train_years"],
                tier=rec["tier"],
                L_year=f["L_year"], L_vintage=f["L_vintage"],
                rel_date_basis=rec["rel_date_basis"],
            )
        )
    return pd.DataFrame(rows, columns=COLUMNS)


def write_with_hash(df: pd.DataFrame, out_dir: Path, mode: str) -> str:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"forecasts_{mode}.csv"
    df.to_csv(path, index=False, lineterminator="\n")
    h = sha256_file(path)
    (out_dir / f"forecasts_{mode}.sha256").write_text(f"{h}  {path.name}\n")
    return h


def manifest_files(root: Path = ROOT) -> list[Path]:
    files = [root / "PROTOCOL.md"]
    files += sorted((root / "data").glob("*.csv"))
    files += [root / "sealed" / "topshares_vintages.csv"]
    code = root / "code" / "nowcast"
    for p in sorted(code.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts and p.suffix in {".py", ".sh", ".ini", ".cfg", ".toml"}:
            files.append(p)
    return [f for f in files if f.exists()]


def write_manifest(root: Path = ROOT) -> Path:
    fz = root / "freeze"
    fz.mkdir(exist_ok=True)
    lines = [f"{sha256_file(p)}  {p.relative_to(root).as_posix()}" for p in manifest_files(root)]
    path = fz / "MANIFEST.sha256"
    path.write_text("\n".join(lines) + "\n")
    return path


def main():
    store = load_store()
    mts = load_mts()
    cov = coverage(store, mts)
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    cov.to_csv(out / "coverage.csv", index=False, lineterminator="\n")
    for mode in MODES:
        df = run_mode(mode, store, mts, cov)
        h = write_with_hash(df, out, mode)
        print(f"{mode}: {len(df)} forecasts, {df['batch'].nunique()} batches, sha256 {h[:12]}")
    write_manifest()
    print("manifest written")


if __name__ == "__main__":
    main()
