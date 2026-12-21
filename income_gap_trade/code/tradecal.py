"""Trading calendar, t_public parsing, entry/exit date logic (spec 1, 4)."""
from __future__ import annotations
import datetime as dt
from bisect import bisect_left, bisect_right
from zoneinfo import ZoneInfo
import pandas as pd

NY = ZoneInfo("America/New_York")
SESSION_OPEN = dt.time(9, 30)
SESSION_CLOSE = dt.time(16, 0)


class TradingCalendar:
    def __init__(self, days):
        self.days = sorted({pd.Timestamp(x).date() for x in days})
        self._idx = {d: i for i, d in enumerate(self.days)}

    @classmethod
    def from_csv(cls, path):
        df = pd.read_csv(path)
        col = "date" if "date" in df.columns else df.columns[0]
        return cls(df[col])

    def __contains__(self, d):
        return d in self._idx

    def index_of(self, d):
        return self._idx[d]

    def first_after(self, d):
        """First trading day strictly after calendar date d, or None."""
        i = bisect_right(self.days, d)
        return self.days[i] if i < len(self.days) else None

    def first_on_or_after(self, d):
        i = bisect_left(self.days, d)
        return self.days[i] if i < len(self.days) else None

    def offset(self, d, n):
        """Trading day n days after trading day d (None if beyond the calendar)."""
        i = self._idx[d] + n
        return self.days[i] if 0 <= i < len(self.days) else None


def parse_t_public(x):
    """Return (aware datetime in America/New_York | None, date | None, status).
    status: 'ok' | 'no_time' (date only) | 'bad'. Naive datetimes are interpreted as New York time."""
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return None, None, "bad"
    if isinstance(x, pd.Timestamp):
        x = x.to_pydatetime()
    if isinstance(x, dt.datetime):
        d = x
    elif isinstance(x, dt.date):
        return None, x, "no_time"
    else:
        s = str(x).strip()
        if not s:
            return None, None, "bad"
        if len(s) == 10 and s[4] == "-" and s[7] == "-":
            try:
                return None, dt.date.fromisoformat(s), "no_time"
            except ValueError:
                return None, None, "bad"
        try:
            d = dt.datetime.fromisoformat(s)
        except ValueError:
            return None, None, "bad"
    d = d.replace(tzinfo=NY) if d.tzinfo is None else d.astimezone(NY)
    return d, d.date(), "ok"


def entry_date(t: dt.datetime, cal: TradingCalendar):
    """Open of the first trading day that begins after >=1 full regular session (09:30-16:00 ET)
    has elapsed after t.  S = first session whose open is >= t; entry = trading day after S.
    (Early-close days are treated as full sessions: recorded assumption.)"""
    d = t.date()
    s = cal.first_on_or_after(d) if t.timetz().replace(tzinfo=None) <= SESSION_OPEN else cal.first_after(d)
    if s is None:
        return None
    return cal.first_after(s)


def exit_date(entry, cal: TradingCalendar, horizon=20):
    """Close of the `horizon`-th trading day after the entry day."""
    return cal.offset(entry, horizon)
