"""Decision dates (frozen cards C1 and C2): last business day of January, April, July and October.

Business day = weekday. None of these month-ends is a US federal holiday, so the last weekday is the last business
day. decision_ts = the decision date at the configured US/Eastern wall-clock time (default 16:00); every timestamp in
the store is US/Eastern wall-clock time, tz-naive.
"""
from __future__ import annotations

import pandas as pd


def last_weekday(year: int, month: int) -> pd.Timestamp:
    d = pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0)
    while d.weekday() >= 5:
        d -= pd.Timedelta(days=1)
    return d


def decision_dates(start: str | pd.Timestamp, end: str | pd.Timestamp, months=(1, 4, 7, 10)) -> pd.DatetimeIndex:
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    out = [last_weekday(y, m) for y in range(start.year, end.year + 1) for m in months]
    return pd.DatetimeIndex(sorted(d for d in out if start <= d <= end))


def decision_ts(date: pd.Timestamp, time_et: str = "16:00") -> pd.Timestamp:
    h, m = (int(x) for x in time_et.split(":"))
    return pd.Timestamp(date).normalize() + pd.Timedelta(hours=h, minutes=m)


def shift_decision_date(date: pd.Timestamp, months: int) -> pd.Timestamp:
    """The decision date `months` calendar months after `date` (last weekday of that month)."""
    d = pd.Timestamp(date) + pd.DateOffset(months=int(months))
    return last_weekday(d.year, d.month)
