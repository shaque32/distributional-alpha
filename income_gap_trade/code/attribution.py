"""C minus B attribution (spec 10). Dollar components reconcile exactly to the net dollar difference:
   net_diff = added_gross + removed_effect + sizing_gross - cost_diff + interest_diff."""
from __future__ import annotations
import math
import pandas as pd
from ledger import LedgerResult

CAPACITY = ("unfilled_budget", "unfilled_cash", "unfilled_zero_shares")


def attribute(B: LedgerResult, C: LedgerResult, signals=None, buy_B="buy_B", buy_C="buy_C", tol=1e-8):
    tB = B.trades.set_index("event_id"); tC = C.trades.set_index("event_id")
    added = tC.index.difference(tB.index)
    removed = tB.index.difference(tC.index)
    both = tB.index.intersection(tC.index)
    g_add = float(tC.loc[added, "gross_pnl"].sum())
    gb = tB.loc[removed, "gross_pnl"]
    losses_avoided = float(-gb[gb < 0].sum())
    gains_missed = float(gb[gb > 0].sum())
    removed_effect = losses_avoided - gains_missed
    resized = both[(tC.loc[both, "shares"] - tB.loc[both, "shares"]).abs() > 1e-12] if len(both) else both
    sizing = float((tC.loc[both, "gross_pnl"] - tB.loc[both, "gross_pnl"]).sum())
    cost_B, cost_C = float(tB["cost"].sum()), float(tC["cost"].sum())
    cost_diff = cost_C - cost_B
    int_diff = C.interest - B.interest
    net_diff = C.final_equity - B.final_equity
    recon = g_add + removed_effect + sizing - cost_diff + int_diff
    if not math.isclose(recon, net_diff, abs_tol=tol):
        raise AssertionError(f"attribution does not reconcile: {recon} vs {net_diff}")

    dB = B.decisions.set_index("event_id")["status"]; dC = C.decisions.set_index("event_id")["status"]
    disp_C = [e for e in removed if dC.get(e) in CAPACITY]   # B filled; C wanted it but was capacity-blocked
    disp_B = [e for e in added if dB.get(e) in CAPACITY]     # C filled; B wanted it but was capacity-blocked
    out = dict(
        net_dollar_diff=net_diff, reconciled_sum=recon,
        trades_added=len(added), trades_added_gross=g_add,
        trades_removed=len(removed), losses_avoided=losses_avoided, gains_missed=gains_missed,
        removed_effect=removed_effect,
        sizing_changes=len(resized), sizing_gross=sizing,
        displaced_in_C=len(disp_C), displaced_in_C_gross_B=float(tB.loc[disp_C, "gross_pnl"].sum()) if disp_C else 0.0,
        displaced_in_B=len(disp_B), displaced_in_B_gross_C=float(tC.loc[disp_B, "gross_pnl"].sum()) if disp_B else 0.0,
        cost_B=cost_B, cost_C=cost_C, cost_diff=cost_diff, interest_diff=int_diff,
        turnover_B=2 * float(tB["notional"].sum()) / B.params.initial_cash,
        turnover_C=2 * float(tC["notional"].sum()) / C.params.initial_cash,
    )
    out["incremental_turnover"] = out["turnover_C"] - out["turnover_B"]
    if signals is not None:
        fc = signals[signals.have_forecast]
        out["signal_decisions_differ"] = int((fc[buy_B] != fc[buy_C]).sum())
        out["signal_decisions_total"] = int(len(fc))
    ids = set(dB.index)
    out["filled_decisions_differ"] = int(sum((dB.get(e) == "filled") != (dC.get(e) == "filled") for e in ids))
    return out
