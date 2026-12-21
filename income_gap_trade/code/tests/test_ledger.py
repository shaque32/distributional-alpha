import datetime as dt
import numpy as np
import pandas as pd
import pytest
from tradecal import TradingCalendar
from guard import Seal, LabelStore
from ledger import LedgerParams, simulate, check_combined_cap, common_range
from attribution import attribute

D = dt.date
CAL = TradingCalendar([d.date() for d in pd.bdate_range("2023-01-02", "2024-12-31")])


def world(specs, rt=0.0):
    """specs: list of (event_id, entry_date, exit_close, buy, pred_net, cik). entry_open = 100 always."""
    sig, lab = [], []
    for eid, en, xc, buy, pn, cik in specs:
        ex = CAL.offset(en, 20)
        sig.append(dict(event_id=eid, cik=cik, t_public=pd.Timestamp(en) - pd.Timedelta(days=3), entry_date=en, exit_date=ex,
                        rt_cost=rt, buy=buy, pred_net=pn, have_forecast=True))
        lab.append(dict(event_id=eid, entry_open=100.0, exit_close=xc, dividend=0.0))
    sig = pd.DataFrame(sig)
    seal = Seal(D(2100, 1, 1), [], {e: "dev" for e in sig.event_id})
    return sig, LabelStore.from_synthetic(pd.DataFrame(lab), seal)


def test_ten_concurrent_opportunities_never_exceed_budget_worst_case_zero():
    en = D(2023, 3, 1)
    specs = [(f"e{i}", en, 0.0, True, 0.05 - i * 0.001, 100 + i) for i in range(10)]   # all go to zero
    sig, store = world(specs, rt=0.003)
    p = LedgerParams(max_position=100.0)
    r = simulate(sig, store, CAL, p)
    assert (r.daily.exposure + r.daily.losses_ytd).max() <= 250.0 + 1e-7
    assert r.final_equity >= 3500.0 - 250.0 - 1e-7          # worst case fits the budget
    assert r.max_exposure_plus_losses <= 250.0 + 1e-7
    st = r.decisions.set_index("event_id").status
    assert (st == "filled").sum() >= 1 and (st == "unfilled_budget").sum() >= 1
    # ranking: highest predicted net filled first
    assert st["e0"] == "filled" and st["e9"] == "unfilled_budget"


def test_losses_reduce_remaining_budget_within_year_and_reset_next_year():
    first = D(2023, 3, 1)
    specs = [("a", first, 0.0, True, .05, 1)]                       # loses everything (~250 budget used)
    later = CAL.offset(first, 30)                                   # after a exits, same year
    specs += [("b", later, 150.0, True, .05, 2)]
    nxt = D(2024, 2, 1)
    specs += [("c", nxt, 150.0, True, .05, 3)]
    sig, store = world(specs)
    r = simulate(sig, store, CAL, LedgerParams(max_position=250.0))
    tr = r.trades.set_index("event_id")
    assert tr.loc["a", "notional"] == pytest.approx(250.0)
    assert "b" not in tr.index and r.decisions.set_index("event_id").status["b"] == "unfilled_budget"   # budget exhausted by realized loss
    assert "c" in tr.index                                          # fresh annual budget
    assert (r.daily.exposure + r.daily.losses_ytd).max() <= 250.0 + 1e-7


def test_tie_break_t_public_then_cik():
    en = D(2023, 3, 1)
    specs = [("z", en, 100.0, True, .02, 30), ("y", en, 100.0, True, .02, 20), ("x", en, 100.0, True, .02, 10)]
    sig, store = world(specs)
    sig.loc[sig.event_id == "z", "t_public"] = pd.Timestamp(en) - pd.Timedelta(days=5)  # earliest
    sig.loc[sig.event_id == "y", "t_public"] = pd.Timestamp(en) - pd.Timedelta(days=2)
    sig.loc[sig.event_id == "x", "t_public"] = pd.Timestamp(en) - pd.Timedelta(days=2)  # ties y on time -> cik 10 < 20
    r = simulate(sig, store, CAL, LedgerParams(max_position=100.0))
    rk = r.trades.set_index("event_id")["rank"]
    assert rk["z"] == 1 and rk["x"] == 2 and rk["y"] == 3


def test_cash_settlement_t_plus_2():
    e1 = D(2023, 3, 1); x1 = CAL.offset(e1, 20)
    e2 = CAL.offset(x1, 1)   # day after exit: proceeds not yet settled
    e3 = CAL.offset(x1, 2)   # settled
    specs = [("a", e1, 100.0, True, .05, 1), ("b", e2, 100.0, True, .05, 2), ("c", e3, 100.0, True, .05, 3)]
    sig, store = world(specs)
    p = LedgerParams(initial_cash=100.0, annual_budget=1000.0, max_position=100.0)
    r = simulate(sig, store, CAL, p)
    st = r.decisions.set_index("event_id").status
    assert st["a"] == "filled" and st["b"] == "unfilled_cash" and st["c"] == "filled"
    assert r.trades.set_index("event_id").loc["a", "settle_date"] == e3
    assert r.final_equity == pytest.approx(100.0)
    p0 = LedgerParams(initial_cash=100.0, annual_budget=1000.0, max_position=100.0, settle_lag=0)
    st0 = simulate(sig, store, CAL, p0).decisions.set_index("event_id").status
    assert st0["b"] == "filled"


def test_whole_shares_and_missed_fill_deterministic():
    en = D(2023, 3, 1)
    specs = [(f"e{i}", en + pd.Timedelta(days=0), 110.0, True, .05, i) for i in range(1)]
    sig, store = world(specs)
    r = simulate(sig, store, CAL, LedgerParams(fractional=False, max_position=250.0, annual_budget=1000.0))
    # price 100, cap 250 -> floor(2.5)=2 whole shares
    assert r.trades.shares.iloc[0] == 2 and r.trades.notional.iloc[0] == pytest.approx(200.0)
    sigm, storem = world([(f"m{i}", CAL.offset(en, i), 100.0, True, .05, i) for i in range(30)])
    pm = LedgerParams(missed_fill_prob=0.5, seed=7, annual_budget=1e6, combined_annual_budget=1e6)
    s1 = simulate(sigm, storem, CAL, pm).decisions.set_index("event_id").status
    s2 = simulate(sigm, storem, CAL, pm).decisions.set_index("event_id").status
    assert s1.equals(s2) and 5 < (s1 == "missed_fill").sum() < 25


def random_world(seed):
    rng = np.random.default_rng(seed)
    specs_B, specs_C = [], []
    days = CAL.days[10:200]
    sig_rows, lab = [], []
    for i in range(80):
        en = days[int(rng.integers(0, len(days)))]
        ex = CAL.offset(en, 20)
        px = 100 * np.exp(rng.normal(0, .3)); xc = px * (1 + rng.normal(0, .08))
        div = float(rng.choice([0.0, 0.5]))
        pn = float(rng.normal(0.01, .02))
        bB = bool(rng.random() < .4); bC = bool(rng.random() < .5)
        sig_rows.append(dict(event_id=f"r{i}", cik=i, t_public=pd.Timestamp(en) - pd.Timedelta(days=2), entry_date=en, exit_date=ex,
                             rt_cost=0.003, buy_B=bB, buy_C=bC, pred_net_B=pn, pred_net_C=pn + float(rng.normal(0, .01)),
                             have_forecast=True))
        lab.append(dict(event_id=f"r{i}", entry_open=px, exit_close=xc, dividend=div))
    sig = pd.DataFrame(sig_rows)
    seal = Seal(D(2100, 1, 1), [], {e: "dev" for e in sig.event_id})
    return sig, LabelStore.from_synthetic(pd.DataFrame(lab), seal)


@pytest.mark.parametrize("seed,frac,rate,miss", [(1, True, 0.0, 0.0), (2, False, 0.03, 0.2), (3, True, 0.05, 0.0)])
def test_attribution_reconciles_exactly(seed, frac, rate, miss):
    sig, store = random_world(seed)
    p = LedgerParams(fractional=frac, cash_rate_annual=rate, missed_fill_prob=miss, seed=seed, max_position=150.0,
                     annual_budget=400.0, combined_annual_budget=800.0)
    rng = common_range((sig, "buy_B"), (sig, "buy_C"))
    B = simulate(sig, store, CAL, p, "B", "buy_B", "pred_net_B", rng)
    C = simulate(sig, store, CAL, p, "C", "buy_C", "pred_net_C", rng)
    a = attribute(B, C, sig, tol=1e-9)
    assert a["reconciled_sum"] == pytest.approx(C.final_equity - B.final_equity, abs=1e-9)
    assert B.final_equity == pytest.approx(p.initial_cash + B.trades.pnl.sum() + B.interest, abs=1e-9)
    assert a["trades_added"] + a["trades_removed"] + len(set(B.trades.event_id) & set(C.trades.event_id)) >= 1
    assert a["signal_decisions_differ"] == int((sig.buy_B != sig.buy_C).sum())
    assert a["incremental_turnover"] == pytest.approx(a["turnover_C"] - a["turnover_B"])
    assert check_combined_cap(B, C, 800.0)


def test_pipeline_attribution_and_caps(world_planted):
    prep, store, out = world_planted
    a = out["attribution"]
    assert a["reconciled_sum"] == pytest.approx(a["net_dollar_diff"], abs=1e-8)
    assert out["combined_cap_ok"]
    for r in out["ledgers"].values():
        assert r.max_exposure_plus_losses <= 250.0 + 1e-7
        years = r.daily["year"].nunique()
        assert r.final_equity >= 3500.0 - 250.0 * years - 1e-6   # worst case: the full budget lost in every calendar year
