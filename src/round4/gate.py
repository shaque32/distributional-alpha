"""Round 4 gate command (SPEC_R4 s5.9).

    python -m src.round4.gate record <gate_id> --test-id ID [--test-id ID ...] --fields-file fields.yaml
    python -m src.round4.gate verify

`record` validates the fields against the schema for the gate type, writes round4/gates/<gate_id>.yaml with
`approval_strength: director-auto` and a structured `test_ids` list, commits ONLY that file, then appends
{gate_id, file, file_sha256, commit, utc, prev_row_sha256} to the hash-chained round4/gates/chain.jsonl and commits
that file alone. Records are immutable: an existing gate id is refused.

`require_gate(gate_id, test_id)` is the library check that ingest, run and scoring code call. It refuses unless the
record is committed and unmodified, its commit is an ancestor of HEAD, the chain verifies, the record's decision is
pass, and test_id is an exact element of the structured `test_ids` list. No substring test on prose anywhere.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

from src.round4.common import (ZERO64, canonical_json, git, git_ok, head_sha, root, rules, sha256_bytes,
                               sha256_file, utc_now)

GATE_ID_RE = re.compile(r"^(G0|G_data|G_cards|G_power_[A-Za-z0-9-]+|G1_freeze|G2)$")
DECISIONS = {"pass", "fail", "stop"}

# Required fields per gate type: name -> python type(s). `decision`, `summary` and `evidence` are common.
COMMON = {"decision": str, "summary": str, "evidence": list}
SCHEMAS = {
    "G0": {"search_count_file": str, "trial_count": int, "programme_stop_rule": str},
    "G_data": {"licence_records": list, "buildable": dict},
    "G_cards": {"cards": list, "dropped": list},
    "G_power": {"card_id": str, "power_record": str, "required_power": (int, float),
                "power_at_plausible": (int, float), "passes": bool, "design_version": int},
    "G1_freeze": {"slots": dict, "freeze_files": list, "freeze_commit": str},
    "G2": {"outcome": int, "report": str},
}


class GateError(Exception):
    pass


def gate_type(gate_id: str) -> str:
    if not GATE_ID_RE.match(gate_id):
        raise GateError(f"unknown gate id {gate_id!r}; allowed G0, G_data, G_cards, G_power_<card>, G1_freeze, G2")
    return "G_power" if gate_id.startswith("G_power_") else gate_id


def validate(gate_id: str, fields: dict, test_ids: list[str], rt: Path) -> list[str]:
    """Return a list of schema problems (empty = valid)."""
    probs = []
    gt = gate_type(gate_id)
    if not isinstance(fields, dict):
        return ["fields file must be a YAML mapping"]
    if not test_ids or not all(isinstance(t, str) and t.strip() == t and t for t in test_ids):
        probs.append("at least one non-empty --test-id is required")
    if len(set(test_ids)) != len(test_ids):
        probs.append("duplicate test ids")
    reserved = {"gate_id", "gate_type", "approval_strength", "test_ids", "recorded_utc", "rules_sha256"}
    for k in reserved & set(fields):
        probs.append(f"field {k!r} is set by the gate command, not the fields file")
    for name, typ in {**COMMON, **SCHEMAS[gt]}.items():
        if name not in fields:
            probs.append(f"missing field {name!r}")
        elif not isinstance(fields[name], typ) or (typ in (int, (int, float)) and isinstance(fields[name], bool)):
            probs.append(f"field {name!r} has type {type(fields[name]).__name__}")
    if probs:
        return probs
    if fields["decision"] not in DECISIONS:
        probs.append(f"decision must be one of {sorted(DECISIONS)}")
    for p in fields["evidence"]:
        if not (rt / str(p)).exists():
            probs.append(f"evidence path {p} does not exist")
    if gt == "G_power":
        card = gate_id[len("G_power_"):]
        if fields["card_id"] != card:
            probs.append("card_id does not match the gate id")
        cap = rules(rt)["power"]["design_versions_max_per_card"]
        if not 1 <= fields["design_version"] <= cap:
            probs.append(f"design_version outside 1..{cap}")
        rec_path = rt / fields["power_record"]
        if not rec_path.exists():
            probs.append("power_record does not exist")
        else:
            from src.round4.power import gate_check
            rec = json.loads(rec_path.read_text())
            chk = gate_check(rec, rules(rt))
            if fields["passes"] and not chk["passes"]:
                probs.append("record claims pass but the power record fails the code check: " + "; ".join(chk["problems"]))
            if fields["passes"] != (fields["decision"] == "pass"):
                probs.append("passes and decision disagree")
            for k in ("required_power", "power_at_plausible"):
                if abs(float(fields[k]) - float(chk[k] if chk[k] is not None else -1)) > 1e-12:
                    probs.append(f"{k} does not match the power record")
    if gt == "G2" and fields["outcome"] not in (1, 2, 3):
        probs.append("outcome must be 1, 2 or 3 (SPEC_R4 s0)")
    if gt == "G0" and fields["trial_count"] < rules(rt)["trials"]["ledger_expected_start"]:
        probs.append("trial_count below the ledger start")
    return probs


# ------------------------------------------------------------------------------------------------- chain
def gates_dir(rt: Path) -> Path:
    return rt / "round4" / "gates"


def chain_path(rt: Path) -> Path:
    return gates_dir(rt) / "chain.jsonl"


def read_chain(rt: Path) -> list[tuple[str, dict]]:
    p = chain_path(rt)
    if not p.exists():
        return []
    return [(ln, json.loads(ln)) for ln in p.read_text().splitlines() if ln.strip()]


def verify_chain(rt: Path | None = None) -> list[str]:
    """Re-check the chain. Returns a list of problems (empty = verified)."""
    rt = root(rt)
    probs: list[str] = []
    prev = ZERO64
    seen = set()
    for i, (ln, row) in enumerate(read_chain(rt)):
        if row.get("prev_row_sha256") != prev:
            probs.append(f"row {i}: prev_row_sha256 mismatch")
        prev = sha256_bytes(ln.encode())
        gid, f, c = row.get("gate_id"), row.get("file"), row.get("commit")
        if gid in seen:
            probs.append(f"row {i}: duplicate gate id {gid}")
        seen.add(gid)
        if f != f"round4/gates/{gid}.yaml":
            probs.append(f"row {i}: file path does not match gate id")
            continue
        if not git_ok(rt, "cat-file", "-e", f"{c}^{{commit}}"):
            probs.append(f"row {i}: commit {c} not found")
            continue
        if not git_ok(rt, "merge-base", "--is-ancestor", c, "HEAD"):
            probs.append(f"row {i}: commit {c} is not an ancestor of HEAD")
        changed = git(rt, "diff-tree", "--no-commit-id", "--name-only", "-r", "--root", c).splitlines()
        if changed != [f]:
            probs.append(f"row {i}: commit {c} touches {changed}, not only {f}")
        blob = _show_bytes(rt, f"{c}:{f}")
        if blob is None or sha256_bytes(blob) != row.get("file_sha256"):
            probs.append(f"row {i}: file hash at commit differs from the chain")
        cur = rt / f
        if not cur.exists() or sha256_file(cur) != row.get("file_sha256"):
            probs.append(f"row {i}: working-tree file differs from the chain")
    # the chain file itself must be committed as-is
    p = chain_path(rt)
    if p.exists():
        if git(rt, "status", "--porcelain", "--", str(p.relative_to(rt))):
            probs.append("chain.jsonl has uncommitted changes")
    # every gate record on disk must be in the chain
    for y in sorted(gates_dir(rt).glob("*.yaml")):
        if y.stem not in seen:
            probs.append(f"{y.name} is not in the chain")
    return probs


def _show_bytes(rt: Path, spec: str) -> bytes | None:
    import subprocess
    r = subprocess.run(["git", "show", spec], cwd=rt, capture_output=True)
    return r.stdout if r.returncode == 0 else None


def _commit_only(rt: Path, rel: str, msg: str) -> str:
    git(rt, "add", "--", rel)
    git(rt, "commit", "-q", "-m", msg, "--only", "--", rel)
    return head_sha(rt)


def record(gate_id: str, test_ids: list[str], fields: dict, rt: Path | None = None) -> dict:
    rt = root(rt)
    gt = gate_type(gate_id)
    out = gates_dir(rt) / f"{gate_id}.yaml"
    if out.exists():
        raise GateError(f"{out.relative_to(rt)} exists; gate records are immutable")
    probs = verify_chain(rt)
    if probs:
        raise GateError("chain does not verify before recording: " + "; ".join(probs))
    probs = validate(gate_id, fields, test_ids, rt)
    if probs:
        raise GateError("schema validation failed: " + "; ".join(probs))
    rel = f"round4/gates/{gate_id}.yaml"
    if git(rt, "status", "--porcelain", "--", rel, "round4/gates/chain.jsonl"):
        raise GateError("gate paths have uncommitted changes")
    rules_file = rt / "round4" / "rules.yaml"
    rec = {
        "gate_id": gate_id, "gate_type": gt, "approval_strength": rules(rt)["gates"]["approval_strength"],
        "test_ids": list(test_ids), "recorded_utc": utc_now(),
        "rules_sha256": sha256_file(rules_file), "base_commit": head_sha(rt), **fields,
    }
    if rec["approval_strength"] != "director-auto":
        raise GateError("rules.yaml approval_strength must be director-auto")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("# Written by `python -m src.round4.gate record`. Director-auto record, not owner approval.\n"
                   + yaml.safe_dump(rec, sort_keys=False))
    commit = _commit_only(rt, rel, f"Round 4 gate record {gate_id} (director-auto)")
    rows = read_chain(rt)
    prev = sha256_bytes(rows[-1][0].encode()) if rows else ZERO64
    row = {"gate_id": gate_id, "file": rel, "file_sha256": sha256_file(out), "commit": commit, "utc": utc_now(),
           "prev_row_sha256": prev}
    with open(chain_path(rt), "a") as f:
        f.write(canonical_json(row) + "\n")
    chain_commit = _commit_only(rt, "round4/gates/chain.jsonl", f"Round 4 gate chain: append {gate_id}")
    return {**row, "chain_commit": chain_commit}


def load_record(gate_id: str, rt: Path | None = None) -> dict:
    rt = root(rt)
    return yaml.safe_load((gates_dir(rt) / f"{gate_id}.yaml").read_text())


def require_gate(gate_id: str, test_id: str, rt: Path | None = None, require_pass: bool = True) -> dict:
    """Refuse (GateError) unless the gate record is committed, unmodified, its commit is an ancestor of HEAD, the
    chain verifies, and test_id is an exact element of the record's structured test_ids list."""
    rt = root(rt)
    gate_type(gate_id)
    rel = f"round4/gates/{gate_id}.yaml"
    if not (rt / rel).exists():
        raise GateError(f"refused: no gate record {rel}")
    if not git_ok(rt, "ls-files", "--error-unmatch", "--", rel):
        raise GateError(f"refused: {rel} is not committed")
    if git(rt, "status", "--porcelain", "--", rel):
        raise GateError(f"refused: {rel} has uncommitted changes")
    probs = verify_chain(rt)
    if probs:
        raise GateError("refused: chain does not verify: " + "; ".join(probs))
    rows = [r for _, r in read_chain(rt) if r["gate_id"] == gate_id]
    if not rows:
        raise GateError(f"refused: {gate_id} is not in the chain")
    if not git_ok(rt, "merge-base", "--is-ancestor", rows[0]["commit"], "HEAD"):
        raise GateError("refused: gate commit is not an ancestor of HEAD")
    rec = load_record(gate_id, rt)
    ids = rec.get("test_ids")
    if not isinstance(ids, list) or test_id not in [i for i in ids if isinstance(i, str)]:
        raise GateError(f"refused: {test_id!r} is not in {gate_id}.test_ids")
    if rec.get("approval_strength") != "director-auto":
        raise GateError("refused: approval_strength is not director-auto")
    if require_pass and rec.get("decision") != "pass":
        raise GateError(f"refused: {gate_id} decision is {rec.get('decision')!r}, not pass")
    return {"gate_id": gate_id, "test_id": test_id, "commit": rows[0]["commit"],
            "file_sha256": rows[0]["file_sha256"]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m src.round4.gate")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record")
    r.add_argument("gate_id")
    r.add_argument("--test-id", action="append", required=True)
    r.add_argument("--fields-file", required=True)
    sub.add_parser("verify")
    q = sub.add_parser("require")
    q.add_argument("gate_id")
    q.add_argument("--test-id", required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "record":
            fields = yaml.safe_load(Path(a.fields_file).read_text())
            print(json.dumps(record(a.gate_id, a.test_id, fields), indent=1))
        elif a.cmd == "verify":
            probs = verify_chain()
            print(json.dumps({"verified": not probs, "rows": len(read_chain(root())), "problems": probs}, indent=1))
            return 0 if not probs else 1
        else:
            print(json.dumps(require_gate(a.gate_id, a.test_id), indent=1))
    except GateError as e:
        print(str(e), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
