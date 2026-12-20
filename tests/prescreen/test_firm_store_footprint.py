import math

from prescreen import firm_store_footprint as m


def test_quintile_gap_known_answer():
    assert abs(m.quintile_gap_sd() - 2.7996) < 1e-3


def test_series_rule_known_answer():
    s = m.series_years(1.0, t=math.sqrt(12 * 10) * 1.0 / math.sqrt(12), months=120, haircut=1.0)
    assert abs(s["sr_annual_raw"] - 1.0) < 1e-9 and abs(s["years_needed_raw"] - 14.8) < 1e-9


def test_units_needed_inverts_bar():
    need = m.units_needed(0.1, 10.0)["n_eff_needed_normal_floor"]
    assert abs(m.bars_at(need, 10.0)["normal_floor_pct"] - 0.1) < 1e-9


def test_haircut_is_58_then_half():
    assert abs(m.HAIRCUT - 0.21) < 1e-12
