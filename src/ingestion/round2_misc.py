"""Round 2 non-BLS sources (spec v4 Wave R2; terms in research/data_licensing/ROUND2_SOURCES.md).

CENSUS_HVS_RENTAL_VACANCY: Census CPS/HVS historical Table 1, national rental vacancy rate, quarterly from 1956.
  The workbook carries holdout-period rows, so the raw response is parsed in memory and only rows dated before the
  holdout are stored (as a CSV raw record whose notes carry the full-response sha256), as Round 1 did for flat files.
  Availability: Census publishes about 27 to 33 days after quarter end and does not revise the "as published" tables
  (FAQ); with no machine-readable release archive the conservative rule is quarter end + 45 days at 10:00 ET.
"""
from __future__ import annotations

import io
import json
import re

import numpy as np
import pandas as pd

from src.ingestion import common as C

HVS_URL = "https://www.census.gov/housing/hvs/data/histtab1.xlsx"
HVS_ID = "CENSUS_HVS_RENTAL_VACANCY"
HVS_LAG_DAYS = 45


def parse_hvs(content: bytes) -> pd.DataFrame:
    x = pd.read_excel(io.BytesIO(content), header=None)
    rows, year, seen = [], None, {}
    for _, r in x.iterrows():
        a = str(r[0]).strip()
        m = re.match(r"^(\d{4})", a)
        if m and (pd.isna(r[1]) or str(r[1]).strip() == ""):
            year = int(m.group(1))
            seen[year] = seen.get(year, 0) + 1
            continue
        q = re.match(r"^([1-4])(st|nd|rd|th)", a)
        if q and year is not None and pd.notna(r[1]):
            try:
                v = float(r[1])
            except ValueError:
                continue
            rows.append({"year": year, "quarter": int(q.group(1)), "block": seen[year], "value": v})
    df = pd.DataFrame(rows)
    # a year printed twice is a methodology break (Census re-weighting); keep the last block, which is the series
    # as continued, and record the break
    last = df.groupby("year")["block"].transform("max")
    df = df[df.block == last].copy()
    df["obs_date"] = pd.to_datetime(dict(year=df.year, month=3 * (df.quarter - 1) + 1, day=1))
    return df


class CensusHvsIngestor:
    def __init__(self, fetcher=None, root=C.ROOT, **_):
        self.fetcher, self.root = fetcher, root
        self.raw = C.RawStore(root)
        self.report: dict = {}

    def fetch(self, end=None):
        C.begin(HVS_ID, end)
        resp = self.fetcher.request_full(HVS_URL)
        df = parse_hvs(resp.body)
        breaks = sorted(int(y) for y, n in df.groupby("year").size().items() if n > 4)
        keep, n_drop = C.drop_holdout_rows(df.rename(columns={}), "obs_date", self.root)
        csv = keep[["obs_date", "value"]].to_csv(index=False).encode()
        rf, _ = self.raw.save(source=HVS_ID, logical="table1_preholdout", filename="hvs_table1.csv", content=csv,
                              url=HVS_URL, ingestor="src.ingestion.round2_misc:CensusHvsIngestor",
                              notes={"full_response_sha256": C.sha256_bytes(resp.body), "holdout_rows_dropped": int(n_drop),
                                     "parsed_from": "xlsx Table 1, column 'United States'"})
        self.report = {"raw": rf.path, "rows": int(len(keep)), "holdout_rows_dropped": int(n_drop)}
        return [rf]

    def rebuild(self, store_file=None):
        rf = self.raw.latest(HVS_ID, "table1_preholdout")
        df = pd.read_csv(io.BytesIO(self.raw.read(rf)), parse_dates=["obs_date"])
        pe = df.obs_date + pd.offsets.QuarterEnd(0)
        avail = (pe + pd.Timedelta(days=HVS_LAG_DAYS)).dt.normalize() + pd.Timedelta(hours=10)
        rows = pd.DataFrame({"series_id": "HVS_RENTAL_VACANCY_US", "obs_date": df.obs_date, "realtime_start": avail,
                             "realtime_end": pd.Timestamp("9999-12-31"), "ingested_at": C.utcnow(),
                             "value": df.value.astype(float), "available_at": avail, "source": HVS_ID,
                             "vintage_mode": "as_published_not_revised", "available_at_rule": f"lag:{HVS_LAG_DAYS}d",
                             "source_series_id": "HVS Table 1 United States", "period_end": pe, "raw_sha256": rf.sha256})
        return C.write_source(rows, HVS_ID, self.root, store_file)

    def ingest(self, end=None):
        self.fetch(end)
        return self.rebuild()


def hvs_ingestor(**kw):
    return CensusHvsIngestor(**kw)
