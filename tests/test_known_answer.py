"""Known-answer tests (spec section 7). Must pass before any run is recorded. Protected file.

The quant engine (src/evaluation/inference.py) is written by the builder in Wave 4. Until it exists, the
engine tests are skipped, not passed. Tests that need published reference values stay skipped until those
values are sourced and verified (never typed from memory).
"""
import importlib

import numpy as np
import pytest

try:
    inf = importlib.import_module("src.evaluation.inference")
except ModuleNotFoundError:
    inf = None

needs_engine = pytest.mark.skipif(inf is None, reason="src/evaluation/inference.py not built yet (Wave 4)")


def _ar1(n, rho, rng):
    e = rng.standard_normal(n)
    u = np.empty(n)
    u[0] = e[0]
    for t in range(1, n):
        u[t] = rho * u[t - 1] + e[t]
    return u


@needs_engine
def test_planted_coefficient_recovered():
    rng = np.random.default_rng(7)
    n = 2000
    x = rng.standard_normal(n)
    y = 0.3 + 0.8 * x + _ar1(n, 0.5, rng)
    X = np.column_stack([np.ones(n), x])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    se = np.sqrt(np.diag(inf.newey_west_cov(X, y - X @ beta, lags=10)))
    assert abs(beta[1] - 0.8) < 4 * se[1]


@needs_engine
@pytest.mark.parametrize("lags", [1, 4, 12])
def test_newey_west_matches_statsmodels(lags):
    import statsmodels.api as sm
    rng = np.random.default_rng(lags)
    n = 500
    x = rng.standard_normal(n)
    y = 1 + 0.5 * x + _ar1(n, 0.6, rng)
    X = sm.add_constant(x)
    fit = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": lags, "use_correction": False})
    np.testing.assert_allclose(inf.newey_west_cov(X, fit.resid, lags), fit.cov_params(), atol=1e-8)


@needs_engine
def test_clark_west_size_and_power():
    # Band from the Wave 0 coding pilot: Clark-West with normal critical values was undersized under the null
    # (roughly 1.5 to 4 percent rejections at nominal 5 percent across seeds), so the size band is [0.005, 0.08].
    rng = np.random.default_rng(12345)
    def rejection_rate(beta, reps=300, R=100, P=200):
        rej = 0
        for _ in range(reps):
            n = R + P
            x = rng.standard_normal(n)
            y = beta * x + rng.standard_normal(n)
            f0, f1 = np.empty(P), np.empty(P)
            for t in range(P):
                i = R + t
                f0[t] = y[:i].mean()
                b = np.polyfit(x[:i], y[:i], 1)
                f1[t] = np.polyval(b, x[i])
            res = inf.clark_west(y[R:], f0, f1, lags=0)
            rej += res["p_value"] < 0.05
        return rej / reps
    assert 0.005 <= rejection_rate(0.0) <= 0.08
    assert rejection_rate(0.3) > 0.8


@pytest.mark.skip(reason="needs published textbook Newey-West, Hodrick (1992) and Clark-West (2007) reference values, sourced and verified in Wave 4")
def test_published_reference_values():
    pass


def test_planted_leak_is_caught():
    import pandas as pd
    from src.asof import LeakageError, assert_no_lookahead
    rows = pd.DataFrame({"available_at": [pd.Timestamp("2020-01-10"), pd.Timestamp("2020-03-10")]})
    with pytest.raises(LeakageError):
        assert_no_lookahead(rows, pd.Timestamp("2020-02-01"))
