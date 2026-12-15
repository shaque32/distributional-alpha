"""Claude Code PostToolUse / SubagentStop hook: writes logs/<agent>.jsonl (spec section 10).

Fields: ts, agent, model, hypothesis_id, action, run_dir, outcome, note. Agents never write these logs.
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def main() -> None:
    try:
        event = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    agent = event.get("agent_type") or "director"
    ti = event.get("tool_input") or {}
    blob = json.dumps(ti)
    hyp = re.search(r"H-[a-z_]+-[0-9]{2}", blob)
    run = re.search(r"experiments/[^\"/]+/runs/[^\"/]+", blob)
    resp = event.get("tool_response")
    outcome = "error" if isinstance(resp, dict) and (resp.get("is_error") or resp.get("error")) else "ok"
    rec = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "agent": agent,
        "agent_id": event.get("agent_id"),
        "model": event.get("model"),
        "hypothesis_id": hyp.group(0) if hyp else None,
        "action": event.get("hook_event_name") + ":" + str(event.get("tool_name")),
        "target": ti.get("file_path") or ti.get("url") or (ti.get("command") or "")[:200] or None,
        "run_dir": run.group(0) if run else None,
        "outcome": outcome,
        "note": None,
    }
    (ROOT / "logs").mkdir(exist_ok=True)
    safe = re.sub(r"[^a-zA-Z0-9_\-]", "_", agent)
    with open(ROOT / f"logs/{safe}.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    sys.exit(0)


if __name__ == "__main__":
    main()
