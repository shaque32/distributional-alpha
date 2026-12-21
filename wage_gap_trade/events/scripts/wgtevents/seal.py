"""Pre-fetch seal: refuse any request or cached file that could carry an observation dated >= 2024-01-01.

Policy (default deny):
  * Every URL must match a known pattern whose date can be derived from the URL itself
    (quarter directory, quarterly data-set name, or accession number + an index-supplied filing date).
  * The derived date (quarter END for quarterly files, filing date for single filings) must be < SEAL_DATE.
  * Endpoints that return "latest" or mixed-date content (companyfacts, companyconcept, frames,
    submissions JSON, company_tickers, full-text search, browse-edgar without dateb) are always refused.
  * Unknown URL patterns are refused.
"""
from __future__ import annotations

import datetime as dt
import re

SEAL_DATE = dt.date(2024, 1, 1)


class SealedError(Exception):
    """Raised before any network access or cache read that could expose sealed observations."""


_QEND = {1: (3, 31), 2: (6, 30), 3: (9, 30), 4: (12, 31)}


def quarter_end(year: int, q: int) -> dt.date:
    m, d = _QEND[q]
    return dt.date(year, m, d)


_ALWAYS_BLOCKED = [
    (re.compile(r"/api/xbrl/companyfacts/", re.I), "companyfacts JSON is a mixed file (all periods incl. 2024+)"),
    (re.compile(r"/api/xbrl/companyconcept/", re.I), "companyconcept JSON is a mixed file (all periods incl. 2024+)"),
    (re.compile(r"/api/xbrl/frames/", re.I), "frames return the LATEST filed fact per period; may come from 2024+ filings"),
    (re.compile(r"data\.sec\.gov/submissions/", re.I), "submissions JSON lists recent (2024+) filings"),
    (re.compile(r"company_tickers", re.I), "company_tickers*.json is a present-day (post-seal) snapshot"),
    (re.compile(r"efts\.sec\.gov", re.I), "full-text search returns mixed-date results"),
    (re.compile(r"/cgi-bin/browse-edgar(?!.*[?&]dateb=(19\d\d|20[01]\d|202[0-3])\d{4})", re.I),
     "browse-edgar without dateb<=2023 lists 2024+ filings"),
    (re.compile(r"/Archives/edgar/(full-index|daily-index)/?$", re.I), "directory listings show current quarters"),
]

_RE_INDEX_Q = re.compile(r"/Archives/edgar/full-index/(\d{4})/QTR([1-4])/(form|master|company|crawler|xbrl)\.(idx|gz|zip|Z|sit)$", re.I)
_RE_DAILY = re.compile(r"/Archives/edgar/daily-index/(\d{4})/QTR([1-4])/\w+\.(\d{8})\.idx(\.gz)?$", re.I)
_RE_FSDS = re.compile(r"/files/dera/data/financial-statement(?:-and-notes)?-data-sets/(\d{4})q([1-4])(?:_notes)?\.zip$", re.I)
_RE_FILING = re.compile(r"/Archives/edgar/data/(\d+)/(\d{10})(\d{2})(\d{6})/(.+)$", re.I)


def accession_year(acc: str) -> int:
    """Year encoded in an accession number 0001125376-21-000126 -> 2021 (sequence year, assigned at submission)."""
    digits = acc.replace("-", "")
    if not re.fullmatch(r"\d{18}", digits):
        raise ValueError(f"bad accession {acc!r}")
    yy = int(digits[10:12])
    return 1900 + yy if yy >= 90 else 2000 + yy


def date_for_url(url: str, filing_date: dt.date | None = None) -> dt.date:
    """Return the latest observation date a URL can carry, or raise SealedError if unknown/blocked."""
    for pat, why in _ALWAYS_BLOCKED:
        if pat.search(url):
            raise SealedError(f"blocked endpoint: {why}: {url}")
    m = _RE_INDEX_Q.search(url)
    if m:
        return quarter_end(int(m.group(1)), int(m.group(2)))
    m = _RE_DAILY.search(url)
    if m:
        return dt.datetime.strptime(m.group(3), "%Y%m%d").date()
    m = _RE_FSDS.search(url)
    if m:
        return quarter_end(int(m.group(1)), int(m.group(2)))
    m = _RE_FILING.search(url)
    if m:
        yy = int(m.group(3))
        acc_year = 1900 + yy if yy >= 90 else 2000 + yy
        if acc_year >= SEAL_DATE.year:
            raise SealedError(f"accession year {acc_year} >= seal: {url}")
        if filing_date is None:
            raise SealedError(f"single-filing URL needs the filing date from a pre-seal index entry: {url}")
        if filing_date.year < acc_year - 1 or filing_date.year > acc_year + 1:
            raise SealedError(f"filing date {filing_date} inconsistent with accession year {acc_year}: {url}")
        return filing_date
    raise SealedError(f"unknown URL pattern (default deny): {url}")


def check_url(url: str, filing_date: dt.date | None = None) -> dt.date:
    d = date_for_url(url, filing_date)
    if d >= SEAL_DATE:
        raise SealedError(f"observation date {d} >= seal {SEAL_DATE}: {url}")
    return d


def check_record_dates(dates, source: str) -> None:
    """Defence in depth after parsing: every record date must be < seal, else the file is quarantined."""
    bad = [d for d in dates if d is not None and d >= SEAL_DATE]
    if bad:
        raise SealedError(f"{source}: {len(bad)} record(s) dated >= seal (first {min(bad)}); quarantine file")


def parse_quarter(s: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d{4})Q([1-4])", s.upper())
    if not m:
        raise ValueError(f"quarter must look like 2003Q1, got {s!r}")
    return int(m.group(1)), int(m.group(2))


def quarter_range(start: str, end: str):
    y, q = parse_quarter(start)
    ye, qe = parse_quarter(end)
    if quarter_end(ye, qe) >= SEAL_DATE:
        raise SealedError(f"end quarter {end} reaches the seal")
    out = []
    while (y, q) <= (ye, qe):
        out.append((y, q))
        q += 1
        if q == 5:
            y, q = y + 1, 1
    return out
