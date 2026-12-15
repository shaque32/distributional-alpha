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
stambaugh_bias_correction, ivx_wald, holm, holm_reject, most_conservative, WalkForwardDesign, simulate_power,
min_detectable_oos_r2_by_simulation.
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
    "WalkForwardDesign", "simulate_power", "min_detectable_oos_r2_by_simulation",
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


def clark_west(y, f_restricted, f_unrestricted, lags: int) -> dict:
    """Clark-West (2007) MSPE-adjusted test of equal predictive accuracy for nested models.

    adj_t = (y_t - f0_t)^2 - [(y_t - f1_t)^2 - (f0_t - f1_t)^2]. The statistic is the mean of adj_t; its t-statistic
    uses the Newey-West variance of the mean (Bartlett, `lags`, no small-sample correction). The p-value is one-sided
    (H1: the unrestricted model has smaller population MSPE), from the standard normal.
    """
    y, f0, f1 = _as_1d(y), _as_1d(f_restricted), _as_1d(f_unrestricted)
    if not (y.shape == f0.shape == f1.shape):
        raise ValueError("y and the two forecasts must have the same length")
    if not (np.all(np.isfinite(y)) and np.all(np.isfinite(f0)) and np.all(np.isfinite(f1))):
        raise ValueError("clark_west needs finite inputs; drop unrealized targets first")
    e0, e1 = y - f0, y - f1
    adj = e0 ** 2 - (e1 ** 2 - (f0 - f1) ** 2)
    P = adj.shape[0]
    mean = float(adj.mean())
    var = float(newey_west_cov(np.ones((P, 1)), adj - mean, lags)[0, 0])
    if var > 0:
        t = mean / math.sqrt(var)
        p = float(stats.norm.sf(t))
    else:
        t, p = float("nan"), float("nan")
    return {"stat": mean, "t_stat": float(t), "p_value": p, "se": math.sqrt(var) if var > 0 else float("nan"),
            "n": int(P), "lags": int(lags), "mspe_restricted": float(np.mean(e0 ** 2)),
            "mspe_unrestricted": float(np.mean(e1 ** 2))}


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
def nonoverlap_ols(y, X, dates, month: int | None = None, cov_type: str = "classic") -> dict:
    """OLS on one origin per calendar year (the origin in `month`), so that 12-month targets do not overlap.

    Rows with a non-finite target or regressor are dropped first. If `month` is None, the month of the first usable
    origin is used. If a year has several origins in that month, the first is kept. cov_type: "classic"
    (s^2 (X'X)^-1 with s^2 = SSR/(n-k)) or "hc0". p-values use Student t with n-k degrees of freedom.
    """
    y = _as_1d(y)
    X = _as_2d(X)
    idx = pd.DatetimeIndex(dates)
    if not (y.shape[0] == X.shape[0] == len(idx)):
        raise ValueError("y, X and dates must have the same length")
    ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
    pos = np.flatnonzero(ok)
    if pos.size == 0:
        raise ValueError("no usable rows")
    if month is None:
        month = int(idx[pos[0]].month)
    sel, years = [], set()
    for i in pos:
        d = idx[i]
        if d.month == month and d.year not in years:
            sel.append(i)
            years.add(d.year)
    sel = np.asarray(sel, dtype=int)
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
            "p_one_sided_positive": stats.t.sf(t, dof), "cov_type": cov_type}


def most_conservative(results: Mapping[str, float]) -> tuple[str, float]:
    """Given {method name: t-statistic for the hypothesized sign}, return the (name, t) with the smallest t.

    The most conservative inference for a one-sided sign test is the one with the smallest t-statistic in the
    direction of the registered sign (pass t for b > 0, or -t for b < 0). Non-finite values count as least favourable.
    """
    if not results:
        raise ValueError("no results")
    def key(item):
        v = item[1]
        return -np.inf if not np.isfinite(v) else v
    name, t = min(results.items(), key=key)
    return name, float(t)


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
    Returns beta (A), wald, p_value (chi2, two-sided), t_stat = A / sqrt(Q), p_one_sided_positive (normal tail of
    t) and the conservative directional p-values p_sign_positive / p_sign_negative (= the two-sided Wald p-value
    when A has that sign, else 1).

    Use the conservative directional p-values for registered sign tests. Under strong endogeneity near a unit root
    the finite-sample distribution of t is shifted in the direction of the endogeneity bias (with a smaller spread,
    so the two-sided Wald test keeps its size), which makes the normal one-sided p-value too liberal in one
    direction. The Monte Carlo in tests/test_engine_inference.py checks both the Wald size and the conservative
    directional size.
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
    wald = A ** 2 / Q
    t = A / math.sqrt(Q) if Q > 0 else float("nan")
    p_wald = float(stats.chi2.sf(wald, 1))
    return {"beta": A, "wald": float(wald), "p_value": p_wald, "t_stat": float(t),
            "p_one_sided_positive": float(stats.norm.sf(t)),
            "p_sign_positive": p_wald if A > 0 else 1.0, "p_sign_negative": p_wald if A < 0 else 1.0,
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
# Minimum detectable OOS R-squared by simulation of the walk-forward design
# ---------------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class WalkForwardDesign:
    """The walk-forward design to simulate, in origin periods.

    n_origins: decision dates with realized targets in the development sample (training plus test).
    first_test: index of the first forecast origin (from the first-origin rule applied to the real dates).
    horizon: target horizon in origin periods; consecutive targets overlap by horizon - 1 periods.
    predictor_ar1: AR(1) coefficient of the predictor at the origin frequency.
    n_baseline: baseline regressors besides the constant (true coefficients zero; they add estimation noise).
    baseline_ar1: AR(1) coefficient of each baseline regressor.
    embargo: extra periods between the realization of a training target and the test origin. Training for origin t
        uses origins s with s + horizon + embargo < t (the strict rule of src.asof.assert_embargo).
    cw_lags: Newey-West lags for Clark-West; default ceil(1.5 * horizon) (spec section 7).
    innov_corr: correlation between the predictor innovation and the contemporaneous one-period target shock.
    active_mask: optional 0/1 sequence of length n_origins; the predictor is x * mask (for interaction designs such
        as W(1 - C)). The population effect is then measured over all origins.
    require_positive_oos_r2: detection requires OOS R-squared > 0 as well as Clark-West p < alpha.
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

    def resolved_cw_lags(self) -> int:
        return int(self.cw_lags) if self.cw_lags is not None else int(math.ceil(1.5 * self.horizon))

    def validate(self) -> None:
        if self.horizon < 1:
            raise ValueError("horizon must be >= 1")
        if not (-1 < self.predictor_ar1 < 1) or not (-1 < self.baseline_ar1 < 1):
            raise ValueError("AR(1) coefficients must be in (-1, 1) for a stationary simulation")
        if not (-1 < self.innov_corr < 1):
            raise ValueError("innov_corr must be in (-1, 1)")
        if not (0 < self.first_test < self.n_origins):
            raise ValueError("first_test must be inside the sample")
        k_u = self.n_baseline + 2
        if self.first_test - self.horizon - self.embargo < k_u + 1:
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


def _simulate_batch(d: WalkForwardDesign, rng: np.random.Generator, S: int):
    """Simulate S replications; return the pieces that make forecasts linear in the effect b.

    Target at origin t: y_t = b * xm_t + e_t, e_t = sum_{j=1..h} eps_{t+j}, Var(e_t) = 1.
    Returns arrays over the test origins (S, P): xm, e, and forecast loadings (a_u, c_u, a_r, c_r) such that
    f_unrestricted = b a_u + c_u and f_restricted = b a_r + c_r.
    """
    N, h, F = d.n_origins, d.horizon, d.first_test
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
        vb = rng.standard_normal((S, N, d.n_baseline))
        B = np.empty_like(vb)
        B[:, 0] = vb[:, 0] / math.sqrt(1 - rb ** 2)
        for t in range(1, N):
            B[:, t] = rb * B[:, t - 1] + vb[:, t]
        cols += [B[:, :, j] for j in range(d.n_baseline)]
    Xr = np.stack(cols, axis=2)                              # (S, N, k_r)
    Xu = np.concatenate([Xr, xm[:, :, None]], axis=2)        # (S, N, k_u)
    test = np.arange(F, N)
    last_train = test - h - 1 - d.embargo                    # last usable training origin for each test origin

    def loadings(Xm):
        k = Xm.shape[2]
        A = np.cumsum(Xm[:, :, :, None] * Xm[:, :, None, :], axis=1)[:, last_train]      # (S, P, k, k)
        rhs = np.stack([np.cumsum(Xm * xm[:, :, None], axis=1)[:, last_train],
                        np.cumsum(Xm * e[:, :, None], axis=1)[:, last_train]], axis=3)    # (S, P, k, 2)
        G = np.linalg.solve(A + 1e-12 * np.eye(k), rhs)
        Xt = Xm[:, test]                                                                  # (S, P, k)
        a = np.einsum("spk,spk->sp", Xt, G[..., 0])
        c = np.einsum("spk,spk->sp", Xt, G[..., 1])
        return a, c

    a_u, c_u = loadings(Xu)
    a_r, c_r = loadings(Xr)
    return xm[:, test], e[:, test], a_u, c_u, a_r, c_r


def _detect(b: float, pieces, lags: int, alpha: float, require_pos: bool):
    xm, e, a_u, c_u, a_r, c_r = pieces
    y = b * xm + e
    f1 = b * a_u + c_u
    f0 = b * a_r + c_r
    e0, e1 = y - f0, y - f1
    adj = e0 ** 2 - (e1 ** 2 - (f0 - f1) ** 2)
    P = adj.shape[1]
    mean = adj.mean(axis=1)
    dm = adj - mean[:, None]
    lrv = np.sum(dm * dm, axis=1)
    for lag, w in zip(range(1, lags + 1), _bartlett_weights(lags)):
        if lag >= P:
            break
        lrv += 2 * w * np.sum(dm[:, lag:] * dm[:, :-lag], axis=1)
    var = lrv / P ** 2
    with np.errstate(divide="ignore", invalid="ignore"):
        t = mean / np.sqrt(var)
    p = stats.norm.sf(t)
    r2 = 1.0 - np.sum(e1 ** 2, axis=1) / np.sum(e0 ** 2, axis=1)
    det = p < alpha
    if require_pos:
        det &= r2 > 0
    return det, r2


class _PowerSim:
    """Common-random-number simulator: draws are made once and reused for every effect size."""

    def __init__(self, d: WalkForwardDesign, n_sims: int, seed: int, batch: int = 250):
        self.d = d
        rng = np.random.default_rng(seed)
        self.batches = []
        left = int(n_sims)
        while left > 0:
            s = min(batch, left)
            self.batches.append(_simulate_batch(d, rng, s))
            left -= s
        self.lags = d.resolved_cw_lags()
        self.scale = _effect_scale(d)

    def run(self, r2: float, alpha: float):
        b = _r2_to_beta(r2, self.scale)
        dets, r2s = [], []
        for pieces in self.batches:
            det, oos = _detect(b, pieces, self.lags, alpha, self.d.require_positive_oos_r2)
            dets.append(det)
            r2s.append(oos)
        det = np.concatenate(dets)
        oos = np.concatenate(r2s)
        return float(det.mean()), oos


def simulate_power(design, effects_r2: Sequence[float], alpha: float = 0.05, n_sims: int = 1000,
                   seed: int = 0) -> pd.DataFrame:
    """Detection rate of the walk-forward test (Clark-West p < alpha, and OOS R-squared > 0 if required) for each
    population effect, expressed as the population R-squared of the predictor term: b^2 Var(x m) / (b^2 Var(x m) + 1).
    """
    d = _coerce_design(design)
    sim = _PowerSim(d, n_sims, seed)
    rows = []
    for r2 in effects_r2:
        pw, oos = sim.run(float(r2), alpha)
        rows.append({"population_r2": float(r2), "beta": _r2_to_beta(float(r2), sim.scale), "power": pw,
                     "median_oos_r2": float(np.median(oos)), "mean_oos_r2": float(np.mean(oos))})
    return pd.DataFrame(rows)


def min_detectable_oos_r2_by_simulation(design, power: float = 0.8, alpha: float = 0.05, n_sims: int = 1000, *,
                                        seed: int = 0, r2_max: float = 0.6, tol: float = 1e-3) -> dict:
    """Smallest population effect detected with probability >= `power` by the walk-forward test of `design`.

    The design (WalkForwardDesign or a dict of its fields) is simulated as specified: n_origins, first forecast
    origin, overlapping h-period targets (sums of h one-period shocks), AR(1) predictor persistence, embargoed
    expanding-window OLS for the nested baseline and baseline + predictor models, Clark-West with Newey-West lags.
    Detection = one-sided Clark-West p < alpha (and OOS R-squared > 0 when design.require_positive_oos_r2).

    The effect is the population R-squared of the predictor term (see simulate_power). Common random numbers are
    used across effect sizes; the power curve is scanned on a grid up to r2_max and refined by bisection to `tol`.
    Returns mde_population_r2 (None if not reached by r2_max: the design cannot detect any effect up to r2_max,
    i.e. untestable at this power), mde_beta, power_at_mde, the median and mean simulated OOS R-squared at the MDE,
    the size (detection rate at zero effect), and the scanned grid.
    """
    d = _coerce_design(design)
    if not (0 < power < 1) or not (0 < alpha < 1):
        raise ValueError("power and alpha must be in (0, 1)")
    sim = _PowerSim(d, n_sims, seed)
    size, _ = sim.run(0.0, alpha)
    grid = [0.0025, 0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
    grid = [g for g in grid if g < r2_max] + [r2_max]
    scanned = [(0.0, size)]
    lo, hi = 0.0, None
    for g in grid:
        pw, _ = sim.run(g, alpha)
        scanned.append((g, pw))
        if pw >= power:
            hi = g
            break
        lo = g
    out = {"design": asdict(d), "power_target": power, "alpha": alpha, "n_sims": int(n_sims), "seed": int(seed),
           "size": size, "cw_lags": sim.lags, "grid": scanned}
    if hi is None:
        out.update({"mde_population_r2": None, "mde_beta": None, "power_at_mde": None, "median_oos_r2_at_mde": None,
                    "mean_oos_r2_at_mde": None, "detectable": False})
        return out
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        pw, _ = sim.run(mid, alpha)
        if pw >= power:
            hi = mid
        else:
            lo = mid
    pw, oos = sim.run(hi, alpha)
    out.update({"mde_population_r2": float(hi), "mde_beta": _r2_to_beta(hi, sim.scale), "power_at_mde": pw,
                "median_oos_r2_at_mde": float(np.median(oos)), "mean_oos_r2_at_mde": float(np.mean(oos)),
                "detectable": True})
    return out
