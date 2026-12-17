"""Write round4/exposure/MANIFEST.json: every input URL, sha256 and retrieval time, every extracted file used, and
every output sha256.

    python -m src.round4.exposure.manifest
"""
from __future__ import annotations

import json
import sys

from src.round4.common import head_sha, root, sha256_file, utc_now, write_json
from src.round4.exposure.build import FILES
from src.round4.exposure.felten import PDF, PDF_SHA256

OUT = "round4/exposure/MANIFEST.json"


def main() -> int:
    rt = root()
    log = [json.loads(ln) for ln in (rt / "round4/exposure/fetch_log.jsonl").read_text().splitlines() if ln.strip()]
    latest = {}
    for r in log:
        latest[r["path"]] = r
    inputs = [{"url": "https://arxiv.org/pdf/2303.01157v2", "path": PDF, "sha256": sha256_file(rt / PDF),
               "expected_sha256": PDF_SHA256, "retrieved_utc": "2026-12-17 (licence clerk; time not recorded)",
               "licence": "CC BY 4.0 (data/licences/felten_lm_aioe.md)"}]
    lic = {"oews_2022": "BLS public domain (data/licences/bls_oews.md)",
           "soc_crosswalk": "BLS public domain (data/licences/crosswalks.md)",
           "onet_27_0": "O*NET 27.0 Database, CC BY 4.0 (data/licences/onet.md)",
           "qwi_labels": "Census, codes and labels only (data/licences/census_qwi.md)"}
    for p, r in sorted(latest.items()):
        if sha256_file(rt / p) != r["sha256"]:
            raise SystemExit(f"{p} changed since fetch")
        inputs.append({**r, "licence": lic.get(p.split("/")[2], "")})
    extracted = {k: {"path": v, "sha256": sha256_file(rt / v)} for k, v in FILES.items()}
    outs = sorted(p for p in (rt / "round4/exposure").iterdir() if p.is_file() and p.name != "MANIFEST.json")
    outs += [rt / "round4/facts/c11_first_print.json"]
    man = {"generated_utc": utc_now(), "head_commit_at_generation": head_sha(rt),
           "code": {p: sha256_file(rt / p) for p in sorted(str(x.relative_to(rt)) for x in
                                                         (rt / "src/round4/exposure").glob("*.py"))},
           "inputs": inputs, "files_used_after_unzip": extracted,
           "outputs": {str(p.relative_to(rt)): sha256_file(p) for p in outs},
           "outcome_series_loaded": False,
           "byte_level_replication": "raw files are gitignored; hashes above; release-asset archive not made"}
    write_json(rt / OUT, man)
    print(f"{len(inputs)} inputs, {len(man['outputs'])} outputs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
