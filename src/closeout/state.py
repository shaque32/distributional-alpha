"""Close-out state (spec s4 item 7), written by code from the ledger.

    python -m src.closeout.state      # writes closeout/state.json; refuses if the ledger count is not 5

governance/state.json is only read; its staleness is listed in `governance_state_stale`, never edited.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from src.round4.common import head_sha, root, sha256_file, utc_now, write_json
from src.round4.state import read_ledger

EXPECTED_TRIALS = 5


class CloseoutStateError(Exception):
    pass


def _stale(rt: Path, n: int) -> dict:
    gp = rt / "governance" / "state.json"
    mism = []
    if gp.exists():
        g = json.loads(gp.read_text())
        if g.get("trial_count") != n:
            mism.append({"field": "trial_count", "governance_value": g.get("trial_count"), "ledger_value": n})
        locked = (g.get("holdout") or {}).get("locked")
        lock_exists = (rt / "governance" / "holdout.lock").exists()
        if locked is not True and lock_exists:
            mism.append({"field": "holdout.locked", "governance_value": locked,
                         "actual": "governance/holdout.lock is committed (sealed)"})
    return {"file": "governance/state.json", "edited": False, "owner_action": True,
            "stale": bool(mism), "mismatches": mism}


def build(rt: Path | None = None) -> dict:
    rt = root(rt)
    rows = read_ledger(rt)
    n = len(rows)
    if n != EXPECTED_TRIALS:
        raise CloseoutStateError(f"refused: ledger has {n} trials, expected {EXPECTED_TRIALS}")
    spent = [r["run_id"] for r in rows if str(r["confirmatory"]).strip().lower() in ("true", "1", "yes")]
    prev = json.loads((rt / "round4" / "state.json").read_text())
    lock = rt / "governance" / "holdout.lock"
    return {
        "schema": "closeout-state-v1", "written_utc": utc_now(), "commit": head_sha(rt),
        "generator": "python -m src.closeout.state",
        "programme_status": "closed on free data",
        "ledger": {"files": [l for l in ("round2/trial_ledger.csv", "round3/trial_ledger.csv",
                                         "round4/trial_ledger.csv") if (rt / l).exists()],
                   "sha256": {l: sha256_file(rt / l) for l in ("round2/trial_ledger.csv", "round3/trial_ledger.csv",
                                                               "round4/trial_ledger.csv") if (rt / l).exists()}},
        "trials": n,
        "slots": {"total": 5, "spent": spent,
                  "slot_4": "reserved, unspent", "slot_5": "reserved, unspent",
                  "spent_count": len(spent), "reserved_unspent_count": 5 - len(spent)},
        "holdout": {"lock_file_sha256": sha256_file(lock), "sealed_start": "2024-01-01",
                    "status": "sealed; no forward test registered"},
        "known_defects": prev.get("known_defects", []),
        "known_defects_source": "round4/state.json known_defects",
        "governance_state_stale": _stale(rt, n),
    }


def main(argv=None) -> int:
    rt = root()
    try:
        res = build(rt)
    except CloseoutStateError as e:
        print(str(e), file=sys.stderr)
        return 1
    write_json(rt / "closeout" / "state.json", res)
    print(json.dumps({k: res[k] for k in ("trials", "slots", "programme_status")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
