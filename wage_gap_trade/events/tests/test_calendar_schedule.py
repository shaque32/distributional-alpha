import datetime as dt

import pytest

from wgtevents import nyse_calendar as nc
from wgtevents.schedule import Schedule

NY = nc.NY
SESS, CLOSED = nc.build()
DATES = {s["date"]: s for s in SESS}


def test_counts_and_bounds():
    assert len(SESS) == 5285            # equals exchange_calendars XNYS 2003-2023 (out/calendar_crosscheck.csv)
    assert SESS[0]["date"] == dt.date(2003, 1, 2) and SESS[-1]["date"] == dt.date(2023, 12, 29)


@pytest.mark.parametrize("d", ["2004-06-11", "2007-01-02", "2012-10-29", "2012-10-30", "2018-12-05",
                               "2022-06-20", "2023-06-19", "2023-04-07", "2004-12-24", "2021-12-24", "2021-07-05",
                               "2015-07-03", "2023-01-02", "2023-11-23"])
def test_closed(d):
    assert dt.date.fromisoformat(d) not in DATES


@pytest.mark.parametrize("d", ["2010-12-31", "2021-12-31", "2004-12-31", "2021-06-18", "2012-10-31", "2015-07-08"])
def test_open(d):
    assert dt.date.fromisoformat(d) in DATES


@pytest.mark.parametrize("d", ["2018-12-24", "2003-12-26", "2019-07-03", "2023-11-24", "2013-07-03"])
def test_early_close(d):
    s = DATES[dt.date.fromisoformat(d)]
    assert s["early_close"] and s["close"].time() == dt.time(13, 0)


def test_not_early_close():
    assert not DATES[dt.date(2021, 7, 2)]["early_close"]
    assert not DATES[dt.date(2010, 12, 23)]["early_close"]


SCH = Schedule(SESS)


def _n_sessions(a, b):
    return sum(1 for s in SESS if dt.date.fromisoformat(a) <= s["date"] <= dt.date.fromisoformat(b))


def test_after_close_release():
    # 10-Q accepted 2021-07-28 16:05:46 ET (Wednesday)
    p = SCH.plan(dt.datetime(2021, 7, 28, 16, 5, 46, tzinfo=NY))
    assert p["reaction_session"] == "2021-07-29" and p["entry_date"] == "2021-07-30"
    assert _n_sessions(p["entry_date"], p["exit_date"]) == 20 and p["exit_idx"] - p["entry_idx"] == 19
    assert p["exit_close_et"].endswith("16:00:00-04:00")


def test_premarket_release():
    p = SCH.plan(dt.datetime(2021, 8, 18, 6, 49, tzinfo=NY))
    assert p["reaction_session"] == "2021-08-18" and p["entry_date"] == "2021-08-19"


def test_intraday_and_boundary_cases():
    assert SCH.plan(dt.datetime(2021, 8, 18, 9, 30, tzinfo=NY))["reaction_session"] == "2021-08-18"
    assert SCH.plan(dt.datetime(2021, 8, 18, 9, 30, 1, tzinfo=NY))["reaction_session"] == "2021-08-19"
    # Friday after-close -> Monday reaction, Tuesday entry; holiday weekend skip
    p = SCH.plan(dt.datetime(2018, 11, 30, 16, 30, tzinfo=NY))
    assert p["reaction_session"] == "2018-12-03" and p["entry_date"] == "2018-12-04"
    p = SCH.plan(dt.datetime(2018, 12, 4, 16, 30, tzinfo=NY))   # Dec 5 closed (Bush)
    assert p["reaction_session"] == "2018-12-06"
    # UTC input is converted
    p = SCH.plan(dt.datetime(2021, 7, 28, 20, 5, 46, tzinfo=dt.timezone.utc))
    assert p["entry_date"] == "2021-07-30"
    assert SCH.plan(dt.datetime(2023, 12, 1, 8, 0, tzinfo=NY))["status"] == "crosses_calendar_end"
    with pytest.raises(ValueError):
        SCH.plan(dt.datetime(2021, 7, 28, 16, 5))
