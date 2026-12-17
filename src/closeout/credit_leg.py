"""Consumer-credit leg (close-out E13): list Round 1 and 2 credit cards and whether any reached a power gate and passed.

    python -m src.closeout.credit_leg      # writes closeout/facts/credit_leg.json
Reads cards, round2 power records, round2/power_log.tsv and the ledger only. No outcome, price or return is loaded.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from src.round4.common import head_sha, root, utc_now, write_json


def compute(rt: Path | None = None) -> dict:
    rt = root(rt)
    r1_cards = sorted(p.name for p in (rt / "hypotheses").glob("H-consumer_credit-*.yaml"))
    r2_cards = sorted(p.stem for p in (rt / "round2" / "cards").glob("R2-credit-*.yaml"))
    r3_4 = sorted(str(p.relative_to(rt)) for pat in ("round3/cards/*.yaml", "round4/cards/*.yaml")
                  for p in rt.glob(pat) if "credit" in p.name.lower())
    logged = set()
    for r in csv.reader(open(rt / "round2" / "power_log.tsv"), delimiter="\t"):
        if r and r[0] != "utc" and "credit" in r[0]:
            logged.add(r[1])
    tests = []
    for rec in sorted((rt / "round2" / "power").glob("R2-credit-*/*.json")):
        d = json.loads(rec.read_text())
        r = d["result"]
        tests.append({"card": d["card_id"], "test_id": d["test_id"], "version": d["version"],
                      "record": str(rec.relative_to(rt)), "in_power_log": d["test_id"] in logged,
                      "plausible_oos_r2": r["plausible_oos_r2"], "power_at_plausible": r["power_at_plausible"],
                      "required_power": r["power_target_mc_adjusted"], "mde_median_oos_r2": r["mde_median_oos_r2"],
                      "passes_power_gate": bool(r["passes_power_gate"]), "reads_targets": d["reads_targets"]})
    ledger = list(csv.DictReader(open(rt / "round2" / "trial_ledger.csv")))
    credit_trials = [x["run_id"] for x in ledger if "credit" in (x["hypothesis_id"] + x["run_id"]).lower()]
    r1_tests = sorted(p.parts[1] for p in rt.glob("experiments/*/runs/*/mde.json"))
    return {"written_utc": utc_now(), "commit": head_sha(rt), "generator": "python -m src.closeout.credit_leg",
            "round1_credit_cards": r1_cards, "round2_credit_cards": r2_cards,
            "round3_round4_credit_cards": r3_4,
            "round1_tests_run_for_credit_cards": [t for t in r1_tests if "credit" in t.lower()],
            "round2_credit_power_tests": tests,
            "credit_cards_reaching_a_power_gate": sorted({t["card"] for t in tests}),
            "credit_cards_passing_a_power_gate": sorted({t["card"] for t in tests if t["passes_power_gate"]}),
            "credit_trials_in_ledger": credit_trials,
            "market_level_or_outcome_tests_on_credit": 0,
            "note": "power records are simulated-design records; no outcome was read (reads_targets false)"}


def main(argv=None) -> int:
    rt = root()
    res = compute(rt)
    write_json(rt / "closeout" / "facts" / "credit_leg.json", res)
    print(json.dumps({k: v for k, v in res.items() if k != "round2_credit_power_tests"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
