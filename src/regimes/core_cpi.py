"""Ex-ante regimes from registered variables (spec section 7: regimes are defined ex ante from a registered variable).

C(t) (frozen card C1) = 1 if the latest published 12-month NSA core CPI-U change before t exceeds the threshold
(3.0 percent in the card), else 0; NaN when core inflation is not observable at t. K(t) in card C2 is the same rule.
The published change is the one-decimal figure BLS prints (director decision 7), formed by published_pct_change() in
decimal arithmetic (decision 9). Subperiods (card C1 threshold) and policy cycles (governance/policy_cycles.yaml) are
date labels only.
"""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import numpy as np
import pandas as pd


def published_pct_change(new_level, old_level, places: int = 1) -> float:
    """Percent change from old_level to new_level as BLS publishes it (director decisions 7 and 9): computed in decimal
    arithmetic from Decimal(repr(level)) of each published index level, then rounded half up (ROUND_HALF_UP, a tie
    goes away from zero) to `places` decimals. No binary floating point enters the change or the rounding, so an exact
    tie such as 3.05 rounds to 3.1. NaN if a level is missing or the base level is not positive."""
    a, b = float(new_level), float(old_level)
    if not (np.isfinite(a) and np.isfinite(b)) or b <= 0:
        return float("nan")
    change = (Decimal(repr(a)) / Decimal(repr(b)) - 1) * 100
    return float(change.quantize(Decimal(1).scaleb(-int(places)), rounding=ROUND_HALF_UP))


def regime_c(core_g12, threshold: float) -> np.ndarray:
    x = np.asarray(core_g12, dtype=float)
    return np.where(np.isfinite(x), (x > float(threshold)).astype(float), np.nan)


def label_periods(dates: pd.DatetimeIndex, periods: list[dict]) -> pd.Series:
    """periods: [{name, start, end}] (inclusive dates). Returns the period name per date, or None."""
    out = pd.Series([None] * len(dates), index=dates, dtype=object)
    for p in periods:
        m = (dates >= pd.Timestamp(p["start"])) & (dates <= pd.Timestamp(p["end"]))
        out[m] = p["name"]
    return out
