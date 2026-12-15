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


def test_most_conservative_picks_largest_p_across_reference_distributions():
    """Blocking finding 1: t-statistics with different reference distributions are not comparable. A Hodrick 1B t
    referred to the normal and a larger non-overlapping t referred to Student t with 8 degrees of freedom: the old
    smallest-t rule chose Hodrick and called the sign significant at 5 percent although the non-overlapping test does
    not reject (the p-values are computed below, not typed). The rule must return the largest p."""
    from scipy import stats
    t = {"hodrick_1b": 1.70, "newey_west": 2.40, "nonoverlap_january": 1.80}
    p = {"hodrick_1b": stats.norm.sf(1.70), "newey_west": stats.norm.sf(2.40),
         "nonoverlap_january": stats.t.sf(1.80, 8)}
    assert min(t, key=t.get) == "hodrick_1b" and p["hodrick_1b"] < 0.05     # what the smallest-t rule would report
    name, pmax = inf.most_conservative(p)
    assert name == "nonoverlap_january" and pmax == pytest.approx(stats.t.sf(1.80, 8))
    assert pmax == max(p.values()) and pmax > 0.05
    assert inf.normal_equivalent_t(pmax) < min(t.values())                   # never above any method's own t


def test_most_conservative_missing_method_counts_as_one_and_ivx_enters_by_p():
    name, p = inf.most_conservative({"newey_west": 0.001, "hodrick_1b": float("nan"), "nonoverlap_january": 0.01})
    assert name == "hodrick_1b" and p == 1.0
    assert inf.most_conservative({"newey_west": 0.001, "ivx": None})[1] == 1.0
    assert inf.most_conservative({"newey_west": 0.001, "ivx": 0.2}) == ("ivx", 0.2)
    with pytest.raises(ValueError):
        inf.most_conservative({"a": 2.1})                                     # a t-statistic is not a p-value


def test_normal_equivalent_t_is_at_most_every_method_t():
    from scipy import stats
    for t, dof in [(3.2, 8), (3.05, 30), (4.0, 12)]:
        p = max(stats.t.sf(t, dof), stats.norm.sf(t - 0.1))
        assert inf.normal_equivalent_t(p) <= min(t, t - 0.1) + 1e-12
    assert inf.normal_equivalent_t(stats.norm.sf(3.0)) == pytest.approx(3.0)


def test_nonoverlap_ols_requires_a_registered_month_and_checks_overlap():
    dates = pd.date_range("1960-01-31", periods=80, freq="3ME")
    rng = np.random.default_rng(55)
    y = rng.standard_normal(80)
    X = np.column_stack([np.ones(80), rng.standard_normal(80)])
    with pytest.raises(TypeError):
        inf.nonoverlap_ols(y, X, dates)                                       # month must be registered
    inf.nonoverlap_ols(y, X, dates, month=1, horizon_months=12)
    with pytest.raises(ValueError, match="overlap"):
        inf.nonoverlap_ols(y, X, dates, month=1, horizon_months=18)          # 18-month targets overlap year to year
    # explicit target ends: an end beyond the next selected origin is refused
    ends = pd.Series(dates + pd.DateOffset(months=13), index=dates)
    with pytest.raises(ValueError, match="overlap"):
        inf.nonoverlap_ols(y, X, dates, month=1, target_end=ends)


def test_clark_west_positions_consecutive_equal_default_and_gaps_contribute_zero():
    rng = np.random.default_rng(56)
    P = 120
    y = rng.standard_normal(P)
    f0 = rng.standard_normal(P) * 0.3
    f1 = f0 + rng.standard_normal(P) * 0.2
    a = inf.clark_west(y, f0, f1, 6)
    b = inf.clark_west(y, f0, f1, 6, positions=np.arange(P) + 7)
    assert a["t_stat"] == pytest.approx(b["t_stat"], rel=1e-12)
    pos = np.concatenate([np.arange(60), np.arange(60) + 70])               # a ten-period gap
    g = inf.clark_west(y, f0, f1, 6, positions=pos)
    adj = (y - f0) ** 2 - ((y - f1) ** 2 - (f0 - f1) ** 2)
    z = np.zeros(130)
    z[pos] = adj - adj.mean()
    S = z @ z + sum(2 * (1 - l / 7) * (z[l:] @ z[:-l]) for l in range(1, 7))
    assert g["t_stat"] == pytest.approx(adj.mean() / np.sqrt(S / P ** 2), rel=1e-12)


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


def test_ivx_exposes_no_liberal_one_sided_p():
    rng = np.random.default_rng(24)
    _, x, y1 = _predictive(200, 0.98, -0.9, 0.0, 1, rng)
    r = inf.ivx_wald(y1[:201], x[:201])
    assert "p_one_sided_positive" not in r
    assert {r["p_sign_positive"], r["p_sign_negative"]} == {r["p_value"], 1.0}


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
        res = inf.min_detectable_oos_r2_by_simulation(d, power=0.8, alpha=0.05, n_sims=400, seed=31, r2_max=0.9)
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
        res = walk_forward(df, "y", ["b1"], ["x"], 12, lambda tr, t: t >= dates[d.first_test], cw_lags=6,
                           embargo_days=0)
        np.testing.assert_allclose(res.predictions["f_unrestricted"].to_numpy(), b * a_u[s] + c_u[s], atol=1e-8)
        np.testing.assert_allclose(res.predictions["f_restricted"].to_numpy(), b * a_r[s] + c_r[s], atol=1e-8)
        np.testing.assert_allclose(res.predictions["y"].to_numpy(), b * xm[s] + e[s], atol=1e-12)


@pytest.mark.parametrize("variant", ["embargo_mask_corr", "month_end_calendar", "excluded_cycle"])
def test_mde_simulation_matches_walk_forward_and_clark_west_on_richer_designs(variant):
    """Finding 6: equivalence beyond the plain design. The simulated forecasts, Clark-West t and OOS R-squared must
    equal those of src.models.walkforward + clark_west + oos_r2 on the same draws, with an embargo, an active mask, a
    Stambaugh-type innovation correlation, a baseline correlated with the predictor, an extra zero-effect predictor,
    training windows taken from a month-end calendar by design_from_dates, and a deleted block of origins (gap)."""
    from src.models.walkforward import design_from_dates, walk_forward
    N, h, first = 72, 3, 30
    rng = np.random.default_rng(60)
    mask = tuple(float(v) for v in (rng.random(N) < 0.7))
    gone = np.zeros(N, dtype=bool)
    if variant == "embargo_mask_corr":
        dates = pd.date_range("1950-01-01", periods=N, freq="MS")          # date + 3 months == date three origins on
        emb_days, kw = 40, {"embargo": 1}                                   # 40 days: one more origin excluded
    else:
        dates = pd.date_range("1950-01-31", periods=N, freq="ME")          # month ends: the calendar roll matters
        emb_days = 0
        if variant == "excluded_cycle":
            gone[44:53] = True                                              # a deleted cycle after the first origin
        des = design_from_dates(pd.DataFrame(index=dates), pd.Series(True, index=dates), h,
                                lambda tr, t: t >= dates[first], embargo_days=emb_days,
                                exclude=pd.Series(gone, index=dates))
        assert des["first_test"] == first
        kw = {"train_sizes": des["train_sizes"], "included": des["included"]}
    d = inf.WalkForwardDesign(n_origins=N, first_test=first, horizon=h, predictor_ar1=0.6, n_baseline=2,
                              baseline_ar1=0.5, baseline_r2=0.4, n_extra_predictors=1, innov_corr=-0.5,
                              active_mask=mask, cw_lags=5, **kw)
    d.validate()
    S, b = 3, 0.3
    pieces, raw = inf._simulate_batch(d, np.random.default_rng(61), S, raw=True)
    pos = d.test_positions()
    t_sim, r2_sim = inf._cw_t(b, pieces, d.resolved_cw_lags(), pos)
    det_sim, _ = inf._detect(b, pieces, d.resolved_cw_lags(), 0.05, True, positions=pos)
    xm, e, a_u, c_u, a_r, c_r = pieces
    for s in range(S):
        df = pd.DataFrame({"y": b * raw["xm"][s] + raw["e"][s], "b1": raw["Xr"][s, :, 1], "b2": raw["Xr"][s, :, 2],
                           "z": raw["Xu"][s, :, 3], "x": raw["xm"][s]}, index=dates)
        assert np.corrcoef(df["b1"], df["x"])[0, 1] > 0.2                  # the baseline is correlated
        res = walk_forward(df.loc[~gone], "y", ["b1", "b2"], ["z", "x"], h, lambda tr, t: t >= dates[first],
                           embargo_days=emb_days, cw_lags=d.resolved_cw_lags())
        assert res.first_origin == dates[first]
        np.testing.assert_allclose(res.predictions["f_unrestricted"].to_numpy(), b * a_u[s] + c_u[s], atol=1e-8)
        np.testing.assert_allclose(res.predictions["f_restricted"].to_numpy(), b * a_r[s] + c_r[s], atol=1e-8)
        np.testing.assert_allclose(res.predictions["y"].to_numpy(), b * xm[s] + e[s], atol=1e-12)
        assert t_sim[s] == pytest.approx(res.clark_west["t_stat"], rel=1e-7)
        assert r2_sim[s] == pytest.approx(res.oos_r2, rel=1e-7)
        assert det_sim[s] == bool(res.clark_west["p_value"] < 0.05 and res.oos_r2 > 0)


def test_train_sizes_that_leak_are_refused():
    d = dict(n_origins=40, first_test=20, horizon=4, train_sizes=tuple(range(17, 37)))     # size t - 3 > t - h
    with pytest.raises(ValueError, match="not realized"):
        inf.min_detectable_oos_r2_by_simulation(d, n_sims=10)


def test_mde_size_adjustment_when_clark_west_over_rejects():
    """Finding 5(d): with few scored forecasts and many lags the normal Clark-West test over-rejects; the MDE must use
    the simulated null quantile, never the nominal value alone."""
    d = dict(n_origins=40, first_test=20, horizon=4, cw_lags=6, require_positive_oos_r2=False)
    res = inf.min_detectable_oos_r2_by_simulation(d, n_sims=1000, seed=62)
    assert res["size_nominal_critical_value"] > 0.05                       # the design over-rejects
    assert res["size_adjusted"] and res["critical_value_used"] > res["critical_value_nominal"]
    assert res["size"] <= 0.05
    plain = inf.min_detectable_oos_r2_by_simulation(d, n_sims=1000, seed=62, size_adjust=False, mc_confidence=0.5)
    assert plain["mde_population_r2"] < res["mde_population_r2"]


def test_mde_conservative_choices_raise_the_mde_and_are_labelled():
    base = dict(n_origins=140, first_test=50, horizon=4, predictor_ar1=0.8, n_baseline=2, baseline_ar1=0.5)
    r0 = inf.min_detectable_oos_r2_by_simulation(base, n_sims=600, seed=63)
    rc = inf.min_detectable_oos_r2_by_simulation({**base, "baseline_r2": 0.5}, n_sims=600, seed=63)
    rh = inf.min_detectable_oos_r2_by_simulation(base, alpha=0.025, n_sims=600, seed=63)
    assert rc["mde_population_r2"] > r0["mde_population_r2"]               # finding 5(b)
    assert rh["mde_population_r2"] >= r0["mde_population_r2"]              # finding 5(c): Holm level
    for r in (r0, rc, rh):                                                 # finding 5(f): MC-adjusted target
        assert r["power_at_mde"] >= r["power_target_mc_adjusted"] > r["power_target"]
        assert r["power_mc_se_at_mde"] > 0
        assert "NOT an out-of-sample" in r["labels"]["mde_population_r2"]   # finding 5(g)
    assert rc["mde_incremental_population_r2"] == pytest.approx(0.5 * rc["mde_population_r2"])


def test_size_adjusted_cw_p_is_never_below_the_normal_p():
    null = np.random.default_rng(64).standard_normal(999) * 1.5             # an over-dispersed null
    for t in (0.5, 1.7, 2.5, 4.0):
        r = inf.size_adjusted_cw_p(t, null)
        assert r["p_conservative"] == max(r["p_normal"], r["p_simulated_null"]) >= r["p_normal"]
    assert inf.size_adjusted_cw_p(2.0, null)["simulated_size"] > 0.05
