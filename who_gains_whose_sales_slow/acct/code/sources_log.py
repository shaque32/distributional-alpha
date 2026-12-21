#!/usr/bin/env python3
"""data/filings_sources.csv: URL, retrieval time (file mtime, UTC) and sha256 of every EDGAR filing page / XBRL
instance cached under raw/edgar/xbrl/<accession>/ for this study."""
import csv, datetime, hashlib, json, os
import pandas as pd

ROOT = "/home/user/wgs"
CACHE = f"{ROOT}/raw/edgar/xbrl"
DATA = f"{ROOT}/acct/data"


def main():
    P = pd.read_pickle(f"{DATA}/panel_full.pkl")
    cik = dict(zip(P["adsh"], P["cik"]))
    for l in open(f"{DATA}/repair_raw.jsonl"):
        r = json.loads(l)
        cik[r["adsh"]] = r["cik"]
    rows = []
    for a, c in cik.items():
        d = f"{CACHE}/{a}"
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            p = f"{d}/{f}"
            b = open(p, "rb").read()
            nd = a.replace("-", "")
            url = (f"https://www.sec.gov/Archives/edgar/data/{int(c)}/{nd}/{a}-index.htm" if f == "index.htm"
                   else f"https://www.sec.gov/Archives/edgar/data/{int(c)}/{nd}/{f}")
            rows.append((url, datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                         hashlib.sha256(b).hexdigest(), len(b)))
    with open(f"{DATA}/filings_sources.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["url", "retrieved_utc", "sha256", "bytes"])
        w.writerows(rows)
    print(len(rows), "files;", sum(1 for r in rows if not r[0].endswith("-index.htm")), "instances")


if __name__ == "__main__":
    main()
