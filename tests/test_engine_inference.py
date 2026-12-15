"""Engine tests for src/evaluation/inference.py (builder, Wave 4). statsmodels is used here only as a reference.

Monte Carlo tests use fixed seeds and small replication counts; bands are wide enough for the Monte Carlo error at
those counts and tight enough to catch a wrong formula.
"""
import numpy as np
import pandas as pd
import pytest
from scipy.signal import lfilter

from src.evaluation import inference as inf


def _ar1(n, rho, rng):
    """Stationary AR(1) with unit innovations: x[0] = v[0] / sqrt(1 - rho^2), x[t] = rho x[t-1] + v[t]."""
    v = rng.standard_normal(n)
    x = lfilter([1.0], [1.0, -rho], v) + (v[0] / np.sqrt(1 - rho ** 2) - v[0]) * rho ** np.arange(n)
    return x, v


# ---------------------------------------------------------------------------------------------------------------
# Newey-West, Clark-West, OOS R-squared
# ---------------------------------------------------------------------------------------------------------------
def test_newey_west_lag0_is_white_hc0():
    import statsmodels.api as sm
    rng = np.random.default_rng(1)
    n = 300
    x = rng.standard_normal(n)
    y = 1 + 0.5 * x + rng.standard_normal(n) * (1 + np.abs(x))
    X = sm.add_constant(x)
    fit = sm.OLS(y, X).fit(cov_type="HC0")
    np.testing.assert_allclose(inf.newey_west_cov(X, fit.resid, 0), fit.cov_params(), atol=1e-10)


@pytest.mark.parametrize("lags", [0, 3, 6])
def test_clark_west_equals_hac_t_of_adjusted_loss_differential(lags):
    import statsmodels.api as sm
    rng = np.random.default_rng(10 + lags)
    P = 150
    y = rng.standard_normal(P)
    f0 = rng.standard_normal(P) * 0.3
    f1 = f0 + rng.standard_normal(P) * 0.2
    adj = (y - f0) ** 2 - ((y - f1) ** 2 - (f0 - f1) ** 2)
    ref = sm.OLS(adj, np.ones(P)).fit(cov_type="HAC", cov_kwds={"maxlags": lags, "use_correction": False})
    res = inf.clark_west(y, f0, f1, lags)
    assert res["stat"] == pytest.approx(adj.mean(), abs=1e-12)
    assert res["t_stat"] == pytest.approx(ref.tvalues[0], rel=1e-9)
    from scipy import stats
    assert res["p_value"] == pytest.approx(stats.norm.sf(ref.tvalues[0]), rel=1e-9)


def test_oos_r2_definition():
    y = np.array([1.0, 2.0, 3.0, 4.0])
    bench = np.full(4, 2.5)
    assert inf.oos_r2(y, y, bench) == 1.0
    assert inf.oos_r2(y, bench, bench) == 0.0
    # hand computation: model errors (0.5, 0, 0, -0.5), bench errors (-1.5, -0.5, 0.5, 1.5)
    f = np.array([0.5, 2.0, 3.0, 4.5])
    assert inf.oos_r2(y, f, bench) == pytest.approx(1 - 0.5 / 5.0)


# ---------------------------------------------------------------------------------------------------------------
# Hodrick (1992) 1B
# ---------------------------------------------------------------------------------------------------------------
def test_hodrick_without_overlap_is_white_with_one_period_residuals():
    rng = np.random.default_rng(2)
    T = 400
    x = rng.standard_normal(T)
    r = 0.2 + rng.standard_normal(T) * (1 + 0.5 * np.abs(x))
    X = np.column_stack([np.ones(T), x])
    res = inf.hodrick_1b(X, r, 1, null_resid="ols")
    b = np.linalg.lstsq(X, r, rcond=None)[0]
    np.testing.assert_allclose(res["beta"], b, atol=1e-12)
    np.testing.assert_allclose(res["cov"], inf.newey_west_cov(X, r - X @ b, 0), atol=1e-12)


def test_hodrick_and_newey_west_agree_in_large_samples_without_overlap():
    rng = np.random.default_rng(3)
    T = 40000
    x, _ = _ar1(T, 0.8, rng)
    r = 0.1 + rng.standard_normal(T) * np.sqrt(0.5 + 0.5 * (x / x.std()) ** 2)  # null true, heteroskedastic
    X = np.column_stack([np.ones(T), x])
    se_h = inf.hodrick_1b_se(X, r, 1)                      # null-imposed residuals
    b = np.linalg.lstsq(X, r, rcond=None)[0]
    se_nw = np.sqrt(np.diag(inf.newey_west_cov(X, r - X @ b, 6)))
    np.testing.assert_allclose(se_h, se_nw, rtol=0.03)


def test_hodrick_matches_monte_carlo_dispersion_with_overlap():
    rng = np.random.default_rng(4)
    T, h, reps = 800, 4, 400
    betas, ses = [], []
    for _ in range(reps):
        x, _ = _ar1(T, 0.9, rng)
        r = rng.standard_normal(T)
        res = inf.hodrick_1b(np.column_stack([np.ones(T), x]), r, h)
        betas.append(res["beta"][1])
        ses.append(res["se"][1])
    ratio = np.mean(ses) / np.std(betas)
    assert 0.88 < ratio < 1.12


def test_long_horizon_sum():
    np.testing.assert_allclose(inf.long_horizon_sum([1, 2, 3, 4, 5], 3), [6, 9, 12])


# ---------------------------------------------------------------------------------------------------------------
# Non-overlapping regression
# ---------------------------------------------------------------------------------------------------------------
def test_nonoverlap_ols_one_origin_per_year_matches_statsmodels():
    import statsmodels.api as sm
    rng = np.random.default_rng(5)
    dates = pd.date_range("1960-01-31", periods=160, freq="3ME")   # Jan, Apr, Jul, Oct month ends
    x = rng.standard_normal(160)
    y = 0.4 * x + rng.standard_normal(160)
    y[-3:] = np.nan                                                 # unrealized targets are dropped
    X = np.column_stack([np.ones(160), x])
    res = inf.nonoverlap_ols(y, X, dates, month=1)
    assert all(d.month == 1 for d in res["dates"])
    assert len(set(d.year for d in res["dates"])) == res["n"]
    sel = res["rows"]
    ref = sm.OLS(y[sel], X[sel]).fit()
    np.testing.assert_allclose(res["beta"], ref.params, atol=1e-12)
    np.testing.assert_allclose(res["se"], ref.bse, atol=1e-12)
    np.testing.assert_allclose(res["p_two_sided"], ref.pvalues, atol=1e-10)


def test_most_conservative_picks_smallest_t():
    name, t = inf.most_conservative({"hodrick": 2.1, "newey_west": 2.6, "nonoverlap": 1.7})
    assert name == "nonoverlap" and t == 1.7
    assert inf.most_conservative({"a": 3.0, "b": float("nan")})[0] == "b"


# ---------------------------------------------------------------------------------------------------------------
# Stambaugh bias correction
# ---------------------------------------------------------------------------------------------------------------
def _predictive(n, rho, corr, b, h, rng):
    """x AR(1); one-period y1[t] = b x[t] + eps[t+1] with corr(eps, v) = corr; h-period target aligned to x."""
    L = n + h
    v = rng.standard_normal(L)
    eps = corr * v + np.sqrt(1 - corr ** 2) * rng.standard_normal(L)
    x = np.empty(L)
    x[0] = v[0] / np.sqrt(1 - rho ** 2)
    for t in range(1, L):
        x[t] = rho * x[t - 1] + v[t]
    y1 = b * x[:-1] + eps[1:]
    c = np.concatenate([[0.0], np.cumsum(y1)])
    yh = np.full(L, np.nan)
    yh[: L - h] = c[h:L] - c[: L - h]
    return yh, x, np.append(y1, np.nan)


@pytest.mark.parametrize("h", [1, 4])
def test_stambaugh_correction_removes_most_of_the_bias(h):
    rng = np.random.default_rng(6 + h)
    reps, n = 1500, 120
    bo, bc = [], []
    for _ in range(reps):
        yh, x, _ = _predictive(n, 0.95, -0.9, 0.0, h, rng)
        r = inf.stambaugh_bias_correction(yh, x, horizon=h)
        bo.append(r["beta_ols"])
        bc.append(r["beta_corrected"])
    bias_ols, bias_c = np.mean(bo), np.mean(bc)
    assert bias_ols > 4 * np.std(bo) / np.sqrt(reps)        # the uncorrected estimator is visibly biased
    assert abs(bias_c) < 0.3 * abs(bias_ols)


# ---------------------------------------------------------------------------------------------------------------
# IVX
# ---------------------------------------------------------------------------------------------------------------
def _ivx_rates(rho, corr, b, K, reps, n, seed):
    rng = np.random.default_rng(seed)
    wald = pos = neg = naive = 0
    for _ in range(reps):
        _, x, y1 = _predictive(n, rho, corr, b, 1, rng)
        x = x[: n + 1]
        y1 = y1[: n + 1]
        r = inf.ivx_wald(y1, x, horizon=K)
        wald += r["p_value"] < 0.05
        pos += r["p_sign_positive"] < 0.05
        neg += r["p_sign_negative"] < 0.05
        X = np.column_stack([np.ones(n), x[:-1]])
        bb = np.linalg.lstsq(X, y1[:-1], rcond=None)[0]
        se = np.sqrt(inf.newey_west_cov(X, y1[:-1] - X @ bb, 0)[1, 1])
        naive += bb[1] / se > 1.645
    return wald / reps, pos / reps, neg / reps, naive / reps


@pytest.mark.parametrize("corr,K", [(-0.9, 1), (0.9, 1), (-0.9, 4)])
def test_ivx_size_under_persistent_endogenous_null(corr, K):
    wald, pos, neg, naive = _ivx_rates(0.98, corr, 0.0, K, reps=600, n=250, seed=21)
    assert 0.02 <= wald <= 0.08
    assert pos <= 0.065 and neg <= 0.065                    # conservative directional tests
    if corr < 0:
        assert naive > 0.10                                  # the null is a hard one for naive OLS t-tests


def test_ivx_power_against_a_fixed_alternative():
    _, pos_weak, _, _ = _ivx_rates(0.98, -0.9, 0.02, 1, reps=200, n=250, seed=22)
    _, pos, _, _ = _ivx_rates(0.98, -0.9, 0.04, 1, reps=200, n=250, seed=22)
    assert pos > 0.7 and pos > pos_weak > 0.1


def test_ivx_documented_parameters():
    rng = np.random.default_rng(23)
    _, x, y1 = _predictive(200, 0.9, 0.0, 0.0, 1, rng)
    r = inf.ivx_wald(y1[:201], x[:201])
    assert r["c_z"] == inf.IVX_C_Z == -1.0
    assert r["beta_z"] == inf.IVX_BETA == 0.95
    assert r["rz"] == pytest.approx(1 - 1 / 200 ** 0.95)


# ---------------------------------------------------------------------------------------------------------------
# Holm
# ---------------------------------------------------------------------------------------------------------------
def test_holm_textbook_example():
    # m = 4, p = (0.01, 0.04, 0.03, 0.005). Sorted: 0.005, 0.01, 0.03, 0.04.
    # Step-down multipliers 4, 3, 2, 1: 0.020, 0.030, 0.060, 0.040 -> running max 0.020, 0.030, 0.060, 0.060.
    # At alpha = 0.05: 0.005 <= 0.05/4 reject; 0.01 <= 0.05/3 reject; 0.03 > 0.05/2 stop.
    p = [0.01, 0.04, 0.03, 0.005]
    np.testing.assert_allclose(inf.holm(p), [0.03, 0.06, 0.06, 0.02])
    assert list(inf.holm_reject(p, 0.05)) == [True, False, False, True]
    from statsmodels.stats.multitest import multipletests
    np.testing.assert_allclose(inf.holm(p), multipletests(p, method="holm")[1])


def test_holm_caps_at_one_and_keeps_order():
    p = [0.5, 0.9, 0.2]
    adj = inf.holm(p)
    assert np.all(adj <= 1) and adj[2] == pytest.approx(0.6) and adj[0] == pytest.approx(1.0)


# ---------------------------------------------------------------------------------------------------------------
# Minimum detectable OOS R-squared
# ---------------------------------------------------------------------------------------------------------------
def test_mde_decreases_with_sample_size():
    mdes = []
    for n in (60, 120, 240):
        d = dict(n_origins=n, first_test=n // 3, horizon=4, predictor_ar1=0.9, n_baseline=2)
        res = inf.min_detectable_oos_r2_by_simulation(d, power=0.8, alpha=0.05, n_sims=400, seed=31)
        assert res["detectable"]
        assert res["power_at_mde"] >= 0.8
        mdes.append(res["mde_population_r2"])
    assert mdes[0] > mdes[1] > mdes[2]


def test_mde_reports_untestable_design():
    d = dict(n_origins=30, first_test=20, horizon=4, predictor_ar1=0.95, n_baseline=3)
    res = inf.min_detectable_oos_r2_by_simulation(d, n_sims=200, seed=32, r2_max=0.05)
    assert res["detectable"] is False and res["mde_population_r2"] is None


def test_mde_power_curve_rises_and_size_is_reported():
    d = inf.WalkForwardDesign(n_origins=160, first_test=50, horizon=4, predictor_ar1=0.8, n_baseline=1)
    curve = inf.simulate_power(d, [0.0, 0.05, 0.3], n_sims=300, seed=33)
    assert curve["power"].iloc[0] < curve["power"].iloc[1] < curve["power"].iloc[2]


def test_mde_simulation_reproduces_the_walk_forward_engine():
    """The vectorized simulation must give the same forecasts as src.models.walkforward on the same draws."""
    from src.models.walkforward import walk_forward
    d = inf.WalkForwardDesign(n_origins=70, first_test=25, horizon=4, predictor_ar1=0.7, n_baseline=1)
    rng = np.random.default_rng(34)
    S = 2
    pieces = inf._simulate_batch(d, np.random.default_rng(34), S)
    # regenerate the same draws to build the data frame the engine sees
    L = d.n_origins + d.horizon + 1
    v = rng.standard_normal((S, L))
    x = np.empty((S, L))
    x[:, 0] = v[:, 0] / np.sqrt(1 - d.predictor_ar1 ** 2)
    for t in range(1, L):
        x[:, t] = d.predictor_ar1 * x[:, t - 1] + v[:, t]
    eta = rng.standard_normal((S, L))
    eps = (d.innov_corr * v + np.sqrt(1 - d.innov_corr ** 2) * eta) / np.sqrt(d.horizon)
    vb = rng.standard_normal((S, d.n_origins, 1))
    B = np.empty_like(vb)
    B[:, 0] = vb[:, 0]
    for t in range(1, d.n_origins):
        B[:, t] = vb[:, t]
    N, h = d.n_origins, d.horizon
    dates = pd.date_range("1950-01-01", periods=N, freq="QS-JAN")   # date + 12 months == date four origins later
    b = 0.35
    xm, e, a_u, c_u, a_r, c_r = pieces
    for s in range(S):
        e_s = np.array([eps[s, t + 1: t + h + 1].sum() for t in range(N)])
        df = pd.DataFrame({"y": b * x[s, :N] + e_s, "b1": B[s, :, 0], "x": x[s, :N]}, index=dates)
        res = walk_forward(df, "y", ["b1"], ["x"], 12, lambda tr, t: t >= dates[d.first_test], cw_lags=6)
        np.testing.assert_allclose(res.predictions["f_unrestricted"].to_numpy(), b * a_u[s] + c_u[s], atol=1e-8)
        np.testing.assert_allclose(res.predictions["f_restricted"].to_numpy(), b * a_r[s] + c_r[s], atol=1e-8)
        np.testing.assert_allclose(res.predictions["y"].to_numpy(), b * xm[s] + e[s], atol=1e-12)
