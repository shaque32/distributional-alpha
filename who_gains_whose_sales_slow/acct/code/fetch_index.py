#!/usr/bin/env python3
"""Download EDGAR full-index form.idx for 2010Q1..2018Q4 (only these URLs) into raw/edgar/xbrl/_fullindex/ and write
data/index_sources.csv (URL, UTC time, sha256). User-Agent comes from env SEC_UA via sec_http (never printed or stored)."""
import csv, datetime, hashlib, os, sys
sys.path.insert(0, "/home/user/wgs/acct/code")
import sec_http

ROOT = "/home/user/wgs"
OUT = f"{ROOT}/raw/edgar/xbrl/_fullindex"
os.makedirs(OUT, exist_ok=True)
rows = []
for y in range(2010, 2019):
    for q in range(1, 5):
        url = f"https://www.sec.gov/Archives/edgar/full-index/{y}/QTR{q}/form.idx"
        dest = f"{OUT}/form_{y}Q{q}.idx"
        if not os.path.exists(dest):
            st, b = sec_http.get(url)
            if st != 200:
                raise SystemExit(f"failed {url} status {st}")
            open(dest, "wb").write(b)
        h = hashlib.sha256(open(dest, "rb").read()).hexdigest()
        rows.append(dict(url=url, file=os.path.basename(dest), sha256=h, bytes=os.path.getsize(dest),
                         retrieved_utc=datetime.datetime.fromtimestamp(os.path.getmtime(dest), datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")))
with open(f"{ROOT}/acct/data/index_sources.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "index files")
