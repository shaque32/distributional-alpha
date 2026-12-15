"""Inference engine for the confirmatory tests (spec section 7). Written from first principles with numpy and scipy.

Conventions used throughout this module
---------------------------------------
- Forecast origins are indexed t = 0..T-1 in time order at the sampling frequency of the decision dates.
- A one-period outcome r1[t] is the outcome realized between origin t and origin t+1. The h-period overlapping
  target at origin t is therefore r1[t] + ... + r1[t+h-1] (h = horizon measured in origin periods).
- A target y[t] "aligned to" a predictor x[t] is the outcome realized after x[t] is observed.
- Nothing in this module reads data files, the network, or any date; callers pass arrays.

Public functions
----------------
newey_west_cov, clark_west, oos_r2, long_horizon_sum, hodrick_1b, hodrick_1b_cov, hodrick_1b_se, nonoverlap_ols,
stambaugh_bias_correction, ivx_wald, holm, holm_reject, most_conservative, normal_equivalent_t, WalkForwardDesign,
simulate_power, min_detectable_oos_r2_by_simulation, cw_null_t, size_adjusted_cw_p.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from typing import Mapping, Sequence

import numpy as np
import pandas as pd
from scipy import stats

__all__ = [
    "newey_west_cov", "clark_west", "oos_r2", "long_horizon_sum", "hodrick_1b", "hodrick_1b_cov", "hodrick_1b_se",
    "nonoverlap_ols", "stambaugh_bias_correction", "ivx_wald", "holm", "holm_reject", "most_conservative",
    "normal_equivalent_t",
    "WalkForwardDesign", "simulate_power", "min_detectable_oos_r2_by_simulation", "cw_null_t", "size_adjusted_cw_p",
    "MDE_LABELS",
    "IVX_C_Z", "IVX_BETA",
]


# ---------------------------------------------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------------------------------------------
def _as_2d(X) -> np.ndarray:
    X = np.asarray(X, dtype=float)
    if X.ndim == 1:
        X = X[:, None]
    if X.ndim != 2:
        raise ValueError("X must be one- or two-dimensional")
    return X


def _as_1d(v, name: str = "array") -> np.ndarray:
    v = np.asarray(v, dtype=float).reshape(-1)
    return v


def _ols(y: np.ndarray, X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    return beta, y - X @ beta


def _bartlett_weights(lags: int) -> np.ndarray:
    return 1.0 - np.arange(1, lags + 1) / (lags + 1.0)


# ---------------------------------------------------------------------------------------------------------------
# Newey-West
# ---------------------------------------------------------------------------------------------------------------
def newey_west_cov(X, resid, lags: int) -> np.ndarray:
    """Newey-West (1987) HAC covariance of OLS coefficients, Bartlett kernel, no small-sample correction.

    cov = (X'X)^-1 S (X'X)^-1 with S = sum_t g_t g_t' + sum_{l=1..L} (1 - l/(L+1)) (G_l + G_l'), g_t = x_t u_t and
    G_l = sum_t g_t g_{t-l}'. With lags = 0 this is White's HC0.
    """
    X = _as_2d(X)
    u = _as_1d(resid)
    if u.shape[0] != X.shape[0]:
        raise ValueError("X and resid have different lengths")
    lags = int(lags)
    if lags < 0:
        raise ValueError("lags must be >= 0")
    g = X * u[:, None]
    S = g.T @ g
    for lag, w in zip(range(1, lags + 1), _bartlett_weights(lags)):
        if lag >= g.shape[0]:
            break
        G = g[lag:].T @ g[:-lag]
        S += w * (G + G.T)
    bread = np.linalg.pinv(X.T @ X)
    return bread @ S @ bread


# ---------------------------------------------------------------------------------------------------------------
# Out-of-sample evaluation
# ---------------------------------------------------------------------------------------------------------------
def oos_r2(y, f_model, f_bench) -> float:
    """Campbell-Thompson (2008) out-of-sample R-squared: 1 - sum (y - f_model)^2 / sum (y - f_bench)^2."""
    y, f1, f0 = _as_1d(y), _as_1d(f_model), _as_1d(f_bench)
    if not (y.shape == f1.shape == f0.shape):
        raise ValueError("y, f_model and f_bench must have the same length")
    den = np.sum((y - f0) ** 2)
    if den == 0:
        return float("nan")
    return float(1.0 - np.sum((y - f1) ** 2) / den)


def _hac_lrv_of_mean(dm: np.ndarray, lags: int, positions=None) -> float:
    """Bartlett long-run variance sum S of a demeaned series, so that Var(mean) = S / P^2.

    positions (optional, strictly increasing integers): the time position of each observation in origin periods.
    Autocovariance terms then pair observations by their distance in time: a missing period contributes zero
    instead of making its neighbours adjacent. Without positions the observations are taken as consecutive.
    """
    if positions is None:
        z = dm
    else:
        pos = np.asarray(positions, dtype=int).reshape(-1)
        if pos.shape[0] != dm.shape[0]:
            raise ValueError("positions must have one entry per observation")
        if np.any(np.diff(pos) <= 0):
            raise ValueError("positions must be strictly increasing")
        z = np.zeros(int(pos[-1] - pos[0]) + 1)
        z[pos - pos[0]] = dm
    S = float(z @ z)
    for lag, w in zip(range(1, lags + 1), _bartlett_weights(lags)):
        if lag >= z.shape[0]:
            break
        S += 2.0 * w * float(z[lag:] @ z[:-lag])
    return S


def clark_west(y, f_restricted, f_unrestricted, lags: int, positions=None) -> dict:
    """Clark-West (2007) MSPE-adjusted test of equal predictive accuracy for nested models.

    adj_t = (y_t - f0_t)^2 - [(y_t - f1_t)^2 - (f0_t - f1_t)^2]. The statistic is the mean of adj_t; its t-statistic
    uses the Newey-West variance of the mean (Bartlett, `lags`, no small-sample correction). The p-value is one-sided
    (H1: the unrestricted model has smaller population MSPE), from the standard normal.
    positions: optional time positions of the forecasts in origin periods (see _hac_lrv_of_mean); with consecutive
    positions the result is identical to positions=None.
    """
    y, f0, f1 = _as_1d(y), _as_1d(f_restricted), _as_1d(f_unrestricted)
    if not (y.shape == f0.shape == f1.shape):
        raise ValueError("y and the two forecasts must have the same length")
    if not (np.all(np.isfinite(y)) and np.all(np.isfinite(f0)) and np.all(np.isfinite(f1))):
        raise ValueError("clark_west needs finite inputs; drop unrealized targets first")
    lags = int(lags)
    if lags < 0:
        raise ValueError("lags must be >= 0")
    e0, e1 = y - f0, y - f1
    adj = e0 ** 2 - (e1 ** 2 - (f0 - f1) ** 2)
    P = adj.shape[0]
    mean = float(adj.mean())
    if positions is None:
        var = float(newey_west_cov(np.ones((P, 1)), adj - mean, lags)[0, 0])
    else:
        var = _hac_lrv_of_mean(adj - mean, lags, positions) / P ** 2
    if var > 0:
        t = mean / math.sqrt(var)
        p = float(stats.norm.sf(t))
    else:
        t, p = float("nan"), float("nan")
    return {"stat": mean, "t_stat": float(t), "p_value": p, "se": math.sqrt(var) if var > 0 else float("nan"),
            "n": int(P), "lags": int(lags), "mspe_restricted": float(np.mean(e0 ** 2)),
            "mspe_unrestricted": float(np.mean(e1 ** 2)),
            "hac_pairs": "consecutive" if positions is None else "by time position"}


# ---------------------------------------------------------------------------------------------------------------
# Hodrick (1992) 1B standard errors for overlapping long-horizon regressions
# ---------------------------------------------------------------------------------------------------------------
def long_horizon_sum(r1, horizon: int) -> np.ndarray:
    """h-period overlapping sums: out[t] = r1[t] + ... + r1[t+h-1], t = 0..T-h."""
    r1 = _as_1d(r1)
    h = int(horizon)
    if h < 1 or h > r1.shape[0]:
        raise ValueError("horizon must be between 1 and len(r1)")
    c = np.concatenate([[0.0], np.cumsum(r1)])
    return c[h:] - c[:-h]


def hodrick_1b(X, r1, horizon: int, null_resid: str = "demean") -> dict:
    """OLS of the h-period overlapping target on X, with Hodrick (1992) estimator 1B of the coefficient covariance.

    Inputs: X (T, p) regressors at origins t = 0..T-1 (include a constant column if wanted); r1 (T,) one-period
    outcomes, r1[t] realized between t and t+1. The regression uses origins t = 0..T-h with target
    long_horizon_sum(r1, h)[t].

    Estimator 1B imposes the null of no predictability: the overlapping error is a sum of one-period errors u,
    so sum_t x_t e_{t,h} = sum_s u_s R_s with the rolled-back regressor R_s = sum of x_t over the regression origins
    t with t <= s <= t+h-1 (in the interior, x_s + x_{s-1} + ... + x_{s-h+1}). Because R_s is known at s, the
    score has no serial correlation under the null and
        cov(b) = (X'X)^-1 [ sum_s u_s^2 R_s R_s' ] (X'X)^-1.
    This uses the exact finite-sample weights (edge origins included) rather than dropping the first h-1 terms.

    null_resid: "demean" (default; u = r1 - mean(r1), the null of a constant expected one-period outcome, as in
    Hodrick 1992) or "ols" (u = residual of the one-period regression of r1 on X).
    Scope: with baseline controls in X, "demean" is the joint null that nothing in X predicts; if the controls do
    predict, the score is not a martingale difference and the 1B standard error of the incremental predictor is not
    valid (neither option repairs the multi-period term the controls add). src/run.py therefore never decides on
    Hodrick 1B alone: the registered sign test uses the largest p across Newey-West, Hodrick 1B and the
    non-overlapping regression (most_conservative), and records the null_resid option used.
    The target must be an exact sum of one-period outcomes at the origin frequency.
    """
    X = _as_2d(X)
    r1 = _as_1d(r1)
    T, p = X.shape
    h = int(horizon)
    if r1.shape[0] != T:
        raise ValueError("X and r1 must have the same number of origins")
    if not (np.all(np.isfinite(X)) and np.all(np.isfinite(r1))):
        raise ValueError("hodrick_1b needs finite inputs")
    n = T - h + 1
    if n <= p:
        raise ValueError("too few overlapping origins for the number of regressors")
    Xr = X[:n]
    y_h = long_horizon_sum(r1, h)
    beta, _ = _ols(y_h, Xr)
    if null_resid == "demean":
        u = r1 - r1.mean()
    elif null_resid == "ols":
        _, u = _ols(r1, X)
    else:
        raise ValueError("null_resid must be 'demean' or 'ols'")
    # R_s = sum_{t=max(0, s-h+1)}^{min(s, n-1)} Xr[t], s = 0..T-1
    c = np.vstack([np.zeros((1, p)), np.cumsum(Xr, axis=0)])
    s = np.arange(T)
    hi = np.minimum(s, n - 1) + 1
    lo = np.maximum(0, s - h + 1)
    R = c[hi] - c[lo]
    g = R * u[:, None]
    S = g.T @ g
    bread = np.linalg.pinv(Xr.T @ Xr)
    cov = bread @ S @ bread
    se = np.sqrt(np.diag(cov))
    with np.errstate(divide="ignore", invalid="ignore"):
        t = beta / se
    return {"beta": beta, "cov": cov, "se": se, "t_stat": t, "n": int(n), "horizon": h, "null_resid": null_resid}


def hodrick_1b_cov(X, r1, horizon: int, null_resid: str = "demean") -> np.ndarray:
    """Coefficient covariance from hodrick_1b."""
    return hodrick_1b(X, r1, horizon, null_resid)["cov"]


def hodrick_1b_se(X, r1, horizon: int, null_resid: str = "demean") -> np.ndarray:
    """Coefficient standard errors from hodrick_1b."""
    return hodrick_1b(X, r1, horizon, null_resid)["se"]


# ---------------------------------------------------------------------------------------------------------------
# Non-overlapping regression (one origin per year)
# ---------------------------------------------------------------------------------------------------------------
def nonoverlap_ols(y, X, dates, month: int, cov_type: str = "classic", *, horizon_months: int = 12,
                  target_end=None) -> dict:
    """OLS on one origin per calendar year (the first origin in the registered `month`), so that targets of up to
    12 months do not overlap.

    Rows with a non-finite target or regressor are dropped first. `month` is required (it must be registered, not
    chosen after seeing the data). Non-overlap is checked, not assumed: each selected origin must be on or after the
    target end of the previous one, with target ends from src.models.walkforward.target_end_dates(dates,
    horizon_months, target_end) (explicit ends, or the calendar-safe default). An overlap raises ValueError.
    cov_type: "classic" (s^2 (X'X)^-1 with s^2 = SSR/(n-k)) or "hc0". p-values use Student t with n-k degrees of
    freedom.
    """
    from src.models.walkforward import target_end_dates

    y = _as_1d(y)
    X = _as_2d(X)
    idx = pd.DatetimeIndex(dates)
    if not (y.shape[0] == X.shape[0] == len(idx)):
        raise ValueError("y, X and dates must have the same length")
    month = int(month)
    if not 1 <= month <= 12:
        raise ValueError("month must be 1..12")
    ends_all = target_end_dates(idx, horizon_months, target_end)
    ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
    pos = np.flatnonzero(ok)
    if pos.size == 0:
        raise ValueError("no usable rows")
    sel, years = [], set()
    for i in pos:
        d = idx[i]
        if d.month == month and d.year not in years:
            sel.append(i)
            years.add(d.year)
    sel = np.asarray(sel, dtype=int)
    for a, b in zip(sel[:-1], sel[1:]):
        if idx[b] < ends_all[a]:
            raise ValueError(f"non-overlapping regression: the target of {idx[a].date()} ends {ends_all[a].date()}, "
                             f"after the next selected origin {idx[b].date()} (horizon {horizon_months} months)")
    n, k = sel.size, X.shape[1]
    if n <= k:
        raise ValueError("too few non-overlapping origins for the number of regressors")
    ys, Xs = y[sel], X[sel]
    beta, u = _ols(ys, Xs)
    bread = np.linalg.pinv(Xs.T @ Xs)
    dof = n - k
    if cov_type == "classic":
        cov = bread * float(u @ u) / dof
    elif cov_type == "hc0":
        cov = newey_west_cov(Xs, u, 0)
    else:
        raise ValueError("cov_type must be 'classic' or 'hc0'")
    se = np.sqrt(np.diag(cov))
    with np.errstate(divide="ignore", invalid="ignore"):
        t = beta / se
    return {"beta": beta, "se": se, "cov": cov, "t_stat": t, "n": int(n), "dof": int(dof), "month": int(month),
            "rows": sel, "dates": idx[sel], "p_two_sided": 2 * stats.t.sf(np.abs(t), dof),
            "p_one_sided_positive": stats.t.sf(t, dof), "cov_type": cov_type, "horizon_months": int(horizon_months)}


def most_conservative(pvalues: Mapping[str, float]) -> tuple[str, float]:
    """Given {method name: one-sided p-value in the registered direction}, return (name, p) with the LARGEST p.

    Each p must come from its own method's reference distribution (Student t for the non-overlapping regression,
    normal for Newey-West and Hodrick 1B, the conservative directional chi-square p for IVX: p_sign_positive or
    p_sign_negative), because t-statistics with different reference distributions are not comparable: with few
    non-overlapping origins a larger t can still carry the larger p. A missing or non-finite p (a registered method
    that could not be computed) counts as 1, the least favourable value.
    """
    if not pvalues:
        raise ValueError("no results")
    clean = {}
    for k, v in pvalues.items():
        v = float("nan") if v is None else float(v)
        if np.isfinite(v) and not (0.0 <= v <= 1.0):
            raise ValueError(f"p-value for {k} is outside [0, 1]: {v}")
        clean[k] = v if np.isfinite(v) else 1.0
    name = max(clean, key=lambda k: clean[k])
    return name, float(clean[name])


def normal_equivalent_t(p: float) -> float:
    """The standard-normal statistic with one-sided p-value p (z = Phi^-1(1 - p)).

    For the largest p across methods this is never above any method's own t in the registered direction (a
    Student-t p is at least the normal p of the same t), so "normal-equivalent t of the most conservative p > 3" is
    a conservative reading of the spec's t-statistic gate across methods with different reference distributions.
    """
    p = float(p)
    if not np.isfinite(p):
        return float("nan")
    return float(stats.norm.isf(min(max(p, 0.0), 1.0)))


# ---------------------------------------------------------------------------------------------------------------
# Stambaugh (1999) bias correction, single persistent predictor
# ---------------------------------------------------------------------------------------------------------------
def stambaugh_bias_correction(y, x, horizon: int = 1) -> dict:
    """Bias-corrected slope of y on [1, x] for a single AR(1) predictor (Stambaugh 1999 / Kendall 1954).

    Inputs: x (N,) the predictor at origins t = 0..N-1 (finite); y (N,) the target aligned to x (realized after
    x[t]; NaN where not realized). horizon = h, the number of origin periods the target spans (1 = one-period).

    Model: x[t+1] = c + rho x[t] + v[t+1]. The regression error e_t is projected on the predictor innovations
    v[t+1..t+h]: e_t = sum_j phi_j v[t+j] + eta_t. To first order in 1/n,
        E[b_hat - b] = - sum_{j=1..h} phi_j (1 + rho + 2 rho^j) / n,
    which for h = 1 is Stambaugh's -phi (1 + 3 rho)/n. Derivation (written for this engine, documented here so it
    can be audited): E[sum (x_t - xbar) v_{t+j} / sum (x_t - xbar)^2] = -(1 + rho)/n from the sample mean plus
    -2 rho^j / n from the ratio expansion, for Gaussian AR(1) x. rho in the formula is the Kendall-corrected
    estimate rho_c = rho_hat + (1 + 3 rho_hat)/n + 3 (1 + 3 rho_hat)/n^2, capped at 0.999.
    """
    y = _as_1d(y)
    x = _as_1d(x)
    N = x.shape[0]
    h = int(horizon)
    if y.shape[0] != N:
        raise ValueError("y and x must have the same length")
    if not np.all(np.isfinite(x)):
        raise ValueError("x must be finite")
    rows = np.flatnonzero(np.isfinite(y))
    n = rows.size
    if n < 10:
        raise ValueError("too few observations")
    Xr = np.column_stack([np.ones(n), x[rows]])
    (a_hat, b_hat), e = _ols(y[rows], Xr)
    (c_hat, rho_hat), v_tail = _ols(x[1:], np.column_stack([np.ones(N - 1), x[:-1]]))
    v = np.full(N, np.nan)
    v[1:] = v_tail
    # projection of e_t on v[t+1..t+h]
    ok = rows[rows + h <= N - 1]
    keep = np.isin(rows, ok)
    V = np.column_stack([v[ok + j] for j in range(1, h + 1)])
    phi = np.linalg.lstsq(np.column_stack([np.ones(ok.size), V]), e[keep], rcond=None)[0][1:]
    rho_c = min(rho_hat + (1 + 3 * rho_hat) / n + 3 * (1 + 3 * rho_hat) / n ** 2, 0.999)
    js = np.arange(1, h + 1)
    bias = -float(np.sum(phi * (1 + rho_c + 2 * rho_c ** js)) / n)
    return {"beta_ols": float(b_hat), "beta_corrected": float(b_hat - bias), "bias": bias, "alpha_ols": float(a_hat),
            "rho_hat": float(rho_hat), "rho_corrected": float(rho_c), "phi": phi, "n": int(n), "horizon": h}


# ---------------------------------------------------------------------------------------------------------------
# IVX (Kostakis, Magdalinos and Stamatogiannis 2015), single predictor
# ---------------------------------------------------------------------------------------------------------------
# Documented parameter choice. The IVX instrument is built with R_z = 1 + c_z / n^beta. We use c_z = -1 and
# beta = 0.95, the setting KMS (2015) report using in their applications (to be checked against the paper by the
# code auditor before any citation). Smaller beta gives better size and less power; beta close to 1 the reverse.
# The size of this implementation under a persistent, endogenous null is checked by Monte Carlo in
# tests/test_engine_inference.py rather than taken on trust.
IVX_C_Z = -1.0
IVX_BETA = 0.95


def ivx_wald(y, x, horizon: int = 1, c_z: float = IVX_C_Z, beta: float = IVX_BETA,
             bandwidth: int | None = None) -> dict:
    """IVX Wald test of H0: no predictability, single predictor, short or long horizon.

    Inputs: x (N,) predictor at origins t = 0..N-1; y (N,) the ONE-PERIOD outcome aligned to x (y[t] realized
    between t and t+1). Pairs t = 0..N-2 are used (each needs the next predictor innovation), so y[N-1] is ignored
    and may be NaN. horizon K: the dependent variable is sum_{i<K} y[t+i] and the regressor sum_{i<K} x[t+i]
    (KMS long-horizon form, under which the one-period coefficient is what is tested).

    Steps (KMS 2015 notation in brackets):
      1. one-period OLS of y on [1, x] -> residuals e [e_t]; AR(1) of x with intercept -> innovations u [u_t].
         (KMS fit the AR(1) without intercept; the intercept here makes u robust to a predictor with non-zero mean.)
      2. sigma_ee = mean(e^2); Omega_uu and Omega_eu are Bartlett long-run (co)variances with bandwidth
         floor(n^(1/3)) (Omega_eu keeps only u_t e_{t-l}, as e is a martingale difference under the model).
      3. instrument z[0] = 0, z[t] = R_z z[t-1] + (x[t] - x[t-1]), R_z = 1 + c_z / n^beta.
      4. A = (Y~' Z) / (X~' Z), Y~ and X~ the demeaned aggregated series, Z the (not demeaned) instrument.
      5. M = ZK'ZK sigma_ee - n_K mean(ZK)^2 (sigma_ee - Omega_eu^2 / Omega_uu), ZK[t] = sum_{i<K} z[t+i].
         Q = M / (Z' X~)^2. Wald = A^2 / Q ~ chi2(1) under H0.
    Returns beta (A), wald, p_value (chi2, two-sided), t_stat = A / sqrt(Q) and the conservative directional
    p-values p_sign_positive / p_sign_negative (= the two-sided Wald p-value when A has that sign, else 1). If Q is
    not positive the test is not valid: wald, p_value and t_stat are NaN and both directional p-values are 1.

    Registered sign tests use only the conservative directional p-values. No normal one-sided p-value of t is
    returned: under strong endogeneity near a unit root the finite-sample distribution of t is shifted in the
    direction of the endogeneity bias (with a smaller spread, so the two-sided Wald test keeps its size), which makes
    a normal one-sided p-value too liberal in one direction. The Monte Carlo in tests/test_engine_inference.py checks
    both the Wald size and the conservative directional size.
    """
    y = _as_1d(y)
    x = _as_1d(x)
    N = x.shape[0]
    K = int(horizon)
    if y.shape[0] != N:
        raise ValueError("y and x must have the same length")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y[:-1])):
        raise ValueError("ivx_wald needs finite x and finite y[:-1]")
    n = N - 1
    if n - K + 1 < 10:
        raise ValueError("too few observations")
    yy, xl, xn = y[:-1], x[:-1], x[1:]
    _, e = _ols(yy, np.column_stack([np.ones(n), xl]))          # e[t] realized between t and t+1
    _, u = _ols(xn, np.column_stack([np.ones(n), xl]))          # u[t] = innovation of x[t+1]; contemporaneous with e[t]
    m = int(math.floor(n ** (1.0 / 3.0))) if bandwidth is None else int(bandwidth)
    sig_ee = float(e @ e) / n
    sig_uu = float(u @ u) / n
    sig_eu = float(e @ u) / n
    om_uu, om_eu = sig_uu, sig_eu
    for lag, w in zip(range(1, m + 1), _bartlett_weights(m)):
        om_uu += 2 * w * float(u[lag:] @ u[:-lag]) / n
        om_eu += w * float(u[lag:] @ e[:-lag]) / n
    rz = 1.0 + c_z / n ** beta
    dx = np.diff(x)
    z = np.zeros(N)
    for t in range(1, N):
        z[t] = rz * z[t - 1] + dx[t - 1]
    z = z[:n]
    nK = n - K + 1
    YK = long_horizon_sum(yy, K)
    XK = long_horizon_sum(xl, K)
    ZK = long_horizon_sum(z, K)
    Z = z[:nK]
    Yt = YK - YK.mean()
    Xt = XK - XK.mean()
    zx = float(Z @ Xt)
    A = float(Yt @ Z) / zx
    fm = sig_ee - om_eu ** 2 / om_uu
    zbar = ZK.mean()
    M = float(ZK @ ZK) * sig_ee - nK * zbar ** 2 * fm
    Q = M / zx ** 2
    if Q > 0 and np.isfinite(Q):
        wald = A ** 2 / Q
        t = A / math.sqrt(Q)
        p_wald = float(stats.chi2.sf(wald, 1))
        p_pos = p_wald if A > 0 else 1.0
        p_neg = p_wald if A < 0 else 1.0
        status = "ok"
    else:
        wald = t = p_wald = float("nan")
        p_pos = p_neg = 1.0
        status = "not valid: Q <= 0"
    return {"beta": A, "wald": float(wald), "p_value": p_wald, "t_stat": float(t), "status": status,
            "p_sign_positive": p_pos, "p_sign_negative": p_neg,
            "n": int(nK), "horizon": K, "c_z": float(c_z),
            "beta_z": float(beta), "rz": float(rz), "bandwidth": m,
            "corr_eu": float(sig_eu / math.sqrt(sig_ee * sig_uu))}


# ---------------------------------------------------------------------------------------------------------------
# Holm step-down
# ---------------------------------------------------------------------------------------------------------------
def holm(pvalues: Sequence[float]) -> np.ndarray:
    """Holm (1979) step-down adjusted p-values, returned in the input order.

    Sorted p_(1) <= ... <= p_(m): adj_(i) = max_{j <= i} min(1, (m - j + 1) p_(j)).
    """
    p = _as_1d(pvalues)
    if p.size == 0:
        return p
    if np.any(~np.isfinite(p)) or np.any(p < 0) or np.any(p > 1):
        raise ValueError("p-values must be finite and in [0, 1]")
    m = p.size
    order = np.argsort(p, kind="mergesort")
    adj_sorted = np.minimum(1.0, np.maximum.accumulate((m - np.arange(m)) * p[order]))
    out = np.empty(m)
    out[order] = adj_sorted
    return out


def holm_reject(pvalues: Sequence[float], alpha: float = 0.05) -> np.ndarray:
    """Holm rejections at family-wise level alpha (textbook rule: reject while p_(i) <= alpha / (m - i + 1))."""
    return holm(pvalues) <= alpha




# ---------------------------------------------------------------------------------------------------------------
# Minimum detectable effect of the walk-forward test, by simulation of the walk-forward design
# ---------------------------------------------------------------------------------------------------------------
MDE_LABELS = {
    "mde_population_r2": "population R-squared of the predictor term, b^2 Var(x m) / (b^2 Var(x m) + 1), at the "
                         "minimum detectable effect; NOT an out-of-sample R-squared",
    "mde_incremental_population_r2": "population R-squared of the predictor term beyond the baseline regressors, "
                                     "(1 - baseline_r2) b^2 Var(x m) / (b^2 Var(x m) + 1), at the minimum "
                                     "detectable effect",
    "median_oos_r2_at_mde": "median simulated walk-forward OOS R-squared against the nested baseline at the minimum "
                            "detectable effect: the minimum detectable out-of-sample R-squared of spec section 7",
}


@dataclass(frozen=True)
class WalkForwardDesign:
    """The walk-forward design to simulate, in origin periods.

    n_origins: decision dates with realized targets in the development sample (training plus test).
    first_test: index of the first forecast origin (from the first-origin rule applied to the real dates).
    horizon: target horizon in origin periods; consecutive targets overlap by horizon - 1 periods.
    predictor_ar1: AR(1) coefficient of the predictor at the origin frequency.
    n_baseline: baseline regressors besides the constant (true coefficients zero; they add estimation noise).
    baseline_ar1: AR(1) coefficient of each baseline regressor.
    baseline_r2: population R-squared of the predictor term on the baseline regressors (0 = independent). It is
        put on the first baseline regressor, whose correlation with the predictor term is sqrt(baseline_r2); a
        baseline correlated with the predictor absorbs part of its effect and lowers power.
    n_extra_predictors: further predictor terms in the unrestricted model with zero true coefficients (a card with
        several predictor terms tests them jointly; each adds estimation noise to the unrestricted forecast).
    embargo: extra periods between the realization of a training target and the test origin. Training for origin t
        uses origins s with s + horizon + embargo < t (the strict rule of src.asof.assert_embargo). Ignored when
        train_sizes is given.
    train_sizes: optional, one entry per scored test origin: the length of the prefix of the origin grid that the
        test origin may train on, taken from the real dates by src.models.walkforward.design_from_dates, i.e. the
        walk-forward's own calendar embargo rule.
    included: optional 0/1 per origin of the grid; excluded origins (for example a deleted policy cycle) are
        neither trained on nor scored, but keep their place in time, so a gap is not treated as adjacent periods
        (in the training windows, the overlap of targets and the Clark-West HAC). Scored test origins are the
        included origins from first_test on.
    cw_lags: Newey-West lags for Clark-West; default ceil(1.5 * horizon) (spec section 7).
    innov_corr: correlation between the predictor innovation and the contemporaneous one-period target shock.
    active_mask: optional 0/1 sequence of length n_origins; the predictor is x * mask (for interaction designs such
        as W(1 - C)). The population effect is then measured over all origins.
    require_positive_oos_r2: detection requires OOS R-squared > 0 as well as a Clark-West rejection.
    """
    n_origins: int
    first_test: int
    horizon: int = 1
    predictor_ar1: float = 0.0
    n_baseline: int = 0
    baseline_ar1: float = 0.0
    embargo: int = 0
    cw_lags: int | None = None
    innov_corr: float = 0.0
    active_mask: tuple | None = field(default=None)
    require_positive_oos_r2: bool = True
    train_sizes: tuple | None = field(default=None)
    baseline_r2: float = 0.0
    n_extra_predictors: int = 0
    included: tuple | None = field(default=None)

    def resolved_cw_lags(self) -> int:
        return int(self.cw_lags) if self.cw_lags is not None else int(math.ceil(1.5 * self.horizon))

    def inclusion(self) -> np.ndarray:
        return np.ones(self.n_origins, dtype=bool) if self.included is None else np.asarray(self.included, bool)

    def test_positions(self) -> np.ndarray:
        """Grid positions of the scored test origins."""
        pos = np.arange(self.first_test, self.n_origins)
        return pos[self.inclusion()[self.first_test:]]

    def last_train(self) -> np.ndarray:
        """Grid index of the last origin of the training prefix of each scored test origin."""
        if self.train_sizes is not None:
            return np.asarray(self.train_sizes, dtype=int) - 1
        return self.test_positions() - self.horizon - 1 - self.embargo

    def validate(self) -> None:
        if self.horizon < 1:
            raise ValueError("horizon must be >= 1")
        if not (-1 < self.predictor_ar1 < 1) or not (-1 < self.baseline_ar1 < 1):
            raise ValueError("AR(1) coefficients must be in (-1, 1) for a stationary simulation")
        if not (-1 < self.innov_corr < 1):
            raise ValueError("innov_corr must be in (-1, 1)")
        if not (0 < self.first_test < self.n_origins):
            raise ValueError("first_test must be inside the sample")
        if not (0.0 <= self.baseline_r2 < 1.0):
            raise ValueError("baseline_r2 must be in [0, 1)")
        if self.baseline_r2 > 0 and self.n_baseline < 1:
            raise ValueError("baseline_r2 > 0 needs at least one baseline regressor")
        if self.n_extra_predictors < 0:
            raise ValueError("n_extra_predictors must be >= 0")
        k_u = self.n_baseline + 2 + self.n_extra_predictors
        if self.included is not None:
            if len(self.included) != self.n_origins:
                raise ValueError("included must have length n_origins")
            if not self.inclusion()[self.first_test]:
                raise ValueError("the first test origin must be included")
        test = self.test_positions()
        if self.train_sizes is None:
            if self.included is not None:
                raise ValueError("a design with excluded origins needs train_sizes")
            if self.first_test - self.horizon - self.embargo < k_u + 1:
                raise ValueError("the first forecast origin has too few embargoed training origins for the model")
        else:
            ts = np.asarray(self.train_sizes)
            if ts.shape != test.shape or not np.all(ts == np.round(ts)):
                raise ValueError("train_sizes needs one integer per scored test origin")
            if np.any(np.diff(ts) < 0):
                raise ValueError("train_sizes must be non-decreasing (expanding window)")
            if np.any(ts > test - self.horizon):
                raise ValueError("train_sizes admits a training target that is not realized before its test origin")
            if int(self.inclusion()[: int(ts[0])].sum()) < k_u + 1:
                raise ValueError("the first forecast origin has too few embargoed training origins for the model")
        if self.active_mask is not None and len(self.active_mask) != self.n_origins:
            raise ValueError("active_mask must have length n_origins")


def _coerce_design(design) -> WalkForwardDesign:
    if isinstance(design, WalkForwardDesign):
        d = design
    else:
        d = dict(design)
        if d.get("active_mask") is not None:
            d["active_mask"] = tuple(float(v) for v in d["active_mask"])
        if d.get("train_sizes") is not None:
            d["train_sizes"] = tuple(int(v) for v in d["train_sizes"])
        if d.get("included") is not None:
            d["included"] = tuple(int(bool(v)) for v in d["included"])
        d = WalkForwardDesign(**d)
    d.validate()
    return d


def _effect_scale(d: WalkForwardDesign) -> float:
    """Population variance of the (masked) predictor relative to the unit-variance target error."""
    var_x = 1.0 / (1.0 - d.predictor_ar1 ** 2)
    share = 1.0 if d.active_mask is None else float(np.mean(np.asarray(d.active_mask, float) ** 2))
    return var_x * share


def _r2_to_beta(r2: float, scale: float) -> float:
    return math.sqrt(r2 / ((1.0 - r2) * scale)) if r2 > 0 else 0.0


def _ar1_panel(rng: np.random.Generator, S: int, N: int, k: int, rho: float) -> np.ndarray:
    vb = rng.standard_normal((S, N, k))
    B = np.empty_like(vb)
    B[:, 0] = vb[:, 0] / math.sqrt(1 - rho ** 2)
    for t in range(1, N):
        B[:, t] = rho * B[:, t - 1] + vb[:, t]
    return B


def _simulate_batch(d: WalkForwardDesign, rng: np.random.Generator, S: int, raw: bool = False):
    """Simulate S replications; return the pieces that make forecasts linear in the effect b.

    Target at origin t: y_t = b * xm_t + e_t, e_t = sum_{j=1..h} eps_{t+j}, Var(e_t) = 1.
    Returns arrays over the test origins (S, P): xm, e, and forecast loadings (a_u, c_u, a_r, c_r) such that
    f_unrestricted = b a_u + c_u and f_restricted = b a_r + c_r. raw=True also returns the full simulated panel
    (xm, e, Xr, Xu over all origins) so tests can run the real walk-forward on the same draws.
    """
    N, h = d.n_origins, d.horizon
    L = N + h + 1
    rho = d.predictor_ar1
    v = rng.standard_normal((S, L))
    x = np.empty((S, L))
    x[:, 0] = v[:, 0] / math.sqrt(1 - rho ** 2)
    for t in range(1, L):
        x[:, t] = rho * x[:, t - 1] + v[:, t]
    eta = rng.standard_normal((S, L))
    eps = (d.innov_corr * v + math.sqrt(1 - d.innov_corr ** 2) * eta) / math.sqrt(h)
    ce = np.concatenate([np.zeros((S, 1)), np.cumsum(eps, axis=1)], axis=1)
    t_idx = np.arange(N)
    e = ce[:, t_idx + h + 1] - ce[:, t_idx + 1]           # eps[t+1] + ... + eps[t+h]
    xm = x[:, :N].copy()
    if d.active_mask is not None:
        xm *= np.asarray(d.active_mask, float)[None, :]
    cols = [np.ones((S, N))]
    if d.n_baseline:
        rb = d.baseline_ar1
        B = _ar1_panel(rng, S, N, d.n_baseline, rb)
        if d.baseline_r2 > 0:
            c = math.sqrt(d.baseline_r2)
            sb = 1.0 / math.sqrt(1 - rb ** 2)
            B[:, :, 0] = c * sb * xm / math.sqrt(_effect_scale(d)) + math.sqrt(1 - c ** 2) * B[:, :, 0]
        cols += [B[:, :, j] for j in range(d.n_baseline)]
    Xr = np.stack(cols, axis=2)                              # (S, N, k_r)
    extra = []
    if d.n_extra_predictors:
        E = _ar1_panel(rng, S, N, d.n_extra_predictors, d.baseline_ar1)
        extra = [E[:, :, j][:, :, None] for j in range(d.n_extra_predictors)]
    Xu = np.concatenate([Xr] + extra + [xm[:, :, None]], axis=2)   # (S, N, k_u)
    test = d.test_positions()
    last_train = d.last_train()                              # last grid origin of each test origin's training prefix
    inc = d.inclusion().astype(float)[None, :, None]         # excluded origins carry no weight in training

    def loadings(Xm):
        k = Xm.shape[2]
        Xw = Xm * inc
        A = np.cumsum(Xw[:, :, :, None] * Xw[:, :, None, :], axis=1)[:, last_train]      # (S, P, k, k)
        rhs = np.stack([np.cumsum(Xw * xm[:, :, None], axis=1)[:, last_train],
                        np.cumsum(Xw * e[:, :, None], axis=1)[:, last_train]], axis=3)    # (S, P, k, 2)
        G = np.linalg.solve(A + 1e-12 * np.eye(k), rhs)
        Xt = Xm[:, test]                                                                  # (S, P, k)
        a = np.einsum("spk,spk->sp", Xt, G[..., 0])
        c = np.einsum("spk,spk->sp", Xt, G[..., 1])
        return a, c

    a_u, c_u = loadings(Xu)
    a_r, c_r = loadings(Xr)
    pieces = (xm[:, test], e[:, test], a_u, c_u, a_r, c_r)
    if raw:
        return pieces, {"xm": xm, "e": e, "Xr": Xr, "Xu": Xu}
    return pieces


def _cw_t(b: float, pieces, lags: int, positions=None):
    """Clark-West t-statistic and OOS R-squared of every replication (same formulas as clark_west and oos_r2; with
    positions, the HAC pairs forecasts by grid distance and gaps contribute zero, as in clark_west)."""
    xm, e, a_u, c_u, a_r, c_r = pieces
    y = b * xm + e
    f1 = b * a_u + c_u
    f0 = b * a_r + c_r
    e0, e1 = y - f0, y - f1
    adj = e0 ** 2 - (e1 ** 2 - (f0 - f1) ** 2)
    P = adj.shape[1]
    mean = adj.mean(axis=1)
    dm = adj - mean[:, None]
    if positions is not None and np.any(np.diff(positions) != 1):
        pos = np.asarray(positions, dtype=int)
        z = np.zeros((dm.shape[0], int(pos[-1] - pos[0]) + 1))
        z[:, pos - pos[0]] = dm
        dm = z
    lrv = np.sum(dm * dm, axis=1)
    for lag, w in zip(range(1, lags + 1), _bartlett_weights(lags)):
        if lag >= dm.shape[1]:
            break
        lrv += 2 * w * np.sum(dm[:, lag:] * dm[:, :-lag], axis=1)
    var = lrv / P ** 2
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(var > 0, mean / np.sqrt(var), np.nan)
    r2 = 1.0 - np.sum(e1 ** 2, axis=1) / np.sum(e0 ** 2, axis=1)
    return t, r2


def _detect(b: float, pieces, lags: int, alpha: float, require_pos: bool, crit: float | None = None,
            positions=None):
    """Detection = Clark-West t > crit (default: the one-sided normal critical value at alpha, i.e. p < alpha) and,
    if required, OOS R-squared > 0. Returns (detected, oos_r2)."""
    t, r2 = _cw_t(b, pieces, lags, positions)
    c = float(stats.norm.isf(alpha)) if crit is None else float(crit)
    det = np.isfinite(t) & (np.nan_to_num(t, nan=-np.inf) > c)
    if require_pos:
        det &= r2 > 0
    return det, r2


class _PowerSim:
    """Common-random-number simulator: draws are made once and reused for every effect size."""

    def __init__(self, d: WalkForwardDesign, n_sims: int, seed: int, batch: int = 250):
        self.d = d
        self.n_sims = int(n_sims)
        rng = np.random.default_rng(seed)
        self.batches = []
        left = int(n_sims)
        while left > 0:
            s = min(batch, left)
            self.batches.append(_simulate_batch(d, rng, s))
            left -= s
        self.lags = d.resolved_cw_lags()
        self.scale = _effect_scale(d)
        self.positions = d.test_positions()

    def stats(self, r2: float):
        b = _r2_to_beta(r2, self.scale)
        ts, r2s = zip(*(_cw_t(b, pieces, self.lags, self.positions) for pieces in self.batches))
        return np.concatenate(ts), np.concatenate(r2s)

    def detected(self, t: np.ndarray, oos: np.ndarray, crit: float) -> np.ndarray:
        det = np.isfinite(t) & (np.nan_to_num(t, nan=-np.inf) > crit)
        if self.d.require_positive_oos_r2:
            det &= oos > 0
        return det

    def critical_value(self, alpha: float, size_adjust: bool) -> dict:
        """Nominal one-sided normal critical value, raised to the simulated null quantile when the simulated size of
        the detection rule exceeds alpha (size adjustment never lowers it below the nominal value)."""
        nominal = float(stats.norm.isf(alpha))
        t0, oos0 = self.stats(0.0)
        size_nominal = float(self.detected(t0, oos0, nominal).mean())
        crit = nominal
        if size_adjust and size_nominal > alpha:
            eligible = t0[np.isfinite(t0) & ((oos0 > 0) if self.d.require_positive_oos_r2 else True)]
            k = int(math.floor(alpha * self.n_sims))
            vals = np.sort(eligible)[::-1]
            if vals.size > k:
                crit = max(nominal, float(vals[k]))
        size_used = float(self.detected(t0, oos0, crit).mean())
        return {"nominal": nominal, "used": crit, "size_nominal": size_nominal, "size_used": size_used,
                "size_adjusted": bool(crit > nominal)}

    def run(self, r2: float, crit: float):
        t, oos = self.stats(r2)
        return float(self.detected(t, oos, crit).mean()), oos


def simulate_power(design, effects_r2: Sequence[float], alpha: float = 0.05, n_sims: int = 1000,
                   seed: int = 0, size_adjust: bool = True) -> pd.DataFrame:
    """Detection rate of the walk-forward test (Clark-West rejection at one-sided alpha, and OOS R-squared > 0 if
    required) for each population effect, expressed as the population R-squared of the predictor term:
    b^2 Var(x m) / (b^2 Var(x m) + 1). With size_adjust the critical value is raised if the simulated size exceeds
    alpha (see _PowerSim.critical_value)."""
    d = _coerce_design(design)
    sim = _PowerSim(d, n_sims, seed)
    cv = sim.critical_value(alpha, size_adjust)
    rows = []
    for r2 in effects_r2:
        pw, oos = sim.run(float(r2), cv["used"])
        rows.append({"population_r2": float(r2), "beta": _r2_to_beta(float(r2), sim.scale), "power": pw,
                     "median_oos_r2": float(np.median(oos)), "mean_oos_r2": float(np.mean(oos)),
                     "critical_value": cv["used"]})
    return pd.DataFrame(rows)


def min_detectable_oos_r2_by_simulation(design, power: float = 0.8, alpha: float = 0.05, n_sims: int = 1000, *,
                                        seed: int = 0, r2_max: float = 0.6, tol: float = 1e-3,
                                        size_adjust: bool = True, mc_confidence: float = 0.95) -> dict:
    """Smallest population effect detected with probability >= `power` by the walk-forward test of `design`.

    The design (WalkForwardDesign or a dict of its fields) is simulated as specified: n_origins, first forecast
    origin, training windows (train_sizes from the real dates, or the horizon + embargo rule), overlapping h-period
    targets (sums of h one-period shocks), AR(1) predictor persistence, baseline regressors (optionally correlated
    with the predictor, baseline_r2), extra zero-effect predictor terms, expanding-window OLS for the nested baseline
    and baseline + predictor models, Clark-West with Newey-West lags.

    Conservative choices (each can only raise the reported MDE):
    - alpha is the level the hypothesis must meet; with a Holm family of m hypotheses pass alpha / m (Holm's first
      step, the strictest threshold a single hypothesis can face). The caller records the family size.
    - size adjustment: if the simulated size of the detection rule exceeds alpha, the critical value is raised to the
      simulated (1 - alpha) null quantile (size-adjusted power); it is never lowered below the nominal value.
    - Monte Carlo error: the MDE is the smallest effect whose simulated power reaches
      power + z(mc_confidence) * sqrt(power (1 - power) / n_sims), so that the true power at the reported MDE is
      at least `power` with Monte Carlo confidence mc_confidence (this removes the downward bias of taking the first
      crossing of a noisy power curve). mc_confidence = 0.5 gives the plain first crossing.

    The effect is labelled in MDE_LABELS: mde_population_r2 is a population R-squared of the predictor term, not an
    OOS R-squared; median_oos_r2_at_mde is the minimum detectable OOS R-squared. Common random numbers are used
    across effect sizes; the power curve is scanned on a grid up to r2_max and refined by bisection to `tol`.
    Returns mde_population_r2 (None if not reached by r2_max: untestable at this power), the incremental population
    R-squared, mde_beta, power_at_mde with its Monte Carlo standard error, median and mean simulated OOS R-squared at
    the MDE, the nominal and used critical values and sizes, the scanned grid, labels and limitations.
    """
    d = _coerce_design(design)
    if not (0 < power < 1) or not (0 < alpha < 1) or not (0.5 <= mc_confidence < 1):
        raise ValueError("power and alpha must be in (0, 1) and mc_confidence in [0.5, 1)")
    sim = _PowerSim(d, n_sims, seed)
    cv = sim.critical_value(alpha, size_adjust)
    crit = cv["used"]
    z = float(stats.norm.ppf(mc_confidence))
    target = min(power + z * math.sqrt(power * (1 - power) / n_sims), 1.0 - 1.0 / n_sims)
    grid = [0.0025, 0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
    grid = [g for g in grid if g < r2_max] + [r2_max]
    scanned = [(0.0, cv["size_used"])]
    lo, hi = 0.0, None
    for g in grid:
        pw, _ = sim.run(g, crit)
        scanned.append((g, pw))
        if pw >= target:
            hi = g
            break
        lo = g
    out = {"design": asdict(d), "power_target": power, "power_target_mc_adjusted": target,
           "mc_confidence": mc_confidence, "alpha": alpha, "n_sims": int(n_sims), "seed": int(seed),
           "size": cv["size_used"], "size_nominal_critical_value": cv["size_nominal"],
           "critical_value_nominal": cv["nominal"], "critical_value_used": crit, "size_adjusted": cv["size_adjusted"],
           "cw_lags": sim.lags, "grid": scanned, "labels": dict(MDE_LABELS),
           "detection_rule": "one-sided Clark-West t above critical_value_used"
                             + (" and OOS R-squared > 0" if d.require_positive_oos_r2 else ""),
           "limitations": ["Gaussian homoskedastic shocks", "innov_corr fixed at the design value",
                           ("detection covers the Clark-West and OOS R-squared clauses only; the card's other clauses "
                            "can only lower power, so the MDE is a lower bound for the full threshold")]}
    if hi is None:
        out.update({"mde_population_r2": None, "mde_incremental_population_r2": None, "mde_beta": None,
                    "power_at_mde": None, "power_mc_se_at_mde": None, "median_oos_r2_at_mde": None,
                    "mean_oos_r2_at_mde": None, "detectable": False})
        return out
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        pw, _ = sim.run(mid, crit)
        if pw >= target:
            hi = mid
        else:
            lo = mid
    pw, oos = sim.run(hi, crit)
    out.update({"mde_population_r2": float(hi), "mde_incremental_population_r2": float(hi * (1.0 - d.baseline_r2)),
                "mde_beta": _r2_to_beta(hi, sim.scale), "power_at_mde": pw,
                "power_mc_se_at_mde": math.sqrt(pw * (1 - pw) / n_sims),
                "median_oos_r2_at_mde": float(np.median(oos)), "mean_oos_r2_at_mde": float(np.mean(oos)),
                "detectable": True})
    return out


def cw_null_t(design, n_sims: int = 1000, seed: int = 0) -> np.ndarray:
    """Clark-West t-statistics of the walk-forward design simulated under the null (zero predictor effect). For equal
    (design, n_sims, seed) the draws are those of min_detectable_oos_r2_by_simulation."""
    d = _coerce_design(design)
    t0, _ = _PowerSim(d, n_sims, seed).stats(0.0)
    return t0


def size_adjusted_cw_p(t_obs: float, null_t, alpha: float = 0.05) -> dict:
    """Clark-West p-value that cannot be anti-conservative for the simulated design.

    p_normal is the registered one-sided normal p. p_simulated_null = (1 + #{null t >= t_obs}) / (1 + n) is the
    p-value against the design's simulated null distribution (cw_null_t). With few scored forecasts relative to the
    Newey-West lags, overlapping targets and persistent regressors, the Bartlett variance is biased down and the
    normal test over-rejects; p_conservative = max(p_normal, p_simulated_null) removes that distortion as far as the
    simulated design represents the data, and is never below the registered p. simulated_size is the rejection rate
    of the normal test at alpha under the simulated null.
    """
    t0 = np.asarray(null_t, dtype=float)
    t0 = t0[np.isfinite(t0)]
    t_obs = float(t_obs)
    if t0.size == 0 or not np.isfinite(t_obs):
        return {"p_normal": float(stats.norm.sf(t_obs)) if np.isfinite(t_obs) else float("nan"),
                "p_simulated_null": float("nan"), "p_conservative": float("nan"), "n_sims": int(t0.size),
                "simulated_size": float("nan"), "alpha": alpha}
    p_norm = float(stats.norm.sf(t_obs))
    p_sim = float((1 + np.sum(t0 >= t_obs)) / (1 + t0.size))
    return {"p_normal": p_norm, "p_simulated_null": p_sim, "p_conservative": max(p_norm, p_sim),
            "n_sims": int(t0.size), "simulated_size": float(np.mean(t0 > stats.norm.isf(alpha))), "alpha": alpha}
