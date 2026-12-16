"""Estimation and inference helpers (numpy only; no scipy/statsmodels available offline)."""
from __future__ import annotations

import math

import numpy as np


# ----------------------------------------------------------------------------- distributions
def norm_sf(x: float) -> float:
    return 0.5 * math.erfc(x / math.sqrt(2.0))


def _betacf(a: float, b: float, x: float) -> float:
    tiny, eps = 1e-300, 1e-15
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 500):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    bt = math.exp(lbt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_sf(t: float, df: float) -> float:
    """P(T > t) for Student t with df degrees of freedom."""
    if not np.isfinite(t):
        return float("nan")
    if df <= 0:
        return float("nan")
    tail = 0.5 * betainc(df / 2.0, 0.5, df / (df + t * t))
    return tail if t >= 0 else 1.0 - tail


# ----------------------------------------------------------------------------- OLS
def independent_columns(X: np.ndarray, tol: float = 1e-8) -> list[int]:
    """Indices of columns kept by a left-to-right scan: a column is dropped if it is (numerically)
    a linear combination of the columns already kept. Columns are scaled to unit norm first."""
    keep, Q = [], np.zeros((X.shape[0], 0))
    for j in range(X.shape[1]):
        v = X[:, j].astype(float)
        nv = np.linalg.norm(v)
        if nv == 0:
            continue
        v = v / nv
        r = v - Q @ (Q.T @ v)
        r = r - Q @ (Q.T @ r)
        nr = np.linalg.norm(r)
        if nr > tol:
            keep.append(j)
            Q = np.column_stack([Q, r / nr])
    return keep


def ols(X: np.ndarray, y: np.ndarray):
    """OLS with deterministic handling of rank deficiency (later dependent columns get coefficient 0)."""
    keep = independent_columns(X)
    b = np.zeros(X.shape[1])
    Xk = X[:, keep]
    bk, *_ = np.linalg.lstsq(Xk, y, rcond=None)
    b[keep] = bk
    return b, keep


def nw_meat(U: np.ndarray, pos: np.ndarray, lags: int) -> np.ndarray:
    """Bartlett-kernel long-run covariance of the rows of U. `pos` holds each row's position on the
    regular quarterly grid, so rows deleted from the sample simply contribute no cross products."""
    n_grid = int(pos.max() - pos.min() + 1)
    G = np.zeros((n_grid, U.shape[1]))
    G[pos - pos.min()] = U
    S = G.T @ G
    for l in range(1, lags + 1):
        w = 1.0 - l / (lags + 1.0)
        g = G[l:].T @ G[:-l]
        S += w * (g + g.T)
    return S


def nw_cov(X: np.ndarray, resid: np.ndarray, pos: np.ndarray, lags: int) -> np.ndarray:
    n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X)
    S = nw_meat(X * resid[:, None], pos, lags)
    return XtXi @ S @ XtXi * (n / (n - k))


def clark_west(y, f0, f1, pos, lags):
    """One-sided Clark-West (2007) test that the larger model (f1) beats the nested baseline (f0)."""
    y, f0, f1 = map(np.asarray, (y, f0, f1))
    e0, e1 = y - f0, y - f1
    f = e0 ** 2 - (e1 ** 2 - (f0 - f1) ** 2)
    n = len(f)
    fbar = f.mean()
    lrv = nw_meat((f - fbar)[:, None], np.asarray(pos), lags)[0, 0] / n
    se = math.sqrt(lrv / n) if lrv > 0 else float("nan")
    stat = fbar / se if se and np.isfinite(se) else float("nan")
    return {"stat": stat, "p_one_sided": norm_sf(stat) if np.isfinite(stat) else float("nan"),
            "mean_adjusted_loss_diff": fbar, "nw_lags": lags, "n": n}


def oos_r2(y, f0, f1):
    y, f0, f1 = map(np.asarray, (y, f0, f1))
    return 1.0 - float(np.sum((y - f1) ** 2) / np.sum((y - f0) ** 2))


def ar1(x: np.ndarray) -> float:
    x = np.asarray(x, float)
    a, b = x[:-1] - x[:-1].mean(), x[1:] - x[1:].mean()
    return float(a @ b / (a @ a))
