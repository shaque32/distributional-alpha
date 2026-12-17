"""Round 4 state reconciler (SPEC_R4 s5.9).

    python -m src.round4.state reconcile

Reads the trial ledger (round2/trial_ledger.csv, which Round 3 appended trial 5 to, plus round3/trial_ledger.csv and
round4/trial_ledger.csv if they ever exist), cross-checks it against run directories on disk, rules.yaml slots and
caps and any previous round4/state.json, and writes round4/state.json. Exits non-zero (and writes nothing) if any
count disagrees. governance/state.json is conductor-owned and is only read: its staleness is reported as a known
defect, never edited.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import yaml

from src.round4.common import head_sha, root, rules, sha256_file, utc_now, write_json

LEDGERS = ("round2/trial_ledger.csv", "round3/trial_ledger.csv", "round4/trial_ledger.csv")
RUN_GLOBS = ("experiments/*/runs/*", "round3/runs/*", "round4/runs/*")


class StateError(Exception):
    pass


def _bool(v) -> bool:
    return str(v).strip().lower() in ("true", "1", "yes")


def read_ledger(rt: Path) -> list[dict]:
    rows = []
    for rel in LEDGERS:
        p = rt / rel
        if p.exists():
            for r in csv.DictReader(open(p)):
                rows.append({**r, "_ledger": rel})
    return rows


def reconcile(rt: Path | None = None, write: bool = True) -> dict:
    rt = root(rt)
    R = rules(rt)
    rows = read_ledger(rt)
    problems: list[str] = []
    nums = [int(r["trial"]) for r in rows]
    if nums != list(range(1, len(rows) + 1)):
        problems.append(f"trial numbers are not 1..{len(rows)} in order: {nums}")
    n = len(rows)
    if n < R["trials"]["ledger_expected_start"]:
        problems.append(f"ledger has {n} trials, fewer than rules.trials.ledger_expected_start "
                        f"{R['trials']['ledger_expected_start']}")
    conf = [r for r in rows if _bool(r["confirmatory"])]
    conf_kind = [r for r in rows if r["kind"].strip() == "confirmatory"]
    if [r["trial"] for r in conf] != [r["trial"] for r in conf_kind]:
        problems.append("confirmatory flag and kind column disagree")
    slots_ledger = [r["run_id"] for r in conf]
    slots_rules = list(R["alpha"]["slots_spent"]) + [s for s in (R["alpha"].get("slots_round4_spent") or [])]
    if slots_ledger != slots_rules:
        problems.append(f"confirmatory slots in ledger {slots_ledger} != rules.alpha.slots_spent {slots_rules}")
    if len(slots_ledger) > R["alpha"]["slots_total"]:
        problems.append("more confirmatory trials than alpha slots")
    r4 = [r for r in rows if r["round"].strip() == "4"]
    r4_conf = sum(_bool(r["confirmatory"]) for r in r4)
    r4_expl = sum((not _bool(r["confirmatory"])) and _bool(r["reads_targets"]) for r in r4)
    if r4_conf > R["trials"]["confirmatory_max"]:
        problems.append("Round 4 confirmatory trials exceed the cap")
    if r4_expl > R["trials"]["exploratory_outcome_max"]:
        problems.append("Round 4 exploratory outcome trials exceed the cap")
    # run directories on disk versus ledger rows
    ledger_dirs = {r["run_dir"].strip().rstrip("/") for r in rows}
    disk_dirs = {str(p.relative_to(rt)) for g in RUN_GLOBS for p in rt.glob(g) if p.is_dir()}
    for d in sorted(ledger_dirs - disk_dirs):
        problems.append(f"ledger run_dir {d} not found on disk")
    for d in sorted(disk_dirs - ledger_dirs):
        problems.append(f"run directory {d} has no ledger row")
    # previous state may not exceed the ledger (trials are never removed)
    sp = rt / "round4" / "state.json"
    if sp.exists():
        prev = json.loads(sp.read_text())
        if int(prev.get("trial_count", 0)) > n:
            problems.append(f"previous round4/state.json trial_count {prev['trial_count']} exceeds ledger {n}")
    # holdout
    lock = rt / "governance" / "holdout.lock"
    lockd = yaml.safe_load(lock.read_text()) if lock.exists() else {}
    if str(lockd.get("holdout_start")) != str(R["holdout"]["sealed_start"]):
        problems.append("holdout.lock holdout_start differs from rules.holdout.sealed_start")
    t_reg = None
    witnesses = sorted((rt / "round4" / "forward").glob("*/witness.json")) if (rt / "round4" / "forward").exists() else []
    if witnesses:
        t_reg = sorted(json.loads(w.read_text()).get("created_at") for w in witnesses)[0]
    owner = rt / "round4" / "decisions" / "owner_holdout_amendment.md"
    defects = []
    gs = rt / "governance" / "state.json"
    if gs.exists():
        g = json.loads(gs.read_text())
        if g.get("trial_count") != n:
            defects.append(f"governance/state.json trial_count {g.get('trial_count')} != ledger {n} (stale; "
                           "conductor-owned, not edited; SPEC_R4 C7)")
        if g.get("holdout", {}).get("locked") is False:
            defects.append("governance/state.json holdout.locked is false although governance/holdout.lock is "
                           "committed (stale)")
        defects.append(f"governance/state.json current_wave {g.get('current_wave')!r} is a Round 1 wave label")
    if lockd.get("holdout_end") == "present":
        defects.append("governance/holdout.lock says holdout_end: present; owner decision ends it at T_reg "
                       "(owner action to amend the wording)")
    state = {
        "schema": "round4-state-v1",
        "written_utc": utc_now(), "commit": head_sha(rt),
        "ledgers_read": [l for l in LEDGERS if (rt / l).exists()],
        "ledger_sha256": {l: sha256_file(rt / l) for l in LEDGERS if (rt / l).exists()},
        "trial_count": n,
        "trials_by_round": {rd: sum(r["round"].strip() == rd for r in rows) for rd in sorted({r["round"].strip() for r in rows})},
        "trial_5_recorded_in": next((r["_ledger"] for r in rows if r["trial"] == "5"), None),
        "confirmatory_trials": len(conf),
        "slots": {"total": R["alpha"]["slots_total"], "slot_alpha": R["alpha"]["slot_alpha"],
                  "spent": slots_ledger, "remaining": R["alpha"]["slots_total"] - len(slots_ledger),
                  "round4_assignment": {"slot4": R["alpha"]["slot4"], "slot5_order": R["alpha"]["slot5_order"]}},
        "round4_trials": {"confirmatory": r4_conf, "exploratory_outcome": r4_expl,
                          "caps": {"confirmatory": R["trials"]["confirmatory_max"],
                                   "exploratory_outcome": R["trials"]["exploratory_outcome_max"]}},
        "holdout": {"lock_file_sha256": sha256_file(lock) if lock.exists() else None,
                    "sealed_start": R["holdout"]["sealed_start"], "sealed_end": "T_reg",
                    "t_reg": t_reg, "status": "sealed from 2024-01-01; no forward test registered" if t_reg is None
                    else f"sealed 2024-01-01 to {t_reg}; forward periods after T_reg readable by frozen scoring code",
                    "owner_decision": str(owner.relative_to(rt)) if owner.exists() else None,
                    "owner_decision_sha256": sha256_file(owner) if owner.exists() else None},
        "known_defects": defects,
        "reconciled": not problems, "problems": problems,
    }
    if problems:
        raise StateError("state does not reconcile with the ledger: " + "; ".join(problems))
    if write:
        write_json(sp, state)
    return state


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m src.round4.state")
    ap.add_argument("cmd", choices=["reconcile"])
    ap.parse_args(argv)
    try:
        print(json.dumps(reconcile(), indent=1))
    except StateError as e:
        print(str(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
