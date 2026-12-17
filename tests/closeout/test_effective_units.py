import math

import pytest

from src.closeout import effective_units as E
from tests.round4.conftest import REPO


def test_floors_and_t_bar():
    assert E.normal_floor(150, 0.04) == pytest.approx(0.0125, abs=0.0001)
    assert E.normal_floor(100, 0.06) == pytest.approx(3.8416 * 0.06 / 10)
    assert E.t_bar(10, 0.04) > E.normal_floor(10, 0.04)
    assert E.t_bar(1, 0.04) is None


def test_time_identified_counts():
    ti = E.time_identified()
    assert ti["first_quarter"] == "2027Q2" and ti["last_quarter"] == "2029Q3" and ti["forward_quarters"] == 10
    assert ti["first_month"] == "2027-02" and ti["last_month"] == "2029-11" and ti["monthly_releases"] == 34
    assert "below 12" in ti["flag"]


def test_compute_structure_no_data_and_null_verdicts():
    r = E.compute(REPO)
    assert r["predictor_only"] and r["data_loaded"] == "none"
    assert sorted(r["candidates"]) == list("abcdefg")
    assert all(c["verdict"] is None for c in r["candidates"].values())
    assert r["candidates"]["a"]["status"].startswith("not computed: needs the BLS CE income-quintile")
    assert r["candidates"]["e"]["floor_at_0_04_percent"] == pytest.approx(1.25, abs=0.01)
    for s, n in r["anchor"]["units_needed_normal_floor_equals_anchor"].items():
        assert math.sqrt(n) == pytest.approx(3.8416 * float(s) / 0.0071)
    assert r["bars"]["100"]["0.04"]["normal_floor"] == pytest.approx(3.8416 * 0.04 / 10)


def test_prescreen_logged_once(tmp_path):
    rt = tmp_path
    r = {"commit": "x"}
    assert E.log_prescreen(rt, r) is True
    assert E.log_prescreen(rt, r) is False
    assert len((rt / "closeout/facts/prescreens.jsonl").read_text().splitlines()) == 1
