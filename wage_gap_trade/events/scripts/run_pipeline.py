#!/usr/bin/env python3
"""Event-universe pipeline (resumable; every request seal-checked; cached under raw/sec/).

Stages (run in order; each is idempotent and resumes from cache):
  index    : EDGAR full-index master.idx for each quarter -> work/index_rows.csv
  fsds     : DERA Financial Statement Data Sets 2009q1.. -> work/s_records.csv (S, both bases)
  headers  : .hdr.sgml for (a) periodic filings without FSDS coverage, (b) candidate 8-Ks filed between a
             periodic filing's period end and its filing date -> work/headers.csv
  events   : join, earliest availability, filters, listing status, schedule -> out/events.csv,
             out/exclusion_log.csv, out/filter_counts.csv

Example (owner-approved contact required; nothing is sent without SEC_UA):
  SEC_UA="Name email@domain" .venv/bin/python -I scripts/run_pipeline.py --start 2003Q1 --end 2023Q4 --stage all
Dry run (no network, prints plan and seal decisions):
  .venv/bin/python -I scripts/run_pipeline.py --start 2003Q1 --end 2023Q4 --dry-run
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from wgtevents import edgar_index, filters, fsds, headers, listing, nyse_calendar, schedule, seal  # noqa: E402
from wgtevents.sec_client import SecClient  # noqa: E402

ROOT = os.path.dirname(HERE)


def _w(path, rows, fields):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def _r(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


class Budget:
    def __init__(self, n):
        self.n = n

    def take(self, client):
        if self.n is not None and client.n_network >= self.n:
            raise SystemExit(f"request budget {self.n} reached; rerun the same command to resume from cache")


def stage_index(client, quarters, work, budget):
    rows = []
    for y, q in quarters:
        budget.take(client)
        text = client.get(edgar_index.index_url(y, q, "master")).decode("latin-1")
        for r in edgar_index.parse_master(text):
            rows.append({"cik": r.cik, "company": r.company, "form": r.form,
                         "date_filed": r.date_filed.isoformat(), "filename": r.filename})
    _w(os.path.join(work, "index_rows.csv"), rows, ["cik", "company", "form", "date_filed", "filename"])
    return rows


def stage_fsds(client, quarters, work, budget):
    filings = {}
    for y, q in quarters:
        if (y, q) < (2009, 1):
            continue
        budget.take(client)
        url = fsds.fsds_url(y, q)
        client.get(url)
        subs, nums = fsds.load_zip(client.cache_path(url))
        filings.update(fsds.facts_by_filing(subs, nums))
    recs = fsds.s_records(filings)
    fields = list(recs[0].keys()) if recs else ["cik"]
    _w(os.path.join(work, "s_records.csv"), recs, fields)
    return recs


def _candidate_8ks(index_rows, s_recs, periodic_hdrs):
    """8-Ks filed in [period_end + 1, periodic filing date] for each periodic filing of the same CIK."""
    windows = {}
    for r in s_recs:
        windows.setdefault(int(r["cik"]), []).append((dt.date.fromisoformat(r["period"]),
                                                      dt.date.fromisoformat(r["filed"])))
    for h in periodic_hdrs:
        if h.get("period"):
            windows.setdefault(int(h["cik"]), []).append((dt.date.fromisoformat(h["period"]),
                                                          dt.date.fromisoformat(h["date_filed"])))
    out = []
    for r in index_rows:
        if r["form"] not in edgar_index.EARNINGS_8K:
            continue
        d = dt.date.fromisoformat(r["date_filed"])
        for pe, fd in windows.get(int(r["cik"]), []):
            if pe < d <= fd:
                out.append(r)
                break
    return out


def stage_headers(client, index_rows, s_recs, work, budget):
    have = {(r["adsh"]) for r in s_recs}
    out = []
    periodic_hdrs = []
    for r in index_rows:  # (a) periodic filings without FSDS coverage
        if r["form"] in edgar_index.PERIODIC and not r["form"].endswith("/A"):
            row = edgar_index.IndexRow(int(r["cik"]), r["company"], r["form"],
                                       dt.date.fromisoformat(r["date_filed"]), r["filename"])
            if row.accession in have:
                continue
            budget.take(client)
            h = headers.parse_header(client.get(row.url("hdr"), row.date_filed).decode("latin-1"))
            rec = _hdr_row(row, h)
            periodic_hdrs.append(rec)
            out.append(rec)
    for r in _candidate_8ks(index_rows, s_recs, periodic_hdrs):  # (b) candidate 8-Ks
        row = edgar_index.IndexRow(int(r["cik"]), r["company"], r["form"],
                                   dt.date.fromisoformat(r["date_filed"]), r["filename"])
        budget.take(client)
        h = headers.parse_header(client.get(row.url("hdr"), row.date_filed).decode("latin-1"))
        out.append(_hdr_row(row, h))
    _w(os.path.join(work, "headers.csv"), out, HDR_FIELDS)
    return out


HDR_FIELDS = ["cik", "company", "form", "date_filed", "accession", "acceptance", "period", "items",
              "earnings_release", "sic", "state_inc", "ba_state"]


def _hdr_row(row, h):
    return {"cik": row.cik, "company": row.company, "form": row.form, "date_filed": row.date_filed.isoformat(),
            "accession": row.accession, "acceptance": h["acceptance"].isoformat() if h["acceptance"] else "",
            "period": h["period"].isoformat() if h.get("period") else "", "items": ";".join(h["items"]),
            "earnings_release": headers.is_earnings_release(h["items"], row.date_filed),
            "sic": h.get("sic") or "", "state_inc": h.get("state_inc") or "", "ba_state": h.get("ba_state") or ""}


def _fsds_accepted(s):
    # sub.txt 'accepted' is 'YYYY-MM-DD HH:MM:SS.0' Eastern
    return dt.datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=headers.NY)


def stage_events(index_rows, s_recs, hdrs, out_dir):
    sessions, _ = nyse_calendar.build()
    sch = schedule.Schedule(sessions)
    ev_list = listing.evidence_from_rows((int(r["cik"]), r["form"], dt.date.fromisoformat(r["date_filed"]))
                                         for r in index_rows)
    for h in hdrs:
        if h["form"].startswith("8-K") and "3.01" in h["items"].split(";"):
            ev_list.setdefault(int(h["cik"]), []).append((dt.date.fromisoformat(h["date_filed"]), "warning", "8-K:3.01"))
    by_cik_8k = {}
    for h in hdrs:
        if h["form"].startswith("8-K") and h["earnings_release"] == "yes" and h["acceptance"]:
            by_cik_8k.setdefault(int(h["cik"]), []).append(h)
    by_cik_filings = {}
    for r in s_recs:
        by_cik_filings.setdefault(int(r["cik"]), []).append(r)
    events, excl = [], []
    counts = {"periodic_filings_with_s_record": len(s_recs)}

    def bump(k):
        counts[k] = counts.get(k, 0) + 1

    for r in s_recs:
        cik = int(r["cik"])
        pe, fd = dt.date.fromisoformat(r["period"]), dt.date.fromisoformat(r["filed"])
        periodic_acc = _fsds_accepted(r["accepted"]) if r.get("accepted") else None
        cands = [h for h in by_cik_8k.get(cik, []) if pe < dt.date.fromisoformat(h["date_filed"]) <= fd]
        k8 = min(cands, key=lambda h: h["acceptance"]) if cands else None
        k8_acc = dt.datetime.fromisoformat(k8["acceptance"]) if k8 else None
        avail = [x for x in (k8_acc, periodic_acc) if x]
        usable = min(avail) if avail else None
        source = ("8-K Item 2.02" if usable == k8_acc else "periodic filing") if usable else "none"
        prior = [f for f in by_cik_filings[cik] if f.get("accepted") and usable and _fsds_accepted(f["accepted"]) < usable]
        pre = max(prior, key=lambda f: f["accepted"]) if prior else None
        attrs = {"sic": (pre or {}).get("sic") or (k8 or {}).get("sic"),
                 "countryinc": (pre or r).get("countryinc"), "countryba": (pre or r).get("countryba"),
                 "name": "", "form": r["form"]}
        reason = None
        if r["status_comparative"] != "ok":
            reason = "S_" + r["status_comparative"]
        elif not k8:
            reason = "no_item_2.02_8k_in_window"
        else:
            ok, first, _ = filters.screen(attrs)
            if not ok:
                reason = first
            else:
                st = listing.status_on(ev_list.get(cik, []), usable.date())
                if st != "listed":
                    reason = "listing_" + st
        plan = sch.plan(usable) if usable else {"status": "no_usable_time"}
        if reason is None and plan["status"] != "ok":
            reason = "schedule_" + plan["status"]
        row = {"cik": cik, "adsh": r["adsh"], "period": r["period"], "S": r["S_comparative"],
               "S_original": r["S_original"], "reclassified": r["reclassified"], "usable_et": usable.isoformat() if usable else "",
               "usable_source": source, "k8_accession": (k8 or {}).get("accession", ""),
               "sic_pre_event": attrs["sic"], "sic_source": "prior_filing" if pre else "8-K_header",
               **{k: plan.get(k, "") for k in ("reaction_session", "entry_date", "exit_date", "entry_idx", "exit_idx")}}
        if reason:
            row["exclusion"] = reason
            excl.append(row)
            bump("excluded:" + reason.split(":")[0] + (":" + reason.split(":")[1] if ":" in reason else ""))
        else:
            events.append(row)
    counts["eligible_events"] = len(events)
    fields = ["cik", "adsh", "period", "S", "S_original", "reclassified", "usable_et", "usable_source",
              "k8_accession", "sic_pre_event", "sic_source", "reaction_session", "entry_date", "exit_date",
              "entry_idx", "exit_idx"]
    _w(os.path.join(out_dir, "events.csv"), events, fields)
    _w(os.path.join(out_dir, "exclusion_log.csv"), excl, fields + ["exclusion"])
    _w(os.path.join(out_dir, "filter_counts.csv"), [{"step": k, "count": v} for k, v in counts.items()], ["step", "count"])
    return events, excl, counts


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", default="2003Q1")
    ap.add_argument("--end", default="2023Q4")
    ap.add_argument("--stage", default="all", choices=["index", "fsds", "headers", "events", "all"])
    ap.add_argument("--rate", type=float, default=5.0)
    ap.add_argument("--max-requests", type=int, default=None)
    ap.add_argument("--cache", default=os.path.join(ROOT, "raw", "sec"))
    ap.add_argument("--work", default=os.path.join(ROOT, "work"))
    ap.add_argument("--out", default=os.path.join(ROOT, "out", "pipeline"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--offline", action="store_true", help="use cache only; never touch the network")
    a = ap.parse_args(argv)
    quarters = seal.quarter_range(a.start, a.end)
    if a.dry_run:
        urls = [edgar_index.index_url(y, q) for y, q in quarters] + \
               [fsds.fsds_url(y, q) for y, q in quarters if (y, q) >= (2009, 1)]
        for u in urls:
            print("ALLOW", seal.check_url(u), u)
        for u in ["https://www.sec.gov/Archives/edgar/full-index/2024/QTR1/master.idx",
                  "https://www.sec.gov/files/dera/data/financial-statement-data-sets/2024q1.zip",
                  "https://data.sec.gov/api/xbrl/frames/us-gaap/OperatingIncomeLoss/USD/CY2019Q1.json",
                  "https://data.sec.gov/api/xbrl/companyfacts/CIK0001125376.json"]:
            try:
                seal.check_url(u)
                print("ALLOW?!", u)
            except seal.SealedError as e:
                print("REFUSE", e)
        print(f"planned bulk files: {len(urls)} (+ one .hdr.sgml per candidate filing; see RESULT.md)")
        return 0
    client = SecClient(a.cache, rate=a.rate, offline=a.offline)
    budget = Budget(a.max_requests)
    st = a.stage
    idx = stage_index(client, quarters, a.work, budget) if st in ("index", "all") else _r(os.path.join(a.work, "index_rows.csv"))
    if st == "index":
        return 0
    srec = stage_fsds(client, quarters, a.work, budget) if st in ("fsds", "all") else _r(os.path.join(a.work, "s_records.csv"))
    if st == "fsds":
        return 0
    hd = stage_headers(client, idx, srec, a.work, budget) if st in ("headers", "all") else _r(os.path.join(a.work, "headers.csv"))
    if st == "headers":
        return 0
    srec = [{k: ("" if v is None else v) for k, v in r.items()} for r in srec]
    srec = [dict(r, status_comparative=r["status_comparative"]) for r in srec]
    hd = [{k: ("" if v is None else str(v)) for k, v in h.items()} for h in hd]
    _, _, counts = stage_events(idx, srec, hd, a.out)
    for k, v in counts.items():
        print(f"{k}\t{v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
