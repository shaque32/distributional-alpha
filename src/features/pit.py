"""Point-in-time reader: every feature value goes through src.asof.as_of (spec section 6).

PointInTime groups the store by series once; series(sid, ts) calls as_of on that series' rows (optionally restricted
to obs dates in a window first, which does not change what as_of returns inside the window). final(sid) returns the
latest vintage of every observation and is used only for targets (outcomes), never for features.
"""
from __future__ import annotations

import pandas as pd

from src.asof import as_of, validate_store
from src.ingestion.common import STORE_COLUMNS


class PointInTime:
    def __init__(self, store: pd.DataFrame):
        validate_store(store)
        self.store = store
        self._by = {sid: g.sort_values(["obs_date", "available_at"]) for sid, g in store.groupby("series_id")}
        self._empty = pd.DataFrame(columns=STORE_COLUMNS)
        self.vintage_ts = pd.Timestamp(store["available_at"].max()) if len(store) else pd.Timestamp.min

    def has(self, sid: str) -> bool:
        return sid in self._by

    def rows(self, sid: str) -> pd.DataFrame:
        return self._by.get(sid, self._empty)

    def series(self, sid: str, ts: pd.Timestamp, obs_from: pd.Timestamp | None = None) -> pd.Series:
        sub = self._by.get(sid, self._empty)
        if obs_from is not None and len(sub):
            sub = sub[sub["obs_date"] >= pd.Timestamp(obs_from)]
        s = as_of(sub, sid, pd.Timestamp(ts))
        s.index = pd.DatetimeIndex(s.index)
        return s.sort_index()

    def rules(self, sid: str, ts: pd.Timestamp, obs_dates) -> list[str]:
        """available_at_rule of the vintages that as_of(sid, ts) returns for obs_dates (for reporting)."""
        sub = self._by.get(sid, self._empty)
        sub = sub[(sub["available_at"] <= pd.Timestamp(ts)) & sub["obs_date"].isin(list(obs_dates))]
        sub = sub.sort_values(["obs_date", "available_at"]).groupby("obs_date").tail(1)
        return list(sub["available_at_rule"])

    def final(self, sid: str) -> pd.Series:
        """Latest vintage of every observation (targets only)."""
        return self.series(sid, self.vintage_ts)
