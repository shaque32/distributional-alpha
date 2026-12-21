"""Shared constants and helpers for the model folder (PROTOCOL sections 3-6)."""
import hashlib
import os

import numpy as np
import pandas as pd

ROOT = "/home/user/wgs"
MODEL = os.path.join(ROOT, "model")

DEFAULT_ORIGINS = os.path.join(ROOT, "acct/origins.csv")
DEFAULT_LABELS = os.path.join(ROOT, "acct/labels.csv")
DEFAULT_VINTAGE = os.path.join(ROOT, "macro/vintage_D.csv")
DEFAULT_CE = os.path.join(ROOT, "customer/GROUP_A/ce_weights.csv")
DEFAULT_ASSIGN_FINAL = os.path.join(ROOT, "customer/assignments_final.csv")
DEFAULT_ASSIGN_UNION = [os.path.join(ROOT, "customer/GROUP_A/assignments.csv"),
                        os.path.join(ROOT, "customer/GROUP_B/assignments.csv")]
DEFAULT_CAND_10K = os.path.join(ROOT, "customer/candidate_10k_filings.csv")

WINDOW_START = pd.Timestamp("2012-04-01")
WINDOW_END = pd.Timestamp("2018-03-31")
STALE_DAYS = 400

# PROTOCOL 7.1 strict-reading overrides of values_public_from, keyed by release_date.
VINTAGE_PUBLIC_OVERRIDES = {"2017-02-02": "2017-02-08", "2012-12-05": "2012-12-17"}

CONT = ["g0", "g1", "size", "m", "dm"]
CONTROLS = ["c_oph", "c_hours", "c_rhc", "c_defl"]
CONTROL_SRC = {"c_oph": "ln_output_per_hour", "c_hours": "ln_employee_hours",
               "c_rhc": "ln_real_hourly_comp", "c_defl": "ln_deflator"}
FQ = ["Q1", "Q2", "Q3", "FY"]

REFIT_START = "2014-01-01"
REFIT_END = "2018-01-01"
PENALTY = 0.001
BOOT_DRAWS = 10_000
BOOT_BLOCK = 4
BOOT_SEED = 20261221
QUARTER_INDEX_START = "2014Q1"
QUARTER_INDEX_END = "2018Q1"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def refit_dates(start=REFIT_START, end=REFIT_END):
    return list(pd.date_range(start, end, freq="QS-JAN"))


def cat_col(category):
    """Stable column name for a category indicator."""
    s = "".join(ch if ch.isalnum() else "_" for ch in category)
    while "__" in s:
        s = s.replace("__", "_")
    return "cat_" + s.strip("_")


def calendar_quarter(ts):
    return pd.PeriodIndex(pd.to_datetime(ts), freq="Q").astype(str)


def quarter_index(start=QUARTER_INDEX_START, end=QUARTER_INDEX_END):
    return [str(p) for p in pd.period_range(start, end, freq="Q")]


def to_date(s):
    return pd.to_datetime(s, errors="coerce").dt.normalize()


def finite(x):
    return np.isfinite(np.asarray(x, dtype=float))
