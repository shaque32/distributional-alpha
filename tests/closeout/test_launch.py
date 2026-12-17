import json

import pytest

from src.closeout import launch as L
from src.round4 import declog
from src.round4.common import sha256_file
from tests.round4.conftest import REPO


def _brief(rt):
    p = rt / "brief.md"
    p.write_text("do the work\n")
    return p


def test_launch_writes_row_with_brief_sha_before_returning(tmp_repo):
    b = _brief(tmp_repo)
    row = L.launch("builder", "claude-sonnet-5-5", "high", b, rt=tmp_repo)
    rows = L._rows(tmp_repo)
    assert len(rows) == 1 and rows[0]["event"] == "agent_launch"      # already on disk when launch() returned
    assert row["brief_sha256"] == sha256_file(b) == rows[0]["brief_sha256"]
    assert rows[0]["role"] == "builder" and rows[0]["model"] == "claude-sonnet-5-5" and rows[0]["effort"] == "high"
    assert declog.verify(tmp_repo) == []


def test_launch_refuses_missing_brief_and_retrospective_note(tmp_repo):
    with pytest.raises(L.LaunchError):
        L.launch("builder", "m", "high", tmp_repo / "nope.md", rt=tmp_repo)
    with pytest.raises(L.LaunchError):
        L.launch("builder", "m", "high", _brief(tmp_repo), note="logged retrospectively", rt=tmp_repo)
    assert L._rows(tmp_repo) == []


def test_freeze_check_blocks_on_later_retrospective_row(tmp_repo):
    declog.add("agent_launch", "a", "m", "high", None, [], [], "launched; logged retrospectively", tmp_repo)   # row 0
    declog.add("agent_launch", "b", "m", "high", None, [], [], "fine", tmp_repo)                                  # row 1
    assert L.freeze_check(0, tmp_repo) == []                 # the old row is before the cut
    declog.add("agent_launch", "c", "m", "high", None, [], [], "Retrospective entry", tmp_repo)                  # row 2
    assert L.freeze_check(0, tmp_repo) == [2]
    assert L.freeze_check(2, tmp_repo) == []


def test_freeze_check_cli_exit_code(tmp_repo, monkeypatch, capsys):
    monkeypatch.setenv("R4_ROOT", str(tmp_repo))
    declog.add("agent_launch", "a", "m", "high", None, [], [], "x", tmp_repo)
    declog.add("agent_launch", "b", "m", "high", None, [], [], "logged retrospectively", tmp_repo)
    assert L.main(["freeze-check", "--after-row", "0"]) == 1
    assert L.main(["freeze-check", "--after-row", "1"]) == 0


def test_audit_on_temp_log_and_real_log(tmp_repo):
    declog.add("agent_launch", "a", "m", "high", None, [], [], "logged retrospectively by director", tmp_repo)
    declog.add("fetch", "b", "m", None, None, [], [], "ok", tmp_repo)
    a = L.audit(tmp_repo)
    assert a["row_count"] == 2 and a["chain_verified"] and [r["row"] for r in a["retrospective_rows"]] == [0]
    real = L.audit(REPO)
    assert real["chain_verified"] and real["retrospective_row_count"] == 7
    assert [r["row"] for r in real["retrospective_rows"]] == list(range(14, 21))
