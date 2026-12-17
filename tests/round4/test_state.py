"""round4/state.json reconciler."""
import shutil
import subprocess

import pytest

from src.round4 import state as S
from tests.round4.conftest import REPO


def test_real_repo_reconciles_without_writing():
    st = S.reconcile(REPO, write=False)
    assert st["trial_count"] == 5
    assert st["trial_5_recorded_in"] == "round2/trial_ledger.csv"
    assert st["slots"]["spent"] == ["C1", "C2", "R3-state-01"] and st["slots"]["remaining"] == 2
    assert any("governance/state.json trial_count 4" in d for d in st["known_defects"])


def _mini(rt):
    (rt / "round2").mkdir()
    shutil.copy(REPO / "round2/trial_ledger.csv", rt / "round2/trial_ledger.csv")
    (rt / "governance").mkdir()
    shutil.copy(REPO / "governance/holdout.lock", rt / "governance/holdout.lock")
    shutil.copy(REPO / "governance/state.json", rt / "governance/state.json")
    for rd in ("experiments/C1/runs/20261216T033935Z", "experiments/C2/runs/20261216T034055Z",
               "experiments/C1x_h15/runs/20261216T035133Z", "experiments/C2x_residual_core/runs/20261216T035223Z",
               "round3/runs/R3-state-01"):
        (rt / rd).mkdir(parents=True)
        (rt / rd / "x").write_text("x")
    subprocess.run(["git", "add", "-A"], cwd=rt, check=True)
    subprocess.run(["git", "commit", "-qm", "m"], cwd=rt, check=True)


def test_writes_state(tmp_repo):
    _mini(tmp_repo)
    st = S.reconcile(tmp_repo)
    assert (tmp_repo / "round4/state.json").exists() and st["reconciled"]


def test_unledgered_run_dir_fails(tmp_repo):
    _mini(tmp_repo)
    (tmp_repo / "round4/runs/R4-L").mkdir(parents=True)
    with pytest.raises(S.StateError, match="no ledger row"):
        S.reconcile(tmp_repo)


def test_ledger_gap_and_slot_mismatch_fail(tmp_repo):
    _mini(tmp_repo)
    p = tmp_repo / "round2/trial_ledger.csv"
    lines = p.read_text().splitlines()
    p.write_text("\n".join(lines[:-1]) + "\n")           # drop trial 5
    with pytest.raises(S.StateError) as e:
        S.reconcile(tmp_repo)
    assert "fewer than" in str(e.value) and "slots" in str(e.value)


def test_previous_state_above_ledger_fails(tmp_repo):
    _mini(tmp_repo)
    S.reconcile(tmp_repo)
    sp = tmp_repo / "round4/state.json"
    sp.write_text(sp.read_text().replace('"trial_count": 5', '"trial_count": 6'))
    with pytest.raises(S.StateError, match="exceeds ledger"):
        S.reconcile(tmp_repo)
