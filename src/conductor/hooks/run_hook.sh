#!/usr/bin/env bash
# Runs a lab hook with the project venv. A non-2 exit code from a PreToolUse hook does NOT block in Claude Code,
# so a missing interpreter must exit 2 (fail closed) for the pre-tool hook.
HOOK="$1"
ROOT="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../../.." && pwd)}"
PY="$ROOT/.venv/bin/python"
if [ ! -x "$PY" ]; then
  if [ "$HOOK" = "pre_tool_use" ]; then echo "BLOCKED: lab venv missing; run 'uv sync' first" >&2; exit 2; fi
  exit 0
fi
"$PY" "$ROOT/src/conductor/hooks/$HOOK.py"
rc=$?
if [ "$HOOK" = "pre_tool_use" ] && [ $rc -ne 0 ] && [ $rc -ne 2 ]; then echo "BLOCKED: policy hook crashed (rc=$rc)" >&2; exit 2; fi
exit $rc
