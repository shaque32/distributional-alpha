"""Director wrapper (resumable via cache): for each kept periodic filing (domestic, nonfinancial, S ok, filed
2012-01-01..2018-12-31), fetch headers of candidate 8-Ks in (period_end, filed] in order of filing date, stopping at
the first that carries an earnings item (Item 2.02 / Item 12) or after MAXC candidates. Writes work/headers.csv."""
import csv, os, sys, datetime as dt, collections
EV = "/home/user/wgt/events"
sys.path.insert(0, os.path.join(EV, "scripts"))
import run_pipeline as rp
from wgtevents.sec_client import SecClient
from wgtevents import edgar_index, headers

def main():
    rate = float(os.environ.get("RATE", "8")); maxc = int(os.environ.get("MAXC", "3"))
    offline = "--offline" in sys.argv
    srec = list(csv.DictReader(open(os.path.join(EV, "work/s_records.csv"))))
    keep = [r for r in srec if r["status_comparative"] == "ok" and r["countryinc"] == "US" and r["sic"]
            and not (6000 <= int(r["sic"]) <= 6799) and "2012-01-01" <= r["filed"] <= "2018-12-31"]
    n = int(os.environ.get("SAMPLE", "0"))
    if n:
        import random
        random.Random(20261221).shuffle(keep); keep = sorted(keep[:n], key=lambda r: (r["cik"], r["filed"]))
    ciks = {r["cik"] for r in keep}
    by = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(EV, "work/index_rows.csv"))):
        if r["cik"] in ciks and r["form"] in edgar_index.EARNINGS_8K:
            by[r["cik"]].append(r)
    for v in by.values(): v.sort(key=lambda r: (r["date_filed"], r["filename"]))
    client = SecClient(os.path.join(EV, "raw", "sec"), rate=rate, offline=offline)
    out, seen = [], {}
    for i, s in enumerate(keep):
        pe, fd = s["period"], s["filed"]
        cands = [r for r in by.get(s["cik"], []) if pe < r["date_filed"] <= fd][:maxc]
        for r in cands:
            row = edgar_index.IndexRow(int(r["cik"]), r["company"], r["form"], dt.date.fromisoformat(r["date_filed"]), r["filename"])
            if row.accession in seen:
                rec = seen[row.accession]
            else:
                try:
                    h = headers.parse_header(client.get(row.url("hdr"), row.date_filed).decode("latin-1"))
                except Exception as e:
                    print("ERR", row.url("hdr"), repr(e)[:150], flush=True); continue
                rec = rp._hdr_row(row, h); seen[row.accession] = rec; out.append(rec)
            if rec["earnings_release"] == "yes": break
        if i % 5000 == 0: print(i, len(keep), "net", client.n_network, flush=True)
    rp._w(os.path.join(EV, os.environ.get("OUTF", "work/headers.csv")), out, rp.HDR_FIELDS)
    print("done headers", len(out), "network", client.n_network)

if __name__ == "__main__":
    main()
