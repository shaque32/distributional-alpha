"""Close-out manifest (SPEC_CLOSEOUT s9).

    python -m src.closeout.manifest      # writes closeout/MANIFEST.yaml and prints its own sha256

Run by the director after the reports exist. Missing reports are recorded as null.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

from src.round4.common import head_sha, root, sha256_file, utc_now

REPORTS = ("reports/report_closeout.md", "reports/decision_memo.md", "closeout/REOPEN.md")


def _sha_map(rt: Path, paths) -> dict:
    return {str(p.relative_to(rt)): sha256_file(p) for p in sorted(set(paths)) if p.is_file()}


def _jsonl_final(rt: Path, rel: str) -> dict:
    p = rt / rel
    if not p.is_file():
        return {"file_sha256": None, "final_line_sha256": None, "lines": 0}
    import hashlib
    lines = [ln for ln in p.read_text().splitlines() if ln.strip()]
    return {"file_sha256": sha256_file(p),
            "final_line_sha256": hashlib.sha256(lines[-1].encode()).hexdigest() if lines else None,
            "lines": len(lines)}


def build(rt: Path | None = None) -> dict:
    rt = root(rt)
    gate_files = [p for g in sorted(rt.glob("round*/gates")) for p in g.rglob("*") if p.is_file()]
    ledgers = [p for p in rt.glob("round*/trial_ledger.csv")] + [p for p in rt.glob("logs/ledger.csv")]
    power = [p for p in rt.glob("round*/power/**/*.json")]
    lic = [p for p in (rt / "data" / "licences").glob("*.md")]
    dm = rt / "data" / "MANIFEST.csv"
    return {
        "schema": "closeout-manifest-v1", "generated_utc": utc_now(), "commit": head_sha(rt),
        "generator": "python -m src.closeout.manifest",
        "replication_note": "Raw data files are gitignored. Byte-level replication is unavailable where a licence "
                            "bars redistribution; the raw-file hashes are in data/MANIFEST.csv (hashed below).",
        "gate_records": _sha_map(rt, gate_files),
        "ledgers": _sha_map(rt, ledgers),
        "power_records": _sha_map(rt, power),
        "licence_records": _sha_map(rt, lic),
        "data_manifest_csv": {"data/MANIFEST.csv": sha256_file(dm) if dm.is_file() else None},
        "hash_chains": {"round4/gates/chain.jsonl": _jsonl_final(rt, "round4/gates/chain.jsonl"),
                        "logs/decisions.jsonl": _jsonl_final(rt, "logs/decisions.jsonl")},
        "closeout_documents": {r: (sha256_file(rt / r) if (rt / r).is_file() else None) for r in REPORTS},
    }


def main(argv=None) -> int:
    rt = root()
    out = rt / "closeout" / "MANIFEST.yaml"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(yaml.safe_dump(build(rt), sort_keys=False))
    print(f"manifest_sha256: {sha256_file(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
