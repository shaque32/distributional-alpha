"""As-of joins for SCE releases. No network; the trading calendar is passed in explicitly."""
from __future__ import annotations
import datetime as dt
from typing import Optional, Sequence

DECISION_TIME = dt.time(15, 30)
AGE_LIMIT_DAYS = 45


def _d(x):
    if isinstance(x, dt.datetime):
        return x.date()
    if isinstance(x, dt.date):
        return x
    return dt.date.fromisoformat(str(x))


def _t(x) -> Optional[dt.time]:
    if x is None:
        return None
    if isinstance(x, dt.time):
        return x
    return dt.time.fromisoformat(str(x))


def trading_day_offset(calendar: Sequence, day, n: int) -> dt.date:
    """Trading day n steps from `day` (n<0 earlier). `day` must itself be a trading day."""
    cal = sorted(_d(c) for c in calendar)
    day = _d(day)
    if day not in cal:
        raise ValueError(f"{day} is not in the supplied trading calendar")
    i = cal.index(day) + n
    if i < 0 or i >= len(cal):
        raise ValueError("calendar too short for requested offset")
    return cal[i]


def decision_date(calendar, announcement_day) -> dt.date:
    """A-2: two trading days before announcement day A."""
    return trading_day_offset(calendar, announcement_day, -2)


def release_usable(release_date, release_time_et, decision_day, decision_time=DECISION_TIME) -> bool:
    """Strictly before the decision timestamp. Same-day release counts only if its time is documented
    and strictly earlier than 15:30 ET."""
    rd, dd = _d(release_date), _d(decision_day)
    if rd < dd:
        return True
    if rd > dd:
        return False
    rt = _t(release_time_et)
    return rt is not None and rt < decision_time


def latest_release(releases: Sequence[dict], decision_day, age_limit: int = AGE_LIMIT_DAYS,
                   decision_time=DECISION_TIME):
    """Latest usable release. Returns (release_or_None, status) with status in
    {'ok','stale','none'}. Stale (> age_limit days old at decision) -> feature missing (None)."""
    usable = [r for r in releases if release_usable(r["release_date"], r.get("release_time_et"),
                                                    decision_day, decision_time)]
    if not usable:
        return None, "none"
    best = max(usable, key=lambda r: (_d(r["release_date"]), str(r.get("release_time_et") or "")))
    age = (_d(decision_day) - _d(best["release_date"])).days
    if age > age_limit:
        return None, "stale"
    return best, "ok"


def check_duplicate_events(events: Sequence[dict], key: str = "announcement_day"):
    """Raise ValueError when two events share the same announcement day."""
    seen = set()
    for e in events:
        k = _d(e[key])
        if k in seen:
            raise ValueError(f"duplicate event on {k}")
        seen.add(k)


def join_events(events: Sequence[dict], releases: Sequence[dict], calendar: Sequence,
                age_limit: int = AGE_LIMIT_DAYS):
    """For events (chronological, key announcement_day) attach decision day, release used, status and
    deltas U/D vs DG's previous decision. Events with missing/stale feature get dU=dD=None and are
    flagged drop=True (dropped for both B and C). A delta also needs the previous decision's value."""
    check_duplicate_events(events)
    evs = sorted(events, key=lambda e: _d(e["announcement_day"]))
    out, prev = [], None
    for e in evs:
        dd = decision_date(calendar, e["announcement_day"])
        rel, status = latest_release(releases, dd, age_limit)
        row = {"announcement_day": _d(e["announcement_day"]), "decision_day": dd,
               "release": rel, "status": status, "U": None, "D": None,
               "dU": None, "dD": None, "drop": True}
        if rel is not None:
            row["U"], row["D"] = rel.get("U"), rel.get("D")
            if prev is not None and prev["U"] is not None:
                row["dU"] = None if row["U"] is None else row["U"] - prev["U"]
                row["dD"] = None if (row["D"] is None or prev["D"] is None) else row["D"] - prev["D"]
                row["drop"] = row["dU"] is None
        out.append(row)
        prev = row if rel is not None else prev
    return out
