"""Shared ingestion machinery (spec sections 6 and 7).

- Catalog clearance: only entries whose status starts with "cleared" are ingested, and every ingestor calls
  src.ingestion.guard.check_entry(entry, end_date) before anything else (see begin()).
- Polite HTTP: descriptive User-Agent, per-host minimum interval, exponential backoff that honours Retry-After, and no
  retry on 401/403/404 (no circumvention of any block).
- Raw storage: data/raw/<source>/<logical>/<fetched_at>__<file>, written once and made read-only, with one row per
  file in data/MANIFEST.csv (path, sha256, bytes, source_url, series_id, fetched_at, ingestor, notes). A fetch whose
  bytes equal the latest stored version of the same logical file stores nothing (idempotent), and a rerun reuses
  files fetched within resume_within_hours (resumable).
- Availability: Availability.resolve() assigns available_at per observation (documented release date, else lag rules;
  see src/ingestion/sources.yaml) and labels the rule used.
- Bitemporal store: build_vintages() turns successive parsed versions into rows keyed as src.asof requires; write_source()
  replaces one source's rows in data/store/store.parquet atomically after validate_store().
- Holdout: observations dated on or after governance/holdout.lock holdout_start are dropped before anything is stored,
  unless governance/state.json shows the holdout ingested (Gate 3). Every date filter fails closed: a data line or
  observation whose date cannot be parsed stops ingestion with HoldoutFilterError before anything is written
  (holdout_cut_lines, dated_lines_after_header, drop_holdout_rows, period_end_of_code).
- Publication timestamps (director decision 1, Wave 4): Fetcher.request_full() keeps the response headers;
  publication_info() records HTTP Last-Modified, Date and ETag and any release date printed on the page in the
  MANIFEST notes (published_at_utc = the latest plausible one). They are used for available_at only where they are
  later than the lag rule: an observed publication lag (Availability.observed_lag_days, only from a stored response
  that is complete to the present, so never from holdout lines; it never stands in for a missing lag rule, director
  decision 10) and the first-seen floor of build_vintages (an observation absent from an earlier complete snapshot
  cannot have been available before that snapshot).
- Store fingerprint (director decision 11): store_record() gives the sha256 of one source's rows in the store file an
  ingestor just wrote (source_rows_sha256); ingest reports record it so src.run can refuse a report that was written
  for other store rows than the ones a run reads.

Timestamps: obs_date, period_end, realtime_start and available_at are US/Eastern wall-clock times (tz-naive), the
convention of src/features/calendar.decision_ts; ingested_at is UTC (tz-naive). An observed_revision row takes its
available_at from the UTC ingest time, which is later than the Eastern wall-clock time of the same instant, so the
mix errs on the side of later availability.

Nothing here touches the network unless an ingestor calls Fetcher.request() with the default transport; tests inject
a transport that serves synthetic fixtures.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import os
import random
import re
import stat
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

import numpy as np
import pandas as pd
import yaml

from src.asof import KEY, validate_store
from src.ingestion import guard

ROOT = Path(__file__).resolve().parents[2]
SOURCES_YAML = Path(__file__).resolve().parent / "sources.yaml"
OPEN_END = pd.Timestamp("2099-12-31")
MANIFEST_COLUMNS = ["path", "sha256", "bytes", "source_url", "series_id", "fetched_at", "ingestor", "notes"]
STORE_COLUMNS = KEY + ["value", "available_at", "source", "vintage_mode", "available_at_rule", "source_series_id",
                       "period_end", "raw_sha256"]
OBS_COLUMNS = ["series_id", "obs_date", "period_end", "value", "source_series_id"]


class IngestionError(RuntimeError):
    pass


class SchemaDriftError(IngestionError):
    pass


class ResolutionError(IngestionError):
    pass


class AvailabilityError(IngestionError):
    pass


class FetchError(IngestionError):
    pass


class HoldoutFilterError(guard.IngestionRefused):
    """A date filter could not verify its result (a data line or observation whose date cannot be parsed, no
    recognised data line, or a cut that removed nothing where the response must extend into the holdout). Raised
    before anything is written: the filter fails closed."""


# ---------------------------------------------------------------------------------------------------------------
# settings, catalog, holdout
# ---------------------------------------------------------------------------------------------------------------
def load_settings(path: Path | None = None) -> dict:
    return yaml.safe_load(Path(path or SOURCES_YAML).read_text())


def source_settings(catalog_id: str, overrides: dict | None = None, path: Path | None = None) -> dict:
    s = load_settings(path)
    out = {"defaults": dict(s.get("defaults", {})), "bls": dict(s.get("bls", {}))}
    out.update(dict(s.get(catalog_id, {})))
    for k, v in (overrides or {}).items():
        out[k] = v
    return out


def load_catalog(path: Path | None = None) -> list[dict]:
    return yaml.safe_load(Path(path or ROOT / "data" / "catalog.yaml").read_text())["entries"]


def load_cleared_entry(series_id: str, catalog_path: Path | None = None) -> dict:
    """Return the catalog entry, refusing anything not cleared (status must start with 'cleared')."""
    matches = [e for e in load_catalog(catalog_path) if e.get("series_id") == series_id]
    if not matches:
        raise guard.IngestionRefused(f"{series_id}: not in the data catalog")
    if len(matches) > 1:
        raise guard.IngestionRefused(f"{series_id}: duplicated in the data catalog")
    return matches[0]


def holdout_start(root: Path = ROOT) -> pd.Timestamp:
    lock = Path(root) / "governance" / "holdout.lock"
    if lock.exists():
        return pd.Timestamp(yaml.safe_load(lock.read_text())["holdout_start"])
    return pd.Timestamp(guard.HOLDOUT_START)


def holdout_open() -> bool:
    """True only once the conductor has recorded the holdout as ingested (Gate 3); read from governance/state.json."""
    return guard._holdout_open()


def begin(series_id: str, end_date: dt.date | None = None, catalog_path: Path | None = None,
          root: Path = ROOT) -> tuple[dict, dt.date]:
    """First call of every ingestor: guard check (licence, terms, cost, holdout), then the clearance status check.

    end_date None means "as late as allowed": the day before holdout_start while the holdout is sealed, else today.
    """
    hs = holdout_start(root).date()
    if end_date is None:
        end_date = dt.date.today() if holdout_open() else hs - dt.timedelta(days=1)
    entry = next((e for e in load_catalog(catalog_path) if e.get("series_id") == series_id), None)
    if entry is None:
        raise guard.IngestionRefused(f"{series_id}: not in the data catalog")
    guard.check_entry(entry, end_date)
    entry = load_cleared_entry(series_id, catalog_path)
    status = str(entry.get("status", "")).strip().lower()
    if not status.startswith("cleared"):
        raise guard.IngestionRefused(f"{series_id}: catalog status {entry.get('status')!r} is not cleared for ingestion")
    if end_date >= hs and not holdout_open():   # belt and braces; guard already refuses this
        raise guard.IngestionRefused(f"{series_id}: end date {end_date} is inside the holdout")
    return entry, end_date


def drop_holdout_rows(df: pd.DataFrame, date_col: str = "obs_date", root: Path = ROOT) -> tuple[pd.DataFrame, int]:
    """Drop observations dated on or after holdout_start unless the holdout is open. Returns (frame, n_dropped).

    Fails closed: a missing or unparseable date raises HoldoutFilterError (also while the holdout is open, so a
    malformed date never reaches the store)."""
    if df.empty:
        return df, 0
    dates = pd.to_datetime(df[date_col], errors="coerce")
    bad = dates.isna()
    if bad.any():
        raise HoldoutFilterError(f"{int(bad.sum())} observation(s) without a parseable {date_col}; nothing stored")
    if holdout_open():
        return df, 0
    keep = dates < holdout_start(root)
    return df.loc[keep].copy(), int((~keep).sum())


def utcnow() -> pd.Timestamp:
    return pd.Timestamp.now(tz="UTC").tz_localize(None)


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------------------------------------------
Transport = Callable[[urllib.request.Request, float], "tuple[int, dict, bytes]"]


@dataclass(frozen=True)
class Response:
    body: bytes
    headers: dict
    status: int
    url: str


_MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
           "november", "december")
_PAGE_RELEASE_LINE = re.compile(r"(?i)\b(last\s+updated?|updated|release\s+date|released|date\s+of\s+release)\b")
_PAGE_DATE_PATTERNS = (
    (re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b"), lambda m: (int(m[1]), int(m[2]), int(m[3]))),
    (re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b"), lambda m: (int(m[3]), int(m[1]), int(m[2]))),
    (re.compile(r"(?i)\b(" + "|".join(_MONTHS) + r")\s+(\d{1,2}),?\s+(\d{4})\b"),
     lambda m: (int(m[3]), _MONTHS.index(m[1].lower()) + 1, int(m[2]))),
)


def _http_date(v) -> pd.Timestamp | None:
    """RFC 7231 HTTP date -> naive UTC timestamp, or None if absent or unparseable."""
    if not v:
        return None
    import email.utils
    try:
        t = email.utils.parsedate_to_datetime(str(v))
    except (TypeError, ValueError, IndexError):
        return None
    if t is None:
        return None
    ts = pd.Timestamp(t)
    return ts.tz_convert("UTC").tz_localize(None) if ts.tzinfo is not None else ts


def page_release_dates(lines: Iterable[str], max_lines: int = 200) -> list[dict]:
    """Release or update dates printed on a page (lines naming a release or an update and holding one explicit date).
    Only metadata lines are read (callers pass preamble lines, never data lines)."""
    out = []
    for i, ln in enumerate(lines):
        if i >= max_lines:
            break
        if not _PAGE_RELEASE_LINE.search(ln):
            continue
        for rx, ymd in _PAGE_DATE_PATTERNS:
            m = rx.search(ln)
            if m:
                try:
                    d = pd.Timestamp(dt.date(*ymd(m)))
                except ValueError:
                    continue
                out.append({"text": ln.strip()[:200], "date": d})
                break
    return out


def publication_info(headers: dict | None, fetched_at: pd.Timestamp, page_dates: list[dict] | None = None) -> dict:
    """Observed publication timestamps for the MANIFEST notes (director decision 1).

    Records HTTP Last-Modified, Date and ETag as sent, Last-Modified in UTC, and release dates printed on the page.
    published_at_utc is the latest plausible publication timestamp (not after fetched_at + 1 day, not before 1990):
    the later of Last-Modified and a page release date (a page date counts from the end of that day). Later is the
    conservative choice for both of its uses (observed lag; first-seen floor). Implausible values are recorded and
    not used."""
    h = {str(k).lower(): v for k, v in (headers or {}).items()}
    fetched_at = pd.Timestamp(fetched_at)
    note: dict = {}
    for k in ("last-modified", "date", "etag"):
        if h.get(k):
            note[f"http_{k.replace('-', '_')}"] = str(h[k])[:200]
    cands, implausible = [], []
    lm = _http_date(h.get("last-modified"))
    if lm is not None:
        note["http_last_modified_utc"] = lm.isoformat()
        cands.append((lm, "http_last_modified"))
    for p in page_dates or []:
        d = pd.Timestamp(p["date"]).normalize() + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
        note.setdefault("page_release_dates", []).append({"text": p["text"], "date": str(pd.Timestamp(p["date"]).date())})
        cands.append((d, "page_release_date"))
    ok = []
    for t, basis in cands:
        if t > fetched_at + pd.Timedelta(days=1) or t < pd.Timestamp("1990-01-01"):
            implausible.append({"basis": basis, "value": t.isoformat()})
        else:
            ok.append((t, basis))
    if implausible:
        note["publication_timestamps_implausible"] = implausible
    if ok:
        t, basis = max(ok, key=lambda x: x[0])
        note["published_at_utc"] = t.isoformat()
        note["published_at_basis"] = basis
    else:
        note["published_at_utc"] = None
        note["published_at_basis"] = "not shown by the source"
    return note


def published_at(rf: "RawFile") -> pd.Timestamp | None:
    v = (rf.notes or {}).get("published_at_utc")
    return pd.Timestamp(v) if v else None


def urllib_transport(req: urllib.request.Request, timeout: float) -> tuple[int, dict, bytes]:
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return int(r.status), dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        try:
            body = e.read()
        except Exception:
            body = b""
        return int(e.code), dict(e.headers or {}), body


class Fetcher:
    """Rate-limited HTTP client. One instance per ingestion run; the per-host clock is shared across sources."""

    def __init__(self, transport: Transport | None = None, settings: dict | None = None,
                 sleep: Callable[[float], None] = time.sleep, clock: Callable[[], float] = time.monotonic):
        d = dict((settings or load_settings()).get("defaults", {}))
        self.transport = transport or urllib_transport
        self.min_interval = dict(d.get("min_interval_seconds", {"default": 2.0}))
        self.max_retries = int(d.get("max_retries", 5))
        self.backoff_base = float(d.get("backoff_base_seconds", 2.0))
        self.timeout = float(d.get("timeout_seconds", 120))
        self.product = str(d.get("user_agent_product", "distributional-alpha-research-ingestor/0.1"))
        self.sleep, self.clock = sleep, clock
        self._last: dict[str, float] = {}
        self.log: list[dict] = []

    def user_agent(self) -> str:
        contact = os.environ.get("LAB_CONTACT", "").strip()
        ua = f"{self.product} (non-commercial research on public statistics; rate-limited bulk download"
        return ua + (f"; contact: {contact})" if contact else ")")

    def _interval(self, host: str) -> float:
        for dom, v in self.min_interval.items():
            if dom != "default" and (host == dom or host.endswith("." + dom)):
                return float(v)
        return float(self.min_interval.get("default", 2.0))

    def _wait(self, host: str) -> None:
        last = self._last.get(host)
        gap = self._interval(host)
        if last is not None:
            delta = self.clock() - last
            if delta < gap:
                self.sleep(gap - delta)
        self._last[host] = self.clock()

    def request(self, url: str, data: bytes | None = None, headers: dict | None = None) -> bytes:
        return self.request_full(url, data=data, headers=headers).body

    def request_full(self, url: str, data: bytes | None = None, headers: dict | None = None) -> "Response":
        """As request(), returning the body with the response headers (publication timestamps, decision 1)."""
        host = urllib.parse.urlparse(url).hostname or ""
        hdrs = {"User-Agent": self.user_agent(), "Accept-Encoding": "identity"}
        hdrs.update(headers or {})
        for attempt in range(self.max_retries + 1):
            self._wait(host)
            req = urllib.request.Request(url, data=data, headers=hdrs, method="POST" if data is not None else "GET")
            try:
                status, rh, body = self.transport(req, self.timeout)
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
                status, rh, body = None, {}, str(exc).encode()
            self.log.append({"url": url, "status": status, "attempt": attempt})
            if status is not None and 200 <= status < 300:
                return Response(body=body, headers=dict(rh or {}), status=int(status), url=url)
            if status in (401, 403, 404, 410):
                hint = " (BLS asks automated clients for a contact in the User-Agent; set LAB_CONTACT)" \
                    if status == 403 else ""
                raise FetchError(f"{url}: HTTP {status}; not retried{hint}")
            if attempt == self.max_retries:
                raise FetchError(f"{url}: failed after {attempt + 1} attempts (last status {status})")
            ra = {k.lower(): v for k, v in (rh or {}).items()}.get("retry-after")
            try:
                delay = float(ra) if ra is not None else self.backoff_base ** (attempt + 1)
            except ValueError:
                delay = self.backoff_base ** (attempt + 1)
            self.sleep(delay + random.uniform(0, 0.25 * delay))
        raise FetchError(url)  # pragma: no cover


# ---------------------------------------------------------------------------------------------------------------
# raw storage and MANIFEST
# ---------------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class RawFile:
    path: str            # repository-relative
    sha256: str
    bytes: int
    source_url: str
    series_id: str       # catalog series_id (the source)
    fetched_at: pd.Timestamp
    ingestor: str
    notes: dict
    logical: str


def _stamp(ts: pd.Timestamp) -> str:
    return ts.strftime("%Y%m%dT%H%M%S%fZ")


class RawStore:
    def __init__(self, root: Path = ROOT):
        self.root = Path(root)
        self.raw_dir = self.root / "data" / "raw"
        self.manifest_path = self.root / "data" / "MANIFEST.csv"

    # manifest -------------------------------------------------------------------------------------------------
    def _rows(self) -> list[dict]:
        if not self.manifest_path.exists():
            return []
        with open(self.manifest_path, newline="") as f:
            return list(csv.DictReader(f))

    def _append(self, row: dict) -> None:
        self.manifest_path.parent.mkdir(parents=True, exist_ok=True)
        new = not self.manifest_path.exists() or self.manifest_path.stat().st_size == 0
        with open(self.manifest_path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=MANIFEST_COLUMNS)
            if new:
                w.writeheader()
            w.writerow(row)

    def versions(self, source: str, logical: str | None = None) -> list[RawFile]:
        out = []
        # LAB_SKIP_MISSING_RAW=1: in a fresh container the raw files of earlier fetches (gitignored) are absent; their
        # manifest rows stay as provenance but are skipped, so a re-fetch forms a new snapshot (Round 2, Wave R2).
        skip_missing = os.environ.get("LAB_SKIP_MISSING_RAW") == "1"
        for r in self._rows():
            if r.get("series_id") != source:
                continue
            if skip_missing and not (self.root / r["path"]).exists():
                continue
            parts = Path(r["path"]).parts
            lg = parts[3] if len(parts) >= 5 else ""
            if logical is not None and lg != logical:
                continue
            notes = json.loads(r["notes"]) if r.get("notes", "").startswith("{") else {"text": r.get("notes", "")}
            ts = pd.Timestamp(r["fetched_at"])
            if ts.tzinfo is not None:
                ts = ts.tz_convert("UTC").tz_localize(None)
            out.append(RawFile(r["path"], r["sha256"], int(r["bytes"]), r["source_url"], r["series_id"], ts,
                               r["ingestor"], notes, lg))
        return sorted(out, key=lambda x: x.fetched_at)

    def latest(self, source: str, logical: str) -> RawFile | None:
        v = self.versions(source, logical)
        return v[-1] if v else None

    def recent(self, source: str, logical: str, within_hours: float, now: pd.Timestamp | None = None) -> RawFile | None:
        last = self.latest(source, logical)
        if last is None:
            return None
        now = now or utcnow()
        return last if (now - last.fetched_at) <= pd.Timedelta(hours=float(within_hours)) else None

    def save(self, *, source: str, logical: str, filename: str, content: bytes, url: str, ingestor: str,
             notes: dict | None = None, fetched_at: pd.Timestamp | None = None) -> tuple[RawFile, bool]:
        """Store bytes unless identical to the latest version of the same logical file. Returns (file, is_new)."""
        if not re.fullmatch(r"[A-Za-z0-9_.\-]+", logical) or not re.fullmatch(r"[A-Za-z0-9_.\-]+", filename):
            raise IngestionError(f"unsafe raw file name {logical!r}/{filename!r}")
        sha = sha256_bytes(content)
        prev = self.latest(source, logical)
        if prev is not None and prev.sha256 == sha:
            return prev, False
        ts = fetched_at or utcnow()
        rel = Path("data") / "raw" / source / logical / f"{_stamp(ts)}__{filename}"
        path = self.root / rel
        if path.exists():
            raise IngestionError(f"raw files are immutable: {rel} exists")
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".part")
        tmp.write_bytes(content)
        os.replace(tmp, path)
        os.chmod(path, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
        notes = dict(notes or {})
        row = {"path": rel.as_posix(), "sha256": sha, "bytes": len(content), "source_url": url, "series_id": source,
               "fetched_at": ts.strftime("%Y-%m-%dT%H:%M:%S.%fZ"), "ingestor": ingestor,
               "notes": json.dumps(notes, sort_keys=True)}
        self._append(row)
        return RawFile(rel.as_posix(), sha, len(content), url, source, ts, ingestor, notes, logical), True

    def read(self, rf: RawFile, verify: bool = True) -> bytes:
        b = (self.root / rf.path).read_bytes()
        if verify and sha256_bytes(b) != rf.sha256:
            raise IngestionError(f"sha256 mismatch for {rf.path}: raw data changed after storage")
        return b

    def sidecar_dir(self, source: str, store_file: Path | None = None) -> Path:
        """Where a source's derived reports go: data/store/reports/<source>/ for the canonical store; for a rebuild into
        another store file (a reproduction), <that file without suffix>_reports/<source>/ beside it, so the canonical
        store's hashed ingest report is never rewritten by it (audit wave4_live_ingestion finding 10)."""
        if store_file is None or Path(store_file).resolve() == store_path(self.root).resolve():
            return self.root / "data" / "store" / "reports" / source
        sf = Path(store_file)
        return sf.parent / f"{sf.stem}_reports" / source

    def write_sidecar(self, source: str, name: str, payload: dict, store_file: Path | None = None) -> Path:
        """Derived, regenerable reports (resolution candidates, calendar coverage); not raw data, not in MANIFEST."""
        p = self.sidecar_dir(source, store_file) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str))
        return p


# ---------------------------------------------------------------------------------------------------------------
# schema contracts
# ---------------------------------------------------------------------------------------------------------------
def schema_hash(columns: Iterable[str]) -> str:
    return sha256_bytes("\n".join(sorted(str(c).strip() for c in columns)).encode())[:16]


@dataclass(frozen=True)
class SchemaContract:
    """Per-source schema contract: required columns must be present; if the catalog records a schema_hash, the
    observed column set must hash to it exactly (any drift fails)."""
    name: str
    required: tuple[str, ...]

    def check(self, columns: Iterable[str], catalog_hash: str | None = None) -> str:
        cols = [str(c).strip() for c in columns]
        missing = [c for c in self.required if c not in cols]
        if missing:
            raise SchemaDriftError(f"{self.name}: schema drift, missing columns {missing}")
        h = schema_hash(cols)
        if catalog_hash and str(catalog_hash).strip() and str(catalog_hash).strip() != h:
            raise SchemaDriftError(f"{self.name}: schema hash {h} differs from catalog schema_hash {catalog_hash}")
        return h


# ---------------------------------------------------------------------------------------------------------------
# periods and availability
# ---------------------------------------------------------------------------------------------------------------
PERIOD_OFFSET = {"D": pd.DateOffset(days=1), "M": pd.DateOffset(months=1), "Q": pd.DateOffset(months=3),
                 "A": pd.DateOffset(years=1)}


def period_end(obs_date: pd.Timestamp, freq: str) -> pd.Timestamp:
    obs_date = pd.Timestamp(obs_date)
    if freq == "D":
        return obs_date
    return obs_date + PERIOD_OFFSET[freq] - pd.Timedelta(days=1)


def _at_time(d: pd.Timestamp, hhmm: str) -> pd.Timestamp:
    h, m = (int(x) for x in str(hhmm).split(":"))
    return pd.Timestamp(d).normalize() + pd.Timedelta(hours=h, minutes=m)


@dataclass
class Availability:
    """available_at per observation; see the order of rules in src/ingestion/sources.yaml."""
    frequency: str
    release_dates: pd.Series | None = None      # index: period start (obs_date); values: release date
    catalog_max_lag_days: float | None = None
    assumed_max_lag_days: float | None = None
    assumed_basis: str | None = None
    release_time: str = "10:00"
    observed_lag_days: float | None = None       # publication lag observed in a complete response (decision 1)
    observed_basis: str | None = None
    report: dict = field(default_factory=dict)

    def max_observed_lag_days(self) -> float | None:
        if self.release_dates is None or len(self.release_dates) == 0:
            return None
        ends = pd.DatetimeIndex([period_end(p, self.frequency) for p in self.release_dates.index])
        lags = (pd.DatetimeIndex(self.release_dates.values).normalize() - ends).days
        return float(np.max(lags))

    def resolve(self, obs: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
        cat = self.catalog_max_lag_days
        obs_lag = self.max_observed_lag_days()
        if cat is not None and not (isinstance(cat, float) and np.isnan(cat)):
            lag, rule = float(cat), "lag:catalog_max_release_lag_days"
        elif obs_lag is not None:
            lag, rule = obs_lag, "lag:max_observed_release_lag"
        elif self.assumed_max_lag_days is not None:
            lag, rule = float(self.assumed_max_lag_days), "lag:assumed_max_release_lag_days"
        else:
            lag, rule = None, None
        rule_lag = lag
        olag = self.observed_lag_days
        if olag is not None and np.isfinite(float(olag)) and lag is not None and float(olag) > lag:
            # decisions 1 and 10: an observed publication lag later than the rule's lag replaces it (later is
            # conservative); it never stands in for a missing rule lag, since one fetch shows how stale the newest
            # line was then, not the largest lag over history
            lag, rule = float(olag), "lag:observed_publication_lag"
        rel = self.release_dates if self.release_dates is not None else pd.Series(dtype="datetime64[ns]")
        rel_map = {pd.Timestamp(k): pd.Timestamp(v) for k, v in rel.items()}
        avail, rules = [], []
        off = PERIOD_OFFSET[self.frequency]
        for d, pe in zip(pd.to_datetime(obs["obs_date"]), pd.to_datetime(obs["period_end"])):
            r = rel_map.get(pd.Timestamp(d))
            if r is not None:
                avail.append(_at_time(r, self.release_time))
                rules.append("release_calendar")
            elif lag is not None:
                avail.append(_at_time(pe + pd.Timedelta(days=lag) + off, self.release_time))
                rules.append(rule)
            else:
                raise AvailabilityError(
                    f"no release date, catalog max_release_lag_days, release-calendar lag or labelled assumption for "
                    f"obs {pd.Timestamp(d).date()} (an observed publication lag does not substitute); refusing to "
                    f"guess availability")
        self.report = {"rule_for_undated_periods": rule, "lag_days_for_undated_periods": lag,
                       "lag_days_before_observed_publication": rule_lag,
                       "max_observed_release_lag_days": obs_lag, "catalog_max_release_lag_days": cat,
                       "assumed_max_release_lag_days": self.assumed_max_lag_days, "assumed_basis": self.assumed_basis,
                       "observed_publication_lag_days": olag, "observed_publication_basis": self.observed_basis}
        idx = obs.index
        return pd.Series(avail, index=idx, dtype="datetime64[ns]"), pd.Series(rules, index=idx, dtype=object)


# ---------------------------------------------------------------------------------------------------------------
# bitemporal store
# ---------------------------------------------------------------------------------------------------------------
FIRST_SEEN_RULE = "observed_publication:first_seen_after_snapshot"


def build_vintages(versions: list[tuple[pd.Timestamp, str, pd.DataFrame]], availability: Availability,
                   source: str, vintage_mode: str, rtol: float = 1e-9,
                   snapshots: list[dict | None] | None = None) -> pd.DataFrame:
    """Turn successive parsed versions into bitemporal rows.

    versions: [(ingested_at, raw_sha256, obs)] in ingest order; obs has OBS_COLUMNS and optionally `available_at`
    and `available_at_rule` (documented first prints). First appearance of (series_id, obs_date): available_at from
    the explicit column, else availability.resolve() (reconstructed). A later version with a different value adds a
    row with available_at = realtime_start = that version's ingested_at (rule "observed_revision") and closes the
    previous row's realtime_end. Unchanged values add nothing, so re-ingesting identical data is idempotent.

    snapshots (optional, aligned with versions; decision 1): None, or {"observed_from": earliest fetch time of the
    version, "published_at": its observed publication timestamp or None, "covered_from"/"covered_until": the obs_date
    range [from, until) in which the version is complete}. An observation first seen in version k although an earlier
    complete version j covered its date was not published at j's fetch time; if the reconstructed available_at is not
    after that time it is provably too early, and available_at becomes version k's publication timestamp (if later
    than j's fetch) else its ingest time (rule FIRST_SEEN_RULE). Explicit (documented) availability is never changed.

    Time zones (audit R9): observed_from, published_at and ingested_at are UTC (tz-naive), available_at is US/Eastern
    wall-clock (tz-naive). The floor compares the Eastern available_at with UTC fetch times and assigns a UTC time to
    an Eastern column; UTC reads four to five hours later than Eastern for the same instant, so both the comparison and
    the assigned value err four to five hours late, which is the safe direction for look-ahead.
    """
    current: dict[tuple, dict] = {}
    rows: list[dict] = []
    snaps = list(snapshots) if snapshots is not None else [None] * len(versions)
    if len(snaps) != len(versions):
        raise ValueError("snapshots must align with versions")
    seen: list[dict] = []      # earlier complete snapshots: observed_from, covered_from, covered_until
    for (ingested_at, sha, obs), snap in zip(versions, snaps):
        if obs.empty:
            if snap is not None and snap.get("covered_until") is not None:
                seen.append(snap)
            continue
        obs = obs.copy()
        obs["obs_date"] = pd.to_datetime(obs["obs_date"])
        obs["period_end"] = pd.to_datetime(obs["period_end"])
        obs = obs.dropna(subset=["value"])
        if "available_at" in obs.columns:
            explicit = obs["available_at"].notna()
        else:
            explicit = pd.Series(False, index=obs.index)
            obs["available_at"] = pd.NaT
            obs["available_at_rule"] = None
        need = obs.loc[~explicit]
        if len(need):
            a, r = availability.resolve(need)
            obs.loc[need.index, "available_at"] = a
            obs.loc[need.index, "available_at_rule"] = r
        obs["_explicit"] = explicit.to_numpy()
        pub_k = (snap or {}).get("published_at")
        for rec in obs.to_dict("records"):
            k = (rec["series_id"], rec["obs_date"])
            v = float(rec["value"])
            prev = current.get(k)
            if prev is None and seen and not rec["_explicit"]:
                absent = [pd.Timestamp(s["observed_from"]) for s in seen
                          if (s.get("covered_from") is None or rec["obs_date"] >= pd.Timestamp(s["covered_from"]))
                          and rec["obs_date"] < pd.Timestamp(s["covered_until"])]
                if absent and pd.Timestamp(rec["available_at"]) <= max(absent):
                    a_max = max(absent)
                    p = pd.Timestamp(pub_k) if pub_k is not None else None
                    t = p if (p is not None and a_max < p <= pd.Timestamp(ingested_at)) else pd.Timestamp(ingested_at)
                    rec["available_at"], rec["available_at_rule"] = t, FIRST_SEEN_RULE
            if prev is None:
                row = {"series_id": rec["series_id"], "obs_date": rec["obs_date"],
                       "realtime_start": pd.Timestamp(rec["available_at"]), "realtime_end": OPEN_END,
                       "ingested_at": pd.Timestamp(ingested_at), "value": v,
                       "available_at": pd.Timestamp(rec["available_at"]), "source": source,
                       "vintage_mode": vintage_mode, "available_at_rule": rec["available_at_rule"],
                       "source_series_id": rec.get("source_series_id"), "period_end": rec["period_end"],
                       "raw_sha256": sha}
                rows.append(row)
                current[k] = row
            elif not np.isclose(v, prev["value"], rtol=rtol, atol=0.0):
                t = max(pd.Timestamp(ingested_at), prev["available_at"] + pd.Timedelta(microseconds=1))
                prev["realtime_end"] = t
                row = dict(prev)
                row.update({"realtime_start": t, "realtime_end": OPEN_END, "ingested_at": pd.Timestamp(ingested_at),
                            "value": v, "available_at": t, "available_at_rule": "observed_revision",
                            "raw_sha256": sha, "source_series_id": rec.get("source_series_id")})
                rows.append(row)
                current[k] = row
        if snap is not None and snap.get("covered_until") is not None:
            seen.append(snap)
    out = pd.DataFrame(rows, columns=STORE_COLUMNS)
    for c in ("obs_date", "realtime_start", "realtime_end", "ingested_at", "available_at", "period_end"):
        out[c] = pd.to_datetime(out[c])
    out["value"] = out["value"].astype(float)
    return out


def store_path(root: Path = ROOT) -> Path:
    return Path(root) / "data" / "store" / "store.parquet"


_TIME_COLUMNS = ("obs_date", "realtime_start", "realtime_end", "ingested_at", "available_at", "period_end")


def source_rows_sha256(store: pd.DataFrame, source: str) -> str:
    """sha256 of one source's rows in a store (director decision 11): every STORE_COLUMNS field as text (timestamps to
    the microsecond, values by repr), rows sorted, so the hash depends neither on row order nor on other sources' rows
    nor on the parquet encoding. Rebuilding another source leaves it unchanged; any change to this source's rows
    changes it."""
    rows = store.loc[store["source"] == source, STORE_COLUMNS]
    cols = []
    for c in STORE_COLUMNS:
        if c in _TIME_COLUMNS:
            t = pd.to_datetime(rows[c])
            cols.append(["" if pd.isna(x) else x.strftime("%Y-%m-%dT%H:%M:%S.%f") for x in t])
        elif c == "value":
            cols.append([repr(float(x)) for x in rows[c].to_numpy(dtype=float)])
        else:
            cols.append(["" if x is None or (isinstance(x, float) and np.isnan(x)) else str(x) for x in rows[c]])
    lines = sorted("\t".join(r) for r in zip(*cols))
    return sha256_bytes("\n".join(lines).encode())


def store_record(source: str, root: Path = ROOT, path: Path | None = None) -> dict:
    """What an ingest report records about the store file the ingestor just wrote (director decision 11): its path,
    the sha256 of the whole file at that moment (it changes whenever another source is rebuilt into the same file) and
    source_rows_sha256 of this source's rows (stable until this source's rows change; src.run compares this one)."""
    p = Path(path) if path else store_path(root)
    try:
        rel = p.resolve().relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        rel = str(p)
    store = pd.read_parquet(p)
    return {"path": rel, "file_sha256_at_write": sha256_bytes(p.read_bytes()), "source": source,
            "source_rows": int((store["source"] == source).sum()),
            "source_rows_sha256": source_rows_sha256(store, source)}


def read_store(root: Path = ROOT, path: Path | None = None) -> pd.DataFrame:
    p = Path(path) if path else store_path(root)
    if not p.exists():
        return pd.DataFrame(columns=STORE_COLUMNS)
    return pd.read_parquet(p)


def write_source(rows: pd.DataFrame, source: str, root: Path = ROOT, path: Path | None = None) -> pd.DataFrame:
    """Replace one source's rows in the store (atomic write). Holdout rows are dropped and validate_store() runs."""
    rows, n_drop = drop_holdout_rows(rows, "obs_date", root)
    if not rows.empty and (rows["source"] != source).any():
        raise IngestionError("rows of another source passed to write_source")
    validate_store(rows)
    p = Path(path) if path else store_path(root)
    existing = read_store(root, p)
    if len(existing):
        existing = existing[existing["source"] != source]
    frames = [f for f in (existing, rows) if len(f)]
    out = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=STORE_COLUMNS)
    out = out[STORE_COLUMNS].sort_values(["source", "series_id", "obs_date", "available_at"]).reset_index(drop=True)
    for c in ("obs_date", "realtime_start", "realtime_end", "ingested_at", "available_at", "period_end"):
        out[c] = pd.to_datetime(out[c])
    validate_store(out)
    if not holdout_open() and len(out) and (pd.to_datetime(out["obs_date"]) >= holdout_start(root)).any():
        raise guard.IngestionRefused("store would contain holdout observations")
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".parquet.part")
    out.to_parquet(tmp, index=False)
    os.replace(tmp, p)
    return out


# ---------------------------------------------------------------------------------------------------------------
# text helpers
# ---------------------------------------------------------------------------------------------------------------
LineDates = Callable[[list[str]], "list[pd.Timestamp | None]"]
_DATA_LIKE_FIRST = re.compile(r'^\s*"?\s*\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4}')
_NUMERIC_FIELD = re.compile(r'^\s*"?\s*[-+]?(\d+(\.\d*)?|\.\d+)([eE][-+]?\d+)?\s*"?\s*$')


def _decode(content: bytes) -> str:
    return content.decode("utf-8-sig", errors="replace") if content[:3] == b"\xef\xbb\xbf" else content.decode(
        "utf-8", errors="replace")


def _looks_like_data(line: str, sep: str) -> bool:
    """A metadata line must not look like an observation: no leading date token, and not three or more fields of
    which at least two are numeric."""
    if _DATA_LIKE_FIRST.match(line):
        return True
    fields = line.split(sep)
    return len(fields) >= 3 and sum(bool(_NUMERIC_FIELD.match(f)) for f in fields) >= 2


def _first_field(line: str, sep: str) -> str:
    return line.split(sep, 1)[0].strip().strip('"').strip()


def iso_date_field(sep: str = ","):
    """Strict YYYY-MM-DD date in the first field (optionally quoted); anything else raises ValueError."""
    def parse(line: str) -> pd.Timestamp:
        tok = _first_field(line, sep)
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", tok):
            raise ValueError(f"first field {tok[:40]!r} is not YYYY-MM-DD")
        return pd.Timestamp(dt.date.fromisoformat(tok))
    return parse


_PERIOD_CODE = re.compile(r"(M(0[1-9]|1[0-3])|Q0[1-5]|S0[1-3]|A01)")


def period_end_of_code(year: str, period: str) -> pd.Timestamp:
    """Last day of the period a LABSTAT (year, period) pair covers; annual codes (M13, Q05, S03, A01) cover the year.
    Used by line filters so that any period touching the holdout is dropped. Raises ValueError if unrecognised."""
    y, p = str(year).strip(), str(period).strip().upper()
    if not re.fullmatch(r"\d{4}", y) or not _PERIOD_CODE.fullmatch(p):
        raise ValueError(f"year/period {y[:10]!r}/{p[:10]!r} not recognised")
    yr = int(y)
    if p in ("M13", "Q05", "S03", "A01", "S02"):
        return pd.Timestamp(yr, 12, 31)
    if p == "S01":
        return pd.Timestamp(yr, 6, 30)
    if p.startswith("M"):
        return pd.Timestamp(yr, int(p[1:]), 1) + pd.offsets.MonthEnd(0)
    return pd.Timestamp(yr, 3 * int(p[2]), 1) + pd.offsets.MonthEnd(0)


def dated_lines_after_header(is_header: Callable[[str], bool], parse_date: Callable[[str], pd.Timestamp],
                             what: str, sep: str = ",", header_first: bool = False) -> LineDates:
    """Line classifier for holdout_cut_lines. Lines before the header row are metadata and must not look like data;
    the header is not dated; after it every non-blank line is a data line whose date parse_date must recognise,
    otherwise HoldoutFilterError (nothing is stored). header_first: the first non-blank line must be the header."""
    def classify(lines: list[str]) -> list:
        out, seen = [], False
        for i, ln in enumerate(lines):
            if not seen:
                if is_header(ln):
                    seen = True
                elif ln.strip() and (header_first or _looks_like_data(ln, sep)):
                    raise HoldoutFilterError(f"{what}: line {i + 1} comes before the header row and "
                                             f"{'is not the header' if header_first else 'looks like data'}; "
                                             "nothing stored")
                out.append(None)
                continue
            if not ln.strip():
                out.append(None)
                continue
            try:
                out.append(pd.Timestamp(parse_date(ln)))
            except (ValueError, TypeError, IndexError, OverflowError) as exc:
                raise HoldoutFilterError(f"{what}: line {i + 1}: date not recognised ({exc}); holdout filter "
                                         "cannot be verified, nothing stored") from None
        if not seen:
            raise HoldoutFilterError(f"{what}: no header row found; nothing stored")
        return out
    return classify


def holdout_cut_lines(content: bytes, line_dates: LineDates, cut: pd.Timestamp, *, require_drop: bool = False,
                      what: str = "response") -> tuple[bytes, dict]:
    """Drop data lines dated on or after `cut`, failing closed. Returns the bytes to store and a MANIFEST note.

    line_dates(lines) returns one entry per line: None for metadata (preamble, header, blank) or the line's date; it
    raises HoldoutFilterError for a data line whose date it cannot parse. The cut then refuses (HoldoutFilterError,
    before anything is written) if no data line was recognised, if require_drop is set and nothing was dropped (a
    response that must extend into the holdout but showed no holdout line means its dates were not read), or if the
    bytes to be stored, re-read with line_dates, are not exactly the kept data lines, all before the cut. The note
    records the full-response sha256 and byte count, lines dropped and kept, and the last kept date; nothing about
    the dropped lines beyond their count."""
    cut = pd.Timestamp(cut)
    lines = _decode(content).splitlines(keepends=True)
    dates = line_dates([ln.rstrip("\r\n") for ln in lines])
    if len(dates) != len(lines):
        raise HoldoutFilterError(f"{what}: line classifier returned {len(dates)} dates for {len(lines)} lines")
    kept, dropped, n_data, last_kept = [], 0, 0, None
    for ln, d in zip(lines, dates):
        if d is None:
            kept.append(ln)
            continue
        n_data += 1
        if d >= cut:
            dropped += 1
            continue
        kept.append(ln)
        last_kept = d if last_kept is None or d > last_kept else last_kept
    if n_data == 0:
        raise HoldoutFilterError(f"{what}: no dated data line recognised; nothing stored")
    if require_drop and dropped == 0:
        raise HoldoutFilterError(f"{what}: no line dated on or after {cut.date()} although the response must extend "
                                 "past it; the date layout was not read as expected, nothing stored")
    stored = content if dropped == 0 else "".join(kept).encode("utf-8")
    check = [d for d in line_dates([ln.rstrip("\r\n") for ln in _decode(stored).splitlines(keepends=True)])
             if d is not None]
    if len(check) != n_data - dropped or any(d >= cut for d in check):
        raise HoldoutFilterError(f"{what}: re-reading the filtered bytes does not give the kept lines before "
                                 f"{cut.date()}; nothing stored")
    note = {"full_response_sha256": sha256_bytes(content), "full_response_bytes": len(content),
            "holdout_lines_dropped": dropped, "data_lines_kept": n_data - dropped,
            "last_kept_date": str(last_kept.date()) if last_kept is not None else None,
            "stored_is_byte_prefix": content.startswith(stored) if dropped else True,
            "holdout_cut": str(cut.date()), "complete_response": dropped == 0}
    return stored, note


def strip_tags(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s)
    s = (s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&#8212;", "-").replace("&mdash;", "-")
         .replace("&ndash;", "-"))
    return re.sub(r"\s+", " ", s).strip()
