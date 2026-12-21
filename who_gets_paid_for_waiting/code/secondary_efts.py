#!/usr/bin/env python3
"""EDGAR full-text search, end date forced to <= 2019-03-28 (seal, applied before retrieval).
Prints only metadata (date, form, company, accession path); no document text.
Needs env SEC_UA (never printed or stored).
Usage: secondary_efts.py 'QUERY' [--start 2001-01-01] [--end 2019-03-28] [--forms 8-K,SC 14D9] [--from 0] [--csv out]
"""
import argparse, csv, json, os, subprocess, sys, time, urllib.parse
p = argparse.ArgumentParser()
p.add_argument("q"); p.add_argument("--start", default="2001-01-01"); p.add_argument("--end", default="2019-03-28")
p.add_argument("--forms"); p.add_argument("--from", dest="frm", type=int, default=0)
p.add_argument("--pages", type=int, default=1); p.add_argument("--csv"); p.add_argument("--quiet", action="store_true")
a = p.parse_args()
if a.end > "2019-03-28": sys.exit("refused: end date after seal")
rows = []; total = None
for i in range(a.pages):
    qs = {"q": a.q, "dateRange": "custom", "startdt": a.start, "enddt": a.end, "from": a.frm + 100 * i}
    if a.forms: qs["forms"] = a.forms
    d = None
    for attempt in range(6):
        r = subprocess.run(["curl", "-sS", "--max-time", "60", "-A", os.environ["SEC_UA"],
                            "https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(qs)], capture_output=True)
        try: d = json.loads(r.stdout)
        except Exception: d = None
        if d and "hits" in d: break
        time.sleep(2 * (attempt + 1))
    if not d or "hits" not in d: print("error after retries", json.dumps(d)[:200]); break
    total = d["hits"]["total"]["value"]
    for h in d["hits"]["hits"]:
        s = h["_source"]
        if s["file_date"] > "2019-03-28": continue
        acc, _, fn = h["_id"].partition(":")
        cik = s["ciks"][0].lstrip("0")
        rows.append([s["file_date"], s.get("form"), s.get("file_type"), "; ".join(s["display_names"])[:110],
                     f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-','')}/{fn}"])
    if len(d["hits"]["hits"]) < 100: break
rows.sort()
print("total hits:", total, "rows:", len(rows), "window:", a.start, a.end)
if not a.quiet:
    for r_ in rows: print(" | ".join(str(x) for x in r_))
if a.csv:
    with open(a.csv, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["file_date", "form", "file_type", "filer", "url"]); w.writerows(rows)
