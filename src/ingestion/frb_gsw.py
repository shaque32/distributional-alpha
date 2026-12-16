"""Federal Reserve Board nominal zero-coupon curve, feds200628.csv (Gurkaynak, Sack and Wright; catalog
FRB_GSW_NOMINAL_CURVE). Confirmatory target of C1 and C2 and the curve baseline terms.

The CSV has a free-text preamble followed by a header row starting with "Date". The ingestor stores the response with
every data line dated on or after the holdout start removed before anything touches disk (the file can only be
downloaded whole); the MANIFEST notes record the full-response sha256, the number of lines removed and whether the
stored bytes are a byte prefix of the response. Parsed columns: the Svensson parameters (BETA0-3, TAU1, TAU2) and the
zero-coupon yields SVENY01..SVENY10 (continuously compounded, percent), stored as series GSW_<column>.

Vintages: the Board re-fits and replaces the file without an archive (catalog known_issues), so this is snapshot mode
from our first ingest; history before it is reconstructed with available_at = obs date + max release lag + one day
(catalog value if set, else the labelled assumption in sources.yaml). Values that change between our snapshots become
new vintages at the later ingest time.

Holdout cut (audit wave4_pipeline finding 1): the cut fails closed. Lines before the "Date" header are metadata and
must not look like data; after it every non-blank line must start with a YYYY-MM-DD date, otherwise nothing is stored
(common.HoldoutFilterError). While the holdout is sealed at least one line must be dropped (the live file runs to the
present, so a cut that drops nothing means the dates were not read), and the stored bytes are re-read to confirm that
every kept date is before the cut. parse_csv() refuses any data row without a YYYY-MM-DD date.

Publication timestamps (director decision 1): the MANIFEST note of each stored file records HTTP Last-Modified, Date
and ETag and any release or update date printed in the preamble (common.publication_info). They change available_at
only where later than the lag rule: (a) an observed publication lag = published_at - newest date in the file, taken
only from a stored file that is the complete response (no line dropped), so never from holdout lines and never while
the holdout is sealed; (b) the first-seen floor of common.build_vintages across snapshots (coverage: every date
before the cut).
"""
from __future__ import annotations

import datetime as dt
import io
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from src.ingestion import common as C

CATALOG_ID = "FRB_GSW_NOMINAL_CURVE"
_HEADER = re.compile(r'^\s*"?Date"?\s*,')


def _is_header(line: str) -> bool:
    return bool(_HEADER.match(line))


# Line classifier of the holdout cut: metadata before the "Date" header, then one YYYY-MM-DD date per data line.
line_dates = C.dated_lines_after_header(_is_header, C.iso_date_field(","), CATALOG_ID, sep=",")


def preamble(content: bytes) -> list[str]:
    lines = C._decode(content).splitlines()
    hdr = next((i for i, ln in enumerate(lines) if _is_header(ln)), len(lines))
    return lines[:hdr]


def parse_csv(content: bytes, columns: list[str], catalog_hash: str | None = None) -> tuple[pd.DataFrame, str]:
    """Data rows after the "Date" header; every data row must carry a YYYY-MM-DD date (HoldoutFilterError
    otherwise: a row whose date cannot be read is never silently dropped)."""
    text = content.decode("utf-8-sig", errors="replace")
    lines = text.splitlines()
    hdr = next((i for i, ln in enumerate(lines) if _is_header(ln)), None)
    if hdr is None:
        raise C.SchemaDriftError(f"{CATALOG_ID}: no header row starting with 'Date'")
    df = pd.read_csv(io.StringIO("\n".join(lines[hdr:])), na_values=["NA", "NaN", "", "ND", "-999.99"])
    df.columns = [str(c).strip() for c in df.columns]
    h = C.SchemaContract(CATALOG_ID, tuple(["Date"] + list(columns))).check(df.columns, catalog_hash)
    raw = df["Date"].astype(str).str.strip().str.strip('"')
    dates = pd.to_datetime(raw, format="%Y-%m-%d", errors="coerce")
    bad = dates.isna() | ~raw.str.fullmatch(r"\d{4}-\d{2}-\d{2}")
    if bad.any():
        raise C.HoldoutFilterError(f"{CATALOG_ID}: {int(bad.sum())} data row(s) without a YYYY-MM-DD date")
    df["Date"] = dates
    return df, h


def observed_lag_days(rf: C.RawFile, df: pd.DataFrame) -> float | None:
    """Publication lag observed in one stored file: published_at - newest date, in whole days rounded up. Only for a
    file that is the complete response (nothing dropped by the holdout cut); None otherwise."""
    pub = C.published_at(rf)
    if pub is None or not rf.notes.get("complete_response", False) or df.empty:
        return None
    return float(math.ceil((pub - pd.Timestamp(df["Date"].max())) / pd.Timedelta(days=1)))


@dataclass
class GswIngestor:
    root: Path = C.ROOT
    fetcher: C.Fetcher | None = None
    catalog_path: Path | None = None
    overrides: dict | None = None
    settings_path: Path | None = None
    now: pd.Timestamp | None = None
    report: dict = field(default_factory=dict)
    catalog_id: str = CATALOG_ID

    def __post_init__(self):
        self.s = C.source_settings(self.catalog_id, self.overrides, self.settings_path)
        self.raw = C.RawStore(self.root)
        self.name = f"src.ingestion.frb_gsw:{self.catalog_id}"

    def columns(self) -> list[str]:
        return list(self.s["columns_params"]) + list(self.s["columns_yields"])

    def fetch(self, end_date: dt.date | None = None) -> list[C.RawFile]:
        entry, end = C.begin(self.catalog_id, end_date, self.catalog_path, self.root)
        within = float(self.s["defaults"].get("resume_within_hours", 20))
        rec = self.raw.recent(self.catalog_id, "feds200628", within, self.now)
        if rec is not None:
            return [rec]
        if self.fetcher is None:
            raise C.FetchError(f"{self.catalog_id}: offline and nothing stored")
        url = self.s.get("url") or entry["url"]
        resp = self.fetcher.request_full(url)
        fetched_at = self.now or C.utcnow()
        content = resp.body
        cut = pd.Timestamp(end) + pd.Timedelta(days=1)       # keep lines dated up to end_date
        sealed = not C.holdout_open()
        if sealed:
            cut = min(cut, C.holdout_start(self.root))
        # fail closed: every data line dated, at least one holdout line dropped while sealed, stored bytes re-read
        stored, note = C.holdout_cut_lines(content, line_dates, cut, require_drop=sealed, what=self.catalog_id)
        df, _ = parse_csv(stored, self.columns(), entry.get("schema_hash"))   # schema contract before storing
        if len(df) and df["Date"].max() >= cut:
            raise C.HoldoutFilterError(f"{self.catalog_id}: parsed dates reach the cut {cut.date()}; nothing stored")
        note.update(C.publication_info(resp.headers, fetched_at, C.page_release_dates(preamble(stored))))
        rf, _ = self.raw.save(source=self.catalog_id, logical="feds200628", filename="feds200628.csv",
                              content=stored, url=url, ingestor=self.name, notes=note, fetched_at=fetched_at)
        return [rf]

    def build_rows(self, entry: dict) -> pd.DataFrame:
        versions, snaps, lags, pubs = [], [], [], []
        for rf in self.raw.versions(self.catalog_id, "feds200628"):
            df, h = parse_csv(self.raw.read(rf), self.columns(), entry.get("schema_hash"))
            self.report["schema_hash"] = h
            long = df.melt(id_vars=["Date"], value_vars=self.columns(), var_name="col", value_name="value")
            long = long.dropna(subset=["value"])
            obs = pd.DataFrame({"series_id": "GSW_" + long["col"], "obs_date": long["Date"],
                                "period_end": long["Date"], "value": long["value"].astype(float),
                                "source_series_id": "feds200628:" + long["col"]})
            obs, n = C.drop_holdout_rows(obs, "obs_date", self.root)
            versions.append((rf.fetched_at, rf.sha256, obs))
            cut = rf.notes.get("holdout_cut")
            snaps.append({"observed_from": rf.fetched_at, "published_at": C.published_at(rf), "covered_from": None,
                          "covered_until": pd.Timestamp(cut) if cut else None})
            lag = observed_lag_days(rf, df)
            if lag is not None:
                lags.append(lag)
            pubs.append({"raw": rf.path, "published_at_utc": rf.notes.get("published_at_utc"),
                         "basis": rf.notes.get("published_at_basis"),
                         "complete_response": bool(rf.notes.get("complete_response", False)),
                         "observed_lag_days": lag})
        if not versions:
            raise C.FetchError(f"{self.catalog_id}: no stored file")
        olag = max(lags) if lags else None
        avail = C.Availability(frequency="D", release_dates=None,
                               catalog_max_lag_days=entry.get("max_release_lag_days"),
                               assumed_max_lag_days=self.s.get("assumed_max_release_lag_days"),
                               assumed_basis=self.s.get("assumed_basis"),
                               release_time=self.s.get("release_time_et", "00:00"),
                               observed_lag_days=olag,
                               observed_basis=("max over complete stored responses of published_at - newest date"
                                               if olag is not None else None))
        rows = C.build_vintages(versions, avail, self.catalog_id, "snapshot+reconstructed", snapshots=snaps)
        self.report["publication"] = {
            "files": pubs, "observed_lag_days": olag,
            "status": ("observed lag used where later than the lag rule" if olag is not None else
                       "no observed lag: every stored file was cut at the holdout (its newest lines are holdout "
                       "lines and are not read) or the source showed no publication timestamp")}
        self.report.update({"availability": avail.report, "rows": int(len(rows)),
                            "rules": rows["available_at_rule"].value_counts().to_dict(),
                            "first_obs": str(rows["obs_date"].min().date()) if len(rows) else None,
                            "last_obs": str(rows["obs_date"].max().date()) if len(rows) else None})
        return rows

    def rebuild(self, store_file: Path | None = None) -> pd.DataFrame:
        entry, _ = C.begin(self.catalog_id, None, self.catalog_path, self.root)
        rows = self.build_rows(entry)
        C.write_source(rows, self.catalog_id, self.root, store_file)
        self.raw.write_sidecar(self.catalog_id, "ingest_report.json", self.report, store_file=store_file)
        return rows

    def ingest(self, end_date: dt.date | None = None) -> pd.DataFrame:
        self.fetch(end_date)
        return self.rebuild()


def ingestor(**kw) -> GswIngestor:
    return GswIngestor(**kw)
