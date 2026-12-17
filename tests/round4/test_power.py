"""Known-answer tests for the Round 4 power gate fixes (SPEC_R4 s5.3 rules 2, 3, 4, 6). Small simulation counts."""
import copy
import math

import numpy as np
import pytest
from scipy import stats

from src.round3.panel_power import PanelDesign, PanelSim
from src.round4 import power as P
from src.round4.common import rules
from tests.round4.conftest import REPO

R = rules(REPO)


# ---------------------------------------------------------------- rule 2: separate searches (analytic power curve)
def _analytic(th):
    return {"power": float(stats.norm.cdf(th / 0.01 - 2.0)), "median_effect": 0.9 * th}


def test_plausible_scan_does_not_stop_at_first_pass():
    req = 0.82
    out = P.separate_searches(_analytic, plausible=0.045, required=req, grid=[0.01, 0.02, 0.03, 0.05, 0.1],
                              mde_tol=0.0005)
    # power passes already at 0.03 but the median effect reaches 0.045 only at theta 0.05
    assert out["at_plausible"]["theta"] == pytest.approx(0.05, abs=1e-4)
    assert "note" not in out["at_plausible"]
    assert out["at_plausible"]["median_effect"] >= 0.045
    # MDE bisected to tolerance around the analytic root
    root = 0.01 * (2.0 + stats.norm.ppf(req))
    assert out["mde_search"]["converged"]
    assert root <= out["mde_theta"] <= root + 0.0005


def test_out_of_grid_plausible_is_noted_and_refused():
    out = P.separate_searches(_analytic, plausible=0.5, required=0.82, grid=[0.01, 0.02, 0.05], mde_tol=0.0005)
    assert "note" in out["at_plausible"]
    rec = {**out, "n_sims": 1000, "sensitivity": {"scenarios": {}}}
    chk = P.gate_check(rec, R)
    assert not chk["passes"] and any("note" in p for p in chk["problems"])


def test_round3_record_fails_round4_check():
    import json
    rec = json.loads((REPO / "round3/power/R3-state-01/stage_a_v2.json").read_text())
    assert not P.gate_check(rec, R)["passes"]


# ---------------------------------------------------------------- shocks
def test_t4_draws_unit_variance():
    z = P._draw(np.random.default_rng(0), 400000, "t4")
    assert abs(z.var() - 1) < 0.05 and stats.kurtosis(z) > 2


# ---------------------------------------------------------------- panel wrapper
def _panel():
    rng = np.random.default_rng(1)
    T, N = 120, 24
    x = np.zeros((T, N))
    for t in range(1, T):
        x[t] = 0.5 * x[t - 1] + rng.standard_normal(N)
    d = PanelDesign(horizon=3, first_test=30, division=[i % 6 for i in range(N)], region=[i % 4 for i in range(N)],
                    cycles=((60, 75),), subperiods=((0, 60), (60, T)))
    return x, d


def test_panel_registered_equals_round3():
    x, d = _panel()
    a, b = PanelSim(x, d, seed=5), P.PanelSimR4(x, d, seed=5)
    assert np.array_equal(a.errors(), b.errors())


def test_panel_gate_structure():
    x, d = _panel()
    R2 = copy.deepcopy(R)
    R2["power"].update(n_sims=30, sensitivity_draws=20)
    rec = P.panel_power_gate(x, d, 0.01, R2)
    assert set(rec["sensitivity"]["scenarios"]) == set(P.SCENARIOS)
    assert all(v["n_draws"] == 20 for k, v in rec["sensitivity"]["scenarios"].items() if k != "registered")
    assert rec["plausible_search"]["converged"] and "note" not in rec["at_plausible"]
    assert rec["at_plausible"]["median_effect"] >= 0.01
    # under the real rules (1,000 draws) this small record cannot pass
    assert not P.gate_check(rec, R)["passes"]


# ---------------------------------------------------------------- long differences, two-way clustering
def _ld(J=150, S=4, T=30, **kw):
    ind, st = np.repeat(np.arange(J), S), np.tile(np.arange(S), J)
    base = dict(industry=ind, state=st, n_windows=T, ind_share=0, state_share=0, common_share=0, cell_share=0,
                rho_window=0, state_time_fe=False, alpha=0.05, z_min=None, ses=("twoway",))
    base.update(kw)
    return P.LongDiffDesign(**base), np.random.default_rng(0).standard_normal(J)


def test_longdiff_size_at_zero_effect():
    d, x = _ld()
    s = P.LongDiffSim(x, d)
    p0 = s.power(0.0, 1000, 11)["power"]
    assert abs(p0 - 0.05) < 3 * math.sqrt(0.05 * 0.95 / 1000) + 0.01


def test_longdiff_size_with_clustered_shocks():
    d, x = _ld(J=120, T=30, ind_share=0.3, state_share=0.1, common_share=0.05, rho_window=0.5, rho_industry=0.5,
               state_time_fe=True, ses=("twoway", "industry"))
    p0 = P.LongDiffSim(x, d).power(0.0, 600, 12)["power"]
    assert p0 < 0.05 + 3 * math.sqrt(0.05 * 0.95 / 600) + 0.02


def test_longdiff_matches_analytic_t_power():
    d, x = _ld()
    s = P.LongDiffSim(x, d)
    se = 1 / math.sqrt(s.sxx)
    r = s.power(2.0 * se, 1000, 12)
    expect = stats.nct.sf(s.crit(), s.df, 2.0)
    assert abs(r["power"] - expect) < 3 * math.sqrt(expect * (1 - expect) / 1000) + 0.02
    assert abs(r["median_effect"] / (2.0 * se) - 1) < 0.1


def test_longdiff_gate_reports_effective_units_and_scenarios():
    J = 30
    ind, st = np.repeat(np.arange(J), 6), np.tile(np.arange(6), J)
    d = P.LongDiffDesign(industry=ind, state=st, n_windows=16)
    R2 = copy.deepcopy(R)
    R2["power"].update(n_sims=60, sensitivity_draws=30)
    rec = P.longdiff_power_gate(np.random.default_rng(3).standard_normal(J), d, 0.3, R2,
                                sector_of_industry=np.arange(J) // 5)
    assert rec["effective_independent_units"] == J
    assert set(rec["sensitivity"]["scenarios"]) == set(P.SCENARIOS)
    assert rec["crit"] >= 3.0
    assert rec["mde_search"]["converged"] and rec["plausible_search"]["converged"]


# ---------------------------------------------------------------- rule 3: return spread in calendar time
def test_analytic_years_formula():
    assert P.analytic_years(0.5) == pytest.approx(59.0, abs=0.1)
    assert P.analytic_years(1.0) == pytest.approx(14.76, abs=0.01)


def test_years_for_power_matches_analytic():
    vol = 0.04
    r = P.years_for_power(0.5 / math.sqrt(12) * vol, np.array([[vol ** 2]]), n_sims=400, seed=3)
    assert abs(r["years_needed"] / r["analytic_years"] - 1) < 0.15


def test_spread_size_with_factors():
    cov = np.array([[0.0016, 0.0006, 0.0002], [0.0006, 0.0020, 0.0003], [0.0002, 0.0003, 0.0010]])
    out = P.return_spread_power(0.0, cov, [240], n_sims=2000, z_crit=float(stats.norm.isf(0.05)), seed=4)
    assert abs(out["power_by_months"][240] - 0.05) < 0.02
    fs = P.factor_structure(cov)
    assert fs["resid_var"] < cov[0, 0] and len(fs["beta"]) == 2


# ---------------------------------------------------------------- rule 6: realised bound coverage
def test_realised_bound_coverage():
    rng = np.random.default_rng(9)
    n, b, reps = 60, 0.3, 4000
    x = rng.standard_normal(n)
    x -= x.mean()
    cover = 0
    for _ in range(reps):
        y = b * x + rng.standard_normal(n)
        bh = x @ y / (x @ x)
        e = y - bh * x
        se = math.sqrt(e @ e / (n - 1) / (x @ x))
        ub = P.realised_upper_bound(bh, {"ols": se}, df=n - 1)["ols"]["upper_bound_coef"]
        cover += b <= ub
    assert abs(cover / reps - 0.95) < 0.012


def test_realised_bound_effect_mapping():
    out = P.realised_upper_bound(-0.01, {"a": 0.005, "b": 0.01}, to_effect=lambda c: 20 * max(c, 0) ** 2)
    assert out["a"]["upper_bound_effect"] == 0.0
    assert out["b"]["upper_bound_effect"] == pytest.approx(20 * (-0.01 + 1.6448536 * 0.01) ** 2, rel=1e-6)
