"""Tests for inference.py. Run: python -m pytest -q /tmp/pilot_code"""
import numpy as np
import pytest
import statsmodels.api as sm

from inference import clark_west, newey_west_cov, oos_r2

MC_SEED = 12345      # seed for both Monte Carlo experiments (fixed before first run)
MC_REPS = 400
T_TOTAL = 300        # total sample per replication
R_INIT = 100         # initial estimation window (expanding/recursive scheme)
BETA_ALT = 0.3       # "clearly nonzero" slope under the alternative


# ---------------------------------------------------------------- helpers
def _ar1_regression(seed, n=500, k=3, rho=0.7):
    rng = np.random.default_rng(seed)
    X = sm.add_constant(rng.standard_normal((n, k)))
    # persistent regressors too, so that x_t * e_t is serially correlated
    for j in range(1, k + 1):
        for t in range(1, n):
            X[t, j] = 0.6 * X[t - 1, j] + X[t, j]
    e = np.empty(n)
    shocks = rng.standard_normal(n)
    e[0] = shocks[0]
    for t in range(1, n):
        e[t] = rho * e[t - 1] + shocks[t]
    y = X @ np.array([1.0, 0.5, -0.25, 2.0]) + e
    return y, X


def recursive_forecasts(y, x, R):
    """One-step-ahead expanding-window forecasts of y[t], t = R..T-1, using only
    observations 0..t-1 for estimation. x[t] is known before y[t] is realised.
    Restricted model: constant only. Unrestricted: constant + x."""
    T = len(y)
    f_r = np.empty(T - R)
    f_u = np.empty(T - R)
    for i, t in enumerate(range(R, T)):
        f_r[i] = y[:t].mean()
        Z = np.column_stack([np.ones(t), x[:t]])
        b = np.linalg.lstsq(Z, y[:t], rcond=None)[0]
        f_u[i] = b[0] + b[1] * x[t]
    return y[R:], f_r, f_u


def cw_rejection_rate(beta, seed):
    rng = np.random.default_rng(seed)
    rejections = 0
    for _ in range(MC_REPS):
        x = rng.standard_normal(T_TOTAL)
        y = beta * x + rng.standard_normal(T_TOTAL)
        y_oos, f_r, f_u = recursive_forecasts(y, x, R_INIT)
        # one-step-ahead forecasts -> lags = h - 1 = 0, as in Clark-West (2007)
        res = clark_west(y_oos, f_r, f_u, lags=0)
        rejections += res.pvalue < 0.05
    return rejections / MC_REPS


# ---------------------------------------------------------------- Newey-West
@pytest.mark.parametrize("L", [1, 4, 12])
@pytest.mark.parametrize("seed", [0, 1, 2])
def test_newey_west_matches_statsmodels(L, seed):
    y, X = _ar1_regression(seed)
    ols = sm.OLS(y, X).fit()
    ref = sm.OLS(y, X).fit(
        cov_type="HAC", cov_kwds={"maxlags": L, "use_correction": False}
    ).cov_params()
    mine = newey_west_cov(X, ols.resid, L)
    assert np.max(np.abs(mine - ref)) < 1e-8


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_newey_west_lag0_is_white_hc0(seed):
    y, X = _ar1_regression(seed)
    ols = sm.OLS(y, X).fit()
    mine = newey_west_cov(X, ols.resid, 0)
    # HC0 from its definition ...
    XtX_inv = np.linalg.inv(X.T @ X)
    hc0 = XtX_inv @ (X.T @ (X * ols.resid[:, None] ** 2)) @ XtX_inv
    assert np.max(np.abs(mine - hc0)) < 1e-12
    # ... and from statsmodels
    assert np.max(np.abs(mine - ols.cov_HC0)) < 1e-8


def test_newey_west_hac_differs_from_white_under_autocorrelation():
    # guards against a kernel loop that silently does nothing
    y, X = _ar1_regression(0)
    resid = sm.OLS(y, X).fit().resid
    v0 = newey_west_cov(X, resid, 0)
    v8 = newey_west_cov(X, resid, 8)
    assert np.all(np.diag(v8)[1:] > 1.2 * np.diag(v0)[1:])


def test_newey_west_input_validation():
    X = np.ones((10, 1))
    e = np.arange(10.0)
    with pytest.raises(ValueError):
        newey_west_cov(X, e, -1)
    with pytest.raises(ValueError):
        newey_west_cov(X, e, 10)
    with pytest.raises(ValueError):
        newey_west_cov(X, e[:-1], 1)


# ---------------------------------------------------------------- Clark-West
def test_clark_west_matches_hac_regression_on_constant():
    rng = np.random.default_rng(7)
    n, L = 250, 5
    y = rng.standard_normal(n)
    f_r = 0.1 * rng.standard_normal(n)
    f_u = 0.3 * y + 0.2 * rng.standard_normal(n)
    f = (y - f_r) ** 2 - ((y - f_u) ** 2 - (f_r - f_u) ** 2)
    ref = sm.OLS(f, np.ones(n)).fit(
        cov_type="HAC", cov_kwds={"maxlags": L, "use_correction": False}
    )
    res = clark_west(y, f_r, f_u, L)
    assert res.stat == pytest.approx(f.mean(), abs=1e-12)
    assert res.tstat == pytest.approx(ref.tvalues[0], abs=1e-8)
    # one-sided p-value is half the two-sided normal p-value when t > 0
    assert res.tstat > 0
    assert res.pvalue == pytest.approx(ref.pvalues[0] / 2.0, abs=1e-10)


def test_clark_west_one_sided_direction():
    # a larger model that is pure noise around a good restricted forecast, with a
    # strongly negative adjusted statistic, must give p > 0.5 (never "reject")
    rng = np.random.default_rng(11)
    n = 300
    y = rng.standard_normal(n)
    f_r = np.zeros(n)
    f_u = -y                       # anti-forecast: adjusted stat = -2*mean(y^2)... < 0
    res = clark_west(y, f_r, f_u, 0)
    assert res.stat < 0 and res.tstat < 0 and res.pvalue > 0.5


def test_clark_west_size_under_null():
    # seed = MC_SEED (12345); extra predictor has zero true coefficient
    # NOTE: this test FAILS as specified (observed 0.025) and is left unweakened.
    # The 5%-12% band is wrong for a nominal-5% CW test with normal critical
    # values: the test is known to be undersized (Clark-West 2007 report actual
    # size of roughly 5-10% for NOMINAL 10% tests). _diag.py shows 2.3-4.2% at
    # nominal 5% across recursive/rolling designs (3000 reps each) and 1.5-3.75%
    # over 20 seeds at this design; ~5.4% at nominal 10%.
    rate = cw_rejection_rate(beta=0.0, seed=MC_SEED)
    print(f"\nCW null rejection rate at 5%: {rate:.4f}")
    assert 0.05 <= rate <= 0.12


def test_clark_west_power_under_alternative():
    # seed = MC_SEED (12345); extra predictor has true coefficient BETA_ALT
    rate = cw_rejection_rate(beta=BETA_ALT, seed=MC_SEED)
    print(f"\nCW rejection rate at 5% with beta={BETA_ALT}: {rate:.4f}")
    assert rate > 0.80


# ---------------------------------------------------------------- OOS R2
def test_oos_r2_zero_when_model_equals_benchmark():
    rng = np.random.default_rng(3)
    y = rng.standard_normal(100)
    fb = np.full(100, y.mean()) + 0.1 * rng.standard_normal(100)
    assert oos_r2(y, fb, fb) == 0.0


def test_oos_r2_one_for_perfect_forecast():
    rng = np.random.default_rng(4)
    y = rng.standard_normal(100)
    fb = np.zeros(100)
    assert oos_r2(y, y, fb) == 1.0


def test_oos_r2_known_value_and_sign():
    y = np.array([1.0, 2.0, 3.0, 4.0])
    fb = np.array([2.0, 2.0, 2.0, 2.0])      # SSE = 1 + 0 + 1 + 4 = 6
    fm = np.array([1.0, 2.0, 2.0, 3.0])      # SSE = 0 + 0 + 1 + 1 = 2
    assert oos_r2(y, fm, fb) == pytest.approx(1.0 - 2.0 / 6.0, abs=1e-15)
    assert oos_r2(y, fb, fm) == pytest.approx(1.0 - 6.0 / 2.0, abs=1e-15)  # negative
