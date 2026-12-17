import pytest

from src.closeout import power_facts as P
from tests.round4.conftest import REPO


def test_plain_normal_mde_and_power():
    r = P.compute(REPO)
    assert r["recorded_sd_of_estimate"] == pytest.approx(0.009818, abs=1e-6)
    assert r["plain_normal"]["mde"] == pytest.approx(0.0377, abs=1e-4)
    assert r["plain_normal"]["mde"] == pytest.approx(3.8416 * r["recorded_sd_of_estimate"])
    assert r["plain_normal"]["power_at_0_020"] == pytest.approx(0.168, abs=0.002)
    assert r["plain_normal"]["power_at_0_0207"] == pytest.approx(0.186, abs=0.002)
    assert r["plain_normal"]["mde_ratio_to_plausible"] == pytest.approx(1.9, abs=0.05)
    assert r["cr2_recorded"]["mde_ratio_to_plausible"] == pytest.approx(5.1, abs=0.05)


def test_clauses_and_bootstrap_and_proxy():
    r = P.compute(REPO)
    assert r["binding_clause"] == "naics3"
    c = r["clauses"]["naics3"]
    assert c["critical_t"] == pytest.approx(7.81, abs=0.01) and c["df"] == pytest.approx(3.42, abs=0.01)
    assert c["binding"] and c["mde_from_stored_fields"] is None and c["mde_null_reason"]
    b = r["bootstrap_predictor_scenario"]
    assert b["median_effective_units"] == pytest.approx(27.5, abs=0.05)
    assert b["median_df_twoway"] == pytest.approx(12.3, abs=0.05)
    assert b["power"] == pytest.approx(0.039)
    assert r["target_free_proxy_units"]["weighted"] == 14
    assert r["exposure_controls_e5"]["sector_r_squared"] == pytest.approx(0.78, abs=0.01)
    assert r["exposure_controls_e5"]["routine_task_correlation"] == pytest.approx(-0.81, abs=0.01)
