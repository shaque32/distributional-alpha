"""Estimators and tests (numpy only; no scipy or statsmodels in this environment).

All functions accept a matrix of targets Y with shape (n, m) so the same code path serves the real
test (m = 1) and the minimum-detectable-effect simulation (m = number of simulated samples).
"""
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
        d = 1.0 + aa * d; d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c; c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d; d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c; c = c if abs(c) > tiny else tiny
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
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    bt = math.exp(lbt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_sf(t: float, df: float) -> float:
    """P(T > t) for Student t with df degrees of freedom."""
    if not np.isfinite(t) or df <= 0:
        return float("nan")
    tail = 0.5 * betainc(df / 2.0, 0.5, df / (df + t * t))
    return tail if t > 0 else 1.0 - tail


def t_crit(alpha: float, df: float) -> float:
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if t_sf(mid, df) > alpha:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ----------------------------------------------------------------------------- linear algebra helpers
def active_columns(X: np.ndarray) -> np.ndarray:
    """Columns that are not identically zero (the C intercept is all-zero in windows without C = 1 dates)."""
    return np.where(np.abs(X).max(axis=0) > 0)[0]


def hat_rows(X: np.ndarray) -> tuple[np.ndarray, np.ndarray, int]:
    """A = (X'X)^-1 X' with zero rows for inactive columns; also returns the active columns and the rank."""
    act = active_columns(X)
    Xa = X[:, act]
    rank = int(np.linalg.matrix_rank(Xa))
    if rank < Xa.shape[1]:
        Aa = np.linalg.pinv(Xa)
    else:
        Aa = np.linalg.solve(Xa.T @ Xa, Xa.T)
    A = np.zeros((X.shape[1], X.shape[0]))
    A[act] = Aa
    return A, act, rank


def lag_pairs(qidx: np.ndarray, L: int) -> list[tuple[np.ndarray, np.ndarray]]:
    """For each lag 1..L, index pairs (i, j) with qidx[i] - qidx[j] == lag (calendar quarters; gap-aware)."""
    pos = {int(q): i for i, q in enumerate(qidx)}
    out = []
    for lag in range(1, L + 1):
        ii = [i for i, q in enumerate(qidx) if int(q) - lag in pos]
        jj = [pos[int(qidx[i]) - lag] for i in ii]
        out.append((np.array(ii, dtype=int), np.array(jj, dtype=int)))
    return out


def bartlett_sum(S: np.ndarray, qidx: np.ndarray, L: int) -> np.ndarray:
    """Newey-West long-run sum  sum_t s_t^2 + 2 sum_l w_l sum_t s_t s_{t-l}  for each column of S (n, m)."""
    v = (S * S).sum(axis=0)
    for lag, (ii, jj) in enumerate(lag_pairs(qidx, L), start=1):
        if len(ii):
            v = v + 2.0 * (1.0 - lag / (L + 1.0)) * (S[ii] * S[jj]).sum(axis=0)
    return v


# ----------------------------------------------------------------------------- coefficient tests
def coef_tests(X: np.ndarray, bcol: int, Y: np.ndarray, D: np.ndarray, qidx: np.ndarray, L: int) -> dict:
    """OLS coefficient on column bcol with Newey-West (Bartlett, L lags) and Hodrick (1992) 1B standard errors.

    Y: (n, m) targets.  D: (n, 4, m) quarterly increments of each target (d_j(t) is realized in quarter
    qidx[t] + j and the four increments sum to the 12-month target).  Both variances carry the n/(n-k) factor.
    """
    n = X.shape[0]
    A, act, k = hat_rows(X)
    a = A[bcol]                                  # (n,)
    b = a @ Y                                    # (m,)
    E = Y - X @ (A @ Y)                          # (n, m) residuals
    corr = n / (n - k)
    var_nw = bartlett_sum(a[:, None] * E, qidx, L) * corr
    # Hodrick 1B: under the null the demeaned increments are serially uncorrelated; group scores by the quarter
    # in which the increment is realized.
    De = D - D.mean(axis=0, keepdims=True)       # demean each increment j separately
    taus = sorted({int(q) + j for q in qidx for j in (1, 2, 3, 4)})
    tpos = {t: i for i, t in enumerate(taus)}
    Wk = np.zeros((len(taus), Y.shape[1]))
    for j in (1, 2, 3, 4):
        rows = np.array([tpos[int(q) + j] for q in qidx])
        np.add.at(Wk, rows, a[:, None] * De[:, j - 1, :])
    var_h = (Wk * Wk).sum(axis=0) * corr
    var_ols = (E * E).sum(axis=0) / (n - k) * (a @ a)
    return {"b": b, "se_nw": np.sqrt(np.maximum(var_nw, 0)), "se_hodrick": np.sqrt(var_h),
            "se_ols": np.sqrt(var_ols), "n": n, "k": k, "df": n - k}


def ols_classical(X: np.ndarray, bcol: int, Y: np.ndarray) -> dict:
    n = X.shape[0]
    A, act, k = hat_rows(X)
    if n - k < 1 or bcol not in act:
        return {"b": np.full(Y.shape[1], np.nan), "se": np.full(Y.shape[1], np.nan), "n": n, "k": k, "df": n - k}
    a = A[bcol]
    E = Y - X @ (A @ Y)
    return {"b": a @ Y, "se": np.sqrt((E * E).sum(axis=0) / (n - k) * (a @ a)), "n": n, "k": k, "df": n - k}


# ----------------------------------------------------------------------------- out-of-sample
def clark_west(Eb: np.ndarray, Ea: np.ndarray, Fb: np.ndarray, Fa: np.ndarray, qidx: np.ndarray, L: int) -> dict:
    """OOS R-squared and Clark-West (2007) MSPE-adjusted statistic with a Newey-West long-run variance."""
    n = Eb.shape[0]
    r2 = 1.0 - (Ea * Ea).sum(axis=0) / (Eb * Eb).sum(axis=0)
    f = Eb * Eb - (Ea * Ea - (Fb - Fa) ** 2)
    fbar = f.mean(axis=0)
    lrv = bartlett_sum(f - fbar, qidx, L) / n
    with np.errstate(invalid="ignore", divide="ignore"):
        stat = fbar / np.sqrt(lrv / n)
    stat = np.where(lrv > 0, stat, np.nan)
    return {"oos_r2": r2, "cw_stat": stat, "cw_fbar": fbar, "n_oos": n}
