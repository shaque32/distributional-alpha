"""Ex-ante regimes from registered variables (spec section 7: regimes are defined ex ante from a registered variable).

C(t) (frozen card C1) = 1 if the latest published 12-month NSA core CPI-U change before t exceeds the threshold
(3.0 percent in the card), else 0; NaN when core inflation is not observable at t. K(t) in card C2 is the same rule.
Subperiods (card C1 threshold) and policy cycles (governance/policy_cycles.yaml) are date labels only.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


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
