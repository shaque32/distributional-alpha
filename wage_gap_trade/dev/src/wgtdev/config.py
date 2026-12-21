"""Paths and frozen constants (see FROZEN_SPEC.md). Changing any value here changes the spec hash."""
from __future__ import annotations

import datetime as dt
import os
import sys

DEV_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WGT_ROOT = os.path.dirname(DEV_ROOT)
OUT = os.path.join(DEV_ROOT, "out")
WAGE_DIR = os.path.join(WGT_ROOT, "wage")
EVENTS_SCRIPTS = os.path.join(WGT_ROOT, "events", "scripts")
SESSIONS_CSV = os.path.join(WGT_ROOT, "events", "out", "nyse_sessions_2003_2023.csv")
WAGE_PARTITION_DIR = os.path.join(OUT, "wage_by_vintage")
SPLIT_JSON = os.path.join(DEV_ROOT, "split.json")

if EVENTS_SCRIPTS not in sys.path:          # reuse wgtevents by import (files are not edited)
    sys.path.insert(0, EVENTS_SCRIPTS)

GLOBAL_SEAL = dt.date(2024, 1, 1)           # nothing dated on/after this is ever opened
FRACTIONAL_LAUNCH = dt.date(2019, 11, 25)   # IBKR fractional shares (rights/broker_assumptions.md s.4)
T2_START = dt.date(2017, 9, 5)              # SEC T+3 -> T+2 compliance date (rights/broker_assumptions.md s.6)
WAGE_RELEASE_TIME = dt.time(10, 0)          # all BLS OES releases 10:00 ET (wage/release_dates.csv)
HOLD = 20                                   # holding sessions, entry open = day 1, exit close of day 20
HOLDOUT_MIN_SHARE = 0.30

# account / sizing (directive p.7, original size rule)
ACCOUNT = 3500.0
LOSS_CAP = 250.0
ANNUAL_AGGREGATE = 500.0
N_SLOTS = 16
SLOT_USD = LOSS_CAP / N_SLOTS               # 15.625
COST_STRESS = 1.5
