"""Round 2 trial ledger and registry (spec v4 sections 4 and 5.5).

round2/trial_ledger.csv carries every counted trial across both rounds: the four Round 1 trials are seeded from
their run directories, and every Round 2 specification run (Stage A, Stage B, exploratory, diagnostics that read
targets) appends one row before its result is computed. Shadow replications and power runs are not trials.
hypotheses/registry_r2.csv holds the Round 2 registered tests, written only by `lab2 register`.
"""
from __future__ import annotations

import csv
import datetime as dt
import glob
import json
from pathlib import Path

from src.conductor.common import ROOT, head_sha

LEDGER = ROOT / "round2/trial_ledger.csv"
REGISTRY = ROOT / "hypotheses/registry_r2.csv"
LEDGER_FIELDS = ["trial", "round", "run_id", "hypothesis_id", "kind", "confirmatory", "reads_targets", "git_sha",
                 "timestamp", "run_dir", "note"]
REGISTRY_FIELDS = ["id", "test_id", "stage", "confirmatory", "timestamp", "git_sha", "card", "predictor", "target",
                   "horizon_months", "sign", "core_baseline", "full_baseline", "sample", "untouched_segment",
                   "threshold", "plausible_oos_r2", "power_at_plausible", "mde_incremental_population_r2",
                   "equivalence_bound_median_oos_r2", "power_record", "reparameterisation_statement"]
MAX_CONFIRMATORY_R2 = 3
MAX_EXPLORATORY_PER_CARD = 3
MAX_EXPLORATORY_TOTAL = 12


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def seed_round1(root: Path = ROOT) -> list[dict]:
    rows = []
    for mf in sorted(glob.glob(str(root / "experiments/*/runs/*/metrics.json"))):
        m = json.loads(Path(mf).read_text())
        if not m.get("trial_counted"):
            continue
        rows.append({"trial": int(m["trial_number"]), "round": 1, "run_id": m["experiment_id"],
                     "hypothesis_id": m["hypothesis_id"], "kind": "confirmatory" if m.get("confirmatory") else "exploratory",
                     "confirmatory": bool(m.get("confirmatory")), "reads_targets": True, "git_sha": "",
                     "timestamp": "", "run_dir": str(Path(mf).parent.relative_to(root)), "note": "Round 1 (seeded)"})
    return sorted(rows, key=lambda r: r["trial"])


def read_ledger(path: Path = LEDGER) -> list[dict]:
    if not path.exists():
        return []
    with open(path) as f:
        return list(csv.DictReader(f))


def init_ledger(path: Path = LEDGER, root: Path = ROOT) -> int:
    if path.exists():
        return len(read_ledger(path))
    rows = seed_round1(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=LEDGER_FIELDS)
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def trial_count(path: Path = LEDGER) -> int:
    return len(read_ledger(path))


def add_trial(run_id: str, hypothesis_id: str, kind: str, confirmatory: bool, run_dir: str, note: str = "",
              path: Path = LEDGER) -> int:
    """Append a counted trial BEFORE its result is computed; returns the new trial number. Enforces the exploratory
    caps (three per card, twelve in total)."""
    if kind not in ("confirmatory", "exploratory", "diagnostic"):
        raise ValueError("kind must be confirmatory, exploratory or diagnostic")
    if kind == "confirmatory" and not confirmatory:
        raise ValueError("a confirmatory trial must have confirmatory=True")
    rows = read_ledger(path)
    if kind == "diagnostic" and sum(r["round"] == "2" and r["kind"] == "diagnostic" for r in rows) >= 3:
        raise RuntimeError("Wave R1 target-reading diagnostics are capped at three")
    if kind == "exploratory":
        r2 = [r for r in rows if r["round"] == "2" and r["kind"] == "exploratory"]
        if len(r2) >= MAX_EXPLORATORY_TOTAL:
            raise RuntimeError("exploratory cap reached (12 in Round 2)")
        if sum(r["hypothesis_id"] == hypothesis_id for r in r2) >= MAX_EXPLORATORY_PER_CARD:
            raise RuntimeError(f"exploratory cap reached for {hypothesis_id} (3 per card)")
    if any(r["run_id"] == run_id for r in rows):
        raise RuntimeError(f"{run_id} already counted: a re-run is a new run id and a new trial")
    n = len(rows) + 1
    with open(path, "a", newline="") as f:
        csv.DictWriter(f, fieldnames=LEDGER_FIELDS).writerow(
            {"trial": n, "round": 2, "run_id": run_id, "hypothesis_id": hypothesis_id, "kind": kind,
             "confirmatory": confirmatory, "reads_targets": True, "git_sha": head_sha(), "timestamp": _now(),
             "run_dir": run_dir, "note": note})
    return n


def read_registry(path: Path = REGISTRY) -> list[dict]:
    if not path.exists():
        return []
    with open(path) as f:
        return list(csv.DictReader(f))


def register(row: dict, path: Path = REGISTRY) -> None:
    rows = read_registry(path)
    if any(r["test_id"] == row["test_id"] for r in rows):
        raise RuntimeError(f"{row['test_id']} is already registered")
    conf_tests = [r for r in rows if str(r["confirmatory"]).lower() == "true"]
    if str(row["confirmatory"]).lower() == "true" and len(conf_tests) >= MAX_CONFIRMATORY_R2:
        # director ruling R0-2: the cap counts confirmatory TESTS (Stage A and Stage B each count), so the Holm
        # family never exceeds C1 + C2 + 3 = 5, the family the power gate simulates
        raise RuntimeError("at most three Round 2 confirmatory tests (Holm family of five)")
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=REGISTRY_FIELDS)
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in REGISTRY_FIELDS} | {"timestamp": _now(), "git_sha": head_sha()})
