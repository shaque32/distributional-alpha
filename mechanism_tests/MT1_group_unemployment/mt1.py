"""MT1 pipeline: expanding-window Clark-West test of a group-unemployment signal. See PREREG.md."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

EXCL_START, EXCL_END = pd.Period("2020-03", "M"), pd.Period("2021-12", "M")
FIRST_OOS = pd.Period("2000-01", "M")


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def build(u: pd.Series, g: pd.Series) -> pd.DataFrame:
    """u, g: monthly rates indexed by pd.PeriodIndex. Row t holds predictors known at t and target for t+1."""
    idx = pd.period_range(u.index.min(), u.index.max(), freq="M")
    u, g = u.reindex(idx), g.reindex(idx)
    du, dg = u.diff(), g.diff()
    rel = dg - du
    df = pd.DataFrame({
        "y": du.shift(-1),
        "du0": du, "du1": du.shift(1), "du2": du.shift(2),
        "s": (rel + rel.shift(1) + rel.shift(2)) / 3.0,
    })
    df["target_month"] = (df.index + 1).month
    # exclusion: target month or any month in the signal window (t-3 .. t+1 levels) inside the excluded span
    bad = np.zeros(len(df), dtype=bool)
    for k in range(-1, 4):
        p = df.index - k
        bad |= (p >= EXCL_START) & (p <= EXCL_END)
    df = df[~bad].dropna()
    return df


def design(df: pd.DataFrame, with_signal: bool) -> np.ndarray:
    dummies = np.zeros((len(df), 12))
    dummies[np.arange(len(df)), df["target_month"].to_numpy() - 1] = 1.0
    cols = [dummies, df[["du0", "du1", "du2"]].to_numpy()]
    if with_signal:
        cols.append(df[["s"]].to_numpy())
    return np.hstack(cols)


def run(df: pd.DataFrame) -> dict:
    y = df["y"].to_numpy()
    X0, X1 = design(df, False), design(df, True)
    target = df.index + 1
    oos = np.where(target >= FIRST_OOS)[0]
    f = []
    for i in oos:
        b0 = np.linalg.lstsq(X0[:i], y[:i], rcond=None)[0]
        b1 = np.linalg.lstsq(X1[:i], y[:i], rcond=None)[0]
        p0, p1 = X0[i] @ b0, X1[i] @ b1
        f.append((y[i] - p0) ** 2 - ((y[i] - p1) ** 2 - (p0 - p1) ** 2))
    f = np.asarray(f)
    cw_z = f.mean() / (f.std(ddof=1) / math.sqrt(len(f)))
    # full-sample partial correlation and coefficient
    b1 = np.linalg.lstsq(X1, y, rcond=None)[0]
    ry = y - X0 @ np.linalg.lstsq(X0, y, rcond=None)[0]
    s = df["s"].to_numpy()
    rs = s - X0 @ np.linalg.lstsq(X0, s, rcond=None)[0]
    rho = float(ry @ rs / math.sqrt((ry @ ry) * (rs @ rs)))
    dof = len(y) - X0.shape[1] - 3
    upper = math.tanh(math.atanh(rho) + 1.6449 / math.sqrt(dof))
    return {"n_total": int(len(y)), "n_oos": int(len(f)), "cw_z": float(cw_z), "coef": float(b1[-1]),
            "rho": rho, "rho_upper95": float(upper)}


def verdict(sig: list[dict], placebo: dict) -> str:
    passed = any(r["cw_z"] >= 3.0 and r["coef"] > 0 and placebo["cw_z"] < 2.0 and r["cw_z"] > placebo["cw_z"]
                 for r in sig)
    if passed:
        return "PASS"
    if all(r["rho_upper95"] < 0.20 for r in sig):
        return "CLEAR FAIL"
    return "INCONCLUSIVE"
