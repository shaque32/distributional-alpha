"""Tests for the deterministic conductor: hooks, schema, catalog guard, report linter, gates."""
import json
from pathlib import Path

import pytest
import yaml

from src.conductor.cli import lint_text, validate_card
from src.conductor.common import ROOT, is_protected
from src.conductor.hooks.pre_tool_use import decide
from src.ingestion.guard import IngestionRefused, check_entry

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.mark.parametrize("path,expected", [
    ("approvals/gate_0.yaml", True), ("governance/state.json", True), ("templates/x.md", True),
    ("src/conductor/cli.py", True), ("src/gates/gates.py", True), (".claude/settings.json", True),
    ("research/rates_front_end/notes.md", False), ("hypotheses/H-rates_front_end-01.yaml", False)])
def test_protected_paths(path, expected):
    assert is_protected(path) is expected


def ev(tool, role=None, **ti):
    e = {"tool_name": tool, "tool_input": ti}
    if role:
        e["agent_type"], e["agent_id"] = role, f"test-{role}"
    return e


def test_hook_blocks_protected_write_even_for_director():
    assert decide(ev("Write", file_path=str(ROOT / "governance/state.json")))[0] == "block"


def test_hook_approvals_only_director_in_auto_mode():
    mode = yaml.safe_load((ROOT / "governance/approval_mode.yaml").read_text())["mode"]
    expected = "allow" if mode == "director_auto" else "block"
    assert decide(ev("Write", file_path=str(ROOT / "approvals/gate_0.yaml")))[0] == expected
    assert decide(ev("Write", "rates_front_end", file_path="approvals/gate_0.yaml"))[0] == "block"


def test_hook_role_allowlist():
    assert decide(ev("Write", "rates_front_end", file_path="research/rates_front_end/notes.md"))[0] == "allow"
    assert decide(ev("Write", "rates_front_end", file_path="research/consumer_credit/notes.md"))[0] == "block"
    assert decide(ev("Write", "rates_front_end", file_path="hypotheses/H-rates_front_end-01.yaml"))[0] == "allow"
    assert decide(ev("Write", "rates_front_end", file_path="/tmp/elsewhere.txt"))[0] == "block"


def test_hook_no_shell_for_researchers():
    assert decide(ev("Bash", "consumer_credit", command="ls"))[0] == "block"
    assert decide(ev("Bash", "builder", command="cp x governance/state.json"))[0] == "block"


def test_hook_fetch_allowlist_and_budget(tmp_path, monkeypatch):
    counts = ROOT / "logs/fetch_counts.json"
    saved = counts.read_text() if counts.exists() else None
    try:
        if counts.exists():
            counts.unlink()
        assert decide(ev("WebFetch", "rates_front_end", url="https://example.org/"))[0] == "block"
        for _ in range(25):
            assert decide(ev("WebFetch", "rates_front_end", url="https://www.federalreserve.gov/x.htm"))[0] == "allow"
        assert decide(ev("WebFetch", "rates_front_end", url="https://www.federalreserve.gov/x.htm"))[0] == "block"
    finally:
        if saved is None:
            counts.unlink(missing_ok=True)
        else:
            counts.write_text(saved)


def test_schema_accepts_valid_card(tmp_path):
    card = yaml.safe_load((FIXTURES / "valid_card.yaml").read_text())
    p = tmp_path / f"{card['id']}.yaml"
    p.write_text(yaml.safe_dump(card))
    assert validate_card(p) == []


def test_schema_rejects_observed_evidence_without_verified_url(tmp_path):
    card = yaml.safe_load((FIXTURES / "valid_card.yaml").read_text())
    card["evidence"] = [{"type": "observed", "text": "x", "citation_url": "https://www.bls.gov/not-verified"}]
    p = tmp_path / f"{card['id']}.yaml"
    p.write_text(yaml.safe_dump(card))
    assert any("verified_sources" in e for e in validate_card(p, check_citations=True))
    assert validate_card(p) == []


def test_schema_rejects_rates_card_without_channel(tmp_path):
    card = yaml.safe_load((FIXTURES / "valid_card.yaml").read_text())
    card["transmission_channel"] = "not_applicable"
    p = tmp_path / f"{card['id']}.yaml"
    p.write_text(yaml.safe_dump(card))
    assert any("transmission channel" in e for e in validate_card(p))


def test_catalog_guard():
    with pytest.raises(IngestionRefused):
        check_entry({"series_id": "A", "license": "", "tos_url": "u", "redistribution_allowed": "yes"})
    with pytest.raises(IngestionRefused):
        check_entry({"series_id": "A", "license": "l", "tos_url": "u", "redistribution_allowed": "yes", "status": "BLOCKED-PENDING-HUMAN"})
    with pytest.raises(IngestionRefused):
        check_entry({"series_id": "A", "license": "l", "tos_url": "u", "redistribution_allowed": "yes", "cost": "1200 USD"})
    import datetime as dt
    with pytest.raises(IngestionRefused):
        check_entry({"series_id": "A", "license": "l", "tos_url": "u", "redistribution_allowed": "yes"}, end_date=dt.date(2024, 6, 1))
    check_entry({"series_id": "A", "license": "l", "tos_url": "u", "redistribution_allowed": "yes"}, end_date=dt.date(2023, 12, 31))


def test_report_linter():
    assert lint_text("The OOS R2 was 0.031 and t = 3.4.")
    assert lint_text("Effective N is 14 cycles.")
    assert not lint_text("The OOS R2 was {{run:experiments/h1/runs/x/metrics.json#oos_r2}} (see §4.7, H1, Gate 0, wave 2).")


def test_gate_refuses_without_approval_file():
    from src.gates.gates import check_approval
    r = check_approval("approvals/gate_99.yaml", remote=False)
    assert not r.passed
