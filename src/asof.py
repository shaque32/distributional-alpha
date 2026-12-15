"""Point-in-time access to the bitemporal store (spec section 6).

The store is one long table keyed (series_id, obs_date, realtime_start, realtime_end, ingested_at), plus
available_at: the earliest timestamp at which that vintage of the observation was observable by us. Features
may only be built through as_of(), which returns, for each obs_date, the latest vintage available strictly at
or before decision_ts.
"""
from __future__ import annotations

import pandas as pd

KEY = ["series_id", "obs_date", "realtime_start", "realtime_end", "ingested_at"]
REQUIRED = KEY + ["value", "available_at"]


class LeakageError(AssertionError):
    pass


def validate_store(df: pd.DataFrame) -> None:
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"store is missing columns: {missing}")
    if df.duplicated(KEY).any():
        raise ValueError("duplicate bitemporal keys in store")
    if (df["available_at"] < df["realtime_start"]).any():
        raise LeakageError("available_at earlier than realtime_start")


def as_of(store: pd.DataFrame, series_id: str, decision_ts: pd.Timestamp) -> pd.Series:
    """Return the series as it was knowable at decision_ts, indexed by obs_date."""
    decision_ts = pd.Timestamp(decision_ts)
    s = store[(store["series_id"] == series_id) & (store["available_at"] <= decision_ts)]
    if s.empty:
        return pd.Series(dtype="float64", name=series_id)
    s = s.sort_values(["obs_date", "available_at"]).groupby("obs_date").tail(1)
    out = s.set_index("obs_date")["value"].rename(series_id)
    assert_no_lookahead(s, decision_ts)
    return out


def assert_no_lookahead(rows: pd.DataFrame, decision_ts: pd.Timestamp) -> None:
    if (rows["available_at"] > pd.Timestamp(decision_ts)).any():
        raise LeakageError("feature uses a value not yet available at decision_ts")


def assert_embargo(train_end: pd.Timestamp, test_start: pd.Timestamp, horizon_months: int, embargo_days: int = 0) -> None:
    """Train end plus horizon plus embargo must precede test start."""
    limit = pd.Timestamp(train_end) + pd.DateOffset(months=horizon_months) + pd.Timedelta(days=embargo_days)
    if limit >= pd.Timestamp(test_start):
        raise LeakageError(f"train_end + horizon + embargo ({limit.date()}) is not before test_start ({pd.Timestamp(test_start).date()})")
