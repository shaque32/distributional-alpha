#!/usr/bin/env python3
"""Write the NYSE regular-session calendar 2003-01-01..2023-12-31 (no network).
Usage: python3 -I scripts/build_calendar.py -> out/nyse_sessions_2003_2023.csv, out/nyse_closed_weekdays_2003_2023.csv"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wgtevents import nyse_calendar as nc  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "out")
os.makedirs(OUT, exist_ok=True)
sessions, closed = nc.build()
with open(os.path.join(OUT, "nyse_sessions_2003_2023.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["session_idx", "date", "open_et", "close_et", "early_close", "note"])
    for i, s in enumerate(sessions):
        w.writerow([i, s["date"].isoformat(), s["open"].isoformat(), s["close"].isoformat(), s["early_close"], s["note"]])
with open(os.path.join(OUT, "nyse_closed_weekdays_2003_2023.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["date", "type", "reason", "source"])
    for d, t, why in closed:
        w.writerow([d.isoformat(), t, why, nc.SPECIAL_CLOSURES.get(d, ("", "rule-based; cross-checked"))[1]])
print(f"sessions={len(sessions)} closed_weekdays={len(closed)} early_closes={sum(s['early_close'] for s in sessions)}")
