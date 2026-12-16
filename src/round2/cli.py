"""`lab2`: Round 2 conductor commands (spec v4). Target-free unless a command says otherwise.

  lab2 status                      trial count, holdout lock hash, closed tests, power records, Round 2 registry
  lab2 power <round2/designs/<card>__<stage>.json> [--sims N] [--lever TEXT]
                                   run the full-threshold power gate on a design built by code (src/round2/design.py)
                                   and log it as the next design version of that card (at most five per card)
  lab2 untouched                   Round 1 target windows (run scan plus the hand-verified register)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from src.conductor.common import ROOT, head_sha
from src.round2 import ledger

POWER_DIR = ROOT / "round2/power"
POWER_LOG = ROOT / "round2/power_log.tsv"     # append-only: card, test, version, sha256 of the record, git sha
MAX_DESIGN_VERSIONS = 5


def holdout_lock_sha256() -> str:
    return hashlib.sha256((ROOT / "governance/holdout.lock").read_bytes()).hexdigest()


def power_versions(card_id: str) -> list[Path]:
    return sorted((POWER_DIR / card_id).glob("v*.json"), key=lambda p: int(p.stem[1:]))


def run_power(design_file: Path, n_sims: int, lever: str, seed: int = 20261216) -> Path:
    from src.round2.power import R2Design, power_gate
    spec = json.loads(Path(design_file).read_text())
    card_id, test_id = spec["card_id"], spec["test_id"]
    key = f"{card_id}"
    prior = power_versions(key)
    logged = [l for l in (POWER_LOG.read_text().splitlines() if POWER_LOG.exists() else []) if l.split("\t")[0] == card_id]
    if len(logged) != len(prior):
        raise RuntimeError(f"{card_id}: power records and the append-only log disagree (deleted or added records)")
    for line, p in zip(logged, prior):
        if line.split("\t")[3] != hashlib.sha256(p.read_bytes()).hexdigest():
            raise RuntimeError(f"{p} does not match its sha256 in the append-only log (edited record)")
    if test_id not in (f"{card_id}:stage_a", f"{card_id}:stage_b", f"{card_id}:single"):
        raise RuntimeError("test_id must be <card_id>:stage_a, <card_id>:stage_b or <card_id>:single")
    if len(prior) >= MAX_DESIGN_VERSIONS:
        raise RuntimeError(f"{card_id}: five design versions already tried (spec v4 section 5.1, per card)")
    if prior and not lever:
        raise RuntimeError("a further design version of a card must name the section 5.2 lever it changes (--lever)")
    d = R2Design(**{k: tuple(tuple(x) for x in v) if k in ("cycles", "subperiods") else
                    (tuple(v) if k in ("cycle_names", "subperiod_names") else v)
                    for k, v in spec["design"].items()})
    res = power_gate(d, spec.get("plausible_oos_r2"), n_sims=n_sims, seed=seed)
    n = len(prior) + 1
    same_test = [p for p in prior if json.loads(p.read_text()).get("test_id") == test_id]
    out = POWER_DIR / key / f"v{n}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        raise RuntimeError(f"{out} exists: power records are never overwritten")
    rec = {"card_id": card_id, "test_id": test_id, "version": n, "version_for_test": len(same_test) + 1,
           "lever_changed": lever or "initial design", "design_file": str(Path(design_file).resolve().relative_to(ROOT)),
           "design_provenance": spec.get("provenance"), "git_sha": head_sha(), "reads_targets": False,
           "plausible_oos_r2": spec.get("plausible_oos_r2"),
           "plausible_justification": spec.get("plausible_justification"), "result": res}
    body = json.dumps(rec, indent=1, default=float)
    out.write_text(body)
    with open(POWER_LOG, "a") as f:
        f.write(f"{card_id}\t{test_id}\tv{n}\t{hashlib.sha256(body.encode()).hexdigest()}\t{head_sha()}\n")
    return out


def cmd_status(a) -> int:
    from src.round2.checks import load_closed, touched_target_windows
    ledger.init_ledger()
    tw = touched_target_windows()
    d = {"head": head_sha()[:12], "trial_count": ledger.trial_count(),
         "trials_by_round": {r: sum(x["round"] == r for x in ledger.read_ledger()) for r in ("1", "2")},
         "holdout_lock_sha256": holdout_lock_sha256(),
         "holdout_lock_text": (ROOT / "governance/holdout.lock").read_text().split("rule:")[0].strip(),
         "closed_tests": [c["run"] for c in load_closed()],
         "round1_earliest_target_window": tw["earliest_window_start"],
         "power_records": {p.name: len(list(p.glob("v*.json"))) for p in sorted(POWER_DIR.glob("*"))} if POWER_DIR.exists() else {},
         "registry_r2_rows": len(ledger.read_registry())}
    print(json.dumps(d, indent=2))
    return 0


def cmd_power(a) -> int:
    out = run_power(Path(a.design), a.sims, a.lever or "")
    r = json.loads(out.read_text())["result"]
    print(json.dumps({"record": str(out.relative_to(ROOT)), "power_at_plausible": r["power_at_plausible"],
                      "passes_power_gate": r["passes_power_gate"], "mde": r["mde_incremental_population_r2"],
                      "mde_median_oos_r2": r["mde_median_oos_r2"]}, indent=1))
    return 0


def cmd_untouched(a) -> int:
    from src.round2.checks import touched_target_windows
    print(json.dumps(touched_target_windows(), indent=1, default=str))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="lab2", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("status").set_defaults(fn=cmd_status)
    s = sp.add_parser("power"); s.add_argument("design"); s.add_argument("--sims", type=int, default=1000)
    s.add_argument("--lever"); s.set_defaults(fn=cmd_power)
    sp.add_parser("untouched").set_defaults(fn=cmd_untouched)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
