"""Access guard. EVERY data loader must go through AccessGuard before touching a network, cache or file.

Policy
  * A request is a declared closed date range [start, end] of observation dates plus a data class.
  * Phase 'dev' (default): protected = split.json protected ranges (holdout from its first session, the
    post-history buffer, and >= 2024-01-01). Phase 'partition' (one-time metadata partition of an INPUT file that
    contains no outcome and nothing >= 2024): protected = >= 2024-01-01 only. Outcome classes are never allowed
    in phase 'partition'.
  * The check runs BEFORE the fetcher is called, BEFORE a cache file is opened and BEFORE a data file is opened.
  * Files and cache entries must declare their own date range in a sidecar '<file>.range.json'
    ({"min_date", "max_date", "sha256"}) written by a trusted partition step. No sidecar -> refused (default deny).
    A declared range touching a protected date -> refused without opening the file (mixed files are refused,
    never filtered). After an allowed open, every row's date is re-checked; any row outside the declared range
    or inside a protected range raises MixedFileError and NO rows are returned.
  * Open-ended or undated requests are refused.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import os

from . import config

OUTCOME_CLASSES = {"price", "return", "volume", "corporate_action", "dividend", "delisting", "cash_rate",
                   "label", "outcome"}
INPUT_CLASSES = {"wage", "filing", "fundamental", "calendar", "event_manifest"}


class ProtectedDateError(Exception):
    """Request would expose a protected (holdout / post-history / 2024+) date. Raised pre-retrieval."""


class MixedFileError(ProtectedDateError):
    """A file's content does not match an allowed declared range; the whole file is refused."""


class AccessGuard:
    def __init__(self, split: dict, phase: str = "dev"):
        if phase not in ("dev", "partition"):
            raise ValueError(phase)
        self.phase = phase
        self.split_sha = hashlib.sha256(json.dumps(split, sort_keys=True).encode()).hexdigest()
        if phase == "dev":
            self.protected = [(dt.date.fromisoformat(r["from"]),
                               dt.date.fromisoformat(r["to"]) if r["to"] else dt.date.max)
                              for r in split["protected_ranges"]]
        else:
            self.protected = [(config.GLOBAL_SEAL, dt.date.max)]
        if not any(a <= config.GLOBAL_SEAL <= b for a, b in self.protected):
            raise ValueError("global 2024 seal missing from protected ranges")
        self.log = []

    # ---------------------------------------------------------------- core check
    def check(self, start, end, data_class: str, what: str = "") -> None:
        if data_class not in OUTCOME_CLASSES | INPUT_CLASSES:
            raise ProtectedDateError(f"unknown data class {data_class!r} (default deny): {what}")
        if self.phase == "partition" and data_class in OUTCOME_CLASSES:
            raise ProtectedDateError(f"outcome class {data_class!r} not allowed in partition phase: {what}")
        if start is None or end is None:
            raise ProtectedDateError(f"undated/open-ended request refused: {what}")
        start, end = _d(start), _d(end)
        if end < start:
            raise ProtectedDateError(f"bad range {start}..{end}: {what}")
        for a, b in self.protected:
            if start <= b and end >= a:
                self.log.append(("refused", str(start), str(end), data_class, what))
                raise ProtectedDateError(f"range {start}..{end} touches protected {a}..{b}: {what}")
        self.log.append(("allowed", str(start), str(end), data_class, what))

    # ---------------------------------------------------------------- network
    def fetch(self, url: str, start, end, data_class: str, fetcher):
        """fetcher(url) is only called after the declared range passes."""
        self.check(start, end, data_class, f"fetch {url}")
        return fetcher(url)

    # ---------------------------------------------------------------- cache
    def cache_read(self, cache_path: str, data_class: str, date_col: str = "date"):
        return self.read_csv(cache_path, data_class, date_col, kind="cache")

    # ---------------------------------------------------------------- files
    def declared_range(self, path: str):
        side = path + ".range.json"
        if not os.path.exists(side):
            raise ProtectedDateError(f"no declared date range sidecar (default deny): {path}")
        meta = json.load(open(side))
        if not meta.get("min_date") or not meta.get("max_date"):
            raise ProtectedDateError(f"sidecar lacks min/max date: {side}")
        return _d(meta["min_date"]), _d(meta["max_date"]), meta.get("sha256")

    def read_csv(self, path: str, data_class: str, date_col: str, kind: str = "file", want=None, declared=None):
        """Return rows (list of dict). want=(start, end) optionally narrows the request; the FILE's declared range is
        what is checked, so a file that also holds protected rows is refused even if 'want' is safe.
        declared=(min, max, sha256|None) may replace the sidecar for a file this worker must not modify; it must
        come from trusted metadata (e.g. the archivist's release table), never from opening the file."""
        lo, hi, sha = (_d(declared[0]), _d(declared[1]), declared[2]) if declared else self.declared_range(path)
        if want is not None:
            self.check(want[0], want[1], data_class, f"{kind} request {path}")
        self.check(lo, hi, data_class, f"{kind} declared range {path}")
        raw = open(path, "rb").read()                       # first open happens only here
        if sha and hashlib.sha256(raw).hexdigest() != sha:
            raise MixedFileError(f"sha256 mismatch vs sidecar: {path}")
        rows = list(csv.DictReader(io.StringIO(raw.decode())))
        bad = []
        for r in rows:
            d = _d(r[date_col])
            if d < lo or d > hi or any(a <= d <= b for a, b in self.protected):
                bad.append(d)
        if bad:
            raise MixedFileError(f"{len(bad)} row(s) outside declared/allowed range (first {min(bad)}); "
                                 f"whole file refused: {path}")
        return rows


def _d(x) -> dt.date:
    if isinstance(x, dt.datetime):
        return x.date()
    if isinstance(x, dt.date):
        return x
    return dt.date.fromisoformat(str(x)[:10])


def write_sidecar(path: str, dates) -> dict:
    ds = [_d(x) for x in dates]
    meta = {"min_date": min(ds).isoformat(), "max_date": max(ds).isoformat(),
            "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(), "rows": len(ds)}
    json.dump(meta, open(path + ".range.json", "w"), indent=1)
    return meta
