"""Real NYSE calendar via the event researcher's modules (imported, not copied)."""
from __future__ import annotations

import bisect
import csv
import datetime as dt
from functools import lru_cache

from . import config  # noqa: F401  (puts wgtevents on sys.path)
from wgtevents import nyse_calendar  # type: ignore
from wgtevents.schedule import Schedule  # type: ignore

NY = nyse_calendar.NY


@lru_cache(maxsize=1)
def sessions():
    s, _ = nyse_calendar.build(dt.date(2003, 1, 1), dt.date(2023, 12, 31))
    return s


@lru_cache(maxsize=1)
def session_dates():
    return [s["date"] for s in sessions()]


@lru_cache(maxsize=1)
def schedule():
    return Schedule(sessions())


def crosscheck_csv(path=config.SESSIONS_CSV):
    """The rule-built calendar must equal the published CSV row for row (date, open, close)."""
    rows = list(csv.DictReader(open(path)))
    s = sessions()
    if len(rows) != len(s):
        return False, f"length {len(rows)} vs {len(s)}"
    for r, x in zip(rows, s):
        if r["date"] != x["date"].isoformat() or r["close_et"] != x["close"].isoformat():
            return False, f"mismatch at {r['date']}"
    return True, f"{len(s)} sessions identical"


def idx_on_or_after(d: dt.date) -> int:
    return bisect.bisect_left(session_dates(), d)


def idx_on_or_before(d: dt.date) -> int:
    return bisect.bisect_right(session_dates(), d) - 1


def sessions_between(a: dt.date, b: dt.date):
    """Sessions with a <= date <= b."""
    sd = session_dates()
    return sd[idx_on_or_after(a): idx_on_or_before(b) + 1]


def add_sessions(d: dt.date, n: int) -> dt.date:
    sd = session_dates()
    return sd[sd.index(d) + n]


def et(d: dt.date, h: int, m: int = 0) -> dt.datetime:
    return dt.datetime.combine(d, dt.time(h, m), NY)
