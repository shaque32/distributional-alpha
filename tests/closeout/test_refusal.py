import json
import shutil
import subprocess

import pytest

from src.round4 import contract as K
from src.round4 import r4m_years as M
from tests.round4.conftest import REPO


def test_refuse_unless_clean_returns_real_result(tmp_repo):
    st = K.refuse_unless_clean(tmp_repo)
    assert st["clean"] is True and len(st["commit"]) == 40 and st["utc"].endswith("Z")
    assert st["dirty_path_count"] == 0


def test_dirty_tree_refused(tmp_repo):
    (tmp_repo / "new_code.py").write_text("x = 1\n")
    with pytest.raises(K.ContractError, match="dirty"):
        K.refuse_unless_clean(tmp_repo)
    assert K.contract_status(tmp_repo)["clean"] is False


def test_entry_points_refuse_on_dirty_tree(tmp_repo, monkeypatch):
    monkeypatch.setenv("R4_ROOT", str(tmp_repo))
    (tmp_repo / "new_code.py").write_text("x = 1\n")
    with pytest.raises(K.ContractError, match="dirty"):
        M.run(tmp_repo / "nonexistent.zip")
    from src.round4.r4l import power_run as PR
    with pytest.raises(K.ContractError, match="dirty"):
        PR.run(10, 1, 1)
    # nothing was written
    assert not (tmp_repo / "round4" / "gates").exists()
    assert not (tmp_repo / "round4" / "power_log.tsv").exists()


def test_dirty_paths_monkeypatch(monkeypatch, tmp_repo):
    monkeypatch.setattr(K, "dirty_paths", lambda rt: ["a.py"])
    with pytest.raises(K.ContractError):
        K.refuse_unless_clean(tmp_repo)


def test_static_warning_text_is_gone():
    src = (REPO / "src/round4/r4l/power_run.py").read_text()
    assert "builder may not commit" not in src
