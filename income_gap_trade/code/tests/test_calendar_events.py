import datetime as dt
import pandas as pd
import pytest
from tradecal import TradingCalendar, parse_t_public, entry_date, exit_date
from survey import derive_survey, asof_release_index
from events import process_events

D = dt.date


def cal_with_holiday():
    days = [d.date() for d in pd.bdate_range("2023-01-02", "2023-06-30")]
    days = [d for d in days if d not in (D(2023, 1, 16), D(2023, 2, 20))]  # MLK, Presidents Day
    return TradingCalendar(days)


def T(s):
    return parse_t_public(s)[0]


def test_entry_0700_1100_1615():
    cal = cal_with_holiday()
    assert entry_date(T("2023-03-07T07:00:00-05:00"), cal) == D(2023, 3, 8)    # Tue 07:00 -> Wed open
    assert entry_date(T("2023-03-07T11:00:00-05:00"), cal) == D(2023, 3, 9)    # Tue 11:00 -> Thu open
    assert entry_date(T("2023-03-07T16:15:00-05:00"), cal) == D(2023, 3, 9)    # Tue 16:15 -> Thu open
    assert entry_date(T("2023-03-07T09:30:00-05:00"), cal) == D(2023, 3, 8)    # session opening exactly at t counts as full
    assert entry_date(T("2023-03-07T09:31:00-05:00"), cal) == D(2023, 3, 9)


def test_entry_exit_across_holiday_and_weekend():
    cal = cal_with_holiday()
    # Fri 2023-01-13 16:15, Monday 01-16 is a holiday: first full session Tue 01-17, entry Wed 01-18
    assert entry_date(T("2023-01-13T16:15:00-05:00"), cal) == D(2023, 1, 18)
    # Saturday news: first full session Mon (or Tue if Monday holiday), entry the day after
    assert entry_date(T("2023-01-14T10:00:00-05:00"), cal) == D(2023, 1, 18)
    assert entry_date(T("2023-02-18T10:00:00-05:00"), cal) == D(2023, 2, 22)   # Sat before holiday Monday 02-20
    en = D(2023, 2, 14)
    ex = exit_date(en, cal, 20)
    assert cal.index_of(ex) - cal.index_of(en) == 20
    assert ex == D(2023, 3, 15)  # skips the 02-20 holiday
    assert entry_date(T("2023-06-29T16:15:00-04:00"), cal) is None  # calendar exhausted


def test_naive_is_new_york_and_utc_converted():
    assert parse_t_public("2023-03-07T07:00:00")[0].utcoffset() == dt.timedelta(hours=-5)
    d, _, _ = parse_t_public("2023-03-07T12:00:00+00:00")  # = 07:00 ET
    assert d.hour == 7
    assert parse_t_public("2023-03-07")[2] == "no_time"


def survey_df():
    # releases on the 5th of the following month (weekday-adjusted not needed for logic tests)
    rows = []
    for i, p in enumerate(pd.period_range("2022-01", "2023-05", freq="M")):
        rel = (p + 1).to_timestamp() + pd.Timedelta(days=4)
        rows.append(dict(release_date=rel.date().isoformat(), ref_month=str(p), U=5 + i * .1, L=30 + i, H=20 + 2 * i))
    return pd.DataFrame(rows)


def ev(eid, t, cik=1, fp="2023Q1", **kw):
    r = dict(event_id=eid, cik=cik, issuer="X", sector="A", fiscal_period=fp, t_public=t,
             timestamp_source="wire", S=1.0, x_conv_1=0.0)
    r.update(kw)
    return r


def test_asof_join_excludes_same_day_release():
    sv = derive_survey(survey_df())
    rels = list(sv["release_date"])
    r_day = D(2023, 2, 5)  # release of ref 2023-01
    i_same = asof_release_index(rels, r_day)
    assert rels[i_same] < r_day                      # same-day release NOT eligible
    assert rels[asof_release_index(rels, D(2023, 2, 6))] == r_day
    assert asof_release_index(rels, D(2022, 1, 1)) is None


def test_delta_missing_month_not_bridged():
    s = survey_df()
    s = s[s.ref_month != "2022-06"]
    sv = derive_survey(s).set_index("ref_month")
    assert pd.isna(sv.loc["2022-07", "dD"]) and pd.isna(sv.loc["2022-07", "dU"])  # prior month absent
    assert not pd.isna(sv.loc["2022-08", "dD"])
    assert sv.loc["2022-08", "dD"] == pytest.approx((sv.loc["2022-08", "L"] - sv.loc["2022-08", "H"])
                                                    - (sv.loc["2022-07", "L"] - sv.loc["2022-07", "H"]))
    assert sv.loc["2022-08", "dL"] == pytest.approx(1.0) and sv.loc["2022-08", "dH"] == pytest.approx(2.0)


def test_delta_missing_L_or_H():
    s = survey_df()
    s.loc[s.ref_month == "2022-06", "L"] = float("nan")
    sv = derive_survey(s).set_index("ref_month")
    assert pd.isna(sv.loc["2022-06", "dD"]) and pd.isna(sv.loc["2022-07", "dD"])
    assert not pd.isna(sv.loc["2022-06", "dU"])


def run(events):
    cal = TradingCalendar([d.date() for d in pd.bdate_range("2022-01-03", "2023-12-29")])
    sv = derive_survey(survey_df())
    return process_events(pd.DataFrame(events), sv, cal)[0].set_index("event_id")


def test_survey_between_news_and_entry_excluded():
    # release 2023-03-05 is a Sunday-> use dates: 2023-04-05 (Wed) release for ref 2023-03
    t = run([
        ev("a", "2023-04-04T16:15:00-04:00", cik=1),   # entry Thu 04-06 ... release 04-05 in (04-04, 04-06] -> exclude
        ev("b", "2023-04-05T07:00:00-04:00", cik=2),   # same-day release: not eligible, entry 04-06; (04-05,04-06] has none
        ev("c", "2023-04-06T07:00:00-04:00", cik=3),   # normal; asof = 04-05 release
        ev("d", "2023-04-03T16:15:00-04:00", cik=4),   # entry 04-05 (Wed) = release date -> inclusive -> exclude
        ev("e", "2023-04-03T07:00:00-04:00", cik=5),   # entry 04-04, release 04-05 after entry -> ok
    ])
    assert t.loc["a", "status"] == "survey_release_between"
    assert t.loc["d", "status"] == "survey_release_between"
    assert t.loc["b", "status"] == "ok" and t.loc["b", "ref_month"] == "2023-02"
    assert t.loc["c", "status"] == "ok" and t.loc["c", "ref_month"] == "2023-03"
    assert t.loc["e", "status"] == "ok" and t.loc["e", "ref_month"] == "2023-02"


def test_no_time_and_no_prior_release_reasons():
    t = run([ev("a", "2023-04-06", cik=1), ev("b", "2022-01-03T07:00:00-05:00", cik=2)])
    assert t.loc["a", "status"] == "no_time"
    assert t.loc["b", "status"] == "no_prior_release"


def test_dedup_keeps_earliest_and_flags_later():
    t = run([ev("late", "2023-04-10T07:00:00-04:00", cik=1), ev("early", "2023-04-06T07:00:00-04:00", cik=1),
             ev("amend", "2023-05-02T07:00:00-04:00", cik=1), ev("other_fp", "2023-05-02T07:00:00-04:00", cik=1, fp="2023Q2")])
    assert t.loc["early", "status"] == "ok"
    assert t.loc["late", "status"] == "dup" and t.loc["late", "dup_of"] == "early"
    assert t.loc["amend", "status"] == "dup"
    assert t.loc["other_fp", "status"] == "ok"
    assert (t.status == "ok").sum() == 2  # copies never become new events


def test_dedup_does_not_promote_copy_when_earliest_excluded():
    t = run([ev("first", "2023-04-06", cik=1), ev("second", "2023-04-10T07:00:00-04:00", cik=1)])
    assert t.loc["first", "status"] == "no_time" and t.loc["second", "status"] == "dup"
