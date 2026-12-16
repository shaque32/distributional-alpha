"""BLS CPS usual weekly earnings, first decile and median, full-time wage and salary workers 16+, NSA, quarterly
(catalog BLS_CPS_WEEKLY_EARNINGS_DECILES; predictor W of C1).

Series are resolved at run time from https://download.bls.gov/pub/time.series/le/le.series by title (sources.yaml);
the resolved IDs are recorded. Release dates come from the "wkyeng" archive.

First-print check (C1 precondition: "published values are not revised, or archive first prints"). For each archived
quarterly release before the holdout, the archived HTML page is fetched and Table 5's row for all workers 16 and over is
parsed (first decile, median). Each parsed value is compared with the current value of the same quarter (director
decision 12, first_print_status()):
- fewer than min_compared_for_confirmation compared: status unverified;
- all compared values equal: status confirmed_not_revised;
- some differ, less than MAX_MISMATCH_SHARE (10 percent) of those compared: status
  revisions_found_first_prints_archived; every mismatch is listed for hand review in the ingest report
  (first_print_check.mismatched, with the archived page), and the archived values are stored as first-print vintages
  (available_at = release date), so as_of() returns the value as first published;
- MAX_MISMATCH_SHARE or more differ: status parse_suspect (a parsing error is likelier than revisions); nothing from
  the parser is used and the C1 gate fails closed.
first_print_gate() is the C1 precondition src.run applies to the report; it recomputes the status from the counts.
Snapshot revisions between our own ingests are recorded as observed_revision vintages either way.
"""
from __future__ import annotations

import datetime as dt
import re
from html.parser import HTMLParser

import numpy as np
import pandas as pd

from src.ingestion import common as C
from src.ingestion import release_calendar as RC
from src.ingestion.bls_labstat import LabstatIngestor

CATALOG_ID = "BLS_CPS_WEEKLY_EARNINGS_DECILES"
D1, MED = "LE_D1_USUAL_WEEKLY_EARNINGS", "LE_MEDIAN_USUAL_WEEKLY_EARNINGS"
ARCHIVE_URL = "https://www.bls.gov/news.release/archives/{code}_{mmddyyyy}.htm"
MAX_MISMATCH_SHARE = 0.10        # director decision 12: at this share of mismatches or more, parse_suspect
PASSING_STATUSES = ("confirmed_not_revised", "revisions_found_first_prints_archived")


def first_print_status(compared: int, matched: int, min_compared: int) -> str:
    """Status of the first-print comparison from its counts (director decision 12)."""
    n, m = int(compared), int(matched)
    if n < max(int(min_compared), 1):
        return "unverified"
    if m == n:
        return "confirmed_not_revised"
    if (n - m) / n < MAX_MISMATCH_SHARE:
        return "revisions_found_first_prints_archived"
    return "parse_suspect"


def first_print_gate(fpc: dict | None) -> tuple[bool, str]:
    """C1 precondition "published values are not revised, or archive first prints" on an ingest report's
    first_print_check (director decision 12). Passes only if every compared first print matched, or fewer than
    MAX_MISMATCH_SHARE differ and each one is listed for hand review; the status is recomputed from the counts, so a
    status string alone cannot pass. parse_suspect, unverified and anything inconsistent fail closed."""
    fpc = fpc or {}
    st = fpc.get("status", "unverified")
    try:
        n, m, need = int(fpc["compared"]), int(fpc["matched"]), int(fpc["min_compared"])
    except (KeyError, TypeError, ValueError):
        return False, f"status {st}: the report does not record compared, matched and min_compared"
    expect = first_print_status(n, m, need)
    if st != expect:
        return False, f"status {st} does not follow from the counts ({n} compared, {m} matched: {expect})"
    if st not in PASSING_STATUSES:
        return False, f"status {st} ({n} compared, {m} matched; parse_suspect at a mismatch share of " \
                      f"{MAX_MISMATCH_SHARE} or more)"
    listed = fpc.get("mismatched") or []
    if len(listed) != n - m or (n > m and not (fpc.get("hand_review") or {}).get("required")):
        return False, f"{n - m} mismatches but {len(listed)} listed for hand review"
    return True, f"status {st}: {n} compared, {n - m} mismatches, each listed for hand review"


class _Tables(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables: list[list[list[str]]] = []
        self._stack: list[list[list[str]]] = []
        self._row: list[str] | None = None
        self._cell: list[str] | None = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self._stack.append([])
        elif tag == "tr" and self._stack:
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None and self._row is not None:
            self._row.append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif tag == "tr" and self._row is not None and self._stack:
            self._stack[-1].append(self._row)
            self._row = None
        elif tag == "table" and self._stack:
            self.tables.append(self._stack.pop())

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


def _number(cell: str) -> float | None:
    s = cell.replace("$", "").replace(",", "").strip()
    return float(s) if re.fullmatch(r"-?\d+(\.\d+)?", s) else None


def parse_table5(html: str, cfg: dict) -> tuple[float, float] | None:
    """(first decile, median) for all full-time wage and salary workers 16+, or None if not found unambiguously."""
    p = _Tables()
    p.feed(html)
    d1h, mh, lab = (re.compile(cfg["d1_header_regex"]), re.compile(cfg["median_header_regex"]),
                    re.compile(cfg["row_label_regex"]))
    found = []
    for t in p.tables:
        cells = [c for row in t for c in row]
        if not (any(d1h.search(c) for c in cells) and any(mh.search(c) for c in cells)):
            continue
        for row in t:
            if row and lab.search(row[0]):
                nums = [n for n in (_number(c) for c in row[1:]) if n is not None]
                if len(nums) == int(cfg["expected_numeric_cells"]):
                    found.append((nums[int(cfg["d1_index"])], nums[int(cfg["median_index"])]))
                break
    return found[0] if len(found) == 1 else None


class BlsCpsEarningsIngestor(LabstatIngestor):
    def _calendar_frame(self) -> pd.DataFrame:
        code = self.s["release_code"]
        rf = self.raw.latest(self.catalog_id, f"release_archive_{code}")
        if rf is None:
            return pd.DataFrame(columns=["period", "release_date"])
        cal = RC.parse_archive_index(self.raw.read(rf).decode("utf-8", errors="replace"), code, self.freq)
        if cal.empty:
            return cal
        rd = pd.to_datetime(cal["release_date"], errors="coerce")
        if rd.isna().any():                       # fails closed (parse_archive_index already refuses bad dates)
            raise C.HoldoutFilterError(f"{self.catalog_id}: release calendar row without a parseable date")
        return cal[rd < C.holdout_start(self.root)]

    def fetch_extra(self, resolved, end) -> list[C.RawFile]:
        cfg = self.s.get("first_print_check") or {}
        if not cfg.get("enabled"):
            return []
        code = self.s["release_code"]
        out = []
        cal = self._calendar_frame().sort_values("release_date").tail(int(cfg.get("max_pages", 200)))
        for r in cal.itertuples(index=False):
            ds = pd.Timestamp(r.release_date).strftime("%m%d%Y")
            try:
                out.append(self._get(f"archive_{code}_{ds}", f"{code}_{ds}.htm",
                                     ARCHIVE_URL.format(code=code, mmddyyyy=ds)))
            except C.FetchError as exc:            # old releases may exist only as PDF or text: not parsed
                self.report.setdefault("first_print_fetch_errors", []).append(str(exc)[:200])
        return out

    def first_prints(self) -> pd.DataFrame:
        cfg = self.s.get("first_print_check") or {}
        code = self.s["release_code"]
        cal = self._calendar_frame()
        recs = []
        for r in cal.itertuples(index=False):
            ds = pd.Timestamp(r.release_date).strftime("%m%d%Y")
            rf = self.raw.latest(self.catalog_id, f"archive_{code}_{ds}")
            if rf is None:
                continue
            got = parse_table5(self.raw.read(rf).decode("utf-8", errors="replace"), cfg)
            recs.append({"period": pd.Timestamp(r.period), "release_date": pd.Timestamp(r.release_date),
                         "d1": got[0] if got else np.nan, "median": got[1] if got else np.nan, "raw": rf.path,
                         "sha": rf.sha256, "fetched_at": rf.fetched_at})
        return pd.DataFrame(recs, columns=["period", "release_date", "d1", "median", "raw", "sha", "fetched_at"])

    def extra_versions(self, resolved, entry):
        cfg = self.s.get("first_print_check") or {}
        fp = self.first_prints() if cfg.get("enabled") else pd.DataFrame()
        need = int(cfg.get("min_compared_for_confirmation", 10))
        status = {"status": "unverified", "pages_parsed": 0, "compared": 0, "matched": 0, "mismatched": [],
                  "min_compared": need, "max_mismatch_share": MAX_MISMATCH_SHARE}
        if fp.empty:
            self.report["first_print_check"] = status
            return []
        fp = fp.dropna(subset=["d1", "median"])
        status["pages_parsed"] = int(len(fp))
        current = self.value_versions(resolved)[-1][2]
        cur = current.pivot_table(index="obs_date", columns="series_id", values="value", aggfunc="last")
        rows = []
        for r in fp.itertuples(index=False):
            if r.period not in cur.index:
                continue
            for name, val in ((D1, r.d1), (MED, r.median)):
                if name in cur.columns and np.isfinite(cur.loc[r.period, name]):
                    status["compared"] += 1
                    if abs(cur.loc[r.period, name] - val) < 0.5:
                        status["matched"] += 1
                    else:
                        status["mismatched"].append({"period": str(r.period.date()), "series": name,
                                                     "first_print": val, "current": float(cur.loc[r.period, name]),
                                                     "release_date": str(r.release_date.date()),
                                                     "archived_page": r.raw})
                rows.append({"series_id": name, "obs_date": r.period, "period_end": C.period_end(r.period, "Q"),
                             "value": val, "source_series_id": resolved.get(name),
                             "available_at": C._at_time(r.release_date, self.s.get(
                                 "release_time_et", self.s["defaults"].get("release_time_et", "10:00"))),
                             "available_at_rule": "archived_first_print"})
        n, m = status["compared"], status["matched"]
        status["status"] = first_print_status(n, m, need)
        status["mismatch_share"] = (n - m) / n if n else None
        status["hand_review"] = {
            "required": bool(n > m),
            "note": "each entry of mismatched (period, series, first print, current value, archived page) is listed "
                    "for hand review against the archived release (director decision 12)"}
        self.report["first_print_check"] = status
        if status["status"] != "revisions_found_first_prints_archived":
            return []
        obs = pd.DataFrame(rows)
        obs, _ = C.drop_holdout_rows(obs, "obs_date", self.root)
        t0 = pd.Timestamp(fp["fetched_at"].max())
        return [(t0, C.sha256_bytes("".join(sorted(fp["sha"])).encode()), obs)]


def ingestor(**kw) -> BlsCpsEarningsIngestor:
    return BlsCpsEarningsIngestor(CATALOG_ID, **kw)
