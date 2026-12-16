"""Tests for the Round 2 pre-target checks (spec v4 sections 4, 5.3, 5.6)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.round2.checks import (closed_hypothesis_check, composition, load_closed, regime_support, spanning,
                               timing_check, touched_target_windows, untouched_segment_ok)


def _card(pc, tc, h, **kw):
    return {"round2": {"predictor_concept": pc, "target_concept": tc, "horizon_months": h, **kw}}


def test_closed_reparameterisation_refused():
    r = closed_hypothesis_check(_card("cps_low_decile_weekly_earnings_growth_gap",
                                      "treasury_zero_excess_return_2y_over_1y", 12,
                                      reparameterisation_statement="new controls"))
    assert r["refused"]


def test_shared_predictor_concept_needs_statement():
    c = _card("low_wage_wage_growth_gap", "treasury_zero_excess_return_6m_2y", 3)
    assert closed_hypothesis_check(c)["refused"]
    c["round2"]["reparameterisation_statement"] = "different measure, frequency, horizon and target"
    r = closed_hypothesis_check(c)
    assert not r["refused"] and r["flags"]


def test_related_concept_same_target_and_horizon_refused():
    r = closed_hypothesis_check(_card("low_wage_earnings_growth_gap", "treasury_zero_excess_return_2y_over_1y", 12,
                                      reparameterisation_statement="x"))
    assert r["refused"]


def test_reversed_sign_c1_card_allowed_as_author_informed():
    r = closed_hypothesis_check(_card("cps_low_decile_weekly_earnings_growth_gap",
                                      "treasury_zero_excess_return_2y_over_1y", 12, reversed_sign_of="H-rates_front_end-01",
                                      author_informed=True, sign="negative",
                                      reparameterisation_statement="ex-ante mechanism ..."))
    assert not r["refused"]
    # same sign claimed as "reversed": refused
    r = closed_hypothesis_check(_card("cps_low_decile_weekly_earnings_growth_gap",
                                      "treasury_zero_excess_return_2y_over_1y", 12, reversed_sign_of="H-rates_front_end-01",
                                      author_informed=True, sign="positive", reparameterisation_statement="x"))
    assert r["refused"]
    # confirmatory reversed card on author-known data: refused (unseen status derived by code)
    r = closed_hypothesis_check(_card("cps_low_decile_weekly_earnings_growth_gap",
                                      "treasury_zero_excess_return_2y_over_1y", 12, reversed_sign_of="H-rates_front_end-01",
                                      author_informed=True, sign="negative", confirmatory_candidate=True,
                                      sample_end="2023-12-31", reparameterisation_statement="x"))
    assert r["refused"]


def test_reversed_sign_needs_normalised_opposite_sign():
    for sg in ("Positive", "zero", ""):
        r = closed_hypothesis_check(_card("cps_low_decile_weekly_earnings_growth_gap",
                                          "treasury_zero_excess_return_2y_over_1y", 12,
                                          reversed_sign_of="H-rates_front_end-01", author_informed=True, sign=sg,
                                          reparameterisation_statement="x"))
        assert r["refused"]


def test_reversed_sign_of_c2_refused():
    r = closed_hypothesis_check(_card("income_weighted_cpi_squeeze_q1_minus_q5", "treasury_zero_excess_return_2y_over_1y",
                                      12, reversed_sign_of="H-fiscal_inflation-02", author_informed=True,
                                      sign="negative", reparameterisation_statement="x"))
    assert r["refused"]


def test_spanning_refuses_target_derived_columns():
    import pytest
    idx = pd.date_range("1980-01-31", periods=50, freq="ME")
    core = pd.DataFrame({"lag_target": np.arange(50.0), "slope": np.ones(50)}, index=idx)
    with pytest.raises(ValueError):
        spanning(pd.Series(np.arange(50.0), index=idx), core)


def test_unrelated_card_passes_and_missing_fields_refused():
    assert not closed_hypothesis_check(_card("rent_over_pay_squeeze", "consumer_loan_charge_off_rate", 3))["refused"]
    assert closed_hypothesis_check({"round2": {}})["refused"]


def test_reversed_sign_needs_author_informed_label():
    c = _card("other", "other_target", 3, reversed_sign_of="H-rates_front_end-01")
    assert closed_hypothesis_check(c)["refused"]
    c["round2"]["author_informed"] = True
    assert not closed_hypothesis_check(c)["refused"]
    c["round2"]["confirmatory_candidate"] = True
    assert closed_hypothesis_check(c)["refused"]
    c["round2"]["sample_end"] = "1975-12-31"
    assert closed_hypothesis_check(c)["refused"]      # forward data only (ruling R0-1 addendum)


def test_closed_list_has_all_four_round1_trials():
    assert {c["run"] for c in load_closed()} == {"C1", "C2", "C1x_h15", "C2x_residual_core"}


def test_spanning_flags_spanned_predictor():
    rng = np.random.default_rng(0)
    idx = pd.date_range("1980-01-31", periods=400, freq="ME")
    B = pd.DataFrame(rng.standard_normal((400, 2)), index=idx, columns=["a", "b"])
    x = pd.Series(B["a"] * 2 + 0.3 * rng.standard_normal(400), index=idx)
    assert spanning(x, B[["a"]], B)["requires_residualised_predictor"]
    x2 = pd.Series(rng.standard_normal(400), index=idx)
    assert not spanning(x2, B[["a"]], B)["requires_residualised_predictor"]


def test_composition_flags_employed_only_cycle_measure():
    rng = np.random.default_rng(1)
    idx = pd.date_range("1980-01-31", periods=300, freq="ME")
    ur = pd.Series(np.cumsum(rng.standard_normal(300)) * 0.1 + 6, index=idx)
    x = ur.diff(12) * 2 + 0.1 * rng.standard_normal(300)
    lw = pd.Series(rng.standard_normal(300), index=idx)
    assert composition(x, lw, ur, employed_only=True)["mechanical_cycle_flag"]
    assert not composition(x, lw, ur, employed_only=False)["mechanical_cycle_flag"]


def test_regime_support_counts_episodes():
    idx = pd.date_range("2000-01-31", periods=120, freq="ME")
    reg = pd.Series(0, index=idx)
    reg.iloc[100:110] = 1
    out = regime_support(reg, 3)
    assert out["by_value"]["1"]["episodes"] == 1 and not out["interaction_allowed"]


def test_timing_requires_explanation_when_published_later():
    rows = [{"series": "x", "typical_release_lag_days": 40, "aggregate": "CPI", "aggregate_release_lag_days": 12,
             "advantage_explanation": ""}]
    assert not timing_check(rows)["pass"]
    rows[0]["advantage_explanation"] = "covers a population the aggregate omits"
    assert timing_check(rows)["pass"]


def test_round1_touched_windows_found():
    t = touched_target_windows()
    # the final C1 replication computed 12-month targets from 1985-01 decision dates with a one-year lagged target
    assert t["earliest_window_start"] <= "1984-01-31"
    assert not untouched_segment_ok("1988-12-31")["pass"]
    assert not untouched_segment_ok("2010-12-31")["pass"]
    assert untouched_segment_ok("1960-12-31")["pass"]
