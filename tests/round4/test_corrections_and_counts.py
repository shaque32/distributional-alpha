"""C1-C10 re-derivation and the Gate 0 search count, on the real repository (read-only)."""
import json

import pytest

from src.round4 import corrections as C
from src.round4 import search_count as Q
from tests.round4.conftest import REPO


def test_corrections_verified():
    items = C.checks(REPO)
    assert all(items[f"C{i}"]["verified"] for i in range(1, 11))
    assert items["C11"]["verified"] is None


def test_r3_bound_replicates_stored_numbers():
    rb = C.realised_bound_r3(REPO)
    r = json.loads((REPO / "round3/runs/R3-state-01/result.json").read_text())
    b, z = r["coef_on_registered_sign_scale"], r["z_conservative"]
    dk = rb["bounds"]["driscoll_kraay_from_stored_z"]
    assert dk["upper_bound_coef"] == pytest.approx(b + 1.6448536269514722 * b / z)
    k = r["in_sample_incremental_r2"] / b ** 2
    assert dk["upper_bound_effect"] == pytest.approx(k * dk["upper_bound_coef"] ** 2)
    assert "not a trial" in rb["status"]


def test_search_count():
    res = Q.count(REPO)
    t = res["totals"]
    assert t["trials"] == 5
    assert t["cards_written"] == sum(v["cards_written"] for v in res["by_round"].values())
    assert res["by_round"]["3"]["power_tests"]["power_log_rows"] == 5
    assert res["deflated_sharpe_trial_count"] == max(t["trials"], t["card_tests_reaching_a_power_gate"])
