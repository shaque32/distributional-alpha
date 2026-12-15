"""Federal Reserve Board H.15 Selected Interest Rates via the Data Download Program (catalog FRB_H15; used for the
exploratory H.15 par-yield variant of C1 only).

The DDP CSV layout has label rows ("Series Description", "Unit:", "Multiplier:", "Currency:", "Unique Identifier:")
followed by a "Time Period" header row and one row per date; "ND"/"NC" mark missing values. The package URL is set
in sources.yaml (FRB_H15.package_url) with {from} and {to} placeholders (MM/DD/YYYY), so the request itself ends before
the holdout and the response is stored unmodified. Columns are resolved by their Series Description (patterns in
sources.yaml); exactly one column must match each pattern.

Date filter (fails closed, audit wave4_pipeline finding 1): every data row after "Time Period" must carry a
YYYY-MM-DD (daily) or YYYY-MM (monthly) date; a row whose date cannot be parsed stops ingestion before anything is
stored (common.HoldoutFilterError), so the holdout check on the parsed dates covers every row of the stored bytes.
The response must also end on or before the requested {to} date.

Publication timestamps (director decision 1): HTTP Last-Modified, Date and ETag are recorded in the MANIFEST note. An
observed publication lag (published_at - newest date) is used only where the response is complete to the present
(requested {to} on or after the fetch date, which cannot happen while the holdout is sealed).
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from src.ingestion import common as C

CATALOG_ID = "FRB_H15"


def _ddp_dates(col: pd.Series) -> pd.Series:
    """Strict DDP dates: YYYY-MM-DD, or YYYY-MM (first of month). Any other value raises HoldoutFilterError."""
    raw = col.astype(str).str.strip()
    day = raw.str.fullmatch(r"\d{4}-\d{2}-\d{2}")
    mon = raw.str.fullmatch(r"\d{4}-\d{2}")
    out = pd.Series(pd.NaT, index=col.index, dtype="datetime64[ns]")
    if day.any():
        out[day] = pd.to_datetime(raw[day], format="%Y-%m-%d", errors="coerce")
    if mon.any():
        out[mon] = pd.to_datetime(raw[mon], format="%Y-%m", errors="coerce")
    bad = out.isna()
    if bad.any():
        first = raw[bad].iloc[0][:40]
        raise C.HoldoutFilterError(f"{CATALOG_ID}: {int(bad.sum())} data row(s) with an unrecognised date "
                                   f"(first: {first!r}); nothing stored")
    return out


def parse_ddp_csv(content: bytes) -> tuple[pd.DataFrame, dict[str, str], dict[str, str]]:
    """Return (data with a Date column and one column per series identifier, id -> description, id -> unit)."""
    rows = list(csv.reader(io.StringIO(content.decode("utf-8-sig", errors="replace"))))
    lab = {r[0].strip().rstrip(":").lower(): r for r in rows if r}
    hdr_i = next((i for i, r in enumerate(rows) if r and r[0].strip().lower() == "time period"), None)
    if hdr_i is None or "series description" not in lab:
        raise C.SchemaDriftError(f"{CATALOG_ID}: DDP CSV without 'Series Description' or 'Time Period' rows")
    ids = [c.strip() for c in rows[hdr_i][1:]]
    desc = dict(zip(ids, [c.strip() for c in lab["series description"][1:]]))
    unit = dict(zip(ids, [c.strip() for c in lab.get("unit", [""] * (len(ids) + 1))[1:]]))
    data = pd.DataFrame([r for r in rows[hdr_i + 1:] if r and "".join(r).strip()], columns=None)
    if data.empty:
        data = pd.DataFrame(columns=["Date"] + ids)
    data = data.iloc[:, : len(ids) + 1]
    data.columns = ["Date"] + ids
    data["Date"] = _ddp_dates(data["Date"])
    for c in ids:
        data[c] = pd.to_numeric(data[c].replace({"ND": None, "NC": None, "NA": None}), errors="coerce")
    return data, desc, unit


@dataclass
class H15Ingestor:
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
        self.name = f"src.ingestion.frb_h15:{self.catalog_id}"

    def fetch(self, end_date: dt.date | None = None, start: dt.date = dt.date(1962, 1, 1)) -> list[C.RawFile]:
        entry, end = C.begin(self.catalog_id, end_date, self.catalog_path, self.root)
        tmpl = self.s.get("package_url")
        if not tmpl or "{from}" not in tmpl or "{to}" not in tmpl:
            raise C.IngestionError(f"{self.catalog_id}: set package_url with {{from}} and {{to}} in sources.yaml")
        within = float(self.s["defaults"].get("resume_within_hours", 20))
        rec = self.raw.recent(self.catalog_id, "ddp_package", within, self.now)
        if rec is not None:
            return [rec]
        if self.fetcher is None:
            raise C.FetchError(f"{self.catalog_id}: offline and nothing stored")
        url = tmpl.replace("{from}", start.strftime("%m/%d/%Y")).replace("{to}", end.strftime("%m/%d/%Y"))
        resp = self.fetcher.request_full(url)
        fetched_at = self.now or C.utcnow()
        content = resp.body
        data, _, _ = parse_ddp_csv(content)            # fails closed on any data row without a parseable date
        if data.empty:
            raise C.HoldoutFilterError(f"{self.catalog_id}: no dated data row in the response; not stored")
        if not C.holdout_open() and data["Date"].max() >= C.holdout_start(self.root):
            raise C.guard.IngestionRefused(f"{self.catalog_id}: response extends into the holdout; not stored")
        if data["Date"].max() > pd.Timestamp(end):
            raise C.HoldoutFilterError(f"{self.catalog_id}: response extends past the requested end {end}; not stored")
        note = {"from": str(start), "to": str(end),
                "complete_response": bool(pd.Timestamp(end) >= pd.Timestamp(fetched_at).normalize()
                                          - pd.Timedelta(days=1))}
        note.update(C.publication_info(resp.headers, fetched_at))
        rf, _ = self.raw.save(source=self.catalog_id, logical="ddp_package", filename="h15.csv", content=content,
                              url=url, ingestor=self.name, notes=note, fetched_at=fetched_at)
        return [rf]

    def resolve(self, desc: dict[str, str]) -> dict[str, str]:
        out, bad = {}, {}
        for name, rx in (self.s.get("series") or {}).items():
            hits = [i for i, d in desc.items() if re.search(rx, d)]
            if len(hits) == 1:
                out[name] = hits[0]
            else:
                bad[name] = [{"id": i, "description": desc[i]} for i in hits] or "no match"
        if bad:
            self.raw.write_sidecar(self.catalog_id, "resolution_candidates.json", bad)
            raise C.ResolutionError(f"{self.catalog_id}: column resolution failed for {sorted(bad)}")
        return out

    def build_rows(self, entry: dict) -> pd.DataFrame:
        versions, snaps, lags = [], [], []
        for rf in self.raw.versions(self.catalog_id, "ddp_package"):
            data, desc, unit = parse_ddp_csv(self.raw.read(rf))
            pub = C.published_at(rf)
            if pub is not None and rf.notes.get("complete_response") and len(data):
                lags.append(float(math.ceil((pub - data["Date"].max()) / pd.Timedelta(days=1))))
            to = rf.notes.get("to")
            frm = rf.notes.get("from")
            snaps.append({"observed_from": rf.fetched_at, "published_at": pub,
                          "covered_from": pd.Timestamp(frm) if frm else None,
                          "covered_until": (pd.Timestamp(to) + pd.Timedelta(days=1)) if to else None})
            res = self.resolve(desc)
            self.report["resolved_series"] = {k: {"id": v, "description": desc[v], "unit": unit.get(v)}
                                              for k, v in res.items()}
            frames = []
            for name, col in res.items():
                d = data[["Date", col]].dropna()
                frames.append(pd.DataFrame({"series_id": name, "obs_date": d["Date"], "period_end": d["Date"],
                                            "value": d[col].astype(float), "source_series_id": col}))
            obs = pd.concat(frames, ignore_index=True)
            obs, _ = C.drop_holdout_rows(obs, "obs_date", self.root)
            versions.append((rf.fetched_at, rf.sha256, obs))
        if not versions:
            raise C.FetchError(f"{self.catalog_id}: no stored file")
        olag = max(lags) if lags else None
        avail = C.Availability(frequency="D", catalog_max_lag_days=entry.get("max_release_lag_days"),
                               assumed_max_lag_days=self.s.get("assumed_max_release_lag_days"),
                               assumed_basis=self.s.get("assumed_basis"),
                               release_time=self.s.get("release_time_et", "00:00"),
                               observed_lag_days=olag,
                               observed_basis=("max over complete stored responses of published_at - newest date"
                                               if olag is not None else None))
        rows = C.build_vintages(versions, avail, self.catalog_id, "snapshot+reconstructed", snapshots=snaps)
        self.report.update({"availability": avail.report, "rows": int(len(rows)),
                            "publication": {"observed_lag_days": olag,
                                            "status": "observed lag used where later than the lag rule"
                                            if olag is not None else "no complete-to-present response stored"}})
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


def ingestor(**kw) -> H15Ingestor:
    return H15Ingestor(**kw)
