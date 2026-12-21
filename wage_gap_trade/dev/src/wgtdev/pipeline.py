"""End-to-end development pipeline (identical code path for synthetic and, once cleared, real inputs)."""
from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd

from . import cal, config, inference as inf, ledger, model


def refit_schedule(split):
    sd = cal.session_dates()
    t0 = dt.date.fromisoformat(split["trading_first_session"])
    t1 = dt.date.fromisoformat(split["dev"]["last_session"])
    sess = cal.sessions_between(t0, t1)
    months = sorted({d for i, d in enumerate(sess) if i == 0 or d.month != sess[i - 1].month})
    wstarts = [dt.date.fromisoformat(w["first"]) for w in split["windows"] if w["block"] == "dev"][1:]
    return sorted(set(months) | set(wstarts)), wstarts


def run(ev, closes, rate, split, n_versions=1, modes=("notional", "whole"), block=inf.BLOCK, fees=ledger.Fees()):
    sd = cal.session_dates()
    refits, wstarts = refit_schedule(split)
    pred, log = model.expanding_forecasts(ev, refits, wstarts)
    ev = ev.copy()
    for c in pred.columns:
        ev[c] = pred[c]
    t0 = cal.idx_on_or_after(dt.date.fromisoformat(split["trading_first_session"]))
    t1 = cal.idx_on_or_before(dt.date.fromisoformat(split["dev"]["last_session"]))
    assert ev.exit_idx.max() <= t1
    tradable = ev.entry_idx >= t0
    evt, cl = ev[tradable].reset_index(drop=True), closes[tradable.to_numpy()]
    res = {"refits": int(len(log)), "events_total": int(len(ev)), "events_forecast": int(ev.pred_B.notna().sum()),
           "t_star": inf.threshold(n_versions)}
    res["forecast_B_vs_C"] = inf.forecast_comparison(evt)
    res["forecast_B_vs_D"] = inf.forecast_comparison(evt, "pred_B", "pred_D")
    ok = log[log.status == "ok"]
    res["coef_SG_C_mean"] = float(ok.coef_SG_C.mean())
    res["coef_SG_C_last"] = float(ok.coef_SG_C.iloc[-1])
    res["coef_SG_C_share_positive"] = float((ok.coef_SG_C > 0).mean())
    res["r2_SG_on_B_mean"] = float(ok.r2_SG_on_B.mean())
    res["remaining_SG_variation_mean"] = float(1 - ok.r2_SG_on_B.mean())
    res["alphas"] = {m: sorted(set(ok[f"alpha_{m}"].round(6))) for m in ("B", "C", "D")}
    out = {"events": ev, "log": log, "summary": res}
    for mode in modes:
        pB, dB, iB = ledger.run_ledger(evt, cl, sd, rate, "pred_B", t0, t1, mode, fees, label="B")
        pC, dC, iC = ledger.run_ledger(evt, cl, sd, rate, "pred_C", t0, t1, mode, fees, label="C")
        d = dC.pnl.to_numpy() - dB.pnl.to_numpy()
        m = {"B": ledger.summarize(pB, dB), "C": ledger.summarize(pC, dC),
             "reconciliation": ledger.reconcile(pB, pC, dB, dC, iB, iC)}
        m["paired_daily"] = inf.mbb_t(d, block)
        m["paired_daily_block_sensitivity"] = {b: inf.mbb_t(d, b)["t"] for b in (20, 60)}
        m["C_above_cash"] = inf.mbb_t(dC.excess.to_numpy(), block)
        m["power"] = inf.power(m["paired_daily"]["se"], res["t_star"])
        # clustered t of the summed position-level contributions (+C, -B)
        fb = pB[pB.status != "missed_fill"] if len(pB) else pB
        fc = pC[pC.status != "missed_fill"] if len(pC) else pC
        if len(fb) + len(fc) > 2:
            contrib = pd.concat([fc.assign(sign=1.0), fb.assign(sign=-1.0)], ignore_index=True)
            meta = ev.set_index("event_id")
            contrib["v"] = contrib.sign * contrib.net_pnl
            contrib["industry_vintage"] = contrib.event_id.map(meta.industry) + "|" + contrib.event_id.map(meta.vintage)
            contrib["sector"] = contrib.event_id.map(meta.industry).str[:2]     # 2-digit NAICS sector
            dims = [("industry_vintage", "industry_vintage"), ("issuer", "issuer_id"), ("entry_date", "entry_date"),
                    ("sector", "sector")]
            if "parent_id" in meta.columns:
                contrib["parent_id"] = contrib.event_id.map(meta.parent_id)
                dims.append(("parent", "parent_id"))
            m["cluster_t"] = {k: inf.cluster_t(contrib.v, contrib[c]) for k, c in dims}
        else:
            m["cluster_t"] = {}
        out[mode] = {"B_pos": pB, "C_pos": pC, "B_day": dB, "C_day": dC, "metrics": m, "paired": d}
    return out
