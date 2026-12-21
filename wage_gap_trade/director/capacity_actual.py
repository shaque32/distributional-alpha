"""Generous capacity bound on the ACTUAL filing calendar (director). Events = periodic filings of domestic
nonfinancial SEC registrants with a comparable S (FSDS, filed 2012-2018). Timing proxy = periodic filing acceptance
(an upper bound on first availability; an earlier Item 2.02 8-K shifts entry earlier by days). Ignores costs, industry
eligibility, listing status; assumes every event triggers. K slots; 20-session hold; dev trading window."""
import csv, os, sys, json, datetime as dt, collections
EV = "/home/user/wgt/events"; sys.path.insert(0, os.path.join(EV, "scripts"))
from wgtevents import nyse_calendar, schedule, capacity, headers
sessions, _ = nyse_calendar.build(); sch = schedule.Schedule(sessions)
date_of = [s["date"] for s in sessions]
rows = [r for r in csv.DictReader(open(os.path.join(EV, "work/s_records.csv")))
        if r["status_comparative"] == "ok" and r["countryinc"] == "US" and r["sic"]
        and not (6000 <= int(r["sic"]) <= 6799) and "2012-01-01" <= r["filed"] <= "2018-12-31"]
cik_of = {r["adsh"]: r["cik"] for r in rows}
out = {}
for wname, lo, hi in [("dev_full", dt.date(2012, 3, 27), dt.date(2019, 3, 28)),
                      ("dev_after_warmup", dt.date(2013, 4, 1), dt.date(2019, 3, 28))]:
    iv = []
    for r in rows:
        acc = dt.datetime.strptime(r["accepted"][:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=headers.NY)
        p = sch.plan(acc)
        if p["status"] != "ok": continue
        e0, e1 = date_of[p["entry_idx"]], date_of[p["exit_idx"]]
        if e0 >= lo and e1 <= hi:
            iv.append((r["adsh"], p["entry_idx"], p["exit_idx"]))
    res = {"events": len(iv), "firms": len({cik_of[a] for a, _, _ in iv})}
    for K in (14, 16):
        g = capacity.greedy_k_slots(iv, K)
        res[f"max_positions_K{K}"] = len(g["selected"])
        if K == 16:
            occ = g["occupancy"]
            res["binding_days_K16"] = sum(1 for v in occ.values() if v >= 16)
            byyr = collections.Counter(date_of[e[1]].year for e in iv if e[0] in g["slot_of"])
            res["selected_by_entry_year_K16"] = dict(sorted(byyr.items()))
            with open(f"/home/user/wgt/director/out/occupancy_{wname}_K16.csv", "w") as f:
                f.write("date,open_positions\n")
                for d in sorted(occ): f.write(f"{date_of[d]},{occ[d]}\n")
            with open(f"/home/user/wgt/director/out/rejected_{wname}_K16.csv", "w") as f:
                f.write("adsh,entry,exit,n_binding_days\n")
                for eid, s, e, b in g["rejected"]: f.write(f"{eid},{date_of[s]},{date_of[e]},{len(b)}\n")
    # slots needed for 1,000
    K = 1
    while len(capacity.greedy_k_slots(iv, K)["selected"]) < 1000: K += 1
    res["slots_needed_for_1000"] = K
    evy = collections.Counter(date_of[s].year for _, s, _ in iv); res["events_by_entry_year"] = dict(sorted(evy.items()))
    out[wname] = res
json.dump(out, open("/home/user/wgt/director/out/capacity_actual.json", "w"), indent=1); print(json.dumps(out, indent=1))
