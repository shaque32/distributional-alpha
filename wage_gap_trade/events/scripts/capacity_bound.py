#!/usr/bin/env python3
"""Capacity upper bound (directive p.5) + universe bound inputs.

  python3 -I scripts/capacity_bound.py --events out/pipeline/events.csv --K 16       # real events (after the SEC run)
  .venv/bin/python -I scripts/capacity_bound.py --synthetic-demo --K 16               # synthetic bunched demo + checks
Outputs under out/: capacity_checks.csv, capacity_<tag>_occupancy.csv, capacity_<tag>_rejected.csv,
capacity_<tag>_by_year.csv, capacity_<tag>_selected.csv, universe_bound.csv
Generous bound: ignores costs, assumes every eligible event triggers, K slots = max funded positions per day."""
import argparse
import csv
import datetime as dt
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wgtevents import capacity as cap, nyse_calendar  # noqa: E402

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "out")


def w(name, rows, fields):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        x = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        x.writeheader()
        x.writerows(rows)


def run(intervals, K, sessions, tag, meta):
    g = cap.greedy_k_slots(intervals, K)
    try:
        opt, _ = cap.milp_max(intervals, K)
    except ImportError:
        opt = "scipy_unavailable"
    occ = g["occupancy"]
    date = lambda i: sessions[i]["date"].isoformat()
    w(f"capacity_{tag}_occupancy.csv",
      [{"session_idx": d, "date": date(d), "occupancy": v, "binding": v >= K} for d, v in sorted(occ.items())],
      ["session_idx", "date", "occupancy", "binding"])
    w(f"capacity_{tag}_rejected.csv",
      [{"event_id": e, "entry": date(s), "exit": date(t), "n_binding_days": len(b),
        "first_binding_day": date(b[0]) if b else ""} for e, s, t, b in g["rejected"]],
      ["event_id", "entry", "exit", "n_binding_days", "first_binding_day"])
    sel = set(g["selected"])
    by = {}
    for e, s, t in intervals:
        y = sessions[s]["date"].year
        ind = meta.get(e, {}).get("industry", "")
        k = (y, ind)
        c = by.setdefault(k, {"year": y, "industry": ind, "eligible": 0, "selected": 0})
        c["eligible"] += 1
        c["selected"] += e in sel
    w(f"capacity_{tag}_by_year.csv", sorted(by.values(), key=lambda r: (r["year"], r["industry"])),
      ["year", "industry", "eligible", "selected"])
    w(f"capacity_{tag}_selected.csv",
      [{"event_id": e, "entry": date(s), "exit": date(t), "slot": g["slot_of"][e]} for e, s, t in intervals if e in sel],
      ["event_id", "entry", "exit", "slot"])
    nb = len(cap.binding_days(occ, K))
    print(f"[{tag}] events={len(intervals)} K={K} greedy={len(sel)} milp={opt} rejected={len(g['rejected'])} binding_days={nb}")
    return len(sel), opt


def directive_checks():
    rows = [
        {"check": "fractional ideal, 750 sessions, K=16, hold 20", "value": 750 * 16 / 20},
        {"check": "integer ideal (unlimited events each session), 750 sessions, K=16", "value": cap.ideal_all_starts(750, 16)},
        {"check": "integer ideal, exactly one event each session, 750 sessions, K=16", "value": cap.ideal_all_starts(750, 16, per_session=1)},
        {"check": "fractional slots needed for 1000 in 750 sessions", "value": -(-1000 * 20 // 750)},
        {"check": "integer ideal 750 sessions K=27", "value": cap.ideal_all_starts(750, 27)},
        {"check": "integer ideal 750 sessions K=28", "value": cap.ideal_all_starts(750, 28)},
        {"check": "USD per equal slot, $250 budget / 27 slots", "value": round(250 / 27, 2)},
    ]
    # minimum contiguous usable sessions to reach 1000 completed positions with K=16
    n = 20
    while 16 * (n // 20) < 1000:
        n += 1
    rows.append({"check": "min contiguous sessions for 1000 positions at K=16", "value": n})
    w("capacity_checks.csv", rows, ["check", "value"])
    for r in rows:
        print(f"{r['check']}: {r['value']}")


def universe_bound(sessions):
    path = os.path.join(ROOT, "raw", "worldbank", "CM.MKT.LDOM.NO_USA_2003_2023.json")
    wb = {int(r["date"]): r["value"] for r in json.load(open(path))[1]}
    per_year = {}
    for s in sessions:
        per_year[s["date"].year] = per_year.get(s["date"].year, 0) + 1
    rows = []
    for y in range(2003, 2024):
        n = wb.get(y)
        rows.append({"year": y, "nyse_sessions": per_year[y], "wfe_listed_domestic_companies_usa": n,
                     "event_upper_bound_4_per_firm": 4 * n if n else "",
                     "events_per_100_eligible_firms_upper": 400,
                     "slot_capacity_K16_within_year": 16 * (per_year[y] // 20),
                     "fractional_capacity_K16": round(16 * per_year[y] / 20, 1)})
    w("universe_bound.csv", rows, list(rows[0].keys()))
    print(f"sessions 2003-2023: {sum(per_year.values())}; K=16 integer ideal over all: {cap.ideal_all_starts(sum(per_year.values()), 16)}")


def synthetic_demo(sessions, K):
    """SYNTHETIC events: 120 firms x 12 quarters 2019-2021, releases bunched 15-45 calendar days after quarter end."""
    rng = random.Random(42)
    idx = {s["date"]: i for i, s in enumerate(sessions)}
    sch_dates = sorted(idx)
    intervals, meta = [], {}
    for f in range(120):
        ind = f"IND{f % 6}"
        lag = rng.randint(15, 45)
        for y in (2019, 2020, 2021):
            for qe in (dt.date(y, 3, 31), dt.date(y, 6, 30), dt.date(y, 9, 30), dt.date(y, 12, 31)):
                d = qe + dt.timedelta(days=lag + rng.randint(-3, 3))
                i = next(j for j, x in enumerate(sch_dates) if x >= d)
                ent = i + 2          # release before open on session i -> reaction i+? (simplified: entry i+2)
                if ent + 19 < len(sessions):
                    eid = f"F{f:03d}_{qe.isoformat()}"
                    intervals.append((eid, ent, ent + 19))
                    meta[eid] = {"industry": ind}
    return intervals, meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--events")
    ap.add_argument("--K", type=int, default=16)
    ap.add_argument("--synthetic-demo", action="store_true")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    sessions, _ = nyse_calendar.build()
    directive_checks()
    universe_bound(sessions)
    if a.synthetic_demo:
        iv, meta = synthetic_demo(sessions, a.K)
        run(iv, a.K, sessions, "synthetic_demo", meta)
    if a.events:
        idx = {s["date"].isoformat(): i for i, s in enumerate(sessions)}
        iv, meta = [], {}
        for r in csv.DictReader(open(a.events)):
            eid = r["adsh"]
            iv.append((eid, idx[r["entry_date"]], idx[r["exit_date"]]))
            meta[eid] = {"industry": r.get("industry_4digit") or r.get("sic_pre_event", "")}
        run(iv, a.K, sessions, "events", meta)


if __name__ == "__main__":
    main()
