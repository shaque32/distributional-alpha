"""Data loaders. Each one calls AccessGuard before any open/fetch/cache read.

wage: grid.csv is partitioned ONCE (phase 'partition': wage inputs only, no outcome, nothing >= 2024; declared
range taken from wage/release_dates.csv metadata) into one file per vintage with a sidecar. The dev loader then
reads only per-vintage files whose release date is outside every protected range.
prices: no source is cleared (rights/RESULT.md); load_prices() exists so the guard path is tested and the
future loader cannot bypass it.
"""
from __future__ import annotations

import csv
import datetime as dt
import glob
import hashlib
import json
import os

from . import config
from .guard import AccessGuard, ProtectedDateError, write_sidecar

WAGE_FIELDS = ["industry", "industry_title", "vintage", "naics_version", "release_date", "release_time_et",
               "P10", "P50", "D", "W", "G", "eligible", "chain_codes"]


def partition_wage_grid(split, grid=os.path.join(config.WAGE_DIR, "grid.csv"),
                        release_table=os.path.join(config.WAGE_DIR, "release_dates.csv"),
                        outdir=config.WAGE_PARTITION_DIR, vintages=None):
    g = AccessGuard(split, phase="partition")
    rel = list(csv.DictReader(open(release_table)))
    lo = min(r["release_date"] for r in rel)
    hi = max(r["release_date"] for r in rel)
    sha = hashlib.sha256(open(grid, "rb").read()).hexdigest()   # hash only (bytes not parsed) for provenance
    rows = g.read_csv(grid, "wage", "release_date", declared=(lo, hi, sha))
    os.makedirs(outdir, exist_ok=True)
    by_v = {}
    for r in rows:
        if r["level"] != "4d" or not r["vintage"].startswith("M"):
            continue
        if vintages and r["vintage"] not in vintages:
            continue
        by_v.setdefault(r["vintage"], []).append({
            "industry": r["industry"], "industry_title": r["industry_title"], "vintage": r["vintage"],
            "naics_version": r["naics_version"], "release_date": r["release_date"],
            "release_time_et": r["release_time_et"], "P10": r["P10"], "P50": r["P50"], "D": r["D"], "W": r["W"],
            "G": r["G_recommended"], "eligible": r["eligible_recommended"],
            "chain_codes": r["chain_codes_recommended"]})
    manifest = {"source": grid, "source_sha256": sha, "declared_range": [lo, hi], "files": {}}
    for v, rs in sorted(by_v.items()):
        p = os.path.join(outdir, f"wage_{v}.csv")
        with open(p, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=WAGE_FIELDS)
            w.writeheader()
            w.writerows(rs)
        manifest["files"][v] = write_sidecar(p, [r["release_date"] for r in rs])
    json.dump(manifest, open(os.path.join(outdir, "MANIFEST.json"), "w"), indent=1)
    return manifest


def load_wage_dev(guard: AccessGuard, indir=config.WAGE_PARTITION_DIR, through: dt.date | None = None):
    """Load every per-vintage wage file whose declared release range is allowed in the dev phase.
    Files whose declared range is protected are skipped WITHOUT being opened (guard raises before open)."""
    out, refused = [], []
    for p in sorted(glob.glob(os.path.join(indir, "wage_M*.csv"))):
        lo, hi, _ = guard.declared_range(p)
        if through is not None and lo > through:
            continue
        try:
            out.extend(guard.read_csv(p, "wage", "release_date"))
        except ProtectedDateError as e:
            refused.append((os.path.basename(p), str(e)))
    return out, refused


def load_prices(guard: AccessGuard, path: str, want=None):
    """Future price loader (no source cleared). Refuses before open if the file or request touches protection."""
    return guard.read_csv(path, "price", "date", want=want)


def fetch_prices(guard: AccessGuard, url: str, start, end, fetcher):
    return guard.fetch(url, start, end, "price", fetcher)


def load_event_manifest(guard: AccessGuard, path: str):
    return guard.read_csv(path, "event_manifest", "reaction_session")
