"""Decisions-log wrapper (close-out E11).

    python -m src.closeout.launch launch --role R --model M --effort E --brief-file F [--note T]
        writes the agent_launch row (with the brief's sha256) BEFORE returning; the caller starts the agent after it.
    python -m src.closeout.launch freeze-check --after-row N
        exits nonzero if any row with index greater than N has "retrospective" in its note.
    python -m src.closeout.launch audit
        writes closeout/facts/declog_audit.json (rows that say "logged retrospectively", chain verify, row count).

The seven retrospective Round 4 rows are never rewritten; they are listed as a disclosed deviation.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from src.round4 import declog
from src.round4.common import root, sha256_file, utc_now, write_json


class LaunchError(Exception):
    pass


def launch(role: str, model: str, effort: str | None, brief_file: str | Path, note: str = "",
           rt: Path | None = None) -> dict:
    rt = root(rt)
    bf = Path(brief_file)
    bf = bf if bf.is_absolute() else rt / bf
    if not bf.is_file():
        raise LaunchError(f"refused: brief file {brief_file} does not exist")
    if "retrospective" in (note or "").lower():
        raise LaunchError("refused: a launch row may not be written retrospectively")
    probs = declog.verify(rt)
    if probs:
        raise LaunchError("refused: decisions log chain does not verify: " + "; ".join(probs))
    try:
        inp = str(bf.relative_to(rt))
    except ValueError:
        inp = str(bf)
    return declog.add("agent_launch", role, model, effort, sha256_file(bf), [inp], [], note or "row written before launch",
                      rt)


def _rows(rt: Path) -> list[dict]:
    return [json.loads(ln) for ln in declog._rows(declog.log_path(rt))]


def freeze_check(after_row: int, rt: Path | None = None) -> list[int]:
    """Indexes of rows after `after_row` whose note says retrospective (empty list = freeze allowed)."""
    rt = root(rt)
    return [i for i, r in enumerate(_rows(rt)) if i > after_row and "retrospective" in str(r.get("note", "")).lower()]


def audit(rt: Path | None = None) -> dict:
    rt = root(rt)
    rows = _rows(rt)
    retro = [{"row": i, "utc": r["utc"], "role": r.get("role"), "event": r.get("event")}
             for i, r in enumerate(rows) if "logged retrospectively" in str(r.get("note", "")).lower()]
    probs = declog.verify(rt)
    return {"written_utc": utc_now(), "generator": "python -m src.closeout.launch audit",
            "row_count": len(rows), "chain_verified": not probs, "chain_problems": probs,
            "retrospective_rows": retro, "retrospective_row_count": len(retro),
            "disclosure": "These rows were written after the agents started; they are disclosed, not rewritten. "
                          "From the close-out on, a retrospective row blocks any freeze (freeze-check)."}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m src.closeout.launch")
    sub = ap.add_subparsers(dest="cmd", required=True)
    l = sub.add_parser("launch")
    l.add_argument("--role", required=True)
    l.add_argument("--model", required=True)
    l.add_argument("--effort", required=True)
    l.add_argument("--brief-file", required=True)
    l.add_argument("--note", default="")
    f = sub.add_parser("freeze-check")
    f.add_argument("--after-row", type=int, required=True)
    sub.add_parser("audit")
    a = ap.parse_args(argv)
    rt = root()
    try:
        if a.cmd == "launch":
            print(json.dumps(launch(a.role, a.model, a.effort, a.brief_file, a.note, rt)))
            return 0
        if a.cmd == "freeze-check":
            bad = freeze_check(a.after_row, rt)
            print(json.dumps({"freeze_allowed": not bad, "retrospective_rows_after": bad}))
            return 0 if not bad else 1
        res = audit(rt)
        write_json(rt / "closeout" / "facts" / "declog_audit.json", res)
        print(json.dumps({k: res[k] for k in ("row_count", "chain_verified", "retrospective_row_count")}))
        return 0
    except LaunchError as e:
        print(str(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
