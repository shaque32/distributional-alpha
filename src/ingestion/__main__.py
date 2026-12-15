"""Command line: python -m src.ingestion {fetch,rebuild,ingest} <SOURCE ...|all> [--end-date YYYY-MM-DD]

fetch    download raw files (network; polite, resumable) and record them in data/MANIFEST.csv
rebuild  rebuild data/store/store.parquet rows of the source from stored raw files only (no network)
ingest   fetch then rebuild
The holdout start (governance/holdout.lock) bounds every request while the holdout is sealed.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys

from src.ingestion import common as C
from src.ingestion.registry import INGESTORS, get


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m src.ingestion")
    ap.add_argument("action", choices=["fetch", "rebuild", "ingest"])
    ap.add_argument("sources", nargs="+")
    ap.add_argument("--end-date", default=None)
    a = ap.parse_args(argv)
    sources = sorted(INGESTORS) if a.sources == ["all"] else a.sources
    end = dt.date.fromisoformat(a.end_date) if a.end_date else None
    fetcher = C.Fetcher() if a.action in ("fetch", "ingest") else None
    status = 0
    for s in sources:
        ing = get(s, fetcher=fetcher)
        try:
            if a.action == "fetch":
                files = ing.fetch(end)
                print(json.dumps({"source": s, "files": [f.path for f in files]}))
            elif a.action == "rebuild":
                rows = ing.rebuild()
                print(json.dumps({"source": s, "rows": int(len(rows)), "report": ing.report}, default=str))
            else:
                rows = ing.ingest(end)
                print(json.dumps({"source": s, "rows": int(len(rows)), "report": ing.report}, default=str))
        except Exception as exc:      # report and continue with the next source
            status = 1
            print(json.dumps({"source": s, "error": f"{type(exc).__name__}: {exc}"}), file=sys.stderr)
    return status


if __name__ == "__main__":
    sys.exit(main())
