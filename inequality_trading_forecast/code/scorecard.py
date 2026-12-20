"""Scorecard. Only called with real scored events (guarded by run.py). Tests use synthetic_* fixtures."""
from __future__ import annotations
import numpy as np
from ledger import run_ledger, INITIAL_CASH


def newey_west_t(x, lags=1):
    x = np.asarray(x, float); n = len(x)
    if n < 3: return float("nan")
    xc = x - x.mean()
    g0 = (xc @ xc) / n
    s = g0
    for l in range(1, lags + 1):
        s += 2 * (1 - l / (lags + 1)) * (xc[l:] @ xc[:-l]) / n
    if s <= 0: return float("nan")
    return float(x.mean() / np.sqrt(s / n))


def max_drawdown(equity):
    e = np.asarray(equity, float); peak = np.maximum.accumulate(e)
    return float((peak - e).max()) if len(e) else 0.0


def with_signals(events, signals):
    return [dict(e, trade=bool(s)) for e, s in zip(events, signals)]


def _run(events, signals, **kw):
    return run_ledger(with_signals(events, signals), **kw)


def event_pnl(res, events):
    """Per-event net dollars (gross+div-cost) keyed by event id, 0 if not traded."""
    m = {t["id"]: t for t in res["trades"]}
    return [m[e["id"]]["net"] if e["id"] in m else 0.0 for e in events]


def equity_path(res):
    eq = res["initial"]; out = [eq]
    for t in sorted(res["trades"], key=lambda r: r["exit_date"]):
        eq += t["net"]; out.append(eq)
    return out


def break_even_half_spread(events, signals, hi=0.05, **kw):
    """Half-spread at which total net trade dollars are zero (None if positive even at hi / negative at 0)."""
    kw = dict(kw)
    def tot(s):
        r = _run(events, signals, **dict(kw, half_spread=s)); return sum(t["net"] for t in r["trades"])
    if tot(0.0) <= 0: return None
    if tot(hi) > 0: return None
    lo_, hi_ = 0.0, hi
    for _ in range(60):
        mid = (lo_ + hi_) / 2
        lo_, hi_ = (mid, hi_) if tot(mid) > 0 else (lo_, mid)
    return (lo_ + hi_) / 2


def attribution(res_b, res_c):
    """Decompose final_cash_C - final_cash_B into trades added/avoided, sizing, extra costs,
    interest; reconciles to ledger totals exactly."""
    tb = {t["id"]: t for t in res_b["trades"]}; tc = {t["id"]: t for t in res_c["trades"]}
    added = avoided = sizing = extra_cost = 0.0
    for i in set(tb) | set(tc):
        b, c = tb.get(i), tc.get(i)
        gb = b["gross"] + b["div"] if b else 0.0; gc = c["gross"] + c["div"] if c else 0.0
        cb = b["cost"] if b else 0.0; cc = c["cost"] if c else 0.0
        if c and not b: added += gc
        elif b and not c: avoided += -gb
        else: sizing += gc - gb
        extra_cost += -(cc - cb)
    interest = res_c["interest"] - res_b["interest"]
    total = added + avoided + sizing + extra_cost + interest
    ledger_diff = res_c["final_cash"] - res_b["final_cash"]
    return {"trades_added": added, "trades_avoided": avoided, "sizing_changes": sizing,
            "extra_costs": extra_cost, "interest_difference": interest, "sum": total,
            "ledger_diff": ledger_diff, "residual": ledger_diff - total}


def random_timing_placebo(events, n_trades, n_sims=1000, seed=0, **kw):
    """C's exposure fraction: same number of trades placed at random events."""
    rng = np.random.default_rng(seed); n = len(events); out = []
    for _ in range(n_sims):
        sig = np.zeros(n, bool); sig[rng.choice(n, size=n_trades, replace=False)] = True
        out.append(_run(events, sig, **kw)["final_cash"] - kw.get("initial", INITIAL_CASH))
    return np.array(out)


def scorecard(events, sig_b, sig_c, calendar, start_date, end_date, daily_rate=None,
              spy=None, n_sims=1000, **kw):
    """events need id, entry/exit dates & prices (real). spy: (start_price, end_price) optional."""
    base = dict(start_date=start_date, end_date=end_date, calendar=calendar, daily_rate=daily_rate, **kw)
    cash = _run(events, np.zeros(len(events), bool), **base)
    al = _run(events, np.ones(len(events), bool), **base)
    rb = _run(events, sig_b, **base); rc = _run(events, sig_c, **base)
    out = {"events": len(events)}
    for name, r in [("A_cash", cash), ("A_always_long", al), ("B", rb), ("C", rc)]:
        gross = sum(t["gross"] + t["div"] for t in r["trades"]); cost = sum(t["cost"] for t in r["trades"])
        out[name] = {"gross": gross, "costs": cost, "net_trades": gross - cost,
                     "interest": r["interest"], "final_net": r["final_cash"] - r["initial"],
                     "drawdown": max_drawdown(equity_path(r)), "n_trades": len(r["trades"])}
    if spy:
        out["A_spy_buy_hold"] = {"gross": INITIAL_CASH * (spy[1] / spy[0] - 1)}
    out["break_even_half_spread_B"] = break_even_half_spread(events, sig_b, **base)
    out["break_even_half_spread_C"] = break_even_half_spread(events, sig_c, **base)
    pb, pc = np.array(event_pnl(rb, events)), np.array(event_pnl(rc, events))
    d = pc - pb
    out["C_minus_B_series"] = d.tolist(); out["C_minus_B_mean"] = float(d.mean())
    out["C_minus_B_NW1_t"] = newey_west_t(d, 1)
    out["attribution"] = attribution(rb, rc)
    nC = len(rc["trades"])
    pl = random_timing_placebo(events, nC, n_sims, **base)
    out["placebo"] = {"mean": float(pl.mean()), "frac_ge_C": float((pl >= out["C"]["final_net"]).mean()),
                      "exposure_fraction": nC / len(events)}
    return out
