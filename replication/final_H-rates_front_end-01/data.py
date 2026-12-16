"""Raw-data loaders for the independent final replication of H-rates_front_end-01.

Reads ONLY files under data/raw_ro (official raw files listed in data/MANIFEST.csv).
Every loader enforces the sealed-holdout guard: a data line dated 2024-01-01 or later is
skipped on its date key alone (its values are never parsed) and counted.
"""
from __future__ import annotations

import datetime as dt
import glob
import html
import os
import re

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CLONE = os.path.abspath(os.path.join(HERE, "..", ".."))
RAW = os.path.join(CLONE, "data", "raw_ro")
HOLDOUT_YEAR = 2024  # sealed holdout starts 2024-01-01
HOLDOUT_START = dt.date(2024, 1, 1)

GUARD = {"lines_skipped_dated_in_holdout": 0}


def _one(pattern: str) -> str:
    hits = sorted(glob.glob(os.path.join(RAW, pattern)))
    if len(hits) != 1:
        raise RuntimeError(f"expected exactly one raw file for {pattern}, found {len(hits)}")
    return hits[0]


# ----------------------------------------------------------------------------- BLS flat files
def load_bls_series(pattern: str, series_ids: list[str]) -> pd.DataFrame:
    """Rows (series_id, year, period, value) for the requested ids from a BLS time.series file."""
    want = set(series_ids)
    width = max(len(s) for s in want)
    rows = []
    with open(_one(pattern), "r", encoding="utf-8", errors="replace") as fh:
        next(fh)
        for line in fh:
            sid = line[:width].strip()
            if sid not in want:
                # cheap reject on the id prefix; never parses the rest of the line
                if line.split("\t", 1)[0].strip() not in want:
                    continue
            parts = line.rstrip("\n").split("\t")
            sid = parts[0].strip()
            if sid not in want:
                continue
            year = int(parts[1])
            if year >= HOLDOUT_YEAR:
                GUARD["lines_skipped_dated_in_holdout"] += 1
                continue
            val = parts[3].strip()
            if val in ("", "-"):
                continue
            rows.append((sid, year, parts[2].strip(), float(val)))
    return pd.DataFrame(rows, columns=["series_id", "year", "period", "value"])


def monthly_series(df: pd.DataFrame, sid: str) -> pd.Series:
    d = df[(df.series_id == sid) & df.period.str.match(r"M(0[1-9]|1[0-2])$")]
    idx = pd.PeriodIndex([pd.Period(year=y, month=int(p[1:]), freq="M") for y, p in zip(d.year, d.period)])
    return pd.Series(d.value.values, index=idx).sort_index()


def quarterly_series(df: pd.DataFrame, sid: str) -> pd.Series:
    d = df[(df.series_id == sid) & df.period.str.match(r"Q0[1-4]$")]
    idx = pd.PeriodIndex([pd.Period(year=y, quarter=int(p[2]), freq="Q") for y, p in zip(d.year, d.period)])
    return pd.Series(d.value.values, index=idx).sort_index()


# ----------------------------------------------------------------------------- release calendars
_MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
     "November", "December"])}
_QUARTERS = {"First": 1, "Second": 2, "Third": 3, "Fourth": 4}


def _href_date(href: str) -> dt.date | None:
    m = re.search(r"_(\d{6,8})\.(?:htm|txt)$", href)
    if not m:
        return None
    s = m.group(1)
    if len(s) == 8:
        return dt.date(int(s[4:]), int(s[:2]), int(s[2:4]))
    if len(s) == 6:  # mmddyy, 1990s only
        return dt.date(1900 + int(s[4:]), int(s[:2]), int(s[2:4]))
    return None


def _release_items(pattern: str):
    s = open(_one(pattern), encoding="utf-8", errors="replace").read()
    parts = re.split(r'<h4 id="(\d{4})">', s)
    for k in range(1, len(parts), 2):
        year = int(parts[k])
        for li in re.findall(r"<li>(.*?)</li>", parts[k + 1], flags=re.S):
            hrefs = [h for h in re.findall(r'href="([^"]+)"', li) if re.search(r"\.(htm|txt)$", h)]
            hrefs = [h for h in hrefs if "/news.release/" in h]
            if not hrefs:
                continue
            txt = html.unescape(re.sub(r"<[^>]+>", "", li)).strip()
            yield year, txt, hrefs[0]


def monthly_release_dates(pattern: str) -> pd.Series:
    """Reference month -> release date, from a stored BLS news-release archive index page."""
    out = {}
    for year, txt, href in _release_items(pattern):
        m = re.match(r"(\w+)\s+(\d{4})", txt)
        d = _href_date(href)
        if not m or m.group(1) not in _MONTHS or d is None:
            continue
        if d >= HOLDOUT_START:  # release calendar entries in the holdout are not needed
            continue
        out[pd.Period(year=int(m.group(2)), month=_MONTHS[m.group(1)], freq="M")] = d
    return pd.Series(out).sort_index()


def quarterly_release_dates(pattern: str) -> pd.Series:
    out = {}
    for year, txt, href in _release_items(pattern):
        m = re.match(r"(First|Second|Third|Fourth) Quarter", txt)
        d = _href_date(href)
        if not m or d is None or d >= HOLDOUT_START:
            continue
        out[pd.Period(year=year, quarter=_QUARTERS[m.group(1)], freq="Q")] = d
    return pd.Series(out).sort_index()


# ----------------------------------------------------------------------------- first prints (weekly earnings)
_QWORD = {"first": 1, "second": 2, "third": 3, "fourth": 4, "1st": 1, "2nd": 2, "3rd": 3, "4th": 4}


def parse_first_print(path: str) -> dict:
    """First decile and median (Total, 16 years and over) from the quarterly-average deciles table of
    one archived Usual Weekly Earnings release."""
    s = open(path, encoding="utf-8", errors="replace").read()
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s)
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    for m in re.finditer(r"Quartiles\s+and\s+selected\s+deciles", s):
        title = re.sub(r"\s+", " ", s[m.start(): m.start() + 400])
        tm = re.search(r"(first|second|third|fourth|1st|2nd|3rd|4th) quarter (\d{4}) averages", title, flags=re.I)
        if not tm or re.search(r"annual averages", title[: tm.end()], flags=re.I):
            continue
        quarter = pd.Period(year=int(tm.group(2)), quarter=_QWORD[tm.group(1).lower()], freq="Q")
        body = s[m.start(): m.start() + 12000]
        rm = re.search(r"Total,\s+16\s+years\s+and\s+over", body)
        if not rm:
            continue
        tail = body[rm.end(): rm.end() + 600]
        nums = [int(x.replace(",", "")) for x in re.findall(r"\$?\s*(\d[\d,]*)", tail)][:6]
        if len(nums) < 6:
            raise RuntimeError(f"cannot parse deciles row in {path}")
        workers, d1, q1, med, q3, d9 = nums
        if not (d1 < q1 < med < q3 < d9 and 80000 < workers < 140000):
            raise RuntimeError(f"implausible deciles row in {path}: {nums}")
        return {"quarter": quarter, "workers_thousands": workers, "d1": d1, "q1": q1, "median": med, "q3": q3,
                "d9": d9}
    raise RuntimeError(f"no quarterly deciles table found in {path}")


def load_first_prints() -> pd.DataFrame:
    rows = []
    for d in sorted(glob.glob(os.path.join(RAW, "BLS_CPS_WEEKLY_EARNINGS_DECILES", "archive_wkyeng_*"))):
        tag = os.path.basename(d).split("_")[-1]
        rel = dt.date(int(tag[4:]), int(tag[:2]), int(tag[2:4]))
        if rel >= HOLDOUT_START:
            GUARD["lines_skipped_dated_in_holdout"] += 1
            continue
        files = sorted(glob.glob(os.path.join(d, "*")))
        if len(files) != 1:
            raise RuntimeError(f"expected one file in {d}")
        rec = parse_first_print(files[0])
        rec["release_date_from_filename"] = rel
        rec["file"] = os.path.relpath(files[0], RAW)
        rows.append(rec)
    df = pd.DataFrame(rows).set_index("quarter").sort_index()
    if df.index.duplicated().any():
        raise RuntimeError("duplicate first-print quarters")
    return df


# ----------------------------------------------------------------------------- GSW curve
def load_gsw() -> pd.DataFrame:
    path = _one("FRB_GSW_NOMINAL_CURVE/feds200628/*.csv")
    rows, header = [], None
    keep = ["BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2", "SVENY01", "SVENY02", "SVENY03", "SVENY04",
            "SVENY05"]
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if header is None:
                if line.startswith("Date,"):
                    header = line.rstrip("\n").split(",")
                    pos = [header.index(k) for k in keep]
                continue
            date_s = line[:10]
            if not re.match(r"\d{4}-\d{2}-\d{2}", date_s):
                continue
            if int(date_s[:4]) >= HOLDOUT_YEAR:
                GUARD["lines_skipped_dated_in_holdout"] += 1
                continue
            parts = line.rstrip("\n").split(",")
            vals = []
            for p in pos:
                v = parts[p] if p < len(parts) else "NA"
                vals.append(np.nan if v in ("NA", "") else float(v))
            rows.append((dt.date.fromisoformat(date_s), *vals))
    df = pd.DataFrame(rows, columns=["date"] + keep).set_index("date").sort_index()
    return df


def svensson_yield(row, n: float) -> float:
    """Continuously compounded zero-coupon yield (percent) at maturity n years from GSW parameters."""
    b0, b1, b2, b3, t1, t2 = row["BETA0"], row["BETA1"], row["BETA2"], row["BETA3"], row["TAU1"], row["TAU2"]
    x1 = n / t1
    l1 = (1 - np.exp(-x1)) / x1
    y = b0 + b1 * l1 + b2 * (l1 - np.exp(-x1))
    if b3 != 0 and np.isfinite(t2) and t2 > 0:
        x2 = n / t2
        y += b3 * ((1 - np.exp(-x2)) / x2 - np.exp(-x2))
    return float(y)
