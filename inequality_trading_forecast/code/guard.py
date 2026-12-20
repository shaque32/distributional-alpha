"""Scoring guard: refuses unless documented permission AND real input files exist."""
from __future__ import annotations
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERMISSION_FILE = os.path.join("permissions", "DEV_PERMISSION.txt")
REAL_INPUTS = [os.path.join("inputs", f) for f in ("sce_releases.csv", "dg_events.csv", "prices.csv")]
UNSCORED_MSG = "UNSCORED: no documented permission and no D vintage"


class ScoringRefused(RuntimeError):
    pass


def scoring_status(root=ROOT):
    missing = []
    if not os.path.isfile(os.path.join(root, PERMISSION_FILE)): missing.append(PERMISSION_FILE)
    missing += [p for p in REAL_INPUTS if not os.path.isfile(os.path.join(root, p))]
    return missing


def require_permission(root=ROOT):
    missing = scoring_status(root)
    if missing:
        raise ScoringRefused(UNSCORED_MSG + "; missing: " + ", ".join(missing))
