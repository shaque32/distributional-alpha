"""Capacity upper bound: largest subset of events whose holding intervals never put more than K
positions on any session (each event = closed integer interval [entry_idx, exit_idx] of session indices).

Why a per-day cap of K equals K identical slots: interval graphs are perfect, so a set of intervals with
maximum point load <= K can always be split into K chains of pairwise disjoint intervals (K slots), and vice
versa. Hence 'no day above K' and 'K slots each holding one position at a time' select the same subsets.

greedy_k_slots: earliest-finish-time with a multiset of slot end times; each interval goes to the slot whose
last end is the LATEST one strictly before its start (best fit); otherwise rejected. This is optimal for
unit-weight interval scheduling on K identical machines (Faigle & Nawijn 1995; Carlisle & Lloyd 1995).
milp_max: integer programme (scipy.optimize.milp / HiGHS) used to verify optimality on test instances.
"""
from __future__ import annotations

import bisect


def greedy_k_slots(intervals, K: int):
    """intervals: list of (event_id, start, end) with start <= end (inclusive integers).
    Returns dict(selected=[ids], slot_of={id: slot}, rejected=[(id, start, end, binding_days)])."""
    if K < 0:
        raise ValueError("K >= 0")
    order = sorted(intervals, key=lambda t: (t[2], t[1], str(t[0])))
    ends = []          # sorted multiset of current slot end times (slots in use)
    end_slot = []      # parallel list of slot ids
    free_slots = list(range(K))[::-1]
    selected, slot_of, rejected = [], {}, []
    for eid, s, e in order:
        if s > e:
            raise ValueError(f"bad interval {eid}")
        j = bisect.bisect_left(ends, s) - 1   # latest end strictly < s
        if j >= 0:
            slot = end_slot.pop(j)
            ends.pop(j)
        elif free_slots:
            slot = free_slots.pop()
        else:
            rejected.append((eid, s, e))
            continue
        k = bisect.bisect_right(ends, e)
        ends.insert(k, e)
        end_slot.insert(k, slot)
        selected.append(eid)
        slot_of[eid] = slot
    occ = occupancy([(i, s, e) for i, s, e in intervals if i in slot_of])
    rej = [(eid, s, e, [d for d in range(s, e + 1) if occ.get(d, 0) >= K]) for eid, s, e in rejected]
    return {"selected": selected, "slot_of": slot_of, "rejected": rej, "occupancy": occ}


def occupancy(intervals):
    diff = {}
    for _, s, e in intervals:
        diff[s] = diff.get(s, 0) + 1
        diff[e + 1] = diff.get(e + 1, 0) - 1
    occ, run = {}, 0
    if not diff:
        return occ
    for d in range(min(diff), max(diff)):
        run += diff.get(d, 0)
        occ[d] = run
    return occ


def binding_days(occ: dict, K: int):
    return sorted(d for d, v in occ.items() if v >= K)


def milp_max(intervals, K: int):
    """Exact optimum via scipy.optimize.milp; returns (value, selected ids). Raises ImportError w/o scipy."""
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import lil_matrix
    n = len(intervals)
    if n == 0:
        return 0, []
    days = sorted({d for _, s, e in intervals for d in range(s, e + 1)})
    pos = {d: i for i, d in enumerate(days)}
    A = lil_matrix((len(days), n))
    for j, (_, s, e) in enumerate(intervals):
        for d in range(s, e + 1):
            A[pos[d], j] = 1
    res = milp(c=-np.ones(n), constraints=LinearConstraint(A.tocsr(), -np.inf, K),
               integrality=np.ones(n), bounds=Bounds(0, 1))
    if not res.success:
        raise RuntimeError(res.message)
    sel = [intervals[j][0] for j in range(n) if res.x[j] > 0.5]
    return int(round(-res.fun)), sel


def ideal_all_starts(n_sessions: int, K: int, hold: int = 20, per_session: int | None = None):
    """Every session offers `per_session` entries (default K = unlimited supply); positions must complete
    inside the window."""
    m = K if per_session is None else per_session
    iv = [((s, c), s, s + hold - 1) for s in range(n_sessions - hold + 1) for c in range(m)]
    return len(greedy_k_slots(iv, K)["selected"])
