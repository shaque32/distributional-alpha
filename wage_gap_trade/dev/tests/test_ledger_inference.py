import datetime as dt

import numpy as np
import pandas as pd
import pytest

from wgtdev import cal, config, inference as inf, ledger


def mk(n_events, entry_idx, preds, px=10.0, issuers=None, path=None, **kw):
    H = config.HOLD
    ev = pd.DataFrame({"event_id": [f"e{i}" for i in range(n_events)],
                       "issuer_id": issuers or [f"I{i:03d}" for i in range(n_events)],
                       "entry_idx": entry_idx, "exit_idx": [e + H - 1 for e in entry_idx],
                       "ref_px": px, "open_px": px, "half_spread": 0.001, "div_day": -1, "div_ps": 0.0,
                       "delist_day": -1, "dlret": np.nan, "delist_type": "performance", "missed_fill": False,
                       "pred_B": preds, "pred_C": preds})
    for k, v in kw.items():
        ev[k] = v
    closes = np.tile(np.full(H, px), (n_events, 1)) if path is None else np.array(path, float)
    return ev, closes


SD = cal.session_dates()
T0 = cal.idx_on_or_after(dt.date(2014, 1, 2))
ZERO = np.zeros(len(SD))


def test_single_position_arithmetic_and_reconciliation():
    path = [[10.0] * 19 + [11.0]]
    ev, cl = mk(1, [T0 + 1], [0.5], path=path)
    pos, day, it = ledger.run_ledger(ev, cl, SD, ZERO, "pred_C", T0, T0 + 30, label="C")
    f = ledger.Fees()
    sh = config.SLOT_USD / 10.0
    c_in = ledger.side_cost(config.SLOT_USD, sh, 0.001, f, False)
    c_out = ledger.side_cost(sh * 11, sh, 0.001, f, True)
    exp = sh * 11 - config.SLOT_USD - c_in - c_out
    assert pos.net_pnl.iloc[0] == pytest.approx(exp)
    assert day.pnl.sum() == pytest.approx(exp)
    assert bool(pos.nonexecutable_pre_fractional.iloc[0])


def test_threshold_blocks_trades_below_stressed_cost():
    ev, cl = mk(1, [T0 + 1], [0.05])        # 5% < 1.5 x (2*0.35/15.625 + spreads) ~ 7%
    pos, day, _ = ledger.run_ledger(ev, cl, SD, ZERO, "pred_C", T0, T0 + 30)
    assert len(pos) == 0


def test_rank_ties_by_issuer_and_slot_budget_limit():
    n = 20
    ev, cl = mk(n, [T0 + 1] * n, [0.5] * n, issuers=[f"I{i:03d}" for i in range(n)][::-1])
    pos, day, _ = ledger.run_ledger(ev, cl, SD, ZERO, "pred_C", T0, T0 + 30)
    # $15.625 x 16 = $250 leaves no room for costs: each position consumes notional + entry cost (incurred) +
    # exit-cost reserve, so the loss-cap budget admits floor(250 / per_position) positions
    f = ledger.Fees()
    sh = config.SLOT_USD / 10.0
    per = config.SLOT_USD + ledger.side_cost(config.SLOT_USD, sh, 0.001, f, False) \
        + ledger.side_cost(config.SLOT_USD, sh, 0.001, f, True)
    k = int(config.LOSS_CAP // per)
    assert k == 14
    assert len(pos) == k
    assert sorted(pos.issuer_id) == [f"I{i:03d}" for i in range(k)]
    assert day.n_open.max() == k


def test_one_position_per_issuer():
    ev, cl = mk(2, [T0 + 1, T0 + 2], [0.5, 0.6], issuers=["A", "A"])
    pos, _, _ = ledger.run_ledger(ev, cl, SD, ZERO, "pred_C", T0, T0 + 30)
    assert len(pos) == 1


def test_whole_share_not_executable_above_slot_price():
    ev, cl = mk(2, [T0 + 1, T0 + 1], [0.5, 0.5], px=20.0)
    pos, day, _ = ledger.run_ledger(ev, cl, SD, ZERO, "pred_C", T0, T0 + 30, mode="whole")
    assert len(pos) == 0 and day.skipped_nonexecutable.sum() == 2
    ev, cl = mk(1, [T0 + 1], [0.5], px=7.0)
    pos, _, _ = ledger.run_ledger(ev, cl, SD, ZERO, "pred_C", T0, T0 + 30, mode="whole")
    assert pos.shares.iloc[0] == 2


def test_delisting_missing_return_conservative_and_missed_fill():
    ev, cl = mk(2, [T0 + 1, T0 + 1], [0.5, 0.5], delist_day=[5, -1], missed_fill=[False, True])
    pos, _, _ = ledger.run_ledger(ev, cl, SD, ZERO, "pred_C", T0, T0 + 30)
    d = pos[pos.status == "delisted"].iloc[0]
    assert d.proceeds == 0.0
    assert (pos.status == "missed_fill").sum() == 1


def test_settlement_lag_and_interest():
    assert ledger.settle_lag(dt.date(2017, 9, 1)) == 3 and ledger.settle_lag(dt.date(2017, 9, 5)) == 2
    rate = np.full(len(SD), 0.0001)
    ev, cl = mk(1, [T0 + 1], [0.5])
    pos, day, it = ledger.run_ledger(ev, cl, SD, rate, "pred_C", T0, T0 + 30)
    # cash leaves only at settlement, so interest on day T0+1..T0+3 still accrues on the full balance
    assert day.interest.iloc[1] == pytest.approx(day.interest.iloc[0] * (1 + 0.0001), rel=1e-6)
    assert day.pnl.sum() == pytest.approx(pos.net_pnl.sum() + it)


def test_loss_cap_halts_trading():
    n = 40
    path = [[10.0] * 19 + [0.5]] * n
    ent = [T0 + 1 + 21 * (i // 15) for i in range(n)]
    ev, cl = mk(n, ent, [0.5] * n, path=path)
    pos, _, _ = ledger.run_ledger(ev, cl, SD, ZERO, "pred_C", T0, T0 + 120)
    assert -pos.net_pnl.sum() <= config.LOSS_CAP + 1e-9
    assert len(pos) < n


def test_identical_forecasts_give_zero_increment():
    rng = np.random.default_rng(0)
    n = 60
    ev, cl = mk(n, list(T0 + 1 + rng.integers(0, 80, n)), list(rng.uniform(0.1, 0.5, n)),
                path=10 * np.exp(np.cumsum(rng.normal(0, 0.02, (n, 20)), 1)))
    pB, dB, iB = ledger.run_ledger(ev, cl, SD, ZERO, "pred_B", T0, T0 + 120, label="B")
    pC, dC, iC = ledger.run_ledger(ev, cl, SD, ZERO, "pred_C", T0, T0 + 120, label="C")
    r = ledger.reconcile(pB, pC, dB, dC, iB, iC)
    assert r["identical_holdings"] and r["total_C_minus_B_usd"] == 0 and r["changed_decisions"] == 0


def test_reconciliation_exact_with_changed_decisions():
    rng = np.random.default_rng(1)
    n = 80
    ev, cl = mk(n, list(T0 + 1 + rng.integers(0, 80, n)), list(rng.uniform(0.1, 0.5, n)),
                path=10 * np.exp(np.cumsum(rng.normal(0, 0.03, (n, 20)), 1)))
    ev["pred_C"] = rng.uniform(-0.2, 0.5, n)
    rate = np.full(len(SD), 0.00005)
    pB, dB, iB = ledger.run_ledger(ev, cl, SD, rate, "pred_B", T0, T0 + 120, label="B")
    pC, dC, iC = ledger.run_ledger(ev, cl, SD, rate, "pred_C", T0, T0 + 120, label="C")
    r = ledger.reconcile(pB, pC, dB, dC, iB, iC)
    assert r["changed_decisions"] > 0
    assert abs(r["reconciliation_residual_usd"]) < 1e-8


def test_thresholds():
    assert inf.threshold(1) == 2.00 and inf.threshold(2) == 2.33 and inf.threshold(5) == 2.33
    assert inf.threshold(6) == 2.58 and inf.threshold(10) == 2.58
    with pytest.raises(ValueError):
        inf.threshold(11)


def test_block_bootstrap_iid_and_power():
    rng = np.random.default_rng(0)
    x = rng.normal(0, 1, 4000)
    se = inf.mbb_se(x, block=1, n_boot=4000)
    assert se == pytest.approx(1 / np.sqrt(4000), rel=0.1)
    # positive autocorrelation -> block SE larger than iid SE
    y = np.convolve(rng.normal(0, 1, 4100), np.ones(20), "valid")[:4000]
    assert inf.mbb_se(y, 40) > 2 * inf.mbb_se(y, 1)
    p = inf.power(0.1, 2.0)
    assert p["mean_daily_to_cross"] == pytest.approx(0.2)
    assert p["mean_daily_80pct_power"] == pytest.approx(0.1 * (2.0 + 0.8416212), rel=1e-6)


def test_cluster_t_one_cluster_per_unit_matches_iid():
    rng = np.random.default_rng(2)
    v = rng.normal(0.1, 1, 500)
    r = inf.cluster_t(v, np.arange(500))
    iid = v.sum() / np.sqrt(500 / 499 * ((v - v.mean()) ** 2).sum())
    assert r["t"] == pytest.approx(iid)


def test_forecast_comparison_detects_better_model():
    rng = np.random.default_rng(3)
    n = 3000
    y = rng.normal(0, 1, n)
    d0 = dt.date(2014, 1, 1)
    df = pd.DataFrame({"y": y, "pred_B": rng.normal(0, 0.1, n), "pred_C": 0.5 * y + rng.normal(0, 0.5, n),
                       "entry_date": [d0 + dt.timedelta(days=int(i)) for i in rng.integers(0, 700, n)]})
    r = inf.forecast_comparison(df)
    assert r["dmse_B_minus_C"] > 0 and r["t_dmse_cluster_month"] > 2 and r["dic_mean"] > 0.3
