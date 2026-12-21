"""Survey derivations (spec 2) and strict as-of join (spec 3)."""
from __future__ import annotations
from bisect import bisect_left
import pandas as pd


def derive_survey(survey: pd.DataFrame) -> pd.DataFrame:
    """Add D = L-H and deltas vs the immediately preceding monthly release (by ref_month).
    If the preceding ref_month row is absent, deltas are NaN (no bridging)."""
    s = survey.copy()
    s["release_date"] = [pd.Timestamp(x).date() for x in s["release_date"]]
    s["ref_period"] = pd.PeriodIndex(s["ref_month"].astype(str), freq="M")
    if s["ref_period"].duplicated().any():
        raise ValueError("duplicate ref_month in survey.csv")
    for c in ("U", "L", "H"):
        s[c] = pd.to_numeric(s[c], errors="coerce")
    s["D"] = s["L"] - s["H"]
    s = s.sort_values("ref_period").reset_index(drop=True)
    byp = s.set_index("ref_period")[["U", "L", "H", "D"]]
    prev = byp.reindex(s["ref_period"] - 1)
    prev.index = s.index
    s["dU"] = s["U"] - prev["U"]
    s["dL"] = s["L"] - prev["L"]
    s["dH"] = s["H"] - prev["H"]
    s["dD"] = s["D"] - prev["D"]
    s["release_month"] = [d.strftime("%Y-%m") for d in s["release_date"]]
    return s.sort_values("release_date").reset_index(drop=True)


def asof_release_index(release_dates_sorted, event_date):
    """Index of the latest release with release_date STRICTLY before event_date, or None.
    A same-day release is not eligible (time of day unknown)."""
    i = bisect_left(release_dates_sorted, event_date) - 1
    return i if i >= 0 else None
