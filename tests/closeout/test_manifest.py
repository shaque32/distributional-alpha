from src.closeout import manifest as M
from tests.round4.conftest import REPO


def test_manifest_runs_with_reports_missing():
    m = M.build(REPO)
    docs = m["closeout_documents"]
    assert set(docs) == set(M.REPORTS)
    for r in M.REPORTS:
        if not (REPO / r).exists():
            assert docs[r] is None
    assert m["gate_records"] and "round4/gates/chain.jsonl" in m["gate_records"]
    assert all(len(v) == 64 for v in m["power_records"].values())
    assert "round4/power/R4-L/v1_power.json" in m["power_records"]
    assert m["hash_chains"]["round4/gates/chain.jsonl"]["final_line_sha256"]
    assert m["hash_chains"]["logs/decisions.jsonl"]["file_sha256"]
    assert "gitignored" in m["replication_note"] and "licence" in m["replication_note"]
    assert m["data_manifest_csv"]["data/MANIFEST.csv"]
    assert any(k.startswith("data/licences/") for k in m["licence_records"])
