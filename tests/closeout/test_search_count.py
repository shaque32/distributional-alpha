import json
import subprocess
import sys

from src.closeout import search_count as S
from tests.round4.conftest import REPO


def test_old_output_disagrees():
    old = json.loads((REPO / "round4/facts/search_count.json").read_text())
    gated = old["card_tests_reaching_a_power_gate"]
    assert "utc" in gated or old["totals"]["card_tests_reaching_a_power_gate"] == 26 \
        or old["totals"]["cards_written"] == 44
    assert old["totals"]["card_tests_reaching_a_power_gate"] != 24
    assert old["totals"]["cards_written"] != 43


def test_new_generator_gives_24_and_43():
    res = S.count(REPO)
    assert res["totals"]["card_tests_reaching_a_power_gate"] == 24
    assert res["totals"]["cards_written"] == 43
    assert res["deflated_sharpe_trial_count"] == 24
    assert res["totals"]["trials"] == 5
    blob = json.dumps(res["by_round"])
    assert '"utc"' not in blob and "test_id" not in blob
    for rd in res["by_round"].values():
        for t in rd["card_tests"]:
            assert t not in ("utc", "test_id", "card") and not t.startswith("20")
    rf = json.loads((REPO / "round4/report_facts.json").read_text())["search_corrected"]
    assert (res["totals"]["cards_written"], res["totals"]["card_tests_reaching_a_power_gate"]) == \
        (rf["cards_total"], rf["card_tests_total"])
    assert "R4-F" not in json.dumps([v["card_files_written"] for v in res["by_round"].values()])


def test_old_cli_refuses():
    r = subprocess.run([sys.executable, "-m", "src.round4.search_count"], cwd=REPO, capture_output=True, text=True)
    assert r.returncode != 0 and "closeout.search_count" in r.stderr
