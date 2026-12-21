"""Access guard. Protected outcomes (forward returns) cannot be loaded in this round.

Scoring requires an authorization record that names this exact spec hash, data and version.
None exists, so load_returns() always raises here. The final holdout (last 30% of the development
span, chronological) and everything on/after 2024-01-01 stay closed in all circumstances.
"""
import hashlib, json, os
import pandas as pd

BOUNDARY = pd.Timestamp("2024-01-01")
HOLDOUT_FRAC = 0.30

def spec_hash(spec_path):
    with open(spec_path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def holdout_start(first_day, last_day=pd.Timestamp("2023-12-31")):
    first_day, last_day = pd.Timestamp(first_day), pd.Timestamp(last_day)
    return first_day + (last_day - first_day) * (1 - HOLDOUT_FRAC)

def authorized(auth_path, spec_path):
    if not os.path.exists(auth_path):
        return False
    with open(auth_path) as f:
        a = json.load(f)
    return a.get("spec_sha256") == spec_hash(spec_path) and a.get("study") == "wage_gap_drift_v1"

def load_returns(path, auth_path, spec_path, first_day):
    if not authorized(auth_path, spec_path):
        raise PermissionError("no documented authorization for this study, data and version: outcomes stay closed")
    df = pd.read_csv(path, parse_dates=["date"])
    if (df["date"] >= BOUNDARY).any():
        raise PermissionError("file mixes sealed 2024+ observations; do not filter afterward")
    if (df["date"] >= holdout_start(first_day)).any():
        raise PermissionError("file contains final-holdout dates")
    return df
