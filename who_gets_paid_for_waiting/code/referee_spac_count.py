#!/usr/bin/env python3
"""Referee: metadata-only list of blank-check companies' proxy / tender filings that mention a trust account and redemption
or conversion rights. EDGAR full-text search, server-side end date never after 2019-03-28. Needs SEC_UA. Reads no document text.
Keyword search, not reviewed row by row. Writes data/referee_spac_filings.csv."""
import csv, json, os, subprocess, time, urllib.parse
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "referee_spac_filings.csv")
def q(s, a, b, fr):
    assert b <= "2019-03-28"
    u = "https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode({"q": s, "forms": "DEFM14A,DEF 14A,SC TO-I,DEFR14A", "dateRange": "custom", "startdt": a, "enddt": b, "from": fr})
    for _ in range(5):
        o = subprocess.run(["curl", "-s", "-A", os.environ["SEC_UA"], u], capture_output=True).stdout; time.sleep(.5)
        try:
            j = json.loads(o)
            if "hits" in j: return j["hits"]
        except ValueError: pass
        time.sleep(1.5)
    raise SystemExit("search failed; list would be incomplete")
rows = {}
for y in range(2005, 2020):
    b = f"{y}-12-31" if y < 2019 else "2019-03-28"
    for s in ('"trust account" "blank check" "initial business combination" redeem', '"trust account" "blank check" "business combination" "conversion rights"'):
        fr = 0
        while True:
            h = q(s, f"{y}-01-01", b, fr)
            for x in h["hits"]:
                o = x["_source"]; rows.setdefault((o["ciks"][0], y), (o["file_date"], o["form"], o["display_names"][0].split("  (")[0], "|".join(o.get("sics") or []), o["adsh"]))
            fr += 100
            if fr >= h["total"]["value"] or not h["hits"]: break
with open(OUT, "w", newline="") as f:
    w = csv.writer(f); w.writerow("cik year file_date form name current_sic accession".split())
    for (k, y), v in sorted(rows.items(), key=lambda z: z[1][0]): w.writerow([k, y, *v])
print("company-years", len(rows))
