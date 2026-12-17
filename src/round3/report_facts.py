"""Code-derived facts for reports/report_3.md placeholders. Reads code-written records only.
Writes round3/report_facts.json."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    s = json.loads((ROOT / "round3/power_summary.json").read_text())["rows"]
    rows = {r["test_id"]: r for r in s}
    led = list(csv.DictReader(open(ROOT / "round2/trial_ledger.csv")))
    res = json.loads((ROOT / "round3/runs/R3-state-01/result.json").read_text())
    sens = json.loads((ROOT / "round3/power/R3-state-01/sensitivity.json").read_text())
    out = {
        "n_tests_gated": len(s), "n_pass": sum(bool(r["passes"]) for r in s),
        "required_power": max(r["required_power"] for r in s),
        "trial_count_total": len(led), "trial_count_round3": sum(r["round"] == "3" for r in led),
        "holdout_lock_sha256": hashlib.sha256((ROOT / "governance/holdout.lock").read_bytes()).hexdigest(),
        "gate": {k.replace(":", "_"): v for k, v in rows.items()},
        "run": {k: v for k, v in res.items() if k not in ("loco",)},
        "run_loco_cycles_passed": sum(r["ok"] for r in res["loco"]),
        "run_loco_cycles": len(res["loco"]),
        "run_loco_wrong_sign": sum(r["coef"] < 0 for r in res["loco"]),
        "sensitivity": sens["rows"], "sensitivity_n_sims": sens["n_sims"],
    }
    p = ROOT / "round3/report_facts.json"
    p.write_text(json.dumps(out, indent=1) + "\n")
    print(p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
