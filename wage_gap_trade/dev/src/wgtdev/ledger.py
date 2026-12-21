"""Two independent $3,500 long-only cash ledgers (B and C) and their paired reconciliation.

Frozen rules (FROZEN_SPEC.md s.7-8):
  * Decision before the entry open from the forecast, using the reaction-session close (ref_px) for share counts.
    Buy only if forecast excess return > stressed round-trip cost fraction (1.5 x [half-spread + slippage +
    commission + SEC fee], applied once, on both sides). Rank by forecast minus cost; ties by issuer_id.
  * Equal slot $15.625 (= $250/16), max 16 open positions, one open position per issuer.
  * Budget: a new position needs  min(250 - incurred_cum, 250 - incurred_year) - worst_case_open
    >= notional + entry cost + exit cost, where incurred = max(0, -realised net P&L incl. costs and dividends) and
    worst_case_open = sum over open positions of (last mark + stressed exit cost). The $500 annual aggregate limit
    is enforced WITHOUT coupling the two counterfactual ledgers: each is held to $250 per calendar year (= 500/2),
    a sufficient condition for the aggregate.
  * Fill: entry at the entry-session open, exit at the close of holding session 20. A missed fill (event-level,
    identical for both ledgers) cancels the order; the next candidate may use the slot.
  * Cash: idle settled cash earns the cash benchmark daily accrual r[t]. Trades settle T+3 (trade date before
    2017-09-05) or T+2. Dividends are credited on the ex-date (pay-date lag ignored). Delisting: position closed at
    the last close x (1 + delisting return), no exit commission; missing performance-related delisting return ->
    -100% (conservative); missing merger-type return -> 0.
  * Modes: 'notional' (fractional shares of $15.625; flagged non-executable before 2019-11-25, the IBKR fractional
    launch) and 'whole' (floor($15.625/ref_px) whole shares; an order of 0 shares is not executable and skipped).
"""
from __future__ import annotations

import dataclasses
import datetime as dt
import math

import numpy as np
import pandas as pd

from . import config


@dataclasses.dataclass(frozen=True)
class Fees:
    min_fee: float = 0.35          # IBKR Pro Tiered minimum per order (2026 snapshot; historical unverified)
    per_share: float = 0.0035      # IBKR Pro Tiered lowest-tier per-share rate (2026 snapshot)
    sec_rate: float = 0.0000206    # SEC Section 31, sales only (current rate; historical rates unverified)
    slippage: float = 0.0010       # per side, fraction of notional (assumption)
    stress: float = config.COST_STRESS


def side_cost(notional, shares, half_spread, fees: Fees, sale: bool) -> float:
    comm = max(fees.min_fee, fees.per_share * shares)
    sec = fees.sec_rate * notional if sale else 0.0
    return fees.stress * ((half_spread + fees.slippage) * notional + comm + sec)


def settle_lag(d: dt.date) -> int:
    return 3 if d < config.T2_START else 2


POS_COLS = ["strategy", "event_id", "issuer_id", "entry_date", "exit_date", "status", "shares", "notional", "costs",
            "dividends", "proceeds", "net_pnl", "rank_net", "nonexecutable_pre_fractional"]


def run_ledger(ev: pd.DataFrame, closes: np.ndarray, dates, rate: np.ndarray, pred_col: str, first_idx: int,
               last_idx: int, mode: str = "notional", fees: Fees = Fees(), label: str = ""):
    """ev rows aligned with closes (n x HOLD). Required ev columns: event_id, issuer_id, entry_idx, exit_idx,
    ref_px, open_px, half_spread, div_day, div_ps, delist_day, dlret, delist_type, missed_fill, <pred_col>.
    dates: list of session dates (global index); rate[t]: cash accrual for session t."""
    assert mode in ("notional", "whole")
    by_entry = {}
    for i, t in enumerate(ev.entry_idx.to_numpy()):
        by_entry.setdefault(int(t), []).append(i)
    E = ev.reset_index(drop=True)
    pred = E[pred_col].to_numpy()
    cash, pending = config.ACCOUNT, []          # pending: (settle_idx, amount)
    open_pos, positions, daily = {}, [], []
    realised_cum, realised_year, year = 0.0, 0.0, None
    V_prev = config.ACCOUNT
    interest_total = 0.0
    for t in range(first_idx, last_idx + 1):
        d = dates[t]
        if d.year != year:
            year, realised_year = d.year, 0.0
        # settlements due
        keep = []
        for s_idx, amt in pending:
            if s_idx <= t:
                cash += amt
            else:
                keep.append((s_idx, amt))
        pending = keep
        interest = cash * rate[t]
        cash += interest
        interest_total += interest
        # ---- entries at the open
        cands = []
        for i in by_entry.get(t, []):
            p = pred[i]
            if not np.isfinite(p):
                continue
            ref = E.ref_px[i]
            sh = config.SLOT_USD / ref if mode == "notional" else math.floor(config.SLOT_USD / ref)
            if sh <= 0:
                cands.append((i, None, "not_executable_whole_share"))
                continue
            notional = sh * ref
            rt = (side_cost(notional, sh, E.half_spread[i], fees, False)
                  + side_cost(notional, sh, E.half_spread[i], fees, True)) / notional
            if p > rt:
                cands.append((i, p - rt, sh))
        ranked = sorted([c for c in cands if c[1] is not None], key=lambda c: (-c[1], E.issuer_id[c[0]]))
        skipped_nonexec = sum(1 for c in cands if c[1] is None)
        for i, net, sh_ref in ranked:
            if len(open_pos) >= config.N_SLOTS:
                break
            iss = E.issuer_id[i]
            if any(q["issuer_id"] == iss for q in open_pos.values()):
                continue
            px = E.open_px[i]
            sh = config.SLOT_USD / px if mode == "notional" else sh_ref
            notional = sh * px
            c_in = side_cost(notional, sh, E.half_spread[i], fees, False)
            c_out = side_cost(notional, sh, E.half_spread[i], fees, True)
            worst_open = sum(q["mark"] + q["c_out"] for q in open_pos.values())
            inc_cum, inc_yr = max(0.0, -realised_cum), max(0.0, -realised_year)
            avail = min(config.LOSS_CAP - inc_cum, config.ANNUAL_AGGREGATE / 2 - inc_yr) - worst_open
            if avail < notional + c_in + c_out:
                continue
            if bool(E.missed_fill[i]):
                positions.append({"strategy": label, "event_id": E.event_id[i], "issuer_id": iss,
                                  "entry_date": d, "status": "missed_fill", "rank_net": net})
                continue
            lag = settle_lag(d)
            pending.append((t + lag, -(notional + c_in)))
            realised_cum -= c_in
            realised_year -= c_in
            open_pos[i] = {"issuer_id": iss, "shares": sh, "notional": notional, "c_in": c_in, "c_out": c_out,
                           "mark": notional, "divs": 0.0, "entry_t": t, "rank_net": net}
        # ---- marks, dividends, delistings and exits at the close
        mv = 0.0
        for i in list(open_pos):
            q = open_pos[i]
            k = t - q["entry_t"]
            px = closes[i, k]
            if int(E.div_day[i]) == k:
                dv = q["shares"] * E.div_ps[i]
                cash += dv
                q["divs"] += dv
                realised_cum += dv
                realised_year += dv
            dl = int(E.delist_day[i])
            exit_now, reason, c_out, proceeds = False, None, 0.0, 0.0
            if dl == k:
                r = E.dlret[i]
                if not np.isfinite(r):
                    r = -1.0 if E.delist_type[i] == "performance" else 0.0
                proceeds = q["shares"] * px * (1 + r)
                exit_now, reason = True, "delisted"
            elif k == config.HOLD - 1:
                proceeds = q["shares"] * px
                c_out = side_cost(proceeds, q["shares"], E.half_spread[i], fees, True)
                exit_now, reason = True, "exit_session_20"
            if exit_now:
                lag = settle_lag(d)
                pending.append((t + lag, proceeds - c_out))
                pnl_part = proceeds - c_out - q["notional"]
                realised_cum += pnl_part
                realised_year += pnl_part
                net = proceeds - c_out + q["divs"] - q["notional"] - q["c_in"]
                positions.append({"strategy": label, "event_id": E.event_id[i], "issuer_id": q["issuer_id"],
                                  "entry_date": dates[q["entry_t"]], "exit_date": d, "status": reason,
                                  "shares": q["shares"], "notional": q["notional"], "costs": q["c_in"] + c_out,
                                  "dividends": q["divs"], "proceeds": proceeds, "net_pnl": net,
                                  "rank_net": q["rank_net"],
                                  "nonexecutable_pre_fractional": mode == "notional"
                                  and dates[q["entry_t"]] < config.FRACTIONAL_LAUNCH})
                del open_pos[i]
            else:
                q["mark"] = q["shares"] * px
                mv += q["mark"]
        V = cash + sum(a for _, a in pending) + mv
        daily.append({"date": d, "V": V, "pnl": V - V_prev, "excess": V - V_prev - rate[t] * V_prev,
                      "interest": interest, "n_open": len(open_pos), "mv": mv,
                      "skipped_nonexecutable": skipped_nonexec})
        V_prev = V
    if open_pos:
        raise RuntimeError(f"{len(open_pos)} positions still open at the end; purge rule violated")
    # settlements after the last day are already counted in V as pending amounts
    pos = pd.DataFrame(positions, columns=POS_COLS) if not positions else pd.DataFrame(positions)
    for c in POS_COLS:
        if c not in pos.columns:
            pos[c] = np.nan
    return pos, pd.DataFrame(daily), interest_total


def summarize(pos: pd.DataFrame, daily: pd.DataFrame) -> dict:
    filled = pos[pos.status != "missed_fill"]
    cum = daily.excess.cumsum()
    years = len(daily) / 252.0
    traded = (filled.notional.sum() + filled.proceeds.sum()) if len(filled) else 0.0
    return {"n_positions": int(len(filled)), "n_missed_fills": int((pos.status == "missed_fill").sum()) if len(pos) else 0,
            "net_above_cash_usd": float(daily.excess.sum()), "per_year_usd": float(daily.excess.sum() / years),
            "costs_usd": float(filled.costs.sum()) if len(filled) else 0.0,
            "max_drawdown_usd": float((cum.cummax() - cum).max()) if len(cum) else 0.0,
            "turnover_per_year_x250": float(traded / years / config.LOSS_CAP),
            "avg_exposure_usd": float(daily.mv.mean()), "avg_exposure_pct_account": float(daily.mv.mean() / config.ACCOUNT),
            "avg_open_positions": float(daily.n_open.mean()), "max_open_positions": int(daily.n_open.max()),
            "days_idle": int((daily.n_open == 0).sum()), "days": int(len(daily)),
            "candidates_not_executable_whole_share": int(daily.skipped_nonexecutable.sum()),
            "n_nonexecutable_pre_fractional": int(filled.nonexecutable_pre_fractional.fillna(False).astype(bool).sum())}


def reconcile(posB: pd.DataFrame, posC: pd.DataFrame, dayB: pd.DataFrame, dayC: pd.DataFrame,
              intB: float, intC: float) -> dict:
    fb = posB[posB.status != "missed_fill"].set_index("event_id")
    fc = posC[posC.status != "missed_fill"].set_index("event_id")
    eb, ec = set(fb.index), set(fc.index)
    common, c_only, b_only = eb & ec, ec - eb, eb - ec
    common_diff = float(sum(fc.net_pnl[e] - fb.net_pnl[e] for e in common))
    c_add = fc.loc[sorted(c_only)] if c_only else fc.iloc[:0]
    b_drop = fb.loc[sorted(b_only)] if b_only else fb.iloc[:0]
    # displacement: same entry date, C bought x not in B and B bought y not in C
    disp = 0
    for d in set(c_add.entry_date) & set(b_drop.entry_date):
        disp += min((c_add.entry_date == d).sum(), (b_drop.entry_date == d).sum())
    total = float(dayC.pnl.sum() - dayB.pnl.sum())
    parts = {"common_positions_diff": common_diff,
             "c_only_gains": float(c_add.net_pnl[c_add.net_pnl > 0].sum()),
             "c_only_losses": float(c_add.net_pnl[c_add.net_pnl <= 0].sum()),
             "b_only_avoided_losses": float(-b_drop.net_pnl[b_drop.net_pnl <= 0].sum()),
             "b_only_missed_gains": float(-b_drop.net_pnl[b_drop.net_pnl > 0].sum()),
             "interest_diff": float(intC - intB)}
    resid = total - sum(parts.values())
    return {"total_C_minus_B_usd": total, **parts, "reconciliation_residual_usd": resid,
            "n_common": len(common), "n_C_only": len(c_only), "n_B_only": len(b_only),
            "changed_decisions": len(c_only) + len(b_only), "displacement_pairs": int(disp),
            "fees_C_minus_B_usd": float(fc.costs.sum() - fb.costs.sum()),
            "identical_holdings": len(c_only) + len(b_only) == 0}
