"""Round 3 power gate runner (round3/SPEC_R3.md sections 3 and 4). Reads predictors only; writes
round3/power/<card>/<version>.json, appends round3/power_log.tsv and writes round3/power_summary.json."""
from __future__ import annotations

import argparse
import dataclasses
import json
import math
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from src.round3 import designs as D
from src.round3.panel_power import power_gate

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "round3" / "power"
VERSION = "v2"     # SPEC_R3 4.4: version 1 = the cards as first written (never gated); version 2 = registered rules


def card(cid: str) -> dict:
    return yaml.safe_load(open(ROOT / "round3" / "cards" / f"{cid}.yaml"))


def _json(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def run_panel(cid: str, n_sims: int) -> dict:
    c = card(cid)
    v, des, prov = D.BUILDERS[cid](D.load())
    des.spanning = max(0.3, round(prov.get("measured_spanning_nonoutcome_term", 0.0), 4))
    t = time.time()
    res = power_gate(v, des, float(c["plausible_oos_r2"]), n_sims=n_sims)
    res.update({"card_id": cid, "test_id": f"{cid}:stage_a", "version": VERSION, "provenance": prov,
                "plausible_justification": c.get("plausible_justification"), "seconds": round(time.time() - t, 1)})
    return res


def national_series() -> pd.Series:
    d = D.load()
    s = d[d.series_id == "PRS85006173"].set_index("obs_date")["value"].sort_index()
    return np.log(s).diff(4).dropna()


def run_national(n_sims: int) -> list[dict]:
    from src.round2.power import R2Design, power_gate as r2_gate
    c = card("R3-national-01")
    x = national_series()
    ar = float(np.corrcoef(x.values[1:], x.values[:-1])[0, 1])
    cy = yaml.safe_load(open(ROOT / "round2" / "policy_cycles_r2.yaml"))["cycles"]
    out = []
    for stage, first, plaus in (("stage_a", "1948-01-01", c["stage_a"]["plausible_oos_r2"]),
                                ("stage_b", "1964-07-01", c["stage_b"]["plausible_oos_r2"])):
        xs = x.loc[first:"2023-07-01"]          # last origin 2023Q3: one-quarter target realised by 2023-12
        dates = xs.index
        segs, names = [], []
        for cc in cy:
            a, b = pd.Timestamp(cc["start"]), pd.Timestamp(cc["end"])
            i0, i1 = int(dates.searchsorted(a)), int(dates.searchsorted(b, side="right"))
            if i1 > i0 and i0 < len(dates):
                segs.append((i0, i1))
                names.append(cc["name"])
        n = len(dates)
        subs = ((0, n // 3), (n // 3, 2 * n // 3), (2 * n // 3, n))
        d = R2Design(n_origins=n, first_test=40, horizon=1, predictor_ar1=round(ar, 3), nonoverlap_step=1,
                     n_baseline=3, baseline_ar1=0.9, baseline_r2=0.2, cycles=tuple(segs), subperiods=subs,
                     family_size=5, cycle_names=tuple(names),
                     subperiod_names=tuple(f"{dates[a].date()}..{dates[b - 1].date()}" for a, b in subs))
        d.validate()
        t = time.time()
        r = r2_gate(d, float(plaus), n_sims=n_sims, seed=20261217)
        r.update({"card_id": "R3-national-01", "test_id": f"R3-national-01:{stage}", "version": "v1",
                  "provenance": {"builder": "src/round3/gate.py (Round 2 gate)", "reads_targets": False,
                                 "origins": f"{dates[0].date()}..{dates[-1].date()} (quarterly)",
                                 "predictor": "4-quarter log change, BLS PRS85006173",
                                 "first_test_rule": "40 quarters (Round 2 ten-year rule)",
                                 "spanning": "assumed 0.2 (no outcome loaded)"},
                  "seconds": round(time.time() - t, 1)})
        out.append(r)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cards", nargs="*", default=["R3-state-01", "R3-state-02", "R3-metro-01", "R3-national-01"])
    ap.add_argument("--n-sims", type=int, default=1000)
    a = ap.parse_args(argv)
    rows = []
    for cid in a.cards:
        recs = run_national(a.n_sims) if cid == "R3-national-01" else [run_panel(cid, a.n_sims)]
        for r in recs:
            p = OUT / cid / f"{r['test_id'].split(':')[1]}_{r['version']}.json"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(r, indent=1, default=_json) + "\n")
            pw = r["power_at_plausible"]
            req = r.get("required_power", r.get("power_target_mc_adjusted"))
            passes = r.get("passes", r.get("passes_power_gate"))
            row = {"test_id": r["test_id"], "version": r["version"], "plausible_oos_r2": r["plausible_oos_r2"],
                   "power_at_plausible": pw, "required_power": req, "passes": passes,
                   "mde_incremental_population_r2": r.get("mde_incremental_population_r2"),
                   "mde_median_oos_r2": r.get("mde_median_oos_r2"), "n_sims": r["n_sims"], "record": str(p.relative_to(ROOT))}
            rows.append(row)
            with open(ROOT / "round3" / "power_log.tsv", "a") as f:
                f.write("\t".join(str(row[k]) for k in row) + "\n")
            print(json.dumps(row, default=_json))
    s = ROOT / "round3" / "power_summary.json"
    prev = json.loads(s.read_text()) if s.exists() else {"rows": []}
    keep = [r for r in prev["rows"] if r["test_id"] not in {x["test_id"] for x in rows}]
    s.write_text(json.dumps({"rows": sorted(keep + rows, key=lambda r: r["test_id"])}, indent=1, default=_json) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
