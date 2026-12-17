import json
import subprocess

from src.closeout import contact_scan as C


def _g(rt, *a):
    subprocess.run(["git", *a], cwd=rt, check=True, capture_output=True)


def test_scan_counts_without_leaking_strings(tmp_repo):
    bad = "someone" + "@" + "example.org"
    (tmp_repo / "notes.txt").write_text(f"line one\ncontact {bad} here\nbot noreply@anthropic.com\n")
    (tmp_repo / "governance").mkdir()
    (tmp_repo / "governance" / "x.yaml").write_text(f"a: {bad}\n")
    (tmp_repo / "logs").mkdir()
    (tmp_repo / "logs" / "l.txt").write_text(f"{bad}\n")          # untracked working-tree log
    _g(tmp_repo, "add", "-A")
    _g(tmp_repo, "commit", "-q", "-m", f"msg with {bad}")
    res = C.scan(tmp_repo)
    cats = res["categories"]
    assert cats["tracked_file_in_unprotected_path"]["paths"] == ["notes.txt"] or \
        "notes.txt" in cats["tracked_file_in_unprotected_path"]["paths"]
    assert "governance/x.yaml" in cats["tracked_file_in_protected_path"]["paths"]
    assert cats["commit_message"]["matches"] == 1
    assert cats["commit_metadata"]["matches"] >= 1       # the fixture's author address is a non-bot address
    assert res["allowed_bot_identity_counts"]["in_files"] == 1
    assert res["_line_numbers_for_director"]["notes.txt"] == [2]
    assert bad not in json.dumps(res) and "example.org" not in json.dumps(res)
