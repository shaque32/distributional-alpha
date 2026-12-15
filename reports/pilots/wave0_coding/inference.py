"""Forecast-evaluation inference tools, implemented from first principles.

newey_west_cov : Newey-West (1987) Bartlett-kernel HAC covariance of OLS coefficients.
clark_west     : Clark and West (2007) MSPE-adjusted test for nested models.
oos_r2         : Campbell and Thompson (2008) out-of-sample R-squared.
"""
from __future__ import annotations

from collections import namedtuple

import numpy as np
from scipy.stats import norm

ClarkWestResult = namedtuple("ClarkWestResult", ["stat", "tstat", "pvalue"])


def _as_1d(a, name):
    a = np.asarray(a, dtype=float)
    if a.ndim == 2 and a.shape[1] == 1:
        a = a[:, 0]
    if a.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional")
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name} contains NaN or infinite values")
    return a


def _check_lags(lags, n):
    if isinstance(lags, bool) or int(lags) != lags:
        raise ValueError("lags must be an integer")
    lags = int(lags)
    if lags < 0:
        raise ValueError("lags must be non-negative")
    if lags >= n:
        raise ValueError("lags must be smaller than the number of observations")
    return lags


def newey_west_cov(X, resid, lags):
    """Newey-West HAC covariance matrix of OLS coefficient estimates.

    V = (X'X)^{-1} S (X'X)^{-1}, with
    S = G_0 + sum_{l=1}^{L} (1 - l/(L+1)) (G_l + G_l'),
    G_l = sum_{t=l+1}^{n} (x_t e_t)(x_{t-l} e_{t-l})'.

    No small-sample (n/(n-k)) correction is applied. With lags=0 this is the
    White (HC0) covariance. X must already contain the constant column if one
    is wanted; resid are the OLS residuals.
    """
    X = np.asarray(X, dtype=float)
    if X.ndim == 1:
        X = X[:, None]
    if X.ndim != 2:
        raise ValueError("X must be two-dimensional")
    if not np.all(np.isfinite(X)):
        raise ValueError("X contains NaN or infinite values")
    e = _as_1d(resid, "resid")
    n, k = X.shape
    if e.shape[0] != n:
        raise ValueError("X and resid must have the same number of rows")
    lags = _check_lags(lags, n)

    u = X * e[:, None]                      # score contributions x_t e_t
    S = u.T @ u
    for lag in range(1, lags + 1):
        w = 1.0 - lag / (lags + 1.0)        # Bartlett weight
        G = u[lag:].T @ u[:-lag]
        S += w * (G + G.T)

    XtX_inv = np.linalg.inv(X.T @ X)
    V = XtX_inv @ S @ XtX_inv
    return 0.5 * (V + V.T)                  # enforce exact symmetry


def clark_west(y, f_restricted, f_unrestricted, lags):
    """Clark and West (2007) MSPE-adjusted test of equal predictive accuracy
    for nested models.

    f_t = (y_t - f1_t)^2 - [(y_t - f2_t)^2 - (f1_t - f2_t)^2],
    where f1 is the restricted (nested, parsimonious) forecast and f2 the
    unrestricted (larger) one. H0: the restricted model is the true one
    (E f_t = 0); H1: the larger model has lower population MSPE (E f_t > 0).

    Returns ClarkWestResult(stat, tstat, pvalue):
      stat   = mean(f_t), i.e. MSPE_restricted - (MSPE_unrestricted - adjustment)
      tstat  = stat / Newey-West SE from regressing f_t on a constant
      pvalue = 1 - Phi(tstat), one-sided (upper tail) standard-normal p-value.

    For h-step-ahead forecasts the usual choice is lags = h - 1.
    """
    y = _as_1d(y, "y")
    f1 = _as_1d(f_restricted, "f_restricted")
    f2 = _as_1d(f_unrestricted, "f_unrestricted")
    if not (y.shape == f1.shape == f2.shape):
        raise ValueError("y, f_restricted and f_unrestricted must have equal length")
    n = y.shape[0]
    if n < 2:
        raise ValueError("need at least two observations")

    f = (y - f1) ** 2 - ((y - f2) ** 2 - (f1 - f2) ** 2)
    stat = f.mean()
    const = np.ones((n, 1))
    var = newey_west_cov(const, f - stat, lags)[0, 0]
    if var <= 0.0:
        # degenerate case (e.g. identical forecasts): the test is undefined
        return ClarkWestResult(float(stat), float("nan"), float("nan"))
    tstat = stat / np.sqrt(var)
    pvalue = norm.sf(tstat)
    return ClarkWestResult(float(stat), float(tstat), float(pvalue))


def oos_r2(y, f_model, f_benchmark):
    """Campbell-Thompson out-of-sample R-squared:

    R2_OOS = 1 - sum (y_t - f_model_t)^2 / sum (y_t - f_benchmark_t)^2.
    """
    y = _as_1d(y, "y")
    fm = _as_1d(f_model, "f_model")
    fb = _as_1d(f_benchmark, "f_benchmark")
    if not (y.shape == fm.shape == fb.shape):
        raise ValueError("y, f_model and f_benchmark must have equal length")
    sse_b = np.sum((y - fb) ** 2)
    if sse_b == 0.0:
        raise ValueError("benchmark forecast errors are all zero; R2_OOS undefined")
    return float(1.0 - np.sum((y - fm) ** 2) / sse_b)
