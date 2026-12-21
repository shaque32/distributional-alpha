#!/usr/bin/env python3
"""Fetch (cached) filing index pages and original XBRL instances for candidate-issuer 10-Q/10-K accessions that
are in the EDGAR full-index but absent from FSDS (data/missing_candidates.csv, made by gap.py), and parse them.

Writes raw/edgar/xbrl/<adsh>/{index.htm, <instance>} (cache) and data/repair_raw.jsonl (one JSON per accession).
Only filings with index date <= 2018-12-31 (guaranteed by index_lib) are requested.
Rerun is idempotent: cached files are reused, no network needed once cached.
"""
import json, os, re, sys, time, hashlib, datetime
sys.path.insert(0, "/home/user/wgs/acct/code")
import pandas as pd
import sec_http, xbrl_lib

ROOT = "/home/user/wgs"
CACHE = f"{ROOT}/raw/edgar/xbrl"
DATA = f"{ROOT}/acct/data"
SEAL = pd.Timestamp("2019-03-29")


def nodash(a):
    return a.replace("-", "")


def idx_url(cik, adsh):
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{nodash(adsh)}/{adsh}-index.htm"


def parse_index_page(html):
    """Row-wise parse of the 'Data Files'/'Document Format Files' tables. An XBRL instance is a document of type
    EX-101.INS or EX-100.INS (early voluntary/limited-program filings), or type XML described as an (extracted)
    XBRL instance document (filings from about 2017 with the instance extracted from the primary document)."""
    docs = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.S)
        if len(tds) < 4:
            continue
        m = re.search(r'<a href="([^"]+)">([^<]+)</a>', tds[2])
        if not m:
            continue
        desc = re.sub(r"<[^>]+>", "", tds[1]).strip()
        docs.append((m.group(1), m.group(2), desc, re.sub(r"<[^>]+>", "", tds[3]).strip()))
    ins = [(h, n) for h, n, d, t in docs if t in ("EX-101.INS", "EX-100.INS") or (t == "XML" and "INSTANCE" in d.upper())]
    per = re.search(r'Period of Report</div>\s*<div class="info">([^<]*)<', html)
    return dict(instance=ins[0][1] if ins else None, instance_href=ins[0][0] if ins else None,
                n_instances=len(ins), period=per.group(1).strip() if per else None,
                doc_types=sorted({t for _, _, _, t in docs}))


def fetch(url, dest):
    if os.path.exists(dest):
        return 200, open(dest, "rb").read(), False
    st, b = sec_http.get(url)
    if st == 200:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as fh:
            fh.write(b)
    return st, b, True


def process(row):
    cik, adsh = int(row["cik"]), row["adsh"]
    rec = dict(cik=cik, adsh=adsh, form=row["form"], filed=str(row["filed"])[:10], name=row["name"])
    d = f"{CACHE}/{adsh}"
    st, b, _ = fetch(idx_url(cik, adsh), f"{d}/index.htm")
    rec["index_http"] = st
    if st != 200:
        rec["status"] = "index_fetch_failed"
        return rec
    html = b.decode("utf-8", "replace")
    rec["index_sha256"] = sec_http.sha256(b)
    pi = parse_index_page(html)
    rec.update({k: pi[k] for k in ("instance", "n_instances", "period", "doc_types")})
    if not pi["instance"]:
        rec["status"] = "no_xbrl_instance"
        return rec
    url = "https://www.sec.gov" + pi["instance_href"] if pi["instance_href"].startswith("/") else None
    if url is None or not url.startswith("https://www.sec.gov/Archives/edgar/data/"):
        rec["status"] = "instance_url_unusable"
        return rec
    rec["instance_url"] = url
    st, b, _ = fetch(url, f"{d}/{os.path.basename(pi['instance'])}")
    rec["instance_http"] = st
    if st != 200:
        rec["status"] = "instance_fetch_failed"
        return rec
    rec["instance_sha256"] = sec_http.sha256(b)
    rec["instance_bytes"] = len(b)
    try:
        p = xbrl_lib.parse_instance(b, cik)
    except xbrl_lib.ParseError as e:
        rec["status"] = "parse_failed"
        rec["error"] = str(e)[:200]
        return rec
    dei = p["dei"]
    rec["dei"] = dei
    period = dei.get("DocumentPeriodEndDate") or pi["period"]
    rec["period_source"] = "dei" if dei.get("DocumentPeriodEndDate") else "index_page"
    if not period:
        rec["status"] = "period_missing"
        return rec
    period = xbrl_lib.dt.date.fromisoformat(period[:10]).isoformat() if re.match(r"\d{4}-\d{2}-\d{2}", period) else None
    if period is None:
        rec["status"] = "period_unparsable"
        return rec
    rec["period"] = period
    rec["n_ctx"], rec["n_other_entity"], rec["n_dim_skipped"], rec["n_unit_skipped"] = (
        p["n_ctx"], p["n_other_entity"], p["n_dim_skipped"], p["n_unit_skipped"])
    rec["facts"] = xbrl_lib.collapse(p, period)
    rec["status"] = "parsed"
    return rec


def main():
    miss = pd.read_csv(f"{DATA}/missing_candidates.csv", dtype={"adsh": str})
    miss = miss.drop_duplicates(["cik", "adsh"]).sort_values("filed", ascending=False)
    if (pd.to_datetime(miss["filed"]) >= SEAL).any():
        raise SystemExit("refusing: sealed date")
    out = f"{DATA}/repair_raw.jsonl"
    done = {}
    if os.path.exists(out):
        for l in open(out):
            r = json.loads(l)
            done[(r["cik"], r["adsh"])] = r
    n = 0
    with open(out, "a") as fh:
        for row in miss.to_dict("records"):
            if (int(row["cik"]), row["adsh"]) in done and done[(int(row["cik"]), row["adsh"])]["status"] not in (
                    "index_fetch_failed", "instance_fetch_failed", "no_xbrl_instance"):
                continue
            rec = process(row)
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            n += 1
            if n % 100 == 0:
                print(n, "of", len(miss), flush=True)
    print("done", n)


if __name__ == "__main__":
    main()
