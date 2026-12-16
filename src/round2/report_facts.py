"""Code-derived facts for the Round 2 final report (reports/report_2.md placeholders). Reads no target.
Writes round2/R3/report_facts.json."""
from __future__ import annotations

import json

from src.conductor.common import ROOT
from src.round2 import ledger
from src.round2.checks import touched_target_windows
from src.round2.cli import holdout_lock_sha256


def main() -> int:
    rows = ledger.read_ledger()
    reg = ledger.read_registry()
    tw = touched_target_windows()
    s = json.loads((ROOT / "round2/R3/power_summary.json").read_text())
    rows_pass = [r for r in s["rows"] if r["passes_power_gate"]]
    out = {"trial_count_total": len(rows), "trial_count_round1": sum(r["round"] == "1" for r in rows),
           "trial_count_round2": sum(r["round"] == "2" for r in rows),
           "round2_registry_rows": len(reg), "round2_confirmatory_frozen": len(reg),
           "holdout_lock_sha256": holdout_lock_sha256(),
           "untouched_segment_end": tw["earliest_window_start"],
           "power_tests": s["n_tests"], "power_cards": s["n_cards"], "power_pass": len(rows_pass),
           "max_power_at_plausible": s["max_power_at_plausible"],
           "min_mde_median_oos_r2": s["min_mde_median_oos_r2"], "max_plausible_oos_r2": s["max_plausible_oos_r2"],
           "design_versions_max_per_card": max(s["design_versions_used"].values()),
           "gate_required_power": max(json.loads((ROOT / r["record"]).read_text())["result"]["power_target_mc_adjusted"]
                                      for r in s["rows"]),
           "n_sims_per_test": min(r["n_sims"] for r in s["rows"])}
    p = ROOT / "round2/R3/report_facts.json"
    p.write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
