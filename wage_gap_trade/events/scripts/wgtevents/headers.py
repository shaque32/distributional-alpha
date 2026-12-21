"""Parse EDGAR filing headers: .hdr.sgml tag format, .txt SEC-HEADER text format, and -index.htm pages.

Earnings-release identification (dated rules, sources in RESULT.md):
  * Form 8-K Item 12 'Results of Operations and Financial Condition' applies to releases made after
    2003-03-28 (Release 33-8176).
  * Item 2.02 replaced Item 12 effective 2004-08-23 (Release 33-8400).
  * Before 2003-03-28 earnings releases have no dedicated item -> 'unidentifiable_by_item'.
"""
from __future__ import annotations

import datetime as dt
import html
import re
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
ITEM12_START = dt.date(2003, 3, 28)
ITEM202_START = dt.date(2004, 8, 23)
RESULTS_TITLE = "results of operations and financial condition"

_TITLE_TO_CODE_2004 = {
    "results of operations and financial condition": "2.02",
    "financial statements and exhibits": "9.01",
    "regulation fd disclosure": "7.01",
    "other events": "8.01",
    "notice of delisting or failure to satisfy a continued listing rule or standard; transfer of listing": "3.01",
    "shell company transactions": "5.06",
    "entry into a material definitive agreement": "1.01",
    "completion of acquisition or disposition of assets": "2.01",
    "non-reliance on previously issued financial statements or a related audit report or completed interim review": "4.02",
    "change in fiscal year": "5.03",
}


def _acc_dt(s: str) -> dt.datetime:
    return dt.datetime.strptime(s.strip()[:14], "%Y%m%d%H%M%S").replace(tzinfo=NY)


def _d(s: str) -> dt.date:
    return dt.datetime.strptime(s.strip()[:8], "%Y%m%d").date()


def _normalise_items(raw_items: list[str], filed: dt.date | None) -> list[str]:
    out = []
    for it in raw_items:
        t = it.strip().rstrip(".").strip()
        if re.fullmatch(r"\d+(\.\d+)?", t):
            out.append(t)
            continue
        m = re.match(r"item\s+(\d+(?:\.\d+)?)", t, re.I)
        if m:
            out.append(m.group(1))
            continue
        low = re.sub(r"\s+", " ", t.lower())
        if low == RESULTS_TITLE:
            out.append("2.02" if (filed is None or filed >= ITEM202_START) else "12")
        elif low in _TITLE_TO_CODE_2004:
            out.append(_TITLE_TO_CODE_2004[low])
        else:
            out.append("text:" + low)
    return out


def parse_header(text: str) -> dict:
    """Parse either header flavour. Returns dict with acceptance (aware NY datetime), items, sic, ..."""
    r: dict = {"items": [], "format": None}
    m = re.search(r"<ACCEPTANCE-DATETIME>\s*(\d{14})", text)
    r["acceptance"] = _acc_dt(m.group(1)) if m else None
    raw_items = []
    if re.search(r"^<ACCESSION-NUMBER>", text, re.M):
        r["format"] = "tag"
        g = lambda tag: (re.search(rf"^<{tag}>([^\n<]*)", text, re.M) or [None, None])[1]
        r["accession"] = g("ACCESSION-NUMBER")
        r["form"] = g("TYPE")
        r["period"] = _d(g("PERIOD")) if g("PERIOD") else None
        r["filed"] = _d(g("FILING-DATE")) if g("FILING-DATE") else None
        raw_items = re.findall(r"^<ITEMS>([^\n<]*)", text, re.M)
        sic = g("ASSIGNED-SIC")
        r["sic"] = int(sic) if sic and sic.strip().isdigit() else None
        r["state_inc"] = (g("STATE-OF-INCORPORATION") or "").strip() or None
        r["fiscal_year_end"] = (g("FISCAL-YEAR-END") or "").strip() or None
        ba = re.search(r"<BUSINESS-ADDRESS>(.*?)</BUSINESS-ADDRESS>", text, re.S)
        st = re.search(r"^<STATE>([^\n<]*)", ba.group(1), re.M) if ba else None
        r["ba_state"] = st.group(1).strip() if st else None
        r["cik"] = int(g("CIK")) if g("CIK") else None
        r["name"] = (g("CONFORMED-NAME") or "").strip() or None
    else:
        r["format"] = "text"
        g = lambda lab: (re.search(rf"^\s*{lab}:\s*(.*?)\s*$", text, re.M) or [None, None])[1]
        r["accession"] = g("ACCESSION NUMBER")
        r["form"] = g("CONFORMED SUBMISSION TYPE")
        r["period"] = _d(g("CONFORMED PERIOD OF REPORT")) if g("CONFORMED PERIOD OF REPORT") else None
        r["filed"] = _d(g("FILED AS OF DATE")) if g("FILED AS OF DATE") else None
        raw_items = re.findall(r"^\s*ITEM INFORMATION:\s*(.*?)\s*$", text, re.M)
        sic = g("STANDARD INDUSTRIAL CLASSIFICATION")
        ms = re.search(r"\[(\d{4})\]", sic or "")
        r["sic"] = int(ms.group(1)) if ms else None
        r["state_inc"] = g("STATE OF INCORPORATION")
        r["fiscal_year_end"] = g("FISCAL YEAR END")
        ba = re.search(r"BUSINESS ADDRESS:(.*?)(?:MAIL ADDRESS:|FORMER COMPANY:|</SEC-HEADER>|\Z)", text, re.S)
        st = re.search(r"^\s*STATE:\s*(\S+)", ba.group(1), re.M) if ba else None
        r["ba_state"] = st.group(1) if st else None
        cik = g("CENTRAL INDEX KEY")
        r["cik"] = int(cik) if cik else None
        r["name"] = g("COMPANY CONFORMED NAME")
    r["items"] = _normalise_items(raw_items, r["filed"])
    return r


def parse_index_htm(page: str) -> dict:
    """Parse the -index.htm filing index page (Accepted, Filing Date, Items, SIC, State of Incorp, exhibits)."""
    txt = html.unescape(re.sub(r"<[^>]+>", "\n", page))
    txt = re.sub(r"[ \t]+", " ", txt)
    lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]

    def after(label):
        for i, ln in enumerate(lines):
            if ln == label and i + 1 < len(lines):
                return lines[i + 1]
        return None

    r = {}
    acc = after("Accepted")
    r["acceptance"] = dt.datetime.strptime(acc, "%Y-%m-%d %H:%M:%S").replace(tzinfo=NY) if acc else None
    fd = after("Filing Date")
    r["filed"] = dt.date.fromisoformat(fd) if fd else None
    pr = after("Period of Report")
    r["period"] = dt.date.fromisoformat(pr) if pr else None
    raw_items = [ln for ln in lines if re.match(r"Item \d+(\.\d+)?:", ln)]
    r["items"] = _normalise_items(raw_items, r["filed"])
    m = re.search(r"SIC:\s*\n?\s*(\d{4})", "\n".join(lines))
    r["sic"] = int(m.group(1)) if m else None
    m = re.search(r"State of Incorp\.:\s*\n?\s*([A-Z0-9]{2})", "\n".join(lines))
    r["state_inc"] = m.group(1) if m else None
    r["exhibit_types"] = sorted(set(re.findall(r"\b(EX-99(?:\.\d+)?)\b", "\n".join(lines))))
    return r


def is_earnings_release(items: list[str], filed: dt.date) -> str:
    """'yes' / 'no' / 'unidentifiable_by_item' (pre-Item-12 era)."""
    if filed < ITEM12_START:
        return "unidentifiable_by_item"
    if "2.02" in items or (filed < ITEM202_START and "12" in items):
        return "yes"
    if "12" in items and filed >= ITEM202_START:
        return "yes"  # legacy label used shortly after the switch
    return "no"
