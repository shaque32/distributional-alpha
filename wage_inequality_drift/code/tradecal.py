"""Rule-based NYSE regular-session calendar, 2012-2023 (pre-boundary only)."""
import datetime as dt

SPECIAL_CLOSURES = {dt.date(2012, 10, 29), dt.date(2012, 10, 30),  # Hurricane Sandy
                    dt.date(2018, 12, 5)}                           # President G.H.W. Bush day of mourning

def _easter(y):
    a = y % 19; b, c = divmod(y, 100); d, e = divmod(b, 4); f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30; i, k = divmod(c, 4); l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451; mo = (h + l - 7 * m + 114) // 31; da = ((h + l - 7 * m + 114) % 31) + 1
    return dt.date(y, mo, da)

def _nth(y, m, wd, n):
    d = dt.date(y, m, 1); d += dt.timedelta((wd - d.weekday()) % 7); return d + dt.timedelta(7 * (n - 1))

def _last(y, m, wd):
    d = dt.date(y, m + 1, 1) - dt.timedelta(1) if m < 12 else dt.date(y, 12, 31)
    return d - dt.timedelta((d.weekday() - wd) % 7)

def _observed(d):
    if d.weekday() == 5: return d - dt.timedelta(1)
    if d.weekday() == 6: return d + dt.timedelta(1)
    return d

def holidays(y):
    h = {_nth(y, 1, 0, 3), _nth(y, 2, 0, 3), _easter(y) - dt.timedelta(2), _last(y, 5, 0),
         _observed(dt.date(y, 7, 4)), _nth(y, 9, 0, 1), _nth(y, 11, 3, 4), _observed(dt.date(y, 12, 25))}
    ny = dt.date(y, 1, 1)
    if ny.weekday() != 5: h.add(_observed(ny))   # NYSE does not observe Sat New Year on Fri Dec 31
    if y >= 2022: h.add(_observed(dt.date(y, 6, 19)))
    return h

def is_session(d):
    if d.year >= 2024: raise PermissionError("calendar sealed from 2024-01-01")
    return d.weekday() < 5 and d not in holidays(d.year) and d not in SPECIAL_CLOSURES

def next_session(d):
    d += dt.timedelta(1)
    while not is_session(d): d += dt.timedelta(1)
    return d

def nth_session_from(entry, n):
    """Session n counting entry as session 1."""
    assert is_session(entry); d = entry
    for _ in range(n - 1): d = next_session(d)
    return d
