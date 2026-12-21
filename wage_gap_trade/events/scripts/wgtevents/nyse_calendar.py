"""NYSE regular-session calendar 2003-2023 built from rules + cited special closures.

Regular holidays (observance: Saturday -> preceding Friday EXCEPT New Year's Day, which is not observed
on Friday Dec 31; Sunday -> following Monday): New Year's Day, Martin Luther King Jr. Day (3rd Mon Jan),
Washington's Birthday (3rd Mon Feb), Good Friday, Memorial Day (last Mon May), Juneteenth (from 2022),
Independence Day, Labor Day (1st Mon Sep), Thanksgiving (4th Thu Nov), Christmas.
Early (13:00 ET) closes: July 3 if a weekday session (when July 4 is a weekday or the rule applies),
day after Thanksgiving, Dec 24 if a weekday session, plus ad hoc 2003-12-26.
Cross-checked against exchange_calendars (XNYS) and pandas_market_calendars (NYSE); see out/.
"""
from __future__ import annotations

import datetime as dt
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")

SPECIAL_CLOSURES = {
    dt.date(2004, 6, 11): ("National Day of Mourning, President Reagan",
                           "https://www.sec.gov/news/press/2004-77.htm (2004-06-07)"),
    dt.date(2007, 1, 2): ("National Day of Mourning, President Ford",
                          "https://www.cbsnews.com/news/stock-markets-to-close-for-fords-funeral (2006-12-29)"),
    dt.date(2012, 10, 29): ("Hurricane Sandy",
                            "https://www.npr.org/2012/10/30/163960661/new-york-stock-exchange-to-reopen-wednesday"),
    dt.date(2012, 10, 30): ("Hurricane Sandy",
                            "https://www.npr.org/2012/10/30/163960661/new-york-stock-exchange-to-reopen-wednesday; "
                            "https://www.sec.gov/news/press/2012/2012-219.htm (reopened 2012-10-31)"),
    dt.date(2018, 12, 5): ("National Day of Mourning, President George H. W. Bush",
                           "https://ir.theice.com/press/news-details/2018/New-York-Stock-Exchange-to-Honor-President-George-H-W-Bush/default.aspx (2018-12-01)"),
}
ADHOC_EARLY = {dt.date(2003, 12, 26): "ad hoc 13:00 close (day after Christmas 2003); cross-check source: exchange_calendars/pandas_market_calendars"}


def _nth_weekday(y, m, wd, n):
    d = dt.date(y, m, 1)
    d += dt.timedelta(days=(wd - d.weekday()) % 7)
    return d + dt.timedelta(weeks=n - 1)


def _last_weekday(y, m, wd):
    d = dt.date(y, m + 1, 1) - dt.timedelta(days=1)
    return d - dt.timedelta(days=(d.weekday() - wd) % 7)


def _easter(y):
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return dt.date(y, month, day)


def _observed(d, new_year=False):
    if d.weekday() == 5:
        return None if new_year else d - dt.timedelta(days=1)
    if d.weekday() == 6:
        return d + dt.timedelta(days=1)
    return d


def holidays(y: int) -> dict:
    h = {}
    def add(d, name):
        if d is not None:
            h[d] = name
    add(_observed(dt.date(y, 1, 1), new_year=True), "New Year's Day")
    add(_nth_weekday(y, 1, 0, 3), "Martin Luther King Jr. Day")
    add(_nth_weekday(y, 2, 0, 3), "Washington's Birthday")
    add(_easter(y) - dt.timedelta(days=2), "Good Friday")
    add(_last_weekday(y, 5, 0), "Memorial Day")
    if y >= 2022:
        add(_observed(dt.date(y, 6, 19)), "Juneteenth")
    add(_observed(dt.date(y, 7, 4)), "Independence Day")
    add(_nth_weekday(y, 9, 0, 1), "Labor Day")
    add(_nth_weekday(y, 11, 3, 4), "Thanksgiving Day")
    add(_observed(dt.date(y, 12, 25)), "Christmas Day")
    return h


def build(start: dt.date = dt.date(2003, 1, 1), end: dt.date = dt.date(2023, 12, 31)):
    """List of dicts: date, open (aware ET), close (aware ET), early_close, note."""
    hol = {}
    for y in range(start.year, end.year + 1):
        hol.update(holidays(y))
    sessions, closed = [], []
    d = start
    while d <= end:
        if d.weekday() < 5:
            if d in hol:
                closed.append((d, "holiday", hol[d]))
            elif d in SPECIAL_CLOSURES:
                closed.append((d, "special_closure", SPECIAL_CLOSURES[d][0]))
            else:
                early, note = False, ""
                thanks = _nth_weekday(d.year, 11, 3, 4)
                if d == thanks + dt.timedelta(days=1):
                    early, note = True, "day after Thanksgiving"
                elif d.month == 7 and d.day == 3:
                    early, note = True, "day before Independence Day"
                elif d.month == 12 and d.day == 24:
                    early, note = True, "Christmas Eve"
                elif d in ADHOC_EARLY:
                    early, note = True, ADHOC_EARLY[d]
                o = dt.datetime.combine(d, dt.time(9, 30), NY)
                c = dt.datetime.combine(d, dt.time(13, 0) if early else dt.time(16, 0), NY)
                sessions.append({"date": d, "open": o, "close": c, "early_close": early, "note": note})
        d += dt.timedelta(days=1)
    return sessions, closed
