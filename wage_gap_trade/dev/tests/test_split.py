import datetime as dt

from wgtdev import cal, split


def test_calendar_matches_event_researcher_csv():
    ok, msg = cal.crosscheck_csv()
    assert ok, msg


def test_split_share_whole_windows_and_seal():
    s = split.build_split()
    assert s["holdout"]["share_of_eligible"] >= 0.30
    assert s["dev"]["sessions"] + s["holdout"]["sessions"] == s["eligible_sessions"]
    # whole windows: holdout starts on the first usable session of a wage window
    starts = {w["first"] for w in s["windows"]}
    assert s["holdout"]["first_session"] in starts
    assert s["holdout"]["vintages"] == ["M2018", "M2019", "M2020"]
    assert s["holdout"]["first_session"] == "2019-03-29"
    # removing the earliest holdout window would drop below 30% (smallest whole-window holdout)
    first_ho = [w for w in s["windows"] if w["block"] == "holdout"][0]
    assert (s["holdout"]["sessions"] - first_ho["sessions"]) / s["eligible_sessions"] < 0.30
    pr = split.protected_ranges(s)
    assert any(a <= dt.date(2024, 1, 1) and b == dt.date.max for a, b in pr)
    # protection is contiguous from the holdout start to infinity
    pr.sort()
    assert pr[0][0] == dt.date(2019, 3, 29)
    for (a1, b1), (a2, b2) in zip(pr, pr[1:]):
        assert a2 <= b1 + dt.timedelta(days=1)


def test_written_split_matches_rebuild():
    assert split.load()["holdout"] == split.build_split()["holdout"]


def test_purge_drops_events_crossing_boundary():
    s = split.build_split()
    hs = split.holdout_start(s)
    sch = cal.schedule()
    # announcement 10 sessions before the holdout: its 20-session label crosses -> purged
    d = cal.add_sessions(hs, -10)
    p = sch.plan(cal.et(d, 16, 5))
    assert dt.date.fromisoformat(p["exit_date"]) >= hs     # would be purged by exit_date < holdout_start
    d2 = cal.add_sessions(hs, -25)
    p2 = sch.plan(cal.et(d2, 16, 5))
    assert dt.date.fromisoformat(p2["exit_date"]) < hs      # stays in dev
