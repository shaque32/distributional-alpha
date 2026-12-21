#!/usr/bin/env python3
"""Task 8: SYNTHETIC end-to-end run (planted S x G effect vs null) on the real calendar and real dev wage inputs.
All outcome-like numbers produced here are SYNTHETIC and say nothing about the real strategy.
Run: /home/user/wgt/events/.venv/bin/python -I src/run_synthetic.py [--mc 20]"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wgtdev import config, ledger, loaders, pipeline, split, synth  # noqa: E402
from wgtdev.guard import AccessGuard  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--mc", type=int, default=20)
a = ap.parse_args()
OUT = os.path.join(config.OUT, "synthetic")
os.makedirs(OUT, exist_ok=True)
S = split.load()
g = AccessGuard(S)
rows, refused = loaders.load_wage_dev(g)
assert {r[0] for r in refused} >= {"wage_M2018.csv", "wage_M2019.csv", "wage_M2020.csv"}


def flat(o, mode):
    m = o[mode]["metrics"]
    s = o["summary"]
    return {"mode": mode, "coef_SG_C_mean": s["coef_SG_C_mean"], "share_SG_pos": s["coef_SG_C_share_positive"],
            "remaining_SG_var": s["remaining_SG_variation_mean"],
            "t_dmse_month": s["forecast_B_vs_C"]["t_dmse_cluster_month"], "dic": s["forecast_B_vs_C"]["dic_mean"],
            "t_dic": s["forecast_B_vs_C"]["t_dic"], "C_minus_B_usd": m["reconciliation"]["total_C_minus_B_usd"],
            "t_paired_mbb": m["paired_daily"]["t"], "t_C_above_cash": m["C_above_cash"]["t"],
            "changed_decisions": m["reconciliation"]["changed_decisions"],
            "n_pos_B": m["B"]["n_positions"], "n_pos_C": m["C"]["n_positions"]}


summary = {"label": "SYNTHETIC - not real outcomes", "versions": 1}
for name, beta in (("plant", 0.04), ("null", 0.0)):
    t = time.time()
    ev, cl, rate, counts = synth.make_panel(rows, S, beta_sg=beta, seed=1)
    o = pipeline.run(ev, cl, rate, S)
    summary[name] = {"beta_sg": beta, "seed": 1, "panel_counts": counts, **o["summary"],
                     **{mode: o[mode]["metrics"] for mode in ("notional", "whole")}, "seconds": time.time() - t}
    o["events"].drop(columns=[c for c in o["events"].columns if c.startswith("j_")]).to_csv(
        os.path.join(OUT, f"SYNTHETIC_{name}_events.csv"), index=False)
    o["log"].to_csv(os.path.join(OUT, f"SYNTHETIC_{name}_refits.csv"), index=False)
    for mode in ("notional", "whole"):
        r = o[mode]
        pd.concat([r["B_pos"], r["C_pos"]]).to_csv(os.path.join(OUT, f"SYNTHETIC_{name}_{mode}_positions.csv"), index=False)
        day = r["B_day"][["date", "V", "pnl", "excess", "n_open"]].rename(columns=lambda c: c if c == "date" else f"B_{c}")
        dC = r["C_day"][["V", "pnl", "excess", "n_open"]].add_prefix("C_")
        day = pd.concat([day, dC], axis=1)
        day["C_minus_B_pnl"] = r["paired"]
        day.to_csv(os.path.join(OUT, f"SYNTHETIC_{name}_{mode}_daily_paired.csv"), index=False)
    print(name, json.dumps(flat(o, "notional"), default=str))

LOWCOST = ledger.Fees(min_fee=0.0, per_share=0.0)   # SENSITIVITY ONLY (commission-free); not the frozen cost model
mc = []
for beta in (0.0, 0.01, 0.04):
    for seed in range(2, 2 + a.mc):
        ev, cl, rate, _ = synth.make_panel(rows, S, beta_sg=beta, seed=seed)
        o = pipeline.run(ev, cl, rate, S)
        for mode in ("notional", "whole"):
            mc.append({"beta_sg": beta, "seed": seed, "costs": "frozen", **flat(o, mode)})
        if beta < 0.04:
            o = pipeline.run(ev, cl, rate, S, modes=("notional",), fees=LOWCOST)
            mc.append({"beta_sg": beta, "seed": seed, "costs": "zero_commission_sensitivity", **flat(o, "notional")})
    print("mc beta", beta, "done", flush=True)
mc = pd.DataFrame(mc)
mc.to_csv(os.path.join(OUT, "SYNTHETIC_monte_carlo.csv"), index=False)
agg = mc.groupby(["beta_sg", "costs", "mode"]).agg(
    runs=("seed", "size"), coef_SG_mean=("coef_SG_C_mean", "mean"),
    reject_forecast_t_dmse_ge2=("t_dmse_month", lambda x: float((x >= 2).mean())),
    reject_forecast_abs_t_dmse_ge2=("t_dmse_month", lambda x: float((x.abs() >= 2).mean())),
    reject_paired_t_ge2=("t_paired_mbb", lambda x: float((x >= 2).mean())),
    reject_paired_abs_t_ge2=("t_paired_mbb", lambda x: float((x.abs() >= 2).mean())),
    share_identical_holdings=("changed_decisions", lambda x: float((x == 0).mean())),
    median_t_paired=("t_paired_mbb", "median"), median_C_minus_B=("C_minus_B_usd", "median"),
    median_changed=("changed_decisions", "median")).reset_index()
agg.to_csv(os.path.join(OUT, "SYNTHETIC_monte_carlo_summary.csv"), index=False)
summary["monte_carlo"] = agg.to_dict(orient="records")
json.dump(summary, open(os.path.join(OUT, "SYNTHETIC_summary.json"), "w"), indent=1, default=str)
print(agg.to_string())
