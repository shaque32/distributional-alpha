"""Chronological dev/holdout split on the frozen ('recommended') wage history.

Eligible dates = usable sessions of the recommended G windows (wage/vintage_windows.csv, variant 'recommended'),
recomputed here from the real calendar. The holdout is the last whole annual wage windows whose share of
eligible sessions is >= 30%, plus every date after the last eligible session (post-history buffer, sealed
conservatively) and everything >= 2024-01-01. Dev = eligible sessions before the holdout start.
Purge: an event whose holding window (reaction session .. exit close) touches a protected date is dropped.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import os

from . import cal, config


def load_windows(path=os.path.join(config.WAGE_DIR, "vintage_windows.csv"), variant="recommended"):
    out = []
    for r in csv.DictReader(open(path)):
        if r["variant"] == variant:
            out.append({k: r[k] for k in ("G_vintage", "release", "first_usable_session", "last_usable_session",
                                          "sessions", "n_industries_with_G")})
    out.sort(key=lambda r: r["release"])
    return out


def build_split(windows=None, min_share=config.HOLDOUT_MIN_SHARE):
    windows = windows or load_windows()
    rows, total = [], 0
    for w in windows:
        a, b = dt.date.fromisoformat(w["first_usable_session"]), dt.date.fromisoformat(w["last_usable_session"])
        n = len(cal.sessions_between(a, b))
        rows.append({**w, "sessions_recomputed": n, "first": a, "last": b})
        total += n
    # contiguity check: each window must start on the session after the previous one ends
    for p, q in zip(rows, rows[1:]):
        assert cal.add_sessions(p["last"], 1) == q["first"], (p["G_vintage"], q["G_vintage"])
    # smallest number of whole trailing windows with share >= min_share
    k, ho = 0, 0
    while ho / total < min_share:
        k += 1
        ho += rows[-k]["sessions_recomputed"]
    dev_w, ho_w = rows[:-k], rows[-k:]
    holdout_start = ho_w[0]["first"]
    dev_last = dev_w[-1]["last"]
    eligible_last = rows[-1]["last"]
    split = {
        "schema": "wgt-dev-split/1",
        "history": "recommended (wage/grid.csv eligible_recommended; G vintages M2011..M2020)",
        "eligible_first_session": rows[0]["first"].isoformat(),
        "eligible_last_session": eligible_last.isoformat(),
        "eligible_sessions": total,
        "dev": {"vintages": [w["G_vintage"] for w in dev_w], "first_session": rows[0]["first"].isoformat(),
                "last_session": dev_last.isoformat(),
                "sessions": sum(w["sessions_recomputed"] for w in dev_w)},
        "holdout": {"vintages": [w["G_vintage"] for w in ho_w], "first_session": holdout_start.isoformat(),
                    "last_eligible_session": eligible_last.isoformat(), "sessions": ho,
                    "share_of_eligible": round(ho / total, 6), "share_ok": ho / total >= min_share},
        "protected_ranges": [
            {"from": holdout_start.isoformat(), "to": eligible_last.isoformat(),
             "why": "sealed holdout: last whole annual wage windows, >= 30% of eligible sessions"},
            {"from": cal.add_sessions(eligible_last, 1).isoformat(), "to": "2023-12-31",
             "why": "after the frozen history (no G); chronologically inside the sealed tail; sealed conservatively"},
            {"from": config.GLOBAL_SEAL.isoformat(), "to": None, "why": "global seal: 2024-01-01 onward"},
        ],
        "dev_access_max_date": (holdout_start - dt.timedelta(days=1)).isoformat(),
        "purge_rule": ("drop any event whose reaction session, entry, holding days or exit close fall on or after "
                       f"{holdout_start.isoformat()}; training labels must end before each decision; no event is "
                       "carried across the boundary in either direction"),
        "warmup": {"vintage": dev_w[0]["G_vintage"], "first_session": rows[0]["first"].isoformat(),
                   "last_session": rows[0]["last"].isoformat(),
                   "rule": "events decided in the first eligible wage window train only; first forecasts/trades "
                           "from the next window's first session"},
        "trading_first_session": dev_w[1]["first"].isoformat(),
        "prior_seal_note": ("The prior study's holdout/seal dates (spec hash a07a3b1f...) were not available to this "
                            "worker; if any prior protected window lies before "
                            f"{holdout_start.isoformat()} it must be added here before any outcome is opened."),
        "windows": [{"vintage": w["G_vintage"], "release": w["release"], "first": w["first"].isoformat(),
                     "last": w["last"].isoformat(), "sessions": w["sessions_recomputed"],
                     "sessions_archivist": int(w["sessions"]), "n_industries_with_G": int(w["n_industries_with_G"]),
                     "block": "holdout" if w in ho_w else "dev"} for w in rows],
    }
    return split


def protected_ranges(split):
    out = []
    for r in split["protected_ranges"]:
        out.append((dt.date.fromisoformat(r["from"]), dt.date.fromisoformat(r["to"]) if r["to"] else dt.date.max))
    return out


def holdout_start(split) -> dt.date:
    return dt.date.fromisoformat(split["holdout"]["first_session"])


def load(path=config.SPLIT_JSON):
    return json.load(open(path))


def write(split, path=config.SPLIT_JSON):
    txt = json.dumps(split, indent=2) + "\n"
    open(path, "w").write(txt)
    return hashlib.sha256(txt.encode()).hexdigest()
