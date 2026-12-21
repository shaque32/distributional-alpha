"""Metadata capacity bounds on the REAL NYSE calendar for the dev window (no events, no prices).

These are upper bounds on completed 20-session positions, NOT event counts. Uses wgtevents.capacity.greedy_k_slots
(earliest-finish best-fit, optimal for unit-weight interval scheduling on K identical slots; verified against MILP by
the event researcher). A position = reaction session r inside the window, entry r+1 (day 1), exit r+20 (close of
day 20); it must complete on or before the window's last session (purge rule).
"""
from __future__ import annotations

import datetime as dt
import math
from collections import Counter

from . import cal, config
from wgtevents import capacity as wcap  # type: ignore


def window_idx(first: dt.date, last: dt.date):
    return cal.idx_on_or_after(first), cal.idx_on_or_before(last)


def intervals(a: int, b: int, per_session: int, allowed=None, settle=False):
    """Candidate positions whose reaction session r in [a, b] and exit r+HOLD <= b.
    allowed(r) -> bool restricts reaction sessions (bunching). settle=True extends each interval by the settlement
    lag so a slot is reused only after the sale proceeds settle (conservative)."""
    sd = cal.session_dates()
    out = []
    for r in range(a, b - config.HOLD + 1):
        if allowed is not None and not allowed(r):
            continue
        s, e = r + 1, r + config.HOLD
        e2 = e + ((3 if sd[e] < config.T2_START else 2) - 1 if settle else 0)
        for c in range(per_session):
            out.append(((r, c), s, e2, e))
    return out


def solve(iv, K):
    res = wcap.greedy_k_slots([(i, s, e) for i, s, e, _ in iv], K)
    sel = set(res["selected"])
    return [x for x in iv if x[0] in sel], res


def by_exit_year(selected):
    sd = cal.session_dates()
    return Counter(sd[x[3]].year for x in selected)


def slots_needed(a, b, target=1000, per_session=None, allowed=None, settle=False, kmax=2000):
    """Smallest K whose optimum reaches target (unlimited supply: K candidates per session)."""
    lo = 1
    while lo <= kmax:
        ps = lo if per_session is None else per_session
        n = len(solve(intervals(a, b, ps, allowed, settle), lo)[0])
        if n >= target:
            return lo, n
        # jump using the per-slot yield to avoid a long linear scan
        per_slot = max(n / lo, 1e-9)
        lo = max(lo + 1, math.ceil(target / per_slot) - 1)
    return None, None


def season_filter(L: int, offset_days: int = 14):
    """Reaction sessions allowed only in 4 reporting seasons: the L sessions starting at the first session on/after
    calendar quarter end + offset_days."""
    sd = cal.session_dates()
    allowed = set()
    for y in range(2011, 2020):
        for m, d in ((3, 31), (6, 30), (9, 30), (12, 31)):
            i0 = cal.idx_on_or_after(dt.date(y, m, d) + dt.timedelta(days=offset_days))
            allowed.update(range(i0, min(i0 + L, len(sd))))
    return lambda r: r in allowed
