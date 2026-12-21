"""SEC Financial Statement Data Sets (DERA, 2009q1+) -> quarterly OperatingIncomeLoss and revenue, and S.

Coverage: the data sets start with submissions from 2009-04-15 (XBRL phase-in: largest filers 2009, all
others by fiscal periods after 2011-06-15). Before that NO structured values exist: S is 'missing_pre_xbrl'
unless statements are parsed from filing documents (not implemented) or a licensed database is used.

Columns dropped on load: `prevrpt` (its value can reflect amendments filed after the file's quarter, i.e.
potentially after the 2024-01-01 seal if a file is regenerated).

S = (OpInc_q - OpInc_{q-4}) / Rev_{q-4}, Rev_{q-4} > 0. Two bases are reported:
  comparative: q-4 values from the prior-year column of the SAME filing (same definitions/reclassifications);
  original:    q-4 values from the original prior-year filing (what was known then).
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import zipfile

from . import seal

OPINC_TAGS = ("OperatingIncomeLoss",)
REV_TAGS = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet")
QUARTERLY_FORMS = {"10-Q", "10-K", "10-QT", "10-KT"}  # amendments (/A) are not events
RECLASS_TOL = 0.005


def fsds_url(year: int, q: int) -> str:
    return f"https://www.sec.gov/files/dera/data/financial-statement-data-sets/{year}q{q}.zip"


def _rows(fh):
    rdr = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8", errors="replace"), delimiter="\t",
                         quoting=csv.QUOTE_NONE)
    yield from rdr


def load_zip(path: str, tags=OPINC_TAGS + REV_TAGS):
    with zipfile.ZipFile(path) as z:
        with z.open("sub.txt") as fh:
            subs = {}
            for r in _rows(fh):
                r.pop("prevrpt", None)
                subs[r["adsh"]] = r
        with z.open("num.txt") as fh:
            nums = [r for r in _rows(fh) if r["tag"] in tags]
    return subs, nums


def _ymd(s: str) -> dt.date:
    return dt.datetime.strptime(s[:8], "%Y%m%d").date()


def month_end_shift(d: dt.date, months: int) -> dt.date:
    y, m = d.year, d.month + months
    while m <= 0:
        y, m = y - 1, m + 12
    while m > 12:
        y, m = y + 1, m - 12
    nxt = dt.date(y + (m == 12), (m % 12) + 1, 1)
    return nxt - dt.timedelta(days=1)


def facts_by_filing(subs: dict, nums: list) -> dict:
    """adsh -> {'sub': sub_row, 'v': {(tag, ddate, qtrs): value}} using consolidated USD us-gaap facts only."""
    out = {}
    for r in nums:
        if r.get("coreg") or r.get("uom") != "USD" or (r.get("segments") or "").strip():
            continue
        if not r.get("version", "").startswith("us-gaap"):
            continue
        if r["adsh"] not in subs or r.get("value", "") == "":
            continue
        e = out.setdefault(r["adsh"], {"sub": subs[r["adsh"]], "v": {}})
        e["v"][(r["tag"], _ymd(r["ddate"]), int(r["qtrs"]))] = float(r["value"])
    seal.check_record_dates([_ymd(e["sub"]["filed"]) for e in out.values()], "fsds sub.txt")
    return out


def _pick(v: dict, tags, ddate, qtrs):
    for t in tags:
        if (t, ddate, qtrs) in v:
            return t, v[(t, ddate, qtrs)]
    return None, None


def quarter_value(v: dict, tags, ddate):
    """Direct 3-month value, else annual minus 9-month YTD within the same filing (Q4 in a 10-K)."""
    t, x = _pick(v, tags, ddate, 1)
    if x is not None:
        return t, x, "direct"
    t4, a = _pick(v, tags, ddate, 4)
    t3, b = _pick(v, (t4,) if t4 else tags, month_end_shift(ddate, -3), 3)
    if a is not None and b is not None:
        return t4, a - b, "fy_minus_9m_same_filing"
    return None, None, None


def q4_cross_filing(filings, by_cik_period, cik, v_fy, tags, p):
    """Q4 = annual (qtrs=4, from the 10-K) minus 9-month YTD (qtrs=3) from the original Q3 10-Q."""
    t4, a = _pick(v_fy, tags, p, 4)
    if a is None:
        return None, None, None
    p9 = month_end_shift(p, -3)
    for adsh in sorted(by_cik_period.get((cik, p9), []), key=lambda x: filings[x]["sub"]["accepted"]):
        _, b = _pick(filings[adsh]["v"], (t4,), p9, 3)
        if b is not None:
            return t4, a - b, "fy_minus_9m_cross_filing"
    return None, None, None


def compute_s(opinc_q, opinc_q4, rev_q4):
    if None in (opinc_q, opinc_q4, rev_q4):
        return None, "missing_value"
    if rev_q4 <= 0:
        return None, "nonpositive_prior_revenue"
    return (opinc_q - opinc_q4) / rev_q4, "ok"


def s_records(filings: dict) -> list[dict]:
    """One record per original 10-Q/10-K: S on comparative and original bases, with exclusion reasons."""
    by_cik_period = {}
    for adsh, e in filings.items():
        s = e["sub"]
        if s["form"] in QUARTERLY_FORMS:
            by_cik_period.setdefault((s["cik"], _ymd(s["period"])), []).append(adsh)
    recs = []
    for adsh, e in filings.items():
        s, v = e["sub"], e["v"]
        if s["form"] not in QUARTERLY_FORMS:
            continue
        p = _ymd(s["period"])
        p4 = month_end_shift(p, -12)
        cik = s["cik"]
        _, oq, how_q = quarter_value(v, OPINC_TAGS, p)
        if oq is None:
            _, oq, how_q = q4_cross_filing(filings, by_cik_period, cik, v, OPINC_TAGS, p)
        _, oq4c, how_c = quarter_value(v, OPINC_TAGS, p4)
        if oq4c is None:
            _, oq4c, how_c = q4_cross_filing(filings, by_cik_period, cik, v, OPINC_TAGS, p4)
        rtag, rq4c, _ = quarter_value(v, REV_TAGS, p4)
        if rq4c is None:
            rtag, rq4c, _ = q4_cross_filing(filings, by_cik_period, cik, v, REV_TAGS, p4)
        S_c, why_c = compute_s(oq, oq4c, rq4c)
        # original basis: prior-year original filing for period p4
        S_o, why_o, oq4o, rq4o, reclass = None, "no_original_filing_loaded", None, None, None
        prior = [a for a in by_cik_period.get((s["cik"], p4), []) if a != adsh]
        if prior:
            pe = filings[sorted(prior, key=lambda a: filings[a]["sub"]["accepted"])[0]]
            _, oq4o, _ = quarter_value(pe["v"], OPINC_TAGS, p4)
            if oq4o is None:
                _, oq4o, _ = q4_cross_filing(filings, by_cik_period, cik, pe["v"], OPINC_TAGS, p4)
            _, rq4o, _ = quarter_value(pe["v"], REV_TAGS, p4)
            if rq4o is None:
                _, rq4o, _ = q4_cross_filing(filings, by_cik_period, cik, pe["v"], REV_TAGS, p4)
            S_o, why_o = compute_s(oq, oq4o, rq4o)
            if pe["sub"].get("fye") and s.get("fye") and pe["sub"]["fye"] != s["fye"]:
                why_c = why_o = "fiscal_year_end_changed"
                S_c = S_o = None
            if None not in (oq4c, oq4o, rq4c, rq4o):
                reclass = (abs(oq4c - oq4o) > RECLASS_TOL * max(1.0, abs(oq4o))
                           or abs(rq4c - rq4o) > RECLASS_TOL * max(1.0, abs(rq4o)))
        recs.append({"cik": int(s["cik"]), "adsh": adsh, "form": s["form"], "fp": s.get("fp"),
                     "period": p.isoformat(), "filed": _ymd(s["filed"]).isoformat(),
                     "accepted": s.get("accepted"), "sic": s.get("sic"),
                     "countryinc": s.get("countryinc"), "countryba": s.get("countryba"),
                     "opinc_q": oq, "opinc_q_method": how_q, "opinc_q4_comparative": oq4c, "opinc_q4_method": how_c,
                     "rev_q4_comparative": rq4c, "rev_tag": rtag, "S_comparative": S_c,
                     "status_comparative": why_c, "opinc_q4_original": oq4o, "rev_q4_original": rq4o,
                     "S_original": S_o, "status_original": why_o, "reclassified": reclass})
    return recs
