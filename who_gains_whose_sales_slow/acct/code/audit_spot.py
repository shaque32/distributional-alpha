#!/usr/bin/env python3
"""Spot check of panel rows against the original EDGAR filings (index page + original XBRL instance), independent
of FSDS: revenue, operating income, period, filed date. 5 formal random issuer-quarters (seed 20261221) plus 25
extra rows as parser-equivalence evidence. Output: data/spotcheck.csv and data/spotcheck.json.
Uses cached downloads in raw/edgar/xbrl/<adsh>/."""
import json, re, sys
sys.path.insert(0, "/home/user/wgs/acct/code")
import numpy as np
import pandas as pd
import repair, sec_http, xbrl_lib

ROOT = "/home/user/wgs"
DATA = f"{ROOT}/acct/data"
R_TAGS = xbrl_lib.R_TAGS


def page_info(cik, adsh):
    d = f"{repair.CACHE}/{adsh}"
    st, b, _ = repair.fetch(repair.idx_url(cik, adsh), f"{d}/index.htm")
    html = b.decode("utf-8", "replace")
    fd = re.search(r'Filing Date</div>\s*<div class="info">([^<]*)<', html)
    pi = repair.parse_index_page(html)
    pi["filing_date"] = fd.group(1).strip() if fd else None
    return pi


def instance_facts(cik, adsh, pi):
    url = "https://www.sec.gov" + pi["instance_href"]
    st, b, _ = repair.fetch(url, f"{repair.CACHE}/{adsh}/{pi['instance']}")
    p = xbrl_lib.parse_instance(b, cik)
    per = p["dei"].get("DocumentPeriodEndDate") or pi["period"]
    return per, {(x["tag"], x["qtrs"]): x for x in xbrl_lib.collapse(p, per)}


def pick_R(tg, q):
    for t in R_TAGS:
        if (t, q) in tg:
            return t, tg[(t, q)]
    return None, None


def check_row(r):
    out = dict(cik=int(r.cik), adsh=r.adsh, form=r.form, period_panel=str(r.period_dt.date()), filed_panel=str(r.filed.date()),
               pos=r.pos, rev_tag_panel=r.rev_tag, R_panel=r.R, O_panel=r.O)
    pi = page_info(int(r.cik), r.adsh)
    out["period_edgar"], out["filed_edgar"] = pi["period"], pi["filing_date"]
    if not pi["instance"]:
        out["status"] = "no_instance"
        return out
    per, tg = instance_facts(int(r.cik), r.adsh, pi)
    out["period_instance"] = per
    if r.form == "10-Q":
        tag, f = pick_R(tg, 1)
        out["R_edgar"] = f["value"] if f else np.nan
        o = tg.get((xbrl_lib.O_TAG, 1))
        out["O_edgar"] = o["value"] if o else np.nan
        out["rev_tag_edgar"] = tag
    else:
        tag, f = pick_R(tg, 4)
        o4 = tg.get((xbrl_lib.O_TAG, 4))
        out["rev_tag_edgar"] = tag
        a3 = r.adsh_q3
        if isinstance(a3, str):
            p3 = page_info(int(r.cik), a3)
            if p3["instance"]:
                _, tg3 = instance_facts(int(r.cik), a3, p3)
                r9 = tg3.get((tag, 3)) if tag else None
                o9 = tg3.get((xbrl_lib.O_TAG, 3))
                out["R_edgar"] = (f["value"] - r9["value"]) if (f and r9 and not f["conflict"] and not r9["conflict"]) else np.nan
                out["O_edgar"] = (o4["value"] - o9["value"]) if (o4 and o9) else np.nan
                out["q3_adsh"] = a3
        # reference only: the quarterly Q4 fact reported inside the 10-K, if any
        t1, f1 = pick_R(tg, 1)
        out["R_reported_q4_in_10K"] = f1["value"] if f1 else np.nan
    out["status"] = "checked"
    return out


def main():
    Q = pd.read_pickle(f"{DATA}/panel_full.pkl")
    pool = Q[(Q["source"] == "fsds") & (Q["R_status"] == "ok") & (Q["O_status"] == "ok") & (Q["filed"] >= "2011-06-01") &
             (Q["filed"] <= "2018-12-31")]
    rng = np.random.default_rng(20261221)
    pick = rng.choice(len(pool), size=30, replace=False)
    rows = pool.iloc[pick]
    res = []
    for i, r in enumerate(rows.itertuples()):
        o = check_row(r)
        o["sample"] = "formal5" if i < 5 else "extra25"
        res.append(o)
    # targeted extra sample of Q4-derived rows (10-K minus original Q3 nine-month YTD), same seed
    p10 = pool[(pool["form"] == "10-K") & pool["adsh_q3"].notna()]
    for r in p10.iloc[rng.choice(len(p10), size=10, replace=False)].itertuples():
        o = check_row(r)
        o["sample"] = "q4derived10"
        res.append(o)
    df = pd.DataFrame(res)
    def eq(a, b):
        return (np.isclose(a, b, rtol=0, atol=0.5) | (a.isna() & b.isna()))
    df["period_ok"] = df["period_panel"] == df["period_edgar"]
    df["filed_ok"] = df["filed_panel"] == df["filed_edgar"]
    df["R_ok"] = eq(df["R_panel"], df["R_edgar"])
    df["O_ok"] = eq(df["O_panel"], df["O_edgar"])
    df.to_csv(f"{DATA}/spotcheck.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    print(df[["sample", "cik", "adsh", "form", "period_panel", "period_ok", "filed_panel", "filed_edgar", "filed_ok", "R_panel", "R_edgar", "R_ok", "O_panel", "O_edgar", "O_ok"]].to_string())
    print(df[df["form"] == "10-K"][["adsh", "R_panel", "R_edgar", "R_reported_q4_in_10K"]].to_string())
    print(df.groupby("sample")[["period_ok", "filed_ok", "R_ok", "O_ok"]].agg(["sum", "count"]))


if __name__ == "__main__":
    main()
