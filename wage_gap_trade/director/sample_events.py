"""Reproducible batch (seed 20261221, 3,000 periodic filings): earliest Item 2.02 8-K vs periodic filing timing,
and the pipeline's own event/exclusion logic (stage_events) on that batch."""
import csv, os, sys, random, json, collections, datetime as dt
EV = "/home/user/wgt/events"; sys.path.insert(0, os.path.join(EV, "scripts"))
import run_pipeline as rp
from wgtevents import nyse_calendar, schedule, headers
rows = [r for r in csv.DictReader(open(os.path.join(EV, "work/s_records.csv"))) if r["status_comparative"] == "ok" and r["countryinc"] == "US"
        and r["sic"] and not (6000 <= int(r["sic"]) <= 6799) and "2012-01-01" <= r["filed"] <= "2018-12-31"]
random.Random(20261221).shuffle(rows); keep = rows[:3000]
ciks = {r["cik"] for r in keep}
idx = [r for r in csv.DictReader(open(os.path.join(EV, "work/index_rows.csv"))) if r["cik"] in ciks]
hd = list(csv.DictReader(open(os.path.join(EV, "work/headers_sample.csv"))))
ev, ex, counts = rp.stage_events(idx, keep, hd, "/home/user/wgt/director/out/sample_pipeline")
sessions, _ = nyse_calendar.build(); sch = schedule.Schedule(sessions)
shift = collections.Counter(); tod = collections.Counter(); lagd = []
for e in ev:
    if e["usable_source"] != "8-K Item 2.02": shift["periodic_first"] += 1
    u = dt.datetime.fromisoformat(e["usable_et"]); t = u.hour * 60 + u.minute
    tod["before_0930" if t < 570 else ("after_1600" if t >= 960 else "intraday")] += 1
    s = next(r for r in keep if r["adsh"] == e["adsh"])
    pacc = dt.datetime.strptime(s["accepted"][:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=headers.NY)
    p = sch.plan(pacc)
    if p["status"] == "ok": lagd.append(p["entry_idx"] - e["entry_idx"])
lagd.sort()
q = lambda p: lagd[int(p * (len(lagd) - 1))]
out = {"batch_filings": len(keep), "filter_counts": counts, "time_of_day_first_availability": dict(tod),
       "periodic_filing_first": shift["periodic_first"], "entry_shift_sessions_proxy_minus_true": {"median": q(.5), "p10": q(.1), "p90": q(.9), "n": len(lagd)},
       "distinct_firms_eligible": len({e["cik"] for e in ev}), "sic_codes_eligible": len({e["sic_pre_event"] for e in ev})}
json.dump(out, open("/home/user/wgt/director/out/sample_summary.json", "w"), indent=1); print(json.dumps(out, indent=1))
