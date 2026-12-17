import json
import shutil

import pytest

from src.closeout import state as S
from tests.round4.conftest import REPO


def test_state_on_real_ledger():
    s = S.build(REPO)
    assert s["trials"] == 5 and s["programme_status"] == "closed on free data"
    assert s["slots"]["spent"] == ["C1", "C2", "R3-state-01"]
    assert s["slots"]["slot_4"] == s["slots"]["slot_5"] == "reserved, unspent"
    assert len(s["holdout"]["lock_file_sha256"]) == 64
    fields = {m["field"] for m in s["governance_state_stale"]["mismatches"]}
    assert fields == {"trial_count", "holdout.locked"} and s["governance_state_stale"]["edited"] is False
    assert s["known_defects"] == json.loads((REPO / "round4/state.json").read_text())["known_defects"]


def test_refuses_when_ledger_count_not_5(tmp_path):
    rt = tmp_path / "r"
    (rt / "round2").mkdir(parents=True)
    shutil.copy(REPO / "round2/trial_ledger.csv", rt / "round2/trial_ledger.csv")
    lines = (rt / "round2/trial_ledger.csv").read_text().splitlines()
    (rt / "round2/trial_ledger.csv").write_text("\n".join(lines[:-1]) + "\n")
    with pytest.raises(S.CloseoutStateError, match="expected 5"):
        S.build(rt)
