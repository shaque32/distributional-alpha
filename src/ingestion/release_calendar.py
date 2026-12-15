"""Historical BLS release dates from the news-release archive index (spec section 6, reconstructed vintages).

The archive index page of a release (https://www.bls.gov/bls/news-release/<code>.htm) links each past release as
/news.release/archives/<code>_<MMDDYYYY>.<ext>. The release date is taken from that file name; the reference period
is parsed from the text of the same list item (for example "... for December 2019", "Fourth Quarter 2019",
"Consumer Expenditures--2019"). When the text has no parsable period, the period is inferred as the latest period
that ended before the release date, and the row is labelled "inferred". Items whose text matches skip_regex (for
example midyear CE releases) are ignored, as are releases dated on or before the end of their reference period.
If one period has several releases (re-issues, HTML and PDF links), the earliest date is the first publication.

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
    return re.compile(r"""href\s*=\s*["']?[^"'>\s]*?/news\.release/archives/""" + re.escape(code)
                      + r"""_(\d{8})\.(?:htm|html|pdf|txt)""", re.I)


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
        dates = {m.group(1) for m in link_re.finditer(item)}
        if not dates:
            continue
        text = strip_tags(item)
        if skip and skip.search(text):
            continue
        for ds in dates:
            try:
                rel = pd.Timestamp(int(ds[4:]), int(ds[:2]), int(ds[2:4]))
            except ValueError:
                # fails closed: a release link whose date cannot be read stops the ingestor (the holdout filter
                # calendar_series(before=...) works on these dates)
                raise HoldoutFilterError(f"release archive {code}: link date {ds!r} is not a valid MMDDYYYY date; "
                                         "nothing stored") from None
            per = _parse_period(text, freq)
            rule = "text"
            if per is None:
                per, rule = _latest_ended_period(rel, freq), "inferred"
            recs.append({"period": per, "release_date": rel, "period_rule": rule, "text": text[:200]})
    df = pd.DataFrame(recs, columns=["period", "release_date", "period_rule", "text"])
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
