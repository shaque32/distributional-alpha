"""Claude Code PreToolUse hook. Exit code 2 blocks the tool call and shows stderr to the agent.

Checks, in order: protected paths, per-role write allowlist, shell access, web fetch domain allowlist and
per-agent fetch budget. Every decision is appended to logs/hooks.jsonl. Fails closed on internal errors for
write and fetch tools.
"""
from __future__ import annotations

import fnmatch
import json
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

WRITE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
FETCH_TOOLS = {"WebFetch"}


def _log(rec: dict) -> None:
    (ROOT / "logs").mkdir(exist_ok=True)
    with open(ROOT / "logs/hooks.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")


def _block(rec: dict, msg: str) -> None:
    rec.update(outcome="blocked", note=msg)
    _log(rec)
    print(f"BLOCKED by lab policy: {msg}", file=sys.stderr)
    sys.exit(2)


def _rel(path: str) -> str:
    p = Path(path)
    if p.is_absolute():
        try:
            return p.resolve().relative_to(ROOT).as_posix()
        except ValueError:
            return "OUTSIDE_REPO:" + p.as_posix()
    return p.as_posix()


def decide(event: dict) -> tuple[str, str]:
    """Return (outcome, note). outcome is 'allow' or 'block'. Pure function for tests."""
    import yaml
    from src.conductor.common import is_protected

    tool = event.get("tool_name", "")
    ti = event.get("tool_input") or {}
    role = event.get("agent_type") or "director"
    roles = yaml.safe_load((ROOT / "governance/roles.yaml").read_text())
    spec = roles.get(role)

    if tool in WRITE_TOOLS:
        rel = _rel(ti.get("file_path") or ti.get("notebook_path") or "")
        if rel.startswith("OUTSIDE_REPO:") and role != "director":
            return "block", f"{role} may not write outside the repository ({rel})"
        if rel.startswith("approvals/") and role == "director":
            mode = yaml.safe_load((ROOT / "governance/approval_mode.yaml").read_text()).get("mode")
            if mode == "director_auto":
                return "allow", "director decision record (director_auto mode)"
        if is_protected(rel):
            return "block", f"{rel} is a protected path; only a human commit may change it"
        if spec is None:
            return "block", f"unknown role {role!r}; no write allowlist"
        if not any(fnmatch.fnmatch(rel, g) for g in spec["writes"]):
            return "block", f"{role} may write only {spec['writes']}, not {rel}"
    if tool == "Bash":
        if spec is None or not spec.get("shell"):
            return "block", f"{role} has no shell access"
        cmd = ti.get("command", "")
        from src.conductor.common import protected_paths
        writey = any(t in cmd for t in (">", "tee ", "mv ", "cp ", "rm ", "sed -i", "truncate", "chmod", "git commit", "git push", "git reset", "git checkout"))
        if writey and any(p.rstrip("/") in cmd for p in protected_paths()):
            return "block", "shell command appears to modify a protected path"
        if "git push" in cmd and role != "director":
            return "block", f"{role} may not push"
    if tool in FETCH_TOOLS:
        url = ti.get("url", "")
        host = (urlparse(url).hostname or "").lower()
        allow = yaml.safe_load((ROOT / "governance/fetch_allowlist.yaml").read_text())
        if not any(host == d or host.endswith("." + d) for d in allow["domains"]):
            return "block", f"domain {host!r} is not on governance/fetch_allowlist.yaml"
        if any(b in url.lower() for b in allow.get("blocked_patterns", [])):
            return "block", "URL looks like an authenticated or account endpoint"
        budgets = yaml.safe_load((ROOT / "governance/budgets.yaml").read_text())
        key = event.get("agent_id") or role
        counts_path = ROOT / "logs/fetch_counts.json"
        counts = json.loads(counts_path.read_text()) if counts_path.exists() else {}
        if counts.get(key, 0) >= budgets["max_web_fetches_per_agent"]:
            return "block", f"web fetch budget of {budgets['max_web_fetches_per_agent']} reached for {key}"
        counts[key] = counts.get(key, 0) + 1
        counts_path.parent.mkdir(exist_ok=True)
        counts_path.write_text(json.dumps(counts, indent=2))
    return "allow", ""


def main() -> None:
    event = json.load(sys.stdin)
    rec = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "event": "PreToolUse",
        "agent": event.get("agent_type") or "director",
        "agent_id": event.get("agent_id"),
        "session_id": event.get("session_id"),
        "tool": event.get("tool_name"),
    }
    try:
        outcome, note = decide(event)
    except Exception as e:  # fail closed for risky tools
        if event.get("tool_name") in WRITE_TOOLS | FETCH_TOOLS | {"Bash"}:
            _block(rec, f"policy hook error, failing closed: {e}")
        outcome, note = "allow", f"hook error on non-risky tool: {e}"
    if outcome == "block":
        _block(rec, note)
    rec.update(outcome="allow", note=note)
    _log(rec)
    sys.exit(0)


if __name__ == "__main__":
    main()
