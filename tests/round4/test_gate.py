"""Round 4 gate command: schema, commit-only-the-record, hash chain, require_gate."""
import json
import subprocess

import pytest
import yaml

from src.round4 import gate as G


def _g(rt, *a):
    return subprocess.run(["git", *a], cwd=rt, capture_output=True, text=True, check=True).stdout.strip()


def g0_fields():
    return {"decision": "pass", "summary": "search count recorded", "evidence": ["uv.lock"],
            "search_count_file": "round4/facts/search_count.json", "trial_count": 5,
            "programme_stop_rule": "Round 4 is the last search round (SPEC_R4 s7)"}


def test_record_commits_only_record_and_chain(tmp_repo):
    (tmp_repo / "other.txt").write_text("staged but not part of the gate\n")
    _g(tmp_repo, "add", "other.txt")
    row = G.record("G0", ["R4-programme"], g0_fields(), tmp_repo)
    assert _g(tmp_repo, "diff-tree", "--no-commit-id", "--name-only", "-r", row["commit"]) == "round4/gates/G0.yaml"
    assert _g(tmp_repo, "diff-tree", "--no-commit-id", "--name-only", "-r", row["chain_commit"]) == "round4/gates/chain.jsonl"
    assert "other.txt" in _g(tmp_repo, "diff", "--cached", "--name-only")      # still staged, not committed
    rec = yaml.safe_load((tmp_repo / "round4/gates/G0.yaml").read_text())
    assert rec["approval_strength"] == "director-auto" and rec["test_ids"] == ["R4-programme"]
    assert G.verify_chain(tmp_repo) == []
    assert G.require_gate("G0", "R4-programme", tmp_repo)["commit"] == row["commit"]


def test_chain_links_rows(tmp_repo):
    G.record("G0", ["R4-programme"], g0_fields(), tmp_repo)
    G.record("G_cards", ["R4-L", "R4-M"], {"decision": "pass", "summary": "s", "evidence": [], "cards": ["R4-L"],
                                           "dropped": []}, tmp_repo)
    rows = G.read_chain(tmp_repo)
    import hashlib
    assert rows[0][1]["prev_row_sha256"] == "0" * 64
    assert rows[1][1]["prev_row_sha256"] == hashlib.sha256(rows[0][0].encode()).hexdigest()
    assert G.verify_chain(tmp_repo) == []


def test_require_gate_exact_structured_match(tmp_repo):
    G.record("G_cards", ["R4-L"], {"decision": "pass", "summary": "R4-M is mentioned only in prose", "evidence": [],
                                   "cards": ["R4-L"], "dropped": ["R4-M"]}, tmp_repo)
    G.require_gate("G_cards", "R4-L", tmp_repo)
    for bad in ("R4-M", "R4", "R4-L ", "r4-l"):
        with pytest.raises(G.GateError):
            G.require_gate("G_cards", bad, tmp_repo)


def test_refuses_failed_decision_and_missing(tmp_repo):
    G.record("G_data", ["R4-L"], {"decision": "fail", "summary": "s", "evidence": [], "licence_records": [],
                                  "buildable": {"R4-L": False}}, tmp_repo)
    with pytest.raises(G.GateError):
        G.require_gate("G_data", "R4-L", tmp_repo)
    assert G.require_gate("G_data", "R4-L", tmp_repo, require_pass=False)
    with pytest.raises(G.GateError):
        G.require_gate("G2", "R4-L", tmp_repo)


def test_tampering_detected(tmp_repo):
    G.record("G0", ["R4-programme"], g0_fields(), tmp_repo)
    p = tmp_repo / "round4/gates/G0.yaml"
    p.write_text(p.read_text().replace("R4-programme", "R4-L"))
    with pytest.raises(G.GateError):
        G.require_gate("G0", "R4-L", tmp_repo)
    _g(tmp_repo, "checkout", "--", "round4/gates/G0.yaml")
    # rewrite the record in a later commit: chain hash no longer matches the working file
    p.write_text(p.read_text().replace("R4-programme", "R4-L"))
    _g(tmp_repo, "commit", "-qam", "edit")
    assert G.verify_chain(tmp_repo)
    with pytest.raises(G.GateError):
        G.require_gate("G0", "R4-L", tmp_repo)


def test_chain_row_tamper(tmp_repo):
    G.record("G0", ["R4-programme"], g0_fields(), tmp_repo)
    G.record("G_cards", ["R4-L"], {"decision": "pass", "summary": "s", "evidence": [], "cards": [], "dropped": []},
             tmp_repo)
    c = tmp_repo / "round4/gates/chain.jsonl"
    lines = c.read_text().splitlines()
    row = json.loads(lines[0])
    row["utc"] = "2000-01-01T00:00:00Z"
    lines[0] = json.dumps(row, sort_keys=True, separators=(",", ":"))
    c.write_text("\n".join(lines) + "\n")
    _g(tmp_repo, "commit", "-qam", "tamper")
    assert any("prev_row_sha256" in p for p in G.verify_chain(tmp_repo))


def test_record_not_ancestor_refused(tmp_repo):
    G.record("G0", ["R4-programme"], g0_fields(), tmp_repo)
    first = _g(tmp_repo, "rev-list", "--max-parents=0", "HEAD")
    _g(tmp_repo, "checkout", "-q", "-b", "side", first)
    for f in ("G0.yaml", "chain.jsonl"):
        assert not (tmp_repo / "round4/gates" / f).exists()
    with pytest.raises(G.GateError):
        G.require_gate("G0", "R4-programme", tmp_repo)


def test_schema_validation(tmp_repo):
    f = g0_fields()
    del f["programme_stop_rule"]
    with pytest.raises(G.GateError, match="missing field"):
        G.record("G0", ["x"], f, tmp_repo)
    with pytest.raises(G.GateError, match="unknown gate id"):
        G.record("G9", ["x"], g0_fields(), tmp_repo)
    with pytest.raises(G.GateError, match="test-id"):
        G.record("G0", [], g0_fields(), tmp_repo)
    f = g0_fields() | {"approval_strength": "owner"}
    with pytest.raises(G.GateError, match="set by the gate command"):
        G.record("G0", ["x"], f, tmp_repo)
    G.record("G0", ["x"], g0_fields(), tmp_repo)
    with pytest.raises(G.GateError, match="immutable"):
        G.record("G0", ["x"], g0_fields(), tmp_repo)


def _power_rec(note=False):
    rec = {"kind": "longdiff", "n_sims": 1000, "plausible": 0.1, "required_power": 0.8208,
           "power_at_plausible": 0.9, "at_plausible": {"theta": 0.1, "power": 0.9, "median_effect": 0.1},
           "plausible_search": {"converged": True}, "mde_theta": 0.08,
           "mde_search": {"converged": True, "tol": 0.0005},
           "sensitivity": {"scenarios": {s: {"power": 0.9, "n_draws": 1000} for s in
                                         ("registered", "student_t4", "block_bootstrap_predictor",
                                          "persistent_baseline", "sign_flip_third")}}}
    if note:
        rec["at_plausible"]["note"] = "median did not reach plausible"
    return rec


@pytest.mark.parametrize("note", [False, True])
def test_power_gate_refuses_noted_record(tmp_repo, note):
    p = tmp_repo / "round4/power/R4-L/v1.json"
    p.parent.mkdir(parents=True)
    p.write_text(json.dumps(_power_rec(note)))
    fields = {"decision": "pass", "summary": "s", "evidence": ["round4/power/R4-L/v1.json"], "card_id": "R4-L",
              "power_record": "round4/power/R4-L/v1.json", "required_power": 0.8208, "power_at_plausible": 0.9,
              "passes": True, "design_version": 1}
    if note:
        with pytest.raises(G.GateError, match="note"):
            G.record("G_power_R4-L", ["R4-L"], fields, tmp_repo)
    else:
        G.record("G_power_R4-L", ["R4-L"], fields, tmp_repo)
        assert G.require_gate("G_power_R4-L", "R4-L", tmp_repo)
