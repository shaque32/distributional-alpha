"""Known-answer tests for the Round 3 panel power simulation (round3/SPEC_R3.md section 4)."""
import numpy as np
import pytest

from src.round3.panel_power import PanelDesign, PanelSim


def _design(T=240, N=40):
    rng = np.random.default_rng(1)
    x = np.zeros((T, N))
    for t in range(1, T):
        x[t] = 0.5 * x[t - 1] + rng.standard_normal(N)
    d = PanelDesign(horizon=3, first_test=60, division=[i % 9 for i in range(N)], region=[i % 4 for i in range(N)],
                    cycles=((100, 120),), subperiods=((0, 120), (120, T)))
    return x, d


def test_planted_effect_recovered():
    x, d = _design()
    s = PanelSim(x, d, seed=3)
    b = s.b_for(0.02, d.spanning)
    vals = []
    for _ in range(40):
        y = (b * s.x + s.errors()) * s.mask
        X, Y = s.X.reshape(-1, s.k), y.reshape(-1)
        def r2(M):
            e = Y - M @ np.linalg.lstsq(M, Y, rcond=None)[0]
            return 1 - e @ e / ((Y - Y.mean()) @ (Y - Y.mean()))
        vals.append(r2(X) - r2(X[:, :-1]))
    assert abs(np.mean(vals) - 0.02) < 0.005


def test_null_rejects_rarely_and_power_rises():
    x, d = _design()
    s = PanelSim(x, d, seed=4)
    c = s.null_crit(150)
    p0 = s.power(0.0, 150, c)["power"]
    p1 = s.power(0.02, 150, c)["power"]
    assert p0 <= 0.05
    assert p1 > p0


def test_single_unit_refused():
    x, d = _design(N=1)
    with pytest.raises(ValueError):
        PanelSim(x, d)
