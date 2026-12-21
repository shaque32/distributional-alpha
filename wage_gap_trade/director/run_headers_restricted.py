"""Director wrapper: fetch 8-K headers only for candidate earnings 8-Ks of domestic nonfinancial firms whose
S record is ok and whose periodic filing was filed 2012-01-01..2018-12-31 (dev window is fed by these; Q4-2018 results
filed in 2019 are outside this pass). Skips header fetches for periodic filings without FSDS coverage (no S anyway)."""
import csv, os, sys, datetime as dt
EV = "/home/user/wgt/events"
sys.path.insert(0, os.path.join(EV, "scripts"))
import run_pipeline as rp
from wgtevents.sec_client import SecClient
from wgtevents import edgar_index, headers

def main():
    rate = float(os.environ.get("RATE", "8")); dry = "--count" in sys.argv
    srec = list(csv.DictReader(open(os.path.join(EV, "work/s_records.csv"))))
    keep = [r for r in srec if r["status_comparative"] == "ok" and r["countryinc"] == "US" and r["sic"]
            and not (6000 <= int(r["sic"]) <= 6799) and "2012-01-01" <= r["filed"] <= "2018-12-31"]
    ciks = {r["cik"] for r in keep}
    idx = [r for r in csv.DictReader(open(os.path.join(EV, "work/index_rows.csv")))
           if r["cik"] in ciks and r["form"] in edgar_index.EARNINGS_8K]
    cands = rp._candidate_8ks(idx, keep, [])
    print("s_records kept", len(keep), "ciks", len(ciks), "candidate 8-Ks", len(cands), flush=True)
    if dry: return
    client = SecClient(os.path.join(EV, "raw", "sec"), rate=rate)
    out = []
    for i, r in enumerate(cands):
        row = edgar_index.IndexRow(int(r["cik"]), r["company"], r["form"], dt.date.fromisoformat(r["date_filed"]), r["filename"])
        try:
            h = headers.parse_header(client.get(row.url("hdr"), row.date_filed).decode("latin-1"))
            out.append(rp._hdr_row(row, h))
        except Exception as e:
            print("ERR", row.url("hdr"), repr(e)[:200], flush=True)
        if i % 2000 == 0: print(i, client.n_network, flush=True)
    rp._w(os.path.join(EV, "work/headers.csv"), out, rp.HDR_FIELDS)
    print("done headers", len(out))

if __name__ == "__main__":
    main()
