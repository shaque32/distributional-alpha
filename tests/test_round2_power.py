"""Known-answer tests for the Round 2 full-threshold power gate (spec v4 sections 5.1 and 6, Wave R0).

1. The vectorized simulator reproduces, replication by replication, an independent loop implementation that uses the
   lab's audited inference functions (clark_west, oos_r2, newey_west_cov, hodrick_1b) and per-origin OLS.
2. A planted effect at a known incremental population R-squared is detected at the simulated rate within Monte Carlo
   error, by an independent loop simulation on fresh draws.
3. The effect map recovers the planted incremental population R-squared by OLS on an independent long path.
4. Under the null the full threshold rejects at most at the Holm level (plus Monte Carlo error).
"""
from __future__ import annotations

import math

import numpy as np
import pytest
from scipy import stats

from src.evaluation.inference import clark_west, hodrick_1b, newey_west_cov, oos_r2
from src.round2.power import (R2Design, FullThresholdSim, beta_for, effect_map, incremental_r2, simulate_panel,
                              _coef_pvalues, power_gate)


def _loop_walk_forward(y, Xr, Xu, d, include):
    pos = [t for t in range(d.first_test, d.n_origins) if include[t]]
    f0, f1 = [], []
    for t in pos:
        tr = [s for s in range(0, t - d.horizon) if include[s]]
        b0, *_ = np.linalg.lstsq(Xr[tr], y[tr], rcond=None)
        b1, *_ = np.linalg.lstsq(Xu[tr], y[tr], rcond=None)
        f0.append(Xr[t] @ b0)
        f1.append(Xu[t] @ b1)
    yy = y[pos]
    cw = clark_west(yy, np.array(f0), np.array(f1), lags=d.nw_lags, positions=np.array(pos))
    return cw["t_stat"], oos_r2(yy, np.array(f1), np.array(f0))


def _design(**kw):
    base = dict(n_origins=150, first_test=50, horizon=3, predictor_ar1=0.8, n_baseline=2, baseline_ar1=0.7,
                baseline_r2=0.2, cycles=((60, 80), (100, 125)), subperiods=((0, 75), (75, 150)), family_size=3,
                ivx=False, nonoverlap_step=3)
    base.update(kw)
    return R2Design(**base)


def test_vectorized_matches_loop_implementation():
    d = _design()
    sim = FullThresholdSim(d, n_sims=20, seed=3, batch=20)
    P, wf = sim.batches[0]
    b = 0.4
    from src.evaluation.inference import _cw_t
    for nm, m in sim.masks.items():
        t_vec, r_vec = _cw_t(b, wf[nm][0], d.nw_lags, wf[nm][1])
        for i in range(5):
            y = b * P["z"][i] + P["e"][i]
            t_loop, r_loop = _loop_walk_forward(y, P["Xr"][i], P["Xu"][i], d, m)
            assert t_vec[i] == pytest.approx(t_loop, rel=1e-6, abs=1e-8)
            assert r_vec[i] == pytest.approx(r_loop, rel=1e-6, abs=1e-8)
    p, bhat = _coef_pvalues(P, d, b)
    for i in range(5):
        y = b * P["z"][i] + P["e"][i]
        X = P["Xu"][i]
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        u = y - X @ beta
        cov = newey_west_cov(X, u, d.nw_lags)
        assert p["newey_west"][i] == pytest.approx(stats.norm.sf(beta[-1] / math.sqrt(cov[-1, -1])), rel=1e-6)
        T = d.n_origins + d.horizon - 1
        r1 = b / d.horizon * P["x_ext"][i, :T] + P["eps"][i, :T]
        Xh = np.vstack([X, np.zeros((d.horizon - 1, X.shape[1]))])
        hb = hodrick_1b(Xh, r1, d.horizon)
        assert hb["beta"][-1] == pytest.approx(beta[-1], rel=1e-8)
        assert p["hodrick_1b"][i] == pytest.approx(stats.norm.sf(hb["t_stat"][-1]), rel=1e-6)
        sel = np.arange(0, d.n_origins, d.horizon)
        bs, *_ = np.linalg.lstsq(X[sel], y[sel], rcond=None)
        us = y[sel] - X[sel] @ bs
        dof = sel.size - X.shape[1]
        se = math.sqrt(np.linalg.inv(X[sel].T @ X[sel])[-1, -1] * (us @ us) / dof)
        assert p["nonoverlap"][i] == pytest.approx(stats.t.sf(bs[-1] / se, dof), rel=1e-6)


def test_target_is_exact_sum_of_one_period_outcomes():
    d = _design()
    P = simulate_panel(d, np.random.default_rng(0), 3)
    b, h = 0.7, d.horizon
    r1 = b / h * P["x_ext"] + np.concatenate([P["eps"], np.zeros((3, P["x_ext"].shape[1] - P["eps"].shape[1]))], 1)
    y = b * P["z"] + P["e"]
    for t in range(d.n_origins):
        assert np.allclose(y[:, t], r1[:, t:t + h].sum(axis=1))


def test_effect_map_recovers_planted_incremental_r2():
    d = _design(n_origins=600, first_test=200, cycles=(), subperiods=())
    m = effect_map(d, T=150_000, seed=11)
    for planted in (0.02, 0.1):
        b = beta_for(planted, m)
        assert incremental_r2(b, m) == pytest.approx(planted, abs=1e-6)
        long = R2Design(**{**d.__dict__, "n_origins": 150_000, "first_test": 1000})
        P = simulate_panel(long, np.random.default_rng(99), 1)
        y = b * P["z"][0] + P["e"][0]
        r2 = lambda X: 1 - np.var(y - X @ np.linalg.lstsq(X, y, rcond=None)[0]) / np.var(y)
        est = r2(P["Xu"][0]) - r2(P["Xr"][0])
        assert est == pytest.approx(planted, abs=0.006)


def test_planted_effect_detected_at_simulated_rate():
    """Clark-West clause at a planted effect: the vectorized rate equals an independent loop simulation's rate within
    Monte Carlo error (fresh draws, loop walk-forward, audited clark_west)."""
    d = _design(n_origins=120, first_test=40, horizon=1, cycles=(), subperiods=(), n_baseline=1, baseline_r2=0.0,
                predictor_ar1=0.5, family_size=2, nonoverlap_step=1)
    planted = 0.08
    sim = FullThresholdSim(d, n_sims=600, seed=5)
    m = effect_map(d)
    b = beta_for(planted, m)
    rate_vec = float(sim.clauses(b)["wf_cw"].mean())
    rng = np.random.default_rng(12345)
    crit = sim.crit["full"]["used"]
    hits, n = 0, 300
    P = simulate_panel(d, rng, n)
    for i in range(n):
        y = b * P["z"][i] + P["e"][i]
        t, r = _loop_walk_forward(y, P["Xr"][i], P["Xu"][i], d, np.ones(d.n_origins, bool))
        hits += (t > crit) and (r > 0)
    rate_loop = hits / n
    se = math.sqrt(rate_vec * (1 - rate_vec) / 600 + rate_loop * (1 - rate_loop) / n)
    assert 0.15 < rate_vec < 0.95, "planted effect should be in the informative range"
    assert abs(rate_vec - rate_loop) < 3.5 * se


def test_null_size_of_full_threshold_on_fresh_draws():
    """Critical values sized on one set of draws keep the null rejection rate at the Holm level on FRESH draws."""
    d = _design(n_origins=200, first_test=60)
    sized = FullThresholdSim(d, n_sims=1500, seed=8)
    fresh = FullThresholdSim(d, n_sims=1500, seed=9)
    fresh.crit = sized.crit
    c = fresh.clauses(0.0)
    level = d.alpha / d.family_size
    assert c["all"].mean() <= level + 3 * math.sqrt(level * (1 - level) / 1500)
    assert c["wf_cw"].mean() <= level + 3 * math.sqrt(level * (1 - level) / 1500)


def test_critical_value_matches_real_size_adjusted_p():
    """A t just above the simulated critical value has size_adjusted_cw_p p_conservative < alpha; just below, not."""
    from src.evaluation.inference import size_adjusted_cw_p
    d = _design(n_origins=200, first_test=60)
    sim = FullThresholdSim(d, n_sims=800, seed=4)
    t0, _ = sim._cw("full", 0.0)
    crit = sim.crit["full"]["used"]
    a = d.alpha / d.family_size
    assert size_adjusted_cw_p(crit + 1e-9, t0, a)["p_conservative"] < a
    assert size_adjusted_cw_p(crit - 1e-6, t0, a)["p_conservative"] >= a or crit == sim.crit["full"]["nominal"]


def test_full_baseline_clause_lowers_power():
    base = _design(n_origins=240, first_test=80)
    with_full = _design(n_origins=240, first_test=80, n_full_extra=6, full_extra_r2=0.3)
    m = effect_map(base)
    b = beta_for(0.08, m)
    assert FullThresholdSim(base, n_sims=200, seed=2).clauses(b)["full_baseline"].all()
    c = FullThresholdSim(with_full, n_sims=300, seed=2).clauses(b)
    assert c["full_baseline"].mean() < 1.0          # the clause binds
    assert c["all"].mean() <= (c["wf_cw"] & c["coef_t3"] & c["subperiods"] & c["loco"]).mean()


def test_loco_deletes_target_windows_and_reapplies_first_origin_rule():
    from src.round2.power import first_scored
    d = _design(n_origins=150, first_test=50, cycles=((10, 30),))
    sim = FullThresholdSim(d, n_sims=10, seed=1, batch=10)
    m = sim.masks["cycle_0"]
    assert not m[10 - d.horizon + 1] and m[10 - d.horizon]
    assert first_scored(d, m) > d.first_test


def test_power_gate_mde_is_where_power_crosses_target():
    d = _design(n_origins=200, first_test=60)
    g = power_gate(d, plausible_oos_r2=0.01, n_sims=200, grid=[0.05, 0.2, 0.5, 0.9], tol=0.05)
    if g["mde_reached"]:
        assert g["mde"]["power_all"] >= g["power_target_mc_adjusted"]
        below = [r for r in g["scanned"] if r["incremental_population_r2"] < g["mde_incremental_population_r2"] - 0.05]
        assert all(r["power_all"] < g["power_target_mc_adjusted"] for r in below)


def test_core_baseline_cap():
    with pytest.raises(ValueError):
        _design(n_baseline=4).validate()
