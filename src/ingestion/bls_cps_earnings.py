"""BLS CPS usual weekly earnings, first decile and median, full-time wage and salary workers 16+, NSA, quarterly
(catalog BLS_CPS_WEEKLY_EARNINGS_DECILES; predictor W of C1).

Series are resolved at run time from https://download.bls.gov/pub/time.series/le/le.series by title (sources.yaml);
the resolved IDs are recorded. Release dates come from the "wkyeng" archive.

First-print check (C1 precondition: "published values are not revised, or archive first prints"). For each archived
quarterly release before the holdout whose reference quarter is on or after the decile series' history start (the
first quarter with current values of both the first decile and the median), the archived copy is fetched: the HTML
copy (/news.release/archives/wkyeng_<date>.htm, from 2008) or, where the archive lists none, the plain-text copy
(/news.release/history/wkyeng_<date>.txt); PDF-only releases are skipped and counted. The quartiles-and-deciles table's
row for all workers 16 and over is parsed (first decile, median): as an HTML table in recent releases (Table 5), and as
preformatted text in older ones (Table 4, found by its title; see parse_text_table). Each parsed value is compared with
the current value of the same quarter (director decision 12, first_print_status()):
- fewer than min_compared_for_confirmation compared: status unverified;
- all compared values equal: status confirmed_not_revised;
- some differ, less than MAX_MISMATCH_SHARE (10 percent) of those compared: status
  revisions_found_first_prints_archived; every mismatch is listed for hand review in the ingest report
  (first_print_check.mismatched, with the archived page), and the archived values are stored as first-print vintages
  (available_at = release date), so as_of() returns the value as first published (only for quarters and series that
  have a current value: archived pages never extend a series' history);
- MAX_MISMATCH_SHARE or more differ: status parse_suspect (a parsing error is likelier than revisions); nothing from
  the parser is used and the C1 gate fails closed.
first_print_gate() is the C1 precondition src.run applies to the report; it recomputes the status from the counts.
Snapshot revisions between our own ingests are recorded as observed_revision vintages either way.

Documented revisions (director decision 16; audit wave4_live_ingestion findings 1, 2 and 4). A mismatch inside a
revision window of sources.yaml (first_print_check.documented_revisions: from, through, release_key, quote) is labelled
documented_revision only if the window's quote appears, whitespace-normalised, in a stored archived page that
data/MANIFEST.csv lists for this source under archive_<release_key>, whose file name is exactly
<release_key>.<extension> (a token match, never a substring of the path) and whose bytes match the MANIFEST sha256; the
release key must name a release of this source (<code>_<MMDDYYYY>) dated after the window's last quarter. The report
records every configured window as applied (with the page path and sha256 and the quote's sha256) or not.
first_print_gate() does not trust the flags: it requires the report's windows to equal those of the current
sources.yaml and re-verifies every flag (window containing the period, page, MANIFEST listing, sha256, quote); any flag
it cannot verify fails the gate. The report also records first-print coverage (every quarter of the archive calendar
from the decile history start, with a current value, must have a parsed archived first print); the gate requires full
coverage and that the compared count equals the (quarter, series) pairs of those quarters.
"""
from __future__ import annotations

import datetime as dt
import html as html_lib
import re
from html.parser import HTMLParser
from pathlib import Path

import numpy as np
import pandas as pd

from src.ingestion import common as C
from src.ingestion import release_calendar as RC
from src.ingestion.bls_labstat import LabstatIngestor

CATALOG_ID = "BLS_CPS_WEEKLY_EARNINGS_DECILES"
D1, MED = "LE_D1_USUAL_WEEKLY_EARNINGS", "LE_MEDIAN_USUAL_WEEKLY_EARNINGS"
SITE = "https://www.bls.gov"
ARCHIVE_URL = SITE + "/news.release/archives/{code}_{mmddyyyy}.htm"     # used when the calendar lists no pages
MAX_MISMATCH_SHARE = 0.10        # director decision 12: at this share of mismatches or more, parse_suspect
PASSING_STATUSES = ("confirmed_not_revised", "revisions_found_first_prints_archived")


def first_print_status(compared: int, matched: int, min_compared: int, documented: int = 0) -> str:
    """Status of the first-print comparison from its counts (director decisions 12 and 16). Mismatches inside a
    revision window documented in an archived release (documented) do not count toward the parse-error share."""
    n, m, d = int(compared), int(matched), int(documented)
    if n < max(int(min_compared), 1) or d < 0 or d > n - m:
        return "unverified"
    if m == n:
        return "confirmed_not_revised"
    if (n - m - d) / n < MAX_MISMATCH_SHARE:
        return "revisions_found_first_prints_archived"
    return "parse_suspect"


def _norm(text) -> str:
    return re.sub(r"\s+", " ", str(text)).strip()


WINDOW_FIELDS = ("from", "through", "release_key", "quote")


def window_record(w: dict) -> dict:
    """A documented_revisions entry of sources.yaml in the canonical form the ingest report repeats (dates as
    YYYY-MM-DD, quote whitespace-normalised)."""
    return {"from": str(pd.Timestamp(w["from"]).date()), "through": str(pd.Timestamp(w["through"]).date()),
            "release_key": str(w.get("release_key") or "").strip(), "quote": _norm(w.get("quote") or "")}


def configured_windows(fp_cfg: dict | None) -> list[dict]:
    """The documented revision windows of a first_print_check setting, canonical form."""
    return [window_record(w) for w in (fp_cfg or {}).get("documented_revisions") or []]


def _window_key(w: dict) -> tuple:
    return tuple(str(w.get(k, "")) for k in WINDOW_FIELDS)


def _in_window(period, w: dict) -> bool:
    return pd.Timestamp(w["from"]) <= pd.Timestamp(period) <= pd.Timestamp(w["through"])


def release_key_problem(w: dict, code: str) -> str | None:
    """None if the window can be documented by its release: release_key is <code>_<MMDDYYYY> for this source's release
    code, dated after the end of the window's last quarter, the window is ordered and the quote is not empty;
    otherwise the reason."""
    key = w["release_key"]
    m = re.fullmatch(re.escape(str(code)) + r"_(\d{2})(\d{2})(\d{4})", key)
    if not m:
        return f"release_key {key!r} is not {code}_<MMDDYYYY>"
    try:
        rd = pd.Timestamp(int(m[3]), int(m[1]), int(m[2]))
    except ValueError:
        return f"release_key {key!r} does not carry a valid date"
    if pd.Timestamp(w["from"]) > pd.Timestamp(w["through"]):
        return f"window {w['from']}..{w['through']} is empty"
    if rd <= C.period_end(pd.Timestamp(w["through"]), "Q"):
        return f"release {key} is dated before the end of the window {w['from']}..{w['through']}"
    if not w["quote"]:
        return "the window has no quote"
    return None


def page_names_release(path: str, key: str) -> bool:
    """True iff a stored raw file is the archived page of release `key`: stored under the logical name
    archive_<key>, and its file name, after the fetch-time prefix, is exactly <key>.<htm|html|txt> (a token match, not
    a substring of the path)."""
    p = Path(str(path))
    _stamp, sep, base = p.name.partition("__")
    stem, dot, ext = base.rpartition(".")
    return (bool(key) and sep == "__" and dot == "." and stem == key and ext.lower() in ("htm", "html", "txt")
            and p.parent.name == f"archive_{key}")


def find_quote_page(raw: C.RawStore, w: dict, path: str | None = None) -> tuple[C.RawFile | None, str]:
    """The stored page that documents window w (path None: the latest such page; else exactly `path`): listed in
    data/MANIFEST.csv for this source, named by page_names_release(), bytes equal to the MANIFEST sha256 (RawStore.read
    verifies), and holding the window's quote in its whitespace-normalised text. Returns (file, "") or (None, reason)."""
    key = w["release_key"]
    pages = [rf for rf in raw.versions(CATALOG_ID, f"archive_{key}") if page_names_release(rf.path, key)]
    if path is not None:
        pages = [rf for rf in pages if rf.path == path]
        if not pages:
            return None, f"{path} is not a MANIFEST-listed page of release {key} for {CATALOG_ID}"
    if not pages:
        return None, f"no MANIFEST-listed page of release {key} for {CATALOG_ID}"
    reasons = []
    for rf in reversed(pages):
        try:
            text = raw.read(rf).decode("utf-8", errors="replace")
        except (OSError, C.IngestionError) as exc:
            reasons.append(f"{rf.path}: {exc}")
            continue
        if w["quote"] in _norm(text):
            return rf, ""
        reasons.append(f"{rf.path}: quote not found")
    return None, "; ".join(reasons)


def verify_documented_revisions(fpc: dict, settings: dict | None = None, root=None) -> tuple[bool, str]:
    """Audit wave4_live_ingestion finding 1: re-verify the documented-revision exemption of a report at run time,
    from the current sources.yaml (settings: the source settings, default C.source_settings(CATALOG_ID)) and the
    stored raw files under `root`. Fails closed on a report whose windows differ from the current ones, and on any
    documented_revision flag without a current window containing its period and a verifiable documenting page."""
    settings = settings if settings is not None else C.source_settings(CATALOG_ID)
    code = settings.get("release_code", "wkyeng")
    current = configured_windows(settings.get("first_print_check"))
    recorded = fpc.get("documented_windows")
    if not isinstance(recorded, list):
        return False, "the report records no documented-revision windows (rebuild the source)"
    try:
        rec_keys = sorted(_window_key(window_record(w)) for w in recorded)
    except (KeyError, TypeError, ValueError):
        return False, "the report's documented-revision windows are malformed"
    if rec_keys != sorted(_window_key(w) for w in current):
        return False, "the report's documented-revision windows differ from the current sources.yaml (rebuild the source)"
    raw = C.RawStore(root if root is not None else C.ROOT)
    cache: dict = {}

    def check(w: dict, page: str | None) -> tuple[C.RawFile | None, str]:
        k = (_window_key(w), page)
        if k not in cache:
            bad = release_key_problem(w, code)
            cache[k] = (None, bad) if bad else find_quote_page(raw, w, page) if page else (None, "no page named")
        return cache[k]

    by_key = {_window_key(window_record(w)): w for w in recorded}
    applied = [w for w in recorded if w.get("applied")]
    for w in applied:
        rf, why = check(window_record(w), w.get("page"))
        if rf is None:
            return False, f"documented revision window {w.get('from')}..{w.get('through')} not verified: {why}"
        if w.get("page_sha256") != rf.sha256:
            return False, f"documented revision window {w.get('from')}..{w.get('through')}: recorded page sha256 " \
                          f"differs from the MANIFEST"
    flagged = [x for x in fpc.get("mismatched") or [] if x.get("documented_revision")]
    for x in flagged:
        try:
            per = pd.Timestamp(x["period"])
        except (KeyError, TypeError, ValueError):
            return False, "a documented_revision flag has no readable period"
        what = f"mismatch {x.get('period')} {x.get('series')}"
        hits = [w for w in current if _in_window(per, w)]
        if not hits:
            return False, f"{what} is flagged documented_revision but no window of the current sources.yaml holds it"
        page = x.get("documented_by")
        if not page:
            return False, f"{what} is flagged documented_revision but names no documenting page"
        reasons, ok = [], None
        for w in hits:
            rf, why = check(w, page)
            if rf is not None:
                ok = (w, rf)
                break
            reasons.append(why)
        if ok is None:
            return False, f"{what}: documented revision not verified ({'; '.join(reasons)})"
        rec = by_key.get(_window_key(ok[0]))
        if not (rec and rec.get("applied") and rec.get("page") == page and rec.get("page_sha256") == ok[1].sha256):
            return False, f"{what}: the report does not record its window as applied with this page and sha256"
    return True, (f"{len(flagged)} documented_revision flag(s) re-verified against {len(applied)} window(s) of the "
                  f"current sources.yaml (quote found in the MANIFEST-listed page, sha256 verified)")


def coverage_problem(fpc: dict) -> str | None:
    """Audit wave4_live_ingestion finding 4: None if every quarter of the archive calendar from the decile history start
    that has a current value has a parsed archived first print and compared counts exactly those (quarter, series)
    pairs; otherwise the reason."""
    cov = fpc.get("coverage")
    if not isinstance(cov, dict):
        return "the report records no first-print coverage (rebuild the source)"
    try:
        n, ok, pairs = int(cov["quarters_expected"]), int(cov["quarters_with_parsed_first_print"]), \
            int(cov["series_quarters_expected"])
        missing = list(cov["missing"])
    except (KeyError, TypeError, ValueError):
        return "the report's first-print coverage record is incomplete"
    if missing or n != ok or n == 0:
        head = ", ".join(f"{m.get('period')} ({m.get('reason')})" for m in missing[:5])
        return f"first prints cover {ok} of {n} calendar quarters; missing: {head or 'none listed'}"
    if pairs != int(fpc.get("compared", -1)):
        return f"compared {fpc.get('compared')} differs from the {pairs} (quarter, series) pairs the coverage expects"
    return None


def first_print_gate(fpc: dict | None, settings: dict | None = None, root=None) -> tuple[bool, str]:
    """C1 precondition "published values are not revised, or archive first prints" on an ingest report's
    first_print_check (director decisions 12 and 16). Passes only if every compared first print matched, or fewer than
    MAX_MISMATCH_SHARE differ apart from verified documented revisions and each one is listed for hand review; the
    status is recomputed from the counts, so a status string alone cannot pass; first-print coverage must be complete
    (coverage_problem); and every documented_revision flag is re-verified from the current sources.yaml and the stored
    pages under `root` (verify_documented_revisions), so a flag alone cannot pass either. parse_suspect, unverified and
    anything inconsistent or unverifiable fail closed."""
    fpc = fpc or {}
    st = fpc.get("status", "unverified")
    try:
        n, m, need = int(fpc["compared"]), int(fpc["matched"]), int(fpc["min_compared"])
    except (KeyError, TypeError, ValueError):
        return False, f"status {st}: the report does not record compared, matched and min_compared"
    listed = fpc.get("mismatched") or []
    documented = sum(1 for x in listed if x.get("documented_revision"))
    if documented != int(fpc.get("documented_revisions", 0) or 0):
        return False, f"status {st}: documented_revisions count does not match the listed mismatches"
    expect = first_print_status(n, m, need, documented)
    if st != expect:
        return False, f"status {st} does not follow from the counts ({n} compared, {m} matched: {expect})"
    if st not in PASSING_STATUSES:
        return False, f"status {st} ({n} compared, {m} matched; parse_suspect at a mismatch share of " \
                      f"{MAX_MISMATCH_SHARE} or more)"
    if len(listed) != n - m or (n > m and not (fpc.get("hand_review") or {}).get("required")):
        return False, f"{n - m} mismatches but {len(listed)} listed for hand review"
    cov = coverage_problem(fpc)
    if cov:
        return False, f"status {st}: {cov}"
    ok, why = verify_documented_revisions(fpc, settings, root)
    if not ok:
        return False, f"status {st}: {why}"
    return True, f"status {st}: {n} compared, {n - m} mismatches, each listed for hand review; first prints cover " \
                 f"every calendar quarter; {why}"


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


_TABLE_HEAD = re.compile(r"(?i)^\s*table\s+\d+\.")


def parse_text_table(page: str, cfg: dict) -> tuple[float, float] | None:
    """(first decile, median) from the preformatted-text copy of the table (older releases: Table 4 inside <pre> in
    the archived .htm, or the .txt copy). The table is found by its title (text_title_regex, over the "Table N." line
    and the next two, since titles wrap); its first line whose label matches row_label_regex must hold exactly
    expected_numeric_cells numbers after the dot leader. None unless exactly one such table and row is found."""
    title = cfg.get("text_title_regex")
    if not title:
        return None
    title, lab = re.compile(title), re.compile(cfg["row_label_regex"])
    text = html_lib.unescape(re.sub(r"<[^>]+>", "", page))
    lines = text.splitlines()
    found, i = [], 0
    while i < len(lines):
        if not (_TABLE_HEAD.match(lines[i]) and title.search(" ".join(ln.strip() for ln in lines[i:i + 3]))):
            i += 1
            continue
        j = i + 1
        while j < len(lines) and not _TABLE_HEAD.match(lines[j]):
            m = lab.search(lines[j].strip())
            if m:
                nums = [n for n in (_number(c) for c in lines[j].strip()[m.end():].split()) if n is not None]
                if len(nums) == int(cfg["expected_numeric_cells"]):
                    found.append((nums[int(cfg["d1_index"])], nums[int(cfg["median_index"])]))
                break
            j += 1
        i = j
    return found[0] if len(found) == 1 else None


def parse_table5(html: str, cfg: dict) -> tuple[float, float] | None:
    """(first decile, median) for all full-time wage and salary workers 16+, or None if not found unambiguously.
    HTML tables first (recent releases); a page without a matching HTML table is read as preformatted text
    (parse_text_table)."""
    p = _Tables()
    p.feed(html)
    d1h, mh, lab = (re.compile(cfg["d1_header_regex"]), re.compile(cfg["median_header_regex"]),
                    re.compile(cfg["row_label_regex"]))
    found, candidates = [], 0
    for t in p.tables:
        cells = [c for row in t for c in row]
        if not (any(d1h.search(c) for c in cells) and any(mh.search(c) for c in cells)):
            continue
        candidates += 1
        for row in t:
            if row and lab.search(row[0]):
                nums = [n for n in (_number(c) for c in row[1:]) if n is not None]
                if len(nums) == int(cfg["expected_numeric_cells"]):
                    found.append((nums[int(cfg["d1_index"])], nums[int(cfg["median_index"])]))
                break
    if candidates:
        return found[0] if len(found) == 1 else None
    return parse_text_table(html, cfg)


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

    def decile_start(self, resolved) -> pd.Timestamp | None:
        """First quarter with current values of both the first decile and the median (latest stored snapshot)."""
        cur = self.value_versions(resolved)[-1][2]
        firsts = [cur.loc[(cur["series_id"] == s) & cur["value"].notna(), "obs_date"].min() for s in (D1, MED)]
        return None if any(pd.isna(f) for f in firsts) else max(pd.Timestamp(f) for f in firsts)

    @staticmethod
    def archived_copy(pages: str | None, code: str, ds: str) -> str | None:
        """Site path of the copy to parse: the HTML copy under /news.release/archives/, else the text copy under
        /news.release/history/; None for a release archived only as PDF. A calendar without a pages column (older
        stored calendars) falls back to the HTML archive path."""
        if pages is None or (isinstance(pages, float) and pd.isna(pages)):
            return ARCHIVE_URL.format(code=code, mmddyyyy=ds)[len(SITE):]
        paths = [x for x in str(pages).split(";") if x]
        for pat in (r"/archives/[^/]+\.html?$", r"/history/[^/]+\.txt$"):
            hit = sorted(x for x in paths if re.search(pat, x))
            if hit:
                return hit[0]
        return None

    def fetch_extra(self, resolved, end) -> list[C.RawFile]:
        cfg = self.s.get("first_print_check") or {}
        if not cfg.get("enabled"):
            return []
        code = self.s["release_code"]
        out = []
        start = self.decile_start(resolved)
        cal = self._calendar_frame()
        if start is not None:
            cal = cal[pd.DatetimeIndex(cal["period"]) >= start]
        cal = cal.sort_values("release_date").tail(int(cfg.get("max_pages", 200)))
        skipped = []
        for r in cal.itertuples(index=False):
            ds = pd.Timestamp(r.release_date).strftime("%m%d%Y")
            path = self.archived_copy(getattr(r, "pages", None), code, ds)
            if path is None:
                skipped.append(str(pd.Timestamp(r.release_date).date()))
                continue
            try:
                out.append(self._get(f"archive_{code}_{ds}", path.rsplit("/", 1)[-1], SITE + path))
            except C.FetchError as exc:
                self.report.setdefault("first_print_fetch_errors", []).append(str(exc)[:200])
        self.report["first_print_pages"] = {"decile_history_start": str(start.date()) if start is not None else None,
                                            "releases": int(len(cal)), "fetched_or_reused": len(out),
                                            "skipped_pdf_only": skipped}
        return out

    def first_prints(self, start: pd.Timestamp | None = None) -> pd.DataFrame:
        cfg = self.s.get("first_print_check") or {}
        code = self.s["release_code"]
        cal = self._calendar_frame()
        if start is not None and len(cal):
            cal = cal[pd.DatetimeIndex(cal["period"]) >= start]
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

    def documented_windows(self, cfg: dict, periods: list | None = None) -> list[dict]:
        """Every revision window of sources.yaml (director decision 16), canonical form (window_record), with
        applied True for each window that a mismatch period falls in (periods None: every window). An applied window
        must be documented by its release (release_key_problem) and its quote found in the stored page of that release
        (find_quote_page: MANIFEST-listed under archive_<release_key>, file name exactly the key, sha256 verified);
        otherwise ingestion stops (fail closed). An applied window records the page path and sha256 and the quote's
        sha256; windows no mismatch falls in are recorded with applied False and nothing rests on them."""
        out = []
        for w in configured_windows(cfg):
            rec = dict(w, applied=False)
            if periods is not None and not any(_in_window(p, w) for p in periods):
                out.append(rec)
                continue
            bad = release_key_problem(w, self.s["release_code"])
            rf, why = (None, bad) if bad else find_quote_page(self.raw, w)
            if rf is None:
                raise C.IngestionError(f"{self.catalog_id}: documented revision window {w['from']}..{w['through']} "
                                       f"not verified: {why}")
            rec.update(applied=True, page=rf.path, page_sha256=rf.sha256,
                       quote_sha256=C.sha256_bytes(w["quote"].encode("utf-8")))
            out.append(rec)
        return out

    def first_print_coverage(self, start: pd.Timestamp | None, fp: pd.DataFrame, cur: pd.DataFrame) -> dict:
        """Audit wave4_live_ingestion finding 4, written on every rebuild: the quarters of the archive calendar (releases
        before the holdout) from the decile history start through the last calendar quarter that have a current value,
        and which of them lack a parsed archived first print (no release in the calendar, no stored page (PDF-only
        release or failed fetch), or a page not parsed). first_print_gate requires an empty list."""
        cal = self._calendar_frame()
        periods = pd.DatetimeIndex(cal["period"]) if len(cal) else pd.DatetimeIndex([])
        rec = {"decile_history_start": str(start.date()) if start is not None else None, "calendar_from": None,
               "calendar_through": None, "quarters_expected": 0, "series_quarters_expected": 0,
               "quarters_with_parsed_first_print": 0, "missing": []}
        if start is None or not len(periods):
            return rec
        lo, hi = max(start, periods.min()), periods.max()
        rec["calendar_from"], rec["calendar_through"] = str(lo.date()), str(hi.date())
        rel = dict(zip(periods, pd.to_datetime(cal["release_date"])))
        stored = set(pd.DatetimeIndex(fp["period"])) if len(fp) else set()
        parsed = set(pd.DatetimeIndex(fp.dropna(subset=["d1", "median"])["period"])) if len(fp) else set()
        names = [c for c in (D1, MED) if c in cur.columns]
        for q in cur.index:
            if not lo <= q <= hi:
                continue
            k = int(sum(np.isfinite(cur.loc[q, c]) for c in names))
            if not k:
                continue
            rec["quarters_expected"] += 1
            rec["series_quarters_expected"] += k
            if q in parsed:
                rec["quarters_with_parsed_first_print"] += 1
                continue
            reason = ("no release listed in the archive calendar" if q not in rel else
                      "page not parsed" if q in stored else "no stored archived page (PDF-only release or fetch error)")
            rec["missing"].append({"period": str(q.date()),
                                   "release_date": str(rel[q].date()) if q in rel else None, "reason": reason})
        return rec

    def extra_versions(self, resolved, entry):
        cfg = self.s.get("first_print_check") or {}
        start = self.decile_start(resolved)
        fp = self.first_prints(start) if cfg.get("enabled") else pd.DataFrame()
        need = int(cfg.get("min_compared_for_confirmation", 10))
        status = {"status": "unverified", "pages_parsed": 0, "compared": 0, "matched": 0, "mismatched": [],
                  "min_compared": need, "max_mismatch_share": MAX_MISMATCH_SHARE}
        if fp.empty:
            self.report["first_print_check"] = status
            return []
        current = self.value_versions(resolved)[-1][2]
        cur = current.pivot_table(index="obs_date", columns="series_id", values="value", aggfunc="last")
        status["coverage"] = self.first_print_coverage(start, fp, cur)
        status["pages_stored"] = int(len(fp))
        status["pages_unparsed"] = sorted(fp.loc[fp["d1"].isna() | fp["median"].isna(), "raw"].astype(str))
        fp = fp.dropna(subset=["d1", "median"])
        status["pages_parsed"] = int(len(fp))
        rows = []
        for r in fp.itertuples(index=False):
            if r.period not in cur.index:
                continue
            for name, val in ((D1, r.d1), (MED, r.median)):
                if not (name in cur.columns and np.isfinite(cur.loc[r.period, name])):
                    continue            # no current value: an archived page never extends the series' history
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
        windows = self.documented_windows(cfg, [x["period"] for x in status["mismatched"]])
        status["documented_windows"] = windows
        for x in status["mismatched"]:
            w = next((w for w in windows if w["applied"] and _in_window(x["period"], w)), None)
            x["documented_revision"] = bool(w)
            if w:
                x["documented_by"] = w["page"]
                x["documented_window"] = {k: w[k] for k in ("from", "through", "release_key")}
        n, m = status["compared"], status["matched"]
        d = sum(1 for x in status["mismatched"] if x["documented_revision"])
        status["documented_revisions"] = d
        status["status"] = first_print_status(n, m, need, d)
        status["mismatch_share"] = (n - m) / n if n else None
        status["undocumented_mismatch_share"] = (n - m - d) / n if n else None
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
