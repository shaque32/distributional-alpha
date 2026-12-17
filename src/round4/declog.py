"""Decisions log (SPEC_R4 s5.9): one JSON line in logs/decisions.jsonl per agent launch, fetch, gate and run.

    python -m src.round4.declog add --event agent_launch --role builder --model claude-opus-5-5 --effort xhigh \
        --brief-file brief.md --input path ... --output path ... [--note text]
    python -m src.round4.declog verify

Each row: utc, event, role, model, effort, brief_sha256, inputs (path -> sha256), outputs, commit, note,
prev_row_sha256 (sha256 of the previous line; the log is hash-chained).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from src.round4.common import (ZERO64, canonical_json, head_sha, root, rules, sha256_bytes, sha256_file,
                               utc_now)

EVENTS = {"agent_launch", "fetch", "gate", "run", "power", "scoring", "other"}


def log_path(rt: Path) -> Path:
    return rt / rules(rt)["logs"]["decisions"]


def _rows(p: Path) -> list[str]:
    return [ln for ln in p.read_text().splitlines() if ln.strip()] if p.exists() else []


def add(event: str, role: str, model: str, effort: str | None, brief_sha256: str | None,
        inputs: list[str], outputs: list[str], note: str = "", rt: Path | None = None) -> dict:
    rt = root(rt)
    if event not in EVENTS:
        raise ValueError(f"event must be one of {sorted(EVENTS)}")
    if not role or not model:
        raise ValueError("role and model are required")
    ins = {}
    for p in inputs:
        full = Path(p) if Path(p).is_absolute() else rt / p
        ins[str(p)] = sha256_file(full) if full.is_file() else None
    lp = log_path(rt)
    rows = _rows(lp)
    row = {"utc": utc_now(), "event": event, "role": role, "model": model, "effort": effort,
           "brief_sha256": brief_sha256, "inputs": ins, "outputs": list(outputs), "commit": head_sha(rt),
           "note": note, "prev_row_sha256": sha256_bytes(rows[-1].encode()) if rows else ZERO64}
    lp.parent.mkdir(parents=True, exist_ok=True)
    with open(lp, "a") as f:
        f.write(canonical_json(row) + "\n")
    return row


def verify(rt: Path | None = None) -> list[str]:
    rt = root(rt)
    prev, probs = ZERO64, []
    for i, ln in enumerate(_rows(log_path(rt))):
        if json.loads(ln).get("prev_row_sha256") != prev:
            probs.append(f"row {i}: prev_row_sha256 mismatch")
        prev = sha256_bytes(ln.encode())
    return probs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m src.round4.declog")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a_ = sub.add_parser("add")
    a_.add_argument("--event", required=True, choices=sorted(EVENTS))
    a_.add_argument("--role", required=True)
    a_.add_argument("--model", required=True)
    a_.add_argument("--effort")
    g = a_.add_mutually_exclusive_group()
    g.add_argument("--brief-file")
    g.add_argument("--brief-text")
    a_.add_argument("--input", action="append", default=[])
    a_.add_argument("--output", action="append", default=[])
    a_.add_argument("--note", default="")
    sub.add_parser("verify")
    a = ap.parse_args(argv)
    if a.cmd == "verify":
        probs = verify()
        print(json.dumps({"verified": not probs, "problems": probs}))
        return 0 if not probs else 1
    brief = (sha256_file(a.brief_file) if a.brief_file else
             sha256_bytes(a.brief_text.encode()) if a.brief_text is not None else None)
    print(json.dumps(add(a.event, a.role, a.model, a.effort, brief, a.input, a.output, a.note)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
