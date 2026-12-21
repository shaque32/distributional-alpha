"""Dated listing-status evidence from EDGAR form types (all available in the quarterly full-index).

Entry evidence : 8-A12B (registration on a national exchange under Exchange Act s.12(b)).
                 8-A12G before 2006-08-01 may be a Nasdaq listing (Nasdaq began operating as an exchange
                 on 2006-08-01; s.12(b) registration of its securities effective 2006-07-31, SEC press
                 release 2006-127) but is equally consistent with OTC -> 'ambiguous_pre_nasdaq_exchange'.
Exit evidence  : 25-NSE (exchange removes class from listing; effective 10 days after filing per Rule 12d2-2(d)),
                 25 (issuer voluntary withdrawal), 15-12B (termination of s.12(b) registration),
                 8-K Item 3.01 (notice of delisting / failure to meet continued listing standard: warning only).
Limitation     : companies listed before EDGAR (1993-1996) have no 8-A on EDGAR; their pre-event listing
                 must come from 10-K cover pages ('Securities registered pursuant to Section 12(b)') or
                 (2019+) dei:SecurityExchangeName. Status 'unknown' is never treated as 'listed'.
"""
from __future__ import annotations

import datetime as dt

NASDAQ_EXCHANGE_START = dt.date(2006, 8, 1)
DELIST_EFFECTIVE_LAG_DAYS = 10

ENTRY = {"8-A12B", "8-A12B/A"}
ENTRY_AMBIG = {"8-A12G", "8-A12G/A"}
EXIT = {"25-NSE", "25", "15-12B"}
WARNING = {"8-K:3.01"}


def evidence_from_rows(rows):
    """rows: iterable of (cik, form, date). Returns cik -> sorted list of (date, kind, form)."""
    ev = {}
    for cik, form, d in rows:
        if form in ENTRY:
            kind = "entry"
        elif form in ENTRY_AMBIG:
            kind = "entry_ambiguous" if d < NASDAQ_EXCHANGE_START else "entry_12g_not_exchange"
        elif form in EXIT:
            kind = "exit"
            if form == "25-NSE":
                d = d + dt.timedelta(days=DELIST_EFFECTIVE_LAG_DAYS)
        elif form in WARNING:
            kind = "warning"
        else:
            continue
        ev.setdefault(int(cik), []).append((d, kind, form))
    for v in ev.values():
        v.sort()
    return ev


def status_on(evidence: list, day: dt.date, cover_page_12b: bool | None = None) -> str:
    """'listed', 'exited', 'ambiguous', or 'unknown' as of `day`, using only evidence dated <= day."""
    past = [e for e in evidence if e[0] <= day]
    last_entry = max((e[0] for e in past if e[1] == "entry"), default=None)
    last_amb = max((e[0] for e in past if e[1] == "entry_ambiguous"), default=None)
    last_exit = max((e[0] for e in past if e[1] == "exit"), default=None)
    if last_exit and (not last_entry or last_exit >= last_entry) and (not last_amb or last_exit >= last_amb):
        return "exited"
    if last_entry:
        return "listed"
    if cover_page_12b:
        return "listed"
    if last_amb:
        return "ambiguous"
    return "unknown"
