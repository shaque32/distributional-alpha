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
"""
from __future__ import annotations

import datetime as dt
import io
import re
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from src.ingestion import common as C

CATALOG_ID = "FRB_GSW_NOMINAL_CURVE"
_DATE_LINE = re.compile(r'^\s*"?(\d{4}-\d{2}-\d{2})"?\s*,')


def _line_date(line: str):
    m = _DATE_LINE.match(line)
    return pd.Timestamp(m.group(1)) if m else None


def parse_csv(content: bytes, columns: list[str], catalog_hash: str | None = None) -> tuple[pd.DataFrame, str]:
    text = content.decode("utf-8-sig", errors="replace")
    lines = text.splitlines()
    hdr = next((i for i, ln in enumerate(lines) if re.match(r'^\s*"?Date"?\s*,', ln)), None)
    if hdr is None:
        raise C.SchemaDriftError(f"{CATALOG_ID}: no header row starting with 'Date'")
    df = pd.read_csv(io.StringIO("\n".join(lines[hdr:])), na_values=["NA", "NaN", "", "ND", "-999.99"])
    df.columns = [str(c).strip() for c in df.columns]
    h = C.SchemaContract(CATALOG_ID, tuple(["Date"] + list(columns))).check(df.columns, catalog_hash)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Date"])
    return df, h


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
        content = self.fetcher.request(url)
        cut = pd.Timestamp(end) + pd.Timedelta(days=1)       # keep lines dated up to end_date
        if not C.holdout_open():
            cut = min(cut, C.holdout_start(self.root))
        stored, note = C.holdout_cut_lines(content, _line_date, cut)
        parse_csv(stored, self.columns(), entry.get("schema_hash"))   # schema contract before storing
        rf, _ = self.raw.save(source=self.catalog_id, logical="feds200628", filename="feds200628.csv",
                              content=stored, url=url, ingestor=self.name, notes=note, fetched_at=self.now)
        return [rf]

    def build_rows(self, entry: dict) -> pd.DataFrame:
        versions = []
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
        if not versions:
            raise C.FetchError(f"{self.catalog_id}: no stored file")
        avail = C.Availability(frequency="D", release_dates=None,
                               catalog_max_lag_days=entry.get("max_release_lag_days"),
                               assumed_max_lag_days=self.s.get("assumed_max_release_lag_days"),
                               assumed_basis=self.s.get("assumed_basis"),
                               release_time=self.s.get("release_time_et", "00:00"))
        rows = C.build_vintages(versions, avail, self.catalog_id, "snapshot+reconstructed")
        self.report.update({"availability": avail.report, "rows": int(len(rows)),
                            "rules": rows["available_at_rule"].value_counts().to_dict(),
                            "first_obs": str(rows["obs_date"].min().date()) if len(rows) else None,
                            "last_obs": str(rows["obs_date"].max().date()) if len(rows) else None})
        return rows

    def rebuild(self, store_file: Path | None = None) -> pd.DataFrame:
        entry, _ = C.begin(self.catalog_id, None, self.catalog_path, self.root)
        rows = self.build_rows(entry)
        C.write_source(rows, self.catalog_id, self.root, store_file)
        self.raw.write_sidecar(self.catalog_id, "ingest_report.json", self.report)
        return rows

    def ingest(self, end_date: dt.date | None = None) -> pd.DataFrame:
        self.fetch(end_date)
        return self.rebuild()


def ingestor(**kw) -> GswIngestor:
    return GswIngestor(**kw)
