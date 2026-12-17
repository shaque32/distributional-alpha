"""Decisions log: required fields and hash chain."""
import json

from src.round4 import declog as L


def test_add_and_verify(tmp_repo):
    (tmp_repo / "in.txt").write_text("x")
    r1 = L.add("agent_launch", "builder", "claude-opus-5-5", "xhigh", "ab" * 32, ["in.txt"], ["src/round4"], rt=tmp_repo)
    r2 = L.add("gate", "director", "claude-opus-5-5", "high", None, [], ["round4/gates/G0.yaml"], rt=tmp_repo)
    assert r1["prev_row_sha256"] == "0" * 64 and r2["prev_row_sha256"] != r1["prev_row_sha256"]
    lines = (tmp_repo / "logs/decisions.jsonl").read_text().splitlines()
    row = json.loads(lines[0])
    for k in ("utc", "role", "model", "effort", "brief_sha256", "inputs", "outputs", "commit"):
        assert k in row
    assert len(row["commit"]) == 40
    assert L.verify(tmp_repo) == []
    lines[0] = lines[0].replace("builder", "director")
    (tmp_repo / "logs/decisions.jsonl").write_text("\n".join(lines) + "\n")
    assert L.verify(tmp_repo)


def test_bad_event_rejected(tmp_repo):
    import pytest
    with pytest.raises(ValueError):
        L.add("lunch", "builder", "m", None, None, [], [], rt=tmp_repo)
