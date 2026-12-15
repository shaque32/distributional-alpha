"""Ingestion guard (spec sections 4.5 and 11). Every ingestor must call check_entry() first."""
from __future__ import annotations

import datetime as dt

from src.conductor.common import ROOT, load_yaml

REQUIRED_NONEMPTY = ("license", "tos_url", "redistribution_allowed")
HOLDOUT_START = dt.date(2024, 1, 1)


class IngestionRefused(RuntimeError):
    pass


def _holdout_open() -> bool:
    import json
    state = json.loads((ROOT / "governance/state.json").read_text())
    return bool(state.get("holdout", {}).get("ingested")) or "3" in state.get("gates_passed", [])


def check_entry(entry: dict, end_date: dt.date | None = None) -> None:
    for f in REQUIRED_NONEMPTY:
        v = entry.get(f)
        if v is None or (isinstance(v, str) and not v.strip()):
            raise IngestionRefused(f"{entry.get('series_id')}: field {f!r} is empty")
    if str(entry.get("status", "")).upper() == "BLOCKED-PENDING-HUMAN":
        raise IngestionRefused(f"{entry.get('series_id')}: BLOCKED-PENDING-HUMAN")
    if str(entry.get("cost", "") or "").strip().lower() not in ("", "0", "free", "none"):
        raise IngestionRefused(f"{entry.get('series_id')}: non-free source needs a purchase approval")
    if end_date is not None and end_date >= HOLDOUT_START and not _holdout_open():
        raise IngestionRefused(f"{entry.get('series_id')}: holdout data (from {HOLDOUT_START}) may not be ingested before Gate 3")


def check_catalog() -> dict[str, str]:
    """Return {series_id: 'ok' | reason} for every catalog entry."""
    out = {}
    for e in load_yaml("data/catalog.yaml")["entries"]:
        try:
            check_entry(e)
            out[e["series_id"]] = "ok"
        except IngestionRefused as err:
            out[e["series_id"]] = str(err)
    return out
