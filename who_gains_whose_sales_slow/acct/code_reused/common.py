"""Shared guards and constants for the wage-gap earnings forecast (PROTOCOL.md sections 0, 1, 3, 4).

No CLI. Imported by features.py, forecast.py, score.py.
"""
import pandas as pd

SEALED_DATE = pd.Timestamp("2019-03-29")        # holdout of spec bfae70ca: every date on/after is sealed
SEALED_DATE_2 = pd.Timestamp("2024-01-01")
DEV_VINTAGES = [f"M{y}" for y in range(2011, 2018)]   # M2011..M2017 only; M2018+ never opened
EARLIEST_T = pd.Timestamp("2012-03-27")
FIRST_REFIT = pd.Timestamp("2013-04-01")
LABEL_WINDOW_DAYS = 180
LAMBDA = 0.001
MIN_TRAIN = 500
BOOT_SEED = 20261221
BOOT_DRAWS = 10_000
BLOCK = 4


class SealedError(RuntimeError):
    """Raised when a sealed date or sealed wage vintage is requested."""


def check_dates(values, what):
    """Raise SealedError if any date in `values` is on/after 2019-03-29 (or 2024-01-01)."""
    s = pd.to_datetime(pd.Series(values), errors="coerce").dropna()
    if len(s) and (s.max() >= SEALED_DATE or s.max() >= SEALED_DATE_2):
        raise SealedError(f"sealed date requested in {what}: max {s.max().date()} >= {SEALED_DATE.date()}")


def check_vintage(v):
    """Raise SealedError for any vintage M2018 or later, or any non-development vintage code."""
    v = str(v)
    try:
        year = int(v.lstrip("M"))
    except ValueError:
        raise SealedError(f"unrecognised vintage {v!r}")
    if year >= 2018:
        raise SealedError(f"sealed wage vintage requested: {v}")
    if v not in DEV_VINTAGES:
        raise SealedError(f"vintage {v} outside development set M2011-M2017")


def norm_sic(x):
    try:
        return f"{int(float(x)):04d}"
    except (TypeError, ValueError):
        return None


def cal_quarter(ts):
    ts = pd.Timestamp(ts)
    return f"{ts.year}Q{(ts.month - 1) // 3 + 1}"
