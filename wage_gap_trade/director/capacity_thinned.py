"""Sensitivity: capacity on the actual proxy calendar after random thinning (seed 7) to the batch's verified-eligible
share and lower shares (stand-ins for unmapped industry and multibusiness exclusions). K=16 and K=14, dev after warm-up."""
import csv, os, sys, random, json, datetime as dt
EV = "/home/user/wgt/events"; sys.path.insert(0, os.path.join(EV, "scripts"))
from wgtevents import nyse_calendar, schedule, capacity, headers
sessions, _ = nyse_calendar.build(); sch = schedule.Schedule(sessions); D = [s["date"] for s in sessions]
rows = [r for r in csv.DictReader(open(os.path.join(EV, "work/s_records.csv"))) if r["status_comparative"] == "ok" and r["countryinc"] == "US"
        and r["sic"] and not (6000 <= int(r["sic"]) <= 6799) and "2012-01-01" <= r["filed"] <= "2018-12-31"]
iv = []
for r in rows:
    p = sch.plan(dt.datetime.strptime(r["accepted"][:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=headers.NY))
    if p["status"] == "ok" and D[p["entry_idx"]] >= dt.date(2013, 4, 1) and D[p["exit_idx"]] <= dt.date(2019, 3, 28):
        iv.append((r["adsh"], p["entry_idx"], p["exit_idx"]))
out = {}
for share in (1.0, 0.309, 0.10, 0.03, 0.01):
    rng = random.Random(7); sub = [x for x in iv if rng.random() < share]
    out[str(share)] = {"events": len(sub), "K16": len(capacity.greedy_k_slots(sub, 16)["selected"]), "K14": len(capacity.greedy_k_slots(sub, 14)["selected"])}
json.dump(out, open("out/capacity_thinned.json", "w"), indent=1); print(out)
