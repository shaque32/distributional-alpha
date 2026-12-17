"""Round 4 run contract: clean tree, contract tests passed on HEAD, manifest hashes."""
import hashlib
import subprocess

import pytest

from src.round4 import contract as K


def _g(rt, *a):
    subprocess.run(["git", *a], cwd=rt, check=True, capture_output=True)


def _add_tests(rt, body="def test_ok():\n    assert True\n"):
    (rt / "tests").mkdir(exist_ok=True)
    (rt / "tests" / "test_known_answer.py").write_text(body)
    (rt / "tests" / "test_leakage.py").write_text("def test_ok():\n    assert True\n")
    (rt / "input.csv").write_text("a,b\n1,2\n")
    _g(rt, "add", "-A")
    _g(rt, "commit", "-qm", "tests")


def test_contract_pass_and_manifest(tmp_repo):
    _add_tests(tmp_repo)
    res = K.record_tests(tmp_repo)
    assert res["passed"] and res["tests"] == 2 and res["clean_tree"]
    man = K.manifest(7, ["input.csv"], tmp_repo)
    assert man["seed"] == 7
    assert man["lockfile_sha256"] == hashlib.sha256(b"lock\n").hexdigest()
    assert man["inputs_sha256"]["input.csv"] == hashlib.sha256(b"a,b\n1,2\n").hexdigest()
    assert man["contract_tests"]["commit"] == man["commit"]


def test_dirty_tree_refused(tmp_repo):
    _add_tests(tmp_repo)
    K.record_tests(tmp_repo)
    (tmp_repo / "input.csv").write_text("changed\n")
    with pytest.raises(K.ContractError, match="dirty"):
        K.manifest(1, ["input.csv"], tmp_repo)
    (tmp_repo / "input.csv").write_text("a,b\n1,2\n")
    (tmp_repo / "untracked.txt").write_text("x")
    with pytest.raises(K.ContractError, match="dirty"):
        K.check(tmp_repo)


def test_failed_or_stale_tests_refused(tmp_repo):
    _add_tests(tmp_repo, "def test_bad():\n    assert False\n")
    assert not K.record_tests(tmp_repo)["passed"]
    with pytest.raises(K.ContractError, match="not a clean pass"):
        K.check(tmp_repo)
    (tmp_repo / "tests" / "test_known_answer.py").write_text("def test_ok():\n    assert True\n")
    _g(tmp_repo, "commit", "-qam", "fix")
    with pytest.raises(K.ContractError, match="no known-answer"):
        K.check(tmp_repo)                      # record is keyed to the previous commit
    assert K.record_tests(tmp_repo)["passed"]
    K.check(tmp_repo)


def test_missing_input_refused(tmp_repo):
    _add_tests(tmp_repo)
    K.record_tests(tmp_repo)
    with pytest.raises(K.ContractError, match="does not exist"):
        K.manifest(1, ["nope.csv"], tmp_repo)
