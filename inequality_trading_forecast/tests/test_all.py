"""All fixtures named synthetic_* are SYNTHETIC test data, never written to out/ or presented as data."""
import datetime as dt
import numpy as np
import pytest
import asof, models, ledger, scorecard, analytic, guard, timeline_check
from ledger import trade_cost, run_ledger

D = dt.date


def synthetic_calendar(n=400, start=D(2020, 1, 1)):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5: out.append(d)
        d += dt.timedelta(days=1)
    return out


def synthetic_trade(i, cal, entry_idx, hold, p0, p1, div=0.0):
    return {"id": i, "entry_date": cal[entry_idx], "exit_date": cal[entry_idx + hold],
            "entry_price": p0, "exit_price": p1, "trade": True, "div_per_share": div}


# ---------- timestamp ordering ----------
def test_release_on_or_after_decision_never_used():
    dd = D(2020, 3, 10)
    rels = [{"release_date": D(2020, 3, 5), "release_time_et": None, "U": 1.0, "D": 0.0},
            {"release_date": D(2020, 3, 10), "release_time_et": None, "U": 2.0, "D": 0.0},
            {"release_date": D(2020, 3, 11), "release_time_et": "11:00", "U": 3.0, "D": 0.0}]
    r, s = asof.latest_release(rels, dd)
    assert r["U"] == 1.0 and s == "ok"


def test_same_day_release_needs_documented_time_before_1530():
    dd = D(2020, 3, 10)
    mk = lambda t: [{"release_date": dd, "release_time_et": t, "U": 9.0, "D": 0.0}]
    assert asof.latest_release(mk("11:00"), dd)[0]["U"] == 9.0
    assert asof.latest_release(mk("15:30"), dd)[0] is None
    assert asof.latest_release(mk("16:00"), dd)[0] is None
    assert asof.latest_release(mk(None), dd)[0] is None


def test_decision_is_two_trading_days_before_announcement():
    cal = synthetic_calendar(30)
    assert asof.decision_date(cal, cal[10]) == cal[8]


def test_duplicate_event_detection():
    with pytest.raises(ValueError):
        asof.check_duplicate_events([{"announcement_day": D(2020, 3, 5)}, {"announcement_day": "2020-03-05"}])


def test_stale_data_age_limit():
    dd = D(2020, 6, 1)
    ok = [{"release_date": dd - dt.timedelta(days=45), "U": 1.0}]
    old = [{"release_date": dd - dt.timedelta(days=46), "U": 1.0}]
    assert asof.latest_release(ok, dd)[1] == "ok"
    assert asof.latest_release(old, dd) == (None, "stale")


def test_join_events_deltas_and_drop():
    cal = synthetic_calendar(300)
    rels = [{"release_date": cal[5], "release_time_et": None, "U": 10.0, "D": 5.0},
            {"release_date": cal[70], "release_time_et": None, "U": 12.0, "D": 4.0}]
    evs = [{"announcement_day": cal[20]}, {"announcement_day": cal[80]}, {"announcement_day": cal[250]}]
    rows = asof.join_events(evs, rels, cal)
    assert rows[0]["drop"] and rows[0]["dU"] is None            # no previous decision
    assert rows[1]["dU"] == 2.0 and rows[1]["dD"] == -1.0 and not rows[1]["drop"]
    assert rows[2]["status"] == "stale" and rows[2]["drop"]


# ---------- models / leakage ----------
def test_ridge_matches_closed_form_and_unpenalised_intercept():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(40, 3)); y = 5 + X @ [1, 0, -1] + rng.normal(size=40) * .01
    m = models.fit_ridge(X, y, 0.1)
    assert m["intercept"] == pytest.approx(y.mean())
    assert models.predict(m, X).mean() == pytest.approx(y.mean())
    assert np.all(np.isfinite(m["beta"]))


def test_loo_lambda_in_grid():
    rng = np.random.default_rng(2); X = rng.normal(size=(30, 4)); y = rng.normal(size=30)
    assert models.loo_cv_lambda(X, y) in models.LAMBDA_GRID


def test_expanding_window_no_label_leakage_and_min_train():
    rng = np.random.default_rng(3); n = 30
    X = rng.normal(size=(n, 6)); y = rng.normal(size=n)
    decision = np.arange(n) * 10.0; exit_ = decision + 2.0 + 100  # label exit is 102 after decision day of same event
    f, info = models.expanding_forecasts(X, y, exit_, decision, "C")
    for k, inf in enumerate(info):
        for j in inf["train_idx"]:
            assert exit_[j] < decision[k]
        if inf["n_train"] < 12: assert np.isnan(f[k])
    assert any(not np.isnan(v) for v in f)


def test_forecast_unchanged_when_future_labels_altered():
    rng = np.random.default_rng(4); n = 30
    X = rng.normal(size=(n, 6)); y = rng.normal(size=n)
    dec = np.arange(n) * 10.0; ex = dec + 2.0
    f1, _ = models.expanding_forecasts(X, y, ex, dec, "B")
    k = 20; y2 = y.copy(); y2[k:] += 100.0   # labels with exit >= decision k
    f2, _ = models.expanding_forecasts(X, y2, ex, dec, "B")
    assert f1[k] == pytest.approx(f2[k])


def test_sign_restriction_positive_beta_set_to_zero():
    rng = np.random.default_rng(5); n = 60
    X = rng.normal(size=(n, 3)); y = 0.5 * X[:, 0] + 2.0 * X[:, 2] + rng.normal(size=n) * .1  # D col positive
    c = models.fit_model_c(X, y, -1)
    assert c["restricted"] and c["beta_D"] == 0.0 and c["beta_D_unrestricted"] > 0
    # restricted prediction ignores column D entirely
    X2 = X.copy(); X2[:, 2] += 50
    assert np.allclose(models.predict_c(c, X), models.predict_c(c, X2))


def test_sign_restriction_negative_beta_kept():
    rng = np.random.default_rng(6); n = 60
    X = rng.normal(size=(n, 3)); y = 0.5 * X[:, 0] - 2.0 * X[:, 2] + rng.normal(size=n) * .1
    c = models.fit_model_c(X, y, -1)
    assert not c["restricted"] and c["beta_D"] < 0 and c["beta_D"] == c["beta_D_unrestricted"]


# ---------- costs ----------
def test_cost_arithmetic_hand_example():
    # notional 250, 2.5 sh, sale 275: 2*.0005*250=.25 ; sec31 275*20.6e-6=.005665 ; taf 2.5*.000166=.000415
    assert trade_cost(250, 2.5, 275, 0.0005) == pytest.approx(1.5 * 0.25608, abs=1e-12)


def test_taf_cap():
    c = trade_cost(0, 1e6, 0, 0.0)   # 1e6 sh * 0.000166 = 166 -> capped at 8.30
    assert c == pytest.approx(1.5 * 8.30)


def test_hurdle_fraction_matches_cost_fraction():
    h = analytic.hurdle_fraction(250.0, 100.0)
    assert h == pytest.approx(1.5 * ledger.expected_cost_fraction(250.0, 100.0, 0.0005))


# ---------- cash constraints, caps, settlement ----------
def test_full_loss_of_250_position_exhausts_strategy():
    cal = synthetic_calendar(60)
    evs = [synthetic_trade("e1", cal, 2, 2, 100.0, 0.0), synthetic_trade("e2", cal, 20, 2, 100.0, 120.0)]
    r = run_ledger(evs, cal[0], cal[50], cal)
    t1 = r["trades"][0]
    assert t1["notional"] == pytest.approx(250.0)
    assert r["strategy_budget_left"] <= 0
    assert any(x.get("skipped") for x in r["records"])   # second trade has no budget
    assert len(r["trades"]) == 1


def test_position_never_exceeds_remaining_budgets():
    cal = synthetic_calendar(300)
    evs = [synthetic_trade(i, cal, 2 + 30 * i, 2, 100.0, 97.0) for i in range(8)]
    r = run_ledger(evs, cal[0], cal[290], cal)
    for t in r["trades"]:
        assert t["notional"] <= t["budget_at_entry"] + 1e-9
        assert t["notional"] <= 250.0 + 1e-9


def test_annual_cap_binds_below_strategy_cap():
    cal = synthetic_calendar(300)
    evs = [synthetic_trade(0, cal, 2, 2, 100.0, 97.0)]
    r = run_ledger(evs, cal[0], cal[50], cal, annual_used_other={cal[4].year: 450.0})
    assert r["trades"][0]["notional"] == pytest.approx(50.0)


def test_cash_constraint_small_account():
    cal = synthetic_calendar(60)
    evs = [synthetic_trade(0, cal, 2, 2, 100.0, 101.0)]
    r = run_ledger(evs, cal[0], cal[40], cal, initial=100.0)
    assert r["trades"][0]["notional"] == pytest.approx(100.0)


def test_settlement_lag_blocks_reuse():
    cal = synthetic_calendar(60)
    # trade 1 exits on cal[4]; with initial 100, all cash is tied up. Settles cal[6].
    e1 = synthetic_trade("a", cal, 2, 2, 100.0, 101.0)
    e2 = synthetic_trade("b", cal, 5, 2, 100.0, 101.0)   # entry cal[5] < settle cal[6]: no settled cash
    e3 = synthetic_trade("c", cal, 8, 2, 100.0, 101.0)   # after settlement: allowed
    r = run_ledger([e1, e2, e3], cal[0], cal[40], cal, initial=100.0)
    ids = [t["id"] for t in r["trades"]]
    assert ids == ["a", "c"]
    assert r["trades"][0]["settle_date"] == cal[6]


def test_whole_share_rounding_and_dividend_and_interest():
    cal = synthetic_calendar(60)
    e = synthetic_trade("x", cal, 2, 2, 100.0, 110.0, div=1.0)
    r = run_ledger([e], cal[0], cal[30], cal, whole_shares=True, daily_rate=lambda d: 0.0001)
    t = r["trades"][0]
    assert t["shares"] == 2 and t["notional"] == 200.0 and t["div"] == 2.0
    assert r["interest"] > 0
    assert r["final_cash"] == pytest.approx(3500 + r["interest"] + t["net"])


# ---------- scorecard ----------
def synthetic_events(cal, n=10):
    rng = np.random.default_rng(7)
    return [synthetic_trade(i, cal, 2 + 25 * i, 2, 100.0, 100.0 * (1 + rng.normal(0, .05))) for i in range(n)]


def test_attribution_reconciles_to_ledger_totals():
    cal = synthetic_calendar(400); evs = synthetic_events(cal)
    sb = np.array([1, 1, 0, 1, 0, 0, 1, 1, 0, 1], bool)
    sc = np.array([1, 0, 1, 1, 0, 1, 0, 1, 1, 0], bool)
    kw = dict(start_date=cal[0], end_date=cal[390], calendar=cal, daily_rate=lambda d: 0.00005)
    rb = scorecard._run(evs, sb, **kw); rc = scorecard._run(evs, sc, **kw)
    a = scorecard.attribution(rb, rc)
    assert abs(a["residual"]) < 1e-9
    assert a["ledger_diff"] == pytest.approx(rc["final_cash"] - rb["final_cash"])


def test_attribution_with_sizing_change():
    cal = synthetic_calendar(400); evs = synthetic_events(cal, 6)
    # B's first trade is a loss -> its budget shrinks; C skips it -> later sizing differs
    evs[0]["exit_price"] = 50.0
    sb = np.ones(6, bool); sc = np.array([0, 1, 1, 1, 1, 1], bool)
    kw = dict(start_date=cal[0], end_date=cal[390], calendar=cal)
    a = scorecard.attribution(scorecard._run(evs, sb, **kw), scorecard._run(evs, sc, **kw))
    assert abs(a["residual"]) < 1e-9 and a["trades_avoided"] > 0


def test_scorecard_full_on_synthetic():
    cal = synthetic_calendar(400); evs = synthetic_events(cal)
    sb = np.array([1, 1, 0, 1, 0, 0, 1, 1, 0, 1], bool)
    sc = np.array([1, 0, 1, 1, 0, 1, 0, 1, 1, 0], bool)
    s = scorecard.scorecard(evs, sb, sc, cal, cal[0], cal[390], spy=(100.0, 110.0), n_sims=50)
    assert abs(s["attribution"]["residual"]) < 1e-9
    assert len(s["C_minus_B_series"]) == 10 and "placebo" in s
    assert s["placebo"]["exposure_fraction"] == 0.6
    assert s["A_cash"]["n_trades"] == 0


def test_newey_west_lag1_formula():
    x = np.array([1., 2., 3., 4., 2., 1.]); n = 6; xc = x - x.mean()
    g0 = xc @ xc / n; g1 = xc[1:] @ xc[:-1] / n
    assert scorecard.newey_west_t(x) == pytest.approx(x.mean() / np.sqrt((g0 + g1) / n))


# ---------- analytic ----------
def test_flip_value_and_breakeven():
    v, rule = analytic.flip_value(0.001, 0.0005, -0.0001)
    assert v == pytest.approx(-5.0) and "dD < dD*" in rule
    bp, usd = analytic.breakeven_edge(250.0)
    assert usd == pytest.approx(bp / 1e4 * 250.0)
    assert 15.0 < bp < 15.7
    assert analytic.power_table()[1:] == (29, 12)


# ---------- guard ----------
def test_guard_refuses_without_permission(tmp_path):
    with pytest.raises(guard.ScoringRefused):
        guard.require_permission(str(tmp_path))
    assert "UNSCORED: no documented permission and no D vintage" == guard.UNSCORED_MSG


def test_guard_refuses_permission_without_inputs(tmp_path):
    (tmp_path / "permissions").mkdir(); (tmp_path / "permissions" / "DEV_PERMISSION.txt").write_text("synthetic_permission")
    with pytest.raises(guard.ScoringRefused):
        guard.require_permission(str(tmp_path))


def test_real_project_has_no_permission_file():
    assert guard.scoring_status()   # non-empty -> run.py will not score


# ---------- real timeline ----------
def test_real_timeline_dg_q3_fy2019():
    out = timeline_check.run_check()
    assert out["decision_day"] == D(2019, 12, 3)
    assert out["selected_release"] == D(2019, 11, 5) and out["selected_U"] == 11.6
    assert out["previous_release"] == D(2019, 10, 15)
    assert out["D"] is None and out["prices"] is None
    assert D(2019, 11, 28) not in timeline_check.NYSE_2019_NOV_DEC
    rel, st = asof.latest_release(timeline_check.RELEASES, out["decision_day"])
    assert rel["release_date"] != D(2019, 12, 9)
