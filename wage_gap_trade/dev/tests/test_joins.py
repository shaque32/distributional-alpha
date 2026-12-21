import datetime as dt
import math
import os

import pytest

from wgtdev import cal, config, loaders, split
from wgtdev.guard import AccessGuard
from wgtdev.joins import WageIndex, norm_industry

S = split.build_split()


@pytest.fixture(scope="module")
def wi():
    rows, _ = loaders.load_wage_dev(AccessGuard(S))
    return WageIndex(rows), rows


def test_four_digit_only():
    assert norm_industry("4521") == "452100"
    assert norm_industry("623100") == "623100"
    assert norm_industry("452000") is None       # 3-digit series published inside the 4-digit file
    assert norm_industry("4520") is None
    assert norm_industry("45") is None
    assert norm_industry("4450A1") is None       # OES aggregate
    assert norm_industry("623110") is None       # 6-digit code is not a 4-digit group


@pytest.mark.parametrize("hh,mm,expect", [(9, 30, "M2014"), (9, 59, "M2014"), (10, 0, "M2014"),
                                          (10, 1, "M2015"), (16, 5, "M2015")])
def test_release_day_edges(wi, hh, mm, expect):
    w, _ = wi
    usable = cal.et(dt.date(2016, 3, 30), hh, mm)        # M2015 released 2016-03-30 10:00 ET
    assert w.locked_vintage(usable) == expect


def test_release_day_join_and_schedule(wi):
    w, _ = wi
    sch = cal.schedule()
    a = w.join("6231", cal.et(dt.date(2016, 3, 30), 9, 30))
    b = w.join("6231", cal.et(dt.date(2016, 3, 30), 16, 5))
    assert a["vintage"] == "M2014" and b["vintage"] == "M2015"
    assert a["G"] != b["G"]
    pa, pb = sch.plan(cal.et(dt.date(2016, 3, 30), 9, 30)), sch.plan(cal.et(dt.date(2016, 3, 30), 16, 5))
    assert pa["reaction_session"] == "2016-03-30" and pa["entry_date"] == "2016-03-31"
    assert pb["reaction_session"] == "2016-03-31" and pb["entry_date"] == "2016-04-01"
    assert cal.add_sessions(dt.date.fromisoformat(pb["entry_date"]), 19).isoformat() == pb["exit_date"]


def test_good_friday_release(wi):
    w, _ = wi
    # M2012 released Good Friday 2013-03-29 10:00 (NYSE closed); a 16:05 announcement that day uses M2012
    j = w.join("6231", cal.et(dt.date(2013, 3, 29), 16, 5))
    assert j["vintage"] == "M2012"
    p = cal.schedule().plan(cal.et(dt.date(2013, 3, 29), 16, 5))
    assert p["reaction_session"] == "2013-04-01"


def test_no_G_before_first_recommended_vintage(wi):
    w, _ = wi
    j = w.join("6231", cal.et(dt.date(2012, 3, 27), 9, 30))   # locks M2010: no recommended G
    assert j["status"] == "no_recommended_G" and j["vintage"] == "M2010"
    assert w.join("6231", cal.et(dt.date(2012, 3, 27), 10, 30))["status"] == "ok"


def test_three_digit_target_series_not_matched(wi):
    w, _ = wi
    assert w.join("452000", cal.et(dt.date(2018, 6, 1), 7, 0))["status"] == "not_four_digit_industry"
    j = w.join("4521", cal.et(dt.date(2018, 6, 1), 7, 0))         # M2017: 4521 no longer published
    assert j["status"] == "industry_not_in_vintage"


def test_G_recomputes_from_D_for_unchanged_chains(wi):
    _, rows = wi
    D = {(r["vintage"], r["industry"]): float(r["D"]) for r in rows}
    n = 0
    for r in rows:
        if r["vintage"] in ("M2014", "M2015", "M2016") and r["eligible"] == "True":
            codes = r["chain_codes"].split(">")
            if len(set(codes)) == 1:
                y = int(r["vintage"][1:])
                prev = [D[(f"M{y - k}", r["industry"])] for k in (1, 2, 3)]
                assert abs(float(r["G"]) - (float(r["D"]) - sum(prev) / 3)) < 2e-6
                assert abs(float(r["W"]) - math.log(float(r["P50"]))) < 1e-5
                assert abs(float(r["D"]) - math.log(float(r["P50"]) / float(r["P10"]))) < 1e-5
                n += 1
    assert n > 700


def test_usable_must_be_aware(wi):
    w, _ = wi
    with pytest.raises(ValueError):
        w.locked_vintage(dt.datetime(2016, 3, 30, 16, 5))
