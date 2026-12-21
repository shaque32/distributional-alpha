import datetime as dt, json, os
import numpy as np, pandas as pd, pytest
import tradecal, guard, ledger, model
from wage_panel import finalize, add_gap, eligible_vintage, RELEASE
from events import build_event, first_full_session_after

def toy_panel(d_by_year, naics="722500"):
    rows = []
    for v, (p10, p50) in d_by_year.items():
        rows.append(dict(VINTAGE=v, NAICS=naics, NAICS_TITLE="x", TOT_EMP="1", H_PCT10=str(p10), H_MEDIAN=str(p50), SRC_FILE="f"))
    return finalize(pd.DataFrame(rows))

# --- calendar
def test_known_holidays():
    assert not tradecal.is_session(dt.date(2019, 4, 19))   # Good Friday 2019
    assert not tradecal.is_session(dt.date(2019, 5, 27))   # Memorial Day
    assert not tradecal.is_session(dt.date(2018, 12, 5))   # day of mourning
    assert not tradecal.is_session(dt.date(2022, 6, 20))   # Juneteenth observed
    assert tradecal.is_session(dt.date(2019, 6, 19))       # not a holiday before 2022
    assert tradecal.is_session(dt.date(2021, 12, 31))      # Sat New Year not observed on Fri

def test_hand_counted_exits():
    assert tradecal.nth_session_from(dt.date(2019, 5, 23), 20) == dt.date(2019, 6, 20)
    assert tradecal.nth_session_from(dt.date(2021, 8, 19), 20) == dt.date(2021, 9, 16)
    assert tradecal.nth_session_from(dt.date(2021, 7, 30), 20) == dt.date(2021, 8, 26)

def test_calendar_sealed():
    with pytest.raises(PermissionError):
        tradecal.is_session(dt.date(2024, 1, 2))

def test_full_session_rule():
    assert first_full_session_after(dt.datetime(2021, 8, 18, 6, 49)) == dt.date(2021, 8, 18)
    assert first_full_session_after(dt.datetime(2021, 8, 18, 9, 31)) == dt.date(2021, 8, 19)
    assert first_full_session_after(dt.datetime(2021, 7, 28, 16, 11)) == dt.date(2021, 7, 29)

# --- wage panel identities
def test_D_and_G_identity():
    p = toy_panel({2017: (8.27, 10.25), 2018: (8.37, 10.86), 2019: (8.47, 11.42), 2020: (8.57, 12.01)})
    p = add_gap(p, "strict")
    d = np.log(np.array([10.25/8.27, 10.86/8.37, 11.42/8.47, 12.01/8.57]))
    assert p.set_index("VINTAGE").G[2020] == pytest.approx(d[3] - d[:3].mean())
    assert p.set_index("VINTAGE").G[[2017, 2018, 2019]].isna().all()

def test_strict_regime_blocks_cross_break():
    p = add_gap(toy_panel({2014: (8, 9), 2015: (8, 9.1), 2016: (8, 9.2), 2017: (8, 9.3)}), "strict")
    assert p.G.isna().all()

def test_suppressed_cell_not_imputed():
    p = toy_panel({2015: ("*", 9.0)})
    assert np.isnan(p.D.iloc[0])

def test_eligibility_waits_for_release():
    p = toy_panel({2018: (8.37, 10.86), 2019: (8.47, 11.42)})
    assert int(eligible_vintage(p, "722500", "2020-03-31 09:59").VINTAGE) == 2018
    assert int(eligible_vintage(p, "722500", "2020-03-31 10:01").VINTAGE) == 2019
    with pytest.raises(PermissionError):
        eligible_vintage(p, "722500", "2024-01-02")

def test_no_release_on_or_after_boundary():
    assert all(pd.Timestamp(v) < pd.Timestamp("2024-01-01") for v in RELEASE.values())

def test_event_signal_definition():
    p = add_gap(toy_panel({2017: (8, 10), 2018: (8, 10.5), 2019: (8, 11), 2020: (8, 12)}), "strict").rename(columns={"G": "G_STRICT"})
    r = build_event(dict(issuer="x", naics="722500", accepted_et="2021-08-18 06:49", oi_cur=110, oi_prev=100, rev_prev=1000), p)
    assert r["S"] == pytest.approx(0.01) and r["status"] == "qualifies" and r["vintage"] == 2020
    r2 = build_event(dict(issuer="y", naics="722500", accepted_et="2021-08-18 06:49", oi_cur=1, oi_prev=0, rev_prev=0), p)
    assert r2["status"] == "excluded"

# --- guard
def test_guard_blocks_without_authorization(tmp_path):
    spec = tmp_path / "spec.md"; spec.write_text("frozen")
    f = tmp_path / "r.csv"; f.write_text("date,ret\n2017-01-03,0.01\n")
    with pytest.raises(PermissionError):
        guard.load_returns(f, tmp_path / "missing.json", spec, "2016-03-30")

def test_guard_blocks_sealed_and_holdout_even_if_authorized(tmp_path):
    spec = tmp_path / "spec.md"; spec.write_text("frozen")
    auth = tmp_path / "a.json"; auth.write_text(json.dumps({"study": "wage_gap_drift_v1", "spec_sha256": guard.spec_hash(spec)}))
    f = tmp_path / "r.csv"; f.write_text("date,ret\n2024-01-03,0.01\n")
    with pytest.raises(PermissionError): guard.load_returns(f, auth, spec, "2016-03-30")
    f.write_text("date,ret\n2023-06-01,0.01\n")
    with pytest.raises(PermissionError): guard.load_returns(f, auth, spec, "2016-03-30")

def test_guard_hash_mismatch(tmp_path):
    spec = tmp_path / "spec.md"; spec.write_text("frozen")
    auth = tmp_path / "a.json"; auth.write_text(json.dumps({"study": "wage_gap_drift_v1", "spec_sha256": "0" * 64}))
    assert not guard.authorized(auth, spec)

# --- ledger
def test_loss_cap_limits_open_notional():
    L = ledger.Ledger("C"); loss = {}
    opened = sum(L.try_open(f"k{i}", "2017-01-03", 15.625, 0.02, 0.001, loss) for i in range(20))
    assert opened == 15 and L.at_risk() <= ledger.STRAT_CAP

def test_cost_hurdle():
    L = ledger.Ledger("B")
    assert not L.try_open("k", "2017-01-03", 15.0, 0.0015, 0.001, {})

def test_cash_reconciles():
    L = ledger.Ledger("B"); loss = {}
    L.try_open("k", "2017-01-03", 15.0, 0.02, 0.001, loss)
    pnl = L.close("k", "2017-02-01", -0.10, loss)
    assert L.cash == pytest.approx(ledger.CASH0 / 2 + pnl)
    assert loss["2017"] == pytest.approx(-pnl)

def test_rank_ties_by_issuer():
    assert ledger.rank_candidates([("B", 0.01), ("A", 0.01), ("C", 0.02)]) == [("C", 0.02), ("A", 0.01), ("B", 0.01)]

# --- model, synthetic only
def synth(n=600, seed=0, beta_sxg=0.0):
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({"S": rng.normal(0, .02, n), "W": rng.normal(2.6, .3, n), "G": rng.normal(0, .03, n),
                      "industry": rng.integers(0, 5, n), "labor_intensity": rng.random(n), "log_size": rng.normal(8, 1, n),
                      "momentum": rng.normal(0, .1, n), "first_reaction": rng.normal(0, .03, n)})
    d["signal_frozen_close"] = pd.date_range("2016-04-01", periods=n, freq="D")
    d["exit_close"] = d.signal_frozen_close + pd.Timedelta(days=28)
    d["excess_ret"] = 0.5 * d.S + beta_sxg * d.S * d.G + rng.normal(0, .05, n)
    return d

def test_identical_inputs_give_identical_forecasts_when_G_zero():
    d = synth(); d["G"] = 0.0
    b, c = model.expanding_forecasts(d, "B"), model.expanding_forecasts(d, "C")
    m = ~np.isnan(b)
    assert np.allclose(b[m], c[m])

def test_no_lookahead_training():
    d = synth(); p1 = model.expanding_forecasts(d, "B")
    d2 = d.copy(); d2.loc[d2.index[-1], "excess_ret"] = 99.0
    p2 = model.expanding_forecasts(d2, "B")
    assert np.allclose(p1[~np.isnan(p1)], p2[~np.isnan(p2)])

def test_residual_share_bounds():
    d = synth(); s = model.residual_sxg_share(d)
    assert 0 < s <= 1
