"""Historical BLS release dates from the news-release archive index (spec section 6, reconstructed vintages).

The archive index page of a release (https://www.bls.gov/bls/news-release/<code>.htm; for the Consumer Expenditure
annual release the CESAN section of the archive home page, see sources.yaml release_archive_url) links each past release
as /news.release/archives/<code>_<MMDDYYYY>.<htm|pdf> or, for older releases, only as the plain-text copy
/news.release/history/<code>_<MMDDYYYY>.txt; releases from the 1990s use a six-digit date, <code>_<MMDDYY>.txt (read as
19YY; any other six-digit year fails closed). The release date is taken from that file name; the reference period
is parsed from the text of the same list item (for example "... for December 2019", "Fourth Quarter 2019",
"Consumer Expenditures--2019"). When the text has no parsable period, the period is inferred as the latest period
that ended before the release date, and the row is labelled "inferred". Items whose text matches skip_regex (for
example midyear CE releases) are ignored, as are releases dated on or before the end of their reference period.
If one period has several releases (re-issues, HTML and PDF links), the earliest date is the first publication. The
column `pages` lists the archived copies linked for that release (site paths, ';'-separated), so that callers can fetch
the HTML or text copy of a release (bls_cps_earnings first prints) without guessing its URL.

The page itself is stored unmodified under data/raw/<source>/release_archive_<code>/ with its sha256 in the MANIFEST,
so the calendar is reproducible from raw files.
"""
from __future__ import annotations

import re

import pandas as pd

from src.ingestion.common import PERIOD_OFFSET, HoldoutFilterError, period_end, strip_tags

MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
          "november", "december"]
_MONTH_RE = re.compile(r"\b(" + "|".join(MONTHS) + r")\s*,?\s*((?:19|20)\d{2})\b", re.I)
_QWORD = {"first": 1, "1st": 1, "second": 2, "2nd": 2, "third": 3, "3rd": 3, "fourth": 4, "4th": 4}
_QTR_RE = re.compile(r"\b(first|second|third|fourth|1st|2nd|3rd|4th)\s+quarter\s*(?:of\s*)?,?\s*((?:19|20)\d{2})\b",
                     re.I)
_Q_RE = re.compile(r"\bQ([1-4])\s*,?\s*((?:19|20)\d{2})\b|\b((?:19|20)\d{2})\s*:?\s*Q([1-4])\b", re.I)
_YEAR_RE = re.compile(r"(?<![\d/])((?:19|20)\d{2})(?![\d/])")
_ITEM_SPLIT = re.compile(r"<\s*(?:li|br|p|tr|div|h\d)\b[^>]*>|\n", re.I)


def archive_link_re(code: str) -> re.Pattern:
    """Links to archived copies of a release: group 1 the folder (archives or history), group 2 the date digits (eight,
    MMDDYYYY, or six, MMDDYY), group 3 the extension."""
    return re.compile(r"""href\s*=\s*["']?[^"'>\s]*?/news\.release/(archives|history)/""" + re.escape(code)
                      + r"""_(\d{8}|\d{6})\.(htm|html|pdf|txt)(?![\w.])""", re.I)


def link_date(ds: str, code: str) -> pd.Timestamp:
    """Release date of an archive file name: MMDDYYYY, or MMDDYY with a year from 1970 to 1999 (the archives switched to
    eight digits in 1999). Anything else fails closed (HoldoutFilterError): the holdout filter works on these dates."""
    try:
        if len(ds) == 8:
            return pd.Timestamp(int(ds[4:]), int(ds[:2]), int(ds[2:4]))
        if len(ds) == 6 and 70 <= int(ds[4:]) <= 99:
            return pd.Timestamp(1900 + int(ds[4:]), int(ds[:2]), int(ds[2:4]))
    except ValueError:
        pass
    raise HoldoutFilterError(f"release archive {code}: link date {ds!r} is not a valid MMDDYYYY (or 19YY MMDDYY) date; "
                             "nothing stored")


def _parse_period(text: str, freq: str) -> pd.Timestamp | None:
    if freq == "M":
        hits = _MONTH_RE.findall(text)
        if len({(m.lower(), y) for m, y in hits}) == 1:
            m, y = hits[0]
            return pd.Timestamp(int(y), MONTHS.index(m.lower()) + 1, 1)
        return None
    if freq == "Q":
        found = {(int(y), _QWORD[w.lower()]) for w, y in _QTR_RE.findall(text)}
        for a, b, c, d in _Q_RE.findall(text):
            found.add((int(b), int(a)) if a else (int(c), int(d)))
        if len(found) == 1:
            y, q = found.pop()
            return pd.Timestamp(y, 3 * (q - 1) + 1, 1)
        return None
    if freq == "A":
        cleaned = _MONTH_RE.sub(" ", re.sub(r"\b\w+\s+\d{1,2},\s*(?:19|20)\d{2}", " ", text))
        years = {int(y) for y in _YEAR_RE.findall(cleaned)}
        if len(years) == 1:
            return pd.Timestamp(years.pop(), 1, 1)
        return None
    raise ValueError(f"unsupported frequency {freq!r}")


def _latest_ended_period(release: pd.Timestamp, freq: str) -> pd.Timestamp:
    r = pd.Timestamp(release).normalize()
    if freq == "M":
        p = pd.Timestamp(r.year, r.month, 1) - pd.DateOffset(months=1)
    elif freq == "Q":
        p = pd.Timestamp(r.year, 3 * ((r.month - 1) // 3) + 1, 1) - pd.DateOffset(months=3)
    elif freq == "A":
        p = pd.Timestamp(r.year - 1, 1, 1)
    else:
        raise ValueError(freq)
    while period_end(p, freq) >= r:
        p = p - PERIOD_OFFSET[freq]
    return p


def parse_archive_index(html: str, code: str, freq: str, skip_regex: str | None = None) -> pd.DataFrame:
    """Return one row per reference period: period (start), release_date, period_rule (text | inferred), text."""
    link_re = archive_link_re(code)
    skip = re.compile(skip_regex) if skip_regex else None
    recs = []
    for item in _ITEM_SPLIT.split(html):
        pages: dict[pd.Timestamp, set[str]] = {}
        for m in link_re.finditer(item):
            # fails closed: a release link whose date cannot be read stops the ingestor (the holdout filter
            # calendar_series(before=...) works on these dates)
            rel = link_date(m.group(2), code)
            pages.setdefault(rel, set()).add(f"/news.release/{m.group(1).lower()}/{code}_{m.group(2)}."
                                             f"{m.group(3).lower()}")
        if not pages:
            continue
        text = strip_tags(item)
        if skip and skip.search(text):
            continue
        for rel, paths in pages.items():
            per = _parse_period(text, freq)
            rule = "text"
            if per is None:
                per, rule = _latest_ended_period(rel, freq), "inferred"
            recs.append({"period": per, "release_date": rel, "period_rule": rule, "text": text[:200],
                         "pages": ";".join(sorted(paths))})
    df = pd.DataFrame(recs, columns=["period", "release_date", "period_rule", "text", "pages"])
    if df.empty:
        return df
    ends = pd.DatetimeIndex([period_end(p, freq) for p in df["period"]])
    df = df[pd.DatetimeIndex(df["release_date"]) > ends]
    df = df.sort_values(["period", "release_date"]).groupby("period", as_index=False).head(1)
    return df.reset_index(drop=True)


def calendar_series(cal: pd.DataFrame, before: pd.Timestamp | None = None) -> pd.Series:
    """period -> release_date, optionally keeping only releases strictly before `before` (the holdout start).
    Fails closed: a row without a parseable release date or period raises HoldoutFilterError."""
    if cal.empty:
        return pd.Series(dtype="datetime64[ns]")
    rd = pd.to_datetime(cal["release_date"], errors="coerce")
    if rd.isna().any() or pd.to_datetime(cal["period"], errors="coerce").isna().any():
        raise HoldoutFilterError("release calendar row without a parseable release date or period")
    c = cal if before is None else cal[rd < pd.Timestamp(before)]
    return pd.Series(pd.to_datetime(c["release_date"]).values, index=pd.DatetimeIndex(c["period"]))
