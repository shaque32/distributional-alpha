import random

import pytest

from wgtevents import capacity as cap


def test_greedy_equals_milp_random():
    pytest.importorskip("scipy")
    rng = random.Random(20240101)
    for trial in range(300):
        n = rng.randint(1, 60)
        H = rng.randint(5, 120)
        K = rng.randint(1, 6)
        hold = rng.choice([None, 20])
        iv = []
        for i in range(n):
            L = hold or rng.randint(1, 25)
            s = rng.randint(0, max(0, H - 1))
            iv.append((i, s, s + L - 1))
        g = cap.greedy_k_slots(iv, K)
        opt, _ = cap.milp_max(iv, K)
        assert len(g["selected"]) == opt, (trial, n, K)
        assert max(g["occupancy"].values(), default=0) <= K
        sel = set(g["selected"])
        occ = g["occupancy"]
        for eid, s, e, bind in g["rejected"]:          # maximality: every rejection hits a full day
            assert eid not in sel and bind and all(occ[d] >= K for d in bind)


def test_slot_assignment_is_disjoint():
    rng = random.Random(7)
    iv = [(i, s, s + 19) for i, s in enumerate(rng.randint(0, 300) for _ in range(400))]
    g = cap.greedy_k_slots(iv, 16)
    by_slot = {}
    for i, s, e in iv:
        if i in g["slot_of"]:
            by_slot.setdefault(g["slot_of"][i], []).append((s, e))
    assert len(by_slot) <= 16
    for spans in by_slot.values():
        spans.sort()
        assert all(a[1] < b[0] for a, b in zip(spans, spans[1:]))


def test_directive_ideal_capacity():
    # 750 sessions, 16 slots, 20-session holds: fractional ideal 750*16/20 = 600; integer optimum 16*floor(750/20)=592
    assert 750 * 16 / 20 == 600
    assert cap.ideal_all_starts(750, 16) == 592
    assert cap.ideal_all_starts(750, 16, per_session=1) == 587   # only one candidate event per session
    # 1,000 positions: fractional bound needs ceil(1000*20/750)=27 slots; whole positions need 28
    assert -(-1000 * 20 // 750) == 27
    assert cap.ideal_all_starts(750, 27) == 999
    assert cap.ideal_all_starts(750, 28) == 1036
    assert round(250 / 27, 2) == 9.26


def test_ideal_matches_milp():
    pytest.importorskip("scipy")
    iv = [(s, s, s + 19) for s in range(750 - 19)]
    assert cap.milp_max(iv, 16)[0] == 587 == len(cap.greedy_k_slots(iv, 16)["selected"])
    iv2 = [((s, c), s, s + 19) for s in range(750 - 19) for c in range(16)]
    assert cap.milp_max(iv2, 16)[0] == 592


def test_binding_days_and_empty():
    g = cap.greedy_k_slots([("a", 0, 4), ("b", 2, 6), ("c", 3, 3)], 2)
    assert set(g["selected"]) == {"a", "c"} or len(g["selected"]) == 2
    assert cap.binding_days(g["occupancy"], 2)
    assert cap.greedy_k_slots([], 3)["selected"] == []
    assert cap.greedy_k_slots([("a", 0, 1)], 0)["selected"] == []
