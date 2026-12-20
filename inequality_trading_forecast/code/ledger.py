"""Single chronological cash ledger. Costs: 1.5 x (2 x half-spread x notional + Sec.31 on sale + TAF), once."""
from __future__ import annotations
import datetime as dt
import math

INITIAL_CASH = 3500.0
STRATEGY_BUDGET = 250.0
ANNUAL_BUDGET = 500.0
COST_MULT = 1.5
SEC31_PER_M = 20.60
TAF_PER_SHARE = 0.000166
TAF_MAX = 8.30
SETTLE_LAG = 2


def _d(x):
    return x if isinstance(x, dt.date) and not isinstance(x, dt.datetime) else (
        x.date() if isinstance(x, dt.datetime) else dt.date.fromisoformat(str(x)))


def trade_cost(notional, shares, sale_value, half_spread, sec31_per_m=SEC31_PER_M,
               taf_per_share=TAF_PER_SHARE, taf_max=TAF_MAX, mult=COST_MULT):
    raw = (2 * half_spread * notional + sale_value * sec31_per_m / 1e6
           + min(taf_per_share * shares, taf_max))
    return mult * raw


def expected_cost_fraction(position, price, half_spread, sec31_per_m=SEC31_PER_M,
                           taf_per_share=TAF_PER_SHARE, taf_max=TAF_MAX):
    """Unmultiplied expected round-trip cost / position, assuming sale value = position.
    Hurdle h = COST_MULT * this."""
    shares = position / price
    return (2 * half_spread * position + position * sec31_per_m / 1e6
            + min(taf_per_share * shares, taf_max)) / position


def run_ledger(events, start_date, end_date, calendar, daily_rate=None, initial=INITIAL_CASH,
               strategy_budget=STRATEGY_BUDGET, annual_budget=ANNUAL_BUDGET,
               whole_shares=False, half_spread=0.0005, annual_used_other=None):
    """events: dicts with entry_date, exit_date, entry_price, exit_price, trade(bool),
    optional div_per_share (ex-date within hold), id. daily_rate: callable date -> fraction/day
    (default 0). Cash interest accrues daily on all cash incl. unsettled proceeds; only SETTLED
    cash can fund a position. Realised losses (net of cost) reduce the strategy and calendar-year
    budgets; gains do not replenish them (conservative)."""
    cal = sorted(_d(c) for c in calendar)
    rate = daily_rate or (lambda d: 0.0)
    annual_used_other = annual_used_other or {}
    evs = sorted((e for e in events if e.get("trade")), key=lambda e: _d(e["entry_date"]))
    cash = float(initial); unsettled = []  # (available_date, amount)
    strat_left = float(strategy_budget); annual_loss = dict(annual_used_other)
    interest_total = 0.0; records = []; open_pos = None
    ei = 0; day = _d(start_date); end = _d(end_date)
    def settle_date(d):
        i = cal.index(d); return cal[i + SETTLE_LAG] if i + SETTLE_LAG < len(cal) else d + dt.timedelta(days=4)
    while day <= end:
        # interest on cash balance at start of day (settled + unsettled)
        bal = cash + sum(a for _, a in unsettled)
        it = bal * rate(day); interest_total += it; cash += it
        # release settled
        still = []
        for av, amt in unsettled:
            if av <= day: cash += amt
            else: still.append((av, amt))
        unsettled = still
        # exit
        if open_pos and _d(open_pos["e"]["exit_date"]) == day:
            e, sh, notional = open_pos["e"], open_pos["shares"], open_pos["notional"]
            sale = sh * e["exit_price"]; div = sh * (e.get("div_per_share") or 0.0)
            cost = trade_cost(notional, sh, sale, half_spread)
            gross = sale - notional
            net = gross + div - cost
            unsettled.append((settle_date(day), sale + div - cost))
            if net < 0:
                strat_left -= -net
                annual_loss[day.year] = annual_loss.get(day.year, 0.0) + (-net)
            open_pos["rec"].update(exit_price=e["exit_price"], gross=gross, div=div, cost=cost, net=net,
                                   settle_date=settle_date(day))
            records.append(open_pos["rec"]); open_pos = None
        # entry (after exit processing so same-day is still blocked: proceeds unsettled)
        while ei < len(evs) and _d(evs[ei]["entry_date"]) == day:
            e = evs[ei]; ei += 1
            if open_pos:
                records.append({"id": e.get("id"), "skipped": "position already open"}); continue
            exit_year = _d(e["exit_date"]).year
            ann_left = annual_budget - annual_loss.get(exit_year, 0.0)
            pos = min(cash, max(strat_left, 0.0), max(ann_left, 0.0))
            if pos <= 0:
                records.append({"id": e.get("id"), "skipped": "no cash or loss budget"}); continue
            if pos < 1.0:
                records.append({"id": e.get("id"), "skipped": "position below $1 minimum"}); continue
            sh = pos / e["entry_price"]
            if whole_shares:
                sh = math.floor(sh)
                if sh < 1:
                    records.append({"id": e.get("id"), "skipped": "< 1 whole share"}); continue
            notional = sh * e["entry_price"]
            cash -= notional
            rec = {"id": e.get("id"), "entry_date": _d(e["entry_date"]), "exit_date": _d(e["exit_date"]),
                   "shares": sh, "notional": notional, "entry_price": e["entry_price"],
                   "budget_at_entry": min(max(strat_left, 0.0), max(ann_left, 0.0))}
            open_pos = {"e": e, "shares": sh, "notional": notional, "rec": rec}
        day += dt.timedelta(days=1)
    final_cash = cash + sum(a for _, a in unsettled)
    return {"records": records, "final_cash": final_cash, "interest": interest_total,
            "initial": initial, "strategy_budget_left": strat_left, "annual_loss": annual_loss,
            "trades": [r for r in records if "net" in r]}
