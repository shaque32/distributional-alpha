"""Cash ledger with hard loss cap, T+2 settlement, ranking of competing opportunities (spec 9)."""
from __future__ import annotations
import hashlib, math
from dataclasses import dataclass, field
import datetime as dt
import pandas as pd
import params
from tradecal import TradingCalendar
from guard import LabelStore


@dataclass(frozen=True)
class LedgerParams:
    initial_cash: float = params.LEDGER_DEFAULTS["initial_cash"]
    annual_budget: float = params.LEDGER_DEFAULTS["annual_budget"]
    combined_annual_budget: float = params.LEDGER_DEFAULTS["combined_annual_budget"]
    max_position: float = params.LEDGER_DEFAULTS["max_position"]
    min_notional: float = params.LEDGER_DEFAULTS["min_notional"]
    fractional: bool = params.LEDGER_DEFAULTS["fractional"]
    settle_lag: int = params.LEDGER_DEFAULTS["settle_lag"]
    cash_rate_annual: float = params.LEDGER_DEFAULTS["cash_rate_annual"]
    missed_fill_prob: float = params.LEDGER_DEFAULTS["missed_fill_prob"]
    seed: int = params.LEDGER_DEFAULTS["seed"]


@dataclass
class LedgerResult:
    label: str
    trades: pd.DataFrame
    decisions: pd.DataFrame
    daily: pd.DataFrame
    interest: float
    final_equity: float
    params: LedgerParams
    max_exposure_plus_losses: float = 0.0


def fill_draw(seed, event_id):
    """Deterministic uniform [0,1) per (seed, event): identical for B and C (paired)."""
    h = hashlib.sha256(f"{seed}:{event_id}".encode()).digest()
    return int.from_bytes(h[:8], "big") / 2.0 ** 64


def simulate(signals: pd.DataFrame, store: LabelStore, cal: TradingCalendar, p: LedgerParams, label="ledger",
             buy_col="buy", net_col="pred_net", date_range=None):
    """signals columns: event_id, cik, t_public, entry_date, exit_date, rt_cost, <buy_col>, <net_col>.
    Orders fill at the stated open (entry) and close (exit) only, plus cost = rt_cost * notional charged at entry.
    Dividend (optional label column, per share) is received at exit. Losses = max(0, -pnl) per closed trade."""
    sig = signals.copy().reset_index(drop=True)
    sig["_cik"] = sig["cik"].astype(str).str.zfill(12)
    buys = sig[sig[buy_col].astype(bool)]
    prices = store.get(buys["event_id"]) if len(buys) else pd.DataFrame(columns=["entry_open", "exit_close", "dividend"])

    status = {}
    for e, b, hf in zip(sig["event_id"], sig[buy_col], sig.get("have_forecast", pd.Series(True, index=sig.index))):
        status[e] = "signal_buy" if b else ("no_forecast" if not hf else "below_hurdle")

    if len(buys):
        lo, hi = buys["entry_date"].min(), buys["exit_date"].max()
    else:
        lo = hi = None
    if date_range is not None:
        lo, hi = date_range
    sched = {}
    for _, r in buys.iterrows():
        sched.setdefault(r["entry_date"], []).append(r)

    settled, pending, open_pos = p.initial_cash, {}, []
    losses, trades, daily = {}, [], []
    exposure, interest, worst = 0.0, 0.0, 0.0
    days = [d for d in cal.days if lo is not None and lo <= d <= hi]
    for d in days:
        yr = d.year
        for k in [k for k in pending if k <= d]:
            settled += pending.pop(k)
        cands = sorted(sched.get(d, []), key=lambda r: (-r[net_col], r["t_public"], r["_cik"]))
        for rank, r in enumerate(cands, 1):
            eid, rt = r["event_id"], r["rt_cost"]
            if fill_draw(p.seed, eid) < p.missed_fill_prob:
                status[eid] = "missed_fill"
                continue
            n_budget = (p.annual_budget - losses.get(yr, 0.0) - exposure) / (1 + rt)
            n_cash = settled / (1 + rt)
            pre = min(p.max_position, n_budget, n_cash)
            px = prices.at[eid, "entry_open"]
            if pre < p.min_notional:
                status[eid] = "unfilled_budget" if n_budget <= n_cash else "unfilled_cash"
                continue
            shares = pre / px if p.fractional else math.floor(pre / px)
            notional = shares * px
            if notional < p.min_notional:
                status[eid] = "unfilled_zero_shares"
                continue
            cost = rt * notional
            outlay = notional + cost
            settled -= outlay
            exposure += outlay
            open_pos.append(dict(event_id=eid, cik=r["cik"], entry_date=d, exit_date=r["exit_date"], shares=shares,
                                 entry_open=px, notional=notional, cost=cost, outlay=outlay, rank=rank,
                                 pred_net=r[net_col]))
            status[eid] = "filled"
            assert exposure + losses.get(yr, 0.0) <= p.annual_budget + 1e-7, "loss budget breached"
        still = []
        for pos in open_pos:
            if pos["exit_date"] != d:
                still.append(pos)
                continue
            pr = prices.loc[pos["event_id"]]
            div = pos["shares"] * pr["dividend"]
            proceeds = pos["shares"] * pr["exit_close"] + div
            pnl = proceeds - pos["outlay"]
            gross = pos["shares"] * (pr["exit_close"] - pos["entry_open"]) + div
            losses[yr] = losses.get(yr, 0.0) + max(0.0, -pnl)
            exposure -= pos["outlay"]
            sd = cal.offset(d, p.settle_lag) or dt.date.max
            pending[sd] = pending.get(sd, 0.0) + proceeds
            trades.append({**pos, "exit_close": pr["exit_close"], "dividend": div, "gross_pnl": gross,
                           "pnl": pnl, "settle_date": sd})
        open_pos = still
        if p.cash_rate_annual:
            i = settled * p.cash_rate_annual / 252.0
            settled += i
            interest += i
        worst = max(worst, exposure + losses.get(yr, 0.0))
        daily.append(dict(date=d, year=yr, settled_cash=settled, unsettled=sum(pending.values()),
                          exposure=exposure, losses_ytd=losses.get(yr, 0.0)))
    final_equity = settled + sum(pending.values())
    tr = pd.DataFrame(trades, columns=["event_id", "cik", "entry_date", "exit_date", "shares", "entry_open", "notional",
                                       "cost", "outlay", "rank", "pred_net", "exit_close", "dividend", "gross_pnl", "pnl",
                                       "settle_date"])
    dec = pd.DataFrame({"event_id": list(status), "status": list(status.values())})
    dec.loc[dec.status == "signal_buy", "status"] = "not_processed"  # outside date range
    return LedgerResult(label, tr, dec, pd.DataFrame(daily), interest, final_equity, p, worst)


def common_range(*signal_frames_with_cols):
    """Date range covering all buy signals in several (signals, buy_col) pairs."""
    los, his = [], []
    for sig, col in signal_frames_with_cols:
        b = sig[sig[col].astype(bool)]
        if len(b):
            los.append(b["entry_date"].min()); his.append(b["exit_date"].max())
    return (min(los), max(his)) if los else None


def check_combined_cap(resB: LedgerResult, resC: LedgerResult, combined=None):
    """Verify, day by day, that B+C open exposure + realized losses year-to-date never exceeds the combined cap.
    Both ledgers must have been simulated over the same date_range."""
    cap = combined if combined is not None else resB.params.combined_annual_budget
    a = resB.daily.set_index("date"); b = resC.daily.set_index("date")
    tot = (a["exposure"] + a["losses_ytd"]).add(b["exposure"] + b["losses_ytd"], fill_value=0.0)
    return bool((tot <= cap + 1e-7).all()) if len(tot) else True
