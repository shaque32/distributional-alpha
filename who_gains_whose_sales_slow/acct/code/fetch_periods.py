#!/usr/bin/env python3
"""FSDS `period` is rounded to the nearest month-end (FSDS documentation), so 52/53-week calendars and 14-week
quarters are invisible in it. This script reads the true 'Period of Report' (and Filing Date) from each filing's
EDGAR index page (cached under raw/edgar/xbrl/<adsh>/index.htm).
Phase 1: every 10-K of the panel. Phase 2: every other filing of issuers whose 10-K period ends are not (all)
month-ends. Writes data/period_true.csv."""
import re, sys, os
sys.path.insert(0, "/home/user/wgs/acct/code")
import pandas as pd
import repair

ROOT = "/home/user/wgs"
DATA = f"{ROOT}/acct/data"


def get_page(cik, adsh):
    st, b, _ = repair.fetch(repair.idx_url(cik, adsh), f"{repair.CACHE}/{adsh}/index.htm")
    if st != 200:
        return dict(http=st)
    html = b.decode("utf-8", "replace")
    per = re.search(r'Period of Report</div>\s*<div class="info">([^<]*)<', html)
    fd = re.search(r'Filing Date</div>\s*<div class="info">([^<]*)<', html)
    return dict(http=200, period_true=per.group(1).strip() if per else None, filing_date=fd.group(1).strip() if fd else None)


def run(rows, out_rows, tag):
    from concurrent.futures import ThreadPoolExecutor
    items = list(rows.itertuples())

    def one(r):
        d = get_page(int(r.cik), r.adsh)
        return dict(adsh=r.adsh, cik=int(r.cik), form=r.form, period_fsds=str(r.period_dt.date()), **d)

    with ThreadPoolExecutor(4) as ex:      # the shared limiter in sec_http keeps the total under 2.8 requests/second
        for i, rec in enumerate(ex.map(one, items)):
            out_rows.append(rec)
            if i % 200 == 0:
                print(tag, i, "of", len(items), flush=True)


def main():
    P = pd.read_pickle(f"{DATA}/panel_full.pkl")
    P = P[P["source"] == "fsds"]
    out = []
    run(P[P["form"] == "10-K"], out, "phase1")
    d = pd.DataFrame(out)
    d["pt"] = pd.to_datetime(d["period_true"], errors="coerce")
    d.to_csv(f"{DATA}/period_true_phase1.csv", index=False)
    k = d[d["pt"].notna()]
    me = k.groupby("cik")["pt"].apply(lambda s: s.dt.is_month_end.mean())
    nonme = set(me[me < 1.0].index) | set(set(P["cik"]) - set(k["cik"]))
    print("issuers with a non-month-end 10-K period or no 10-K page:", len(nonme), flush=True)
    rest = P[P["cik"].isin(nonme) & (P["form"] != "10-K")]
    run(rest, out, "phase2")
    d = pd.DataFrame(out)
    d.to_csv(f"{DATA}/period_true.csv", index=False)
    print("done", len(d))


if __name__ == "__main__":
    main()
