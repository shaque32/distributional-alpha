"""Director decision 16: mismatches inside a revision window documented in an archived release do not count toward
the parse-error share, stay listed for hand review, and a window whose quote cannot be found fails closed."""
import pytest

from src.ingestion import bls_cps_earnings as E
from src.ingestion import common as C


def _fpc(n, m, documented, status):
    mism = [{"period": "2000-01-01", "documented_revision": i < documented} for i in range(n - m)]
    return {"status": status, "compared": n, "matched": m, "min_compared": 10, "mismatched": mism,
            "documented_revisions": documented, "hand_review": {"required": n > m}}


def test_status_excludes_documented_mismatches():
    assert E.first_print_status(190, 171, 10) == "parse_suspect"
    assert E.first_print_status(190, 171, 10, documented=19) == "revisions_found_first_prints_archived"
    assert E.first_print_status(190, 171, 10, documented=0) == "parse_suspect"
    assert E.first_print_status(100, 80, 10, documented=5) == "parse_suspect"      # 15 undocumented >= 10 percent
    assert E.first_print_status(100, 90, 10, documented=11) == "unverified"        # more documented than mismatched


def test_gate_recounts_documented_mismatches():
    ok, _ = E.first_print_gate(_fpc(190, 171, 19, "revisions_found_first_prints_archived"))
    assert ok
    bad = _fpc(190, 171, 19, "revisions_found_first_prints_archived")
    bad["documented_revisions"] = 0                                                 # count disagrees with the list
    assert not E.first_print_gate(bad)[0]
    claim = _fpc(190, 171, 0, "revisions_found_first_prints_archived")              # no documented label: suspect
    assert not E.first_print_gate(claim)[0]


def test_unverifiable_window_fails_closed(tmp_path):
    ing = E.ingestor(root=tmp_path)
    cfg = {"documented_revisions": [{"from": "2000-01-01", "through": "2002-10-01", "release_key": "wkyeng_04172003",
                                     "quote": "All data have been revised back to January 2000."}]}
    with pytest.raises(C.IngestionError):
        ing.documented_windows(cfg)
    ing.raw.save(source=E.CATALOG_ID, logical="archive_wkyeng_04172003", filename="wkyeng_04172003.txt",
                 content=b"Note.  All data have been revised\n back to January 2000.  More.", url="https://x",
                 ingestor="test")
    w = ing.documented_windows(cfg)
    assert len(w) == 1 and "wkyeng_04172003" in w[0]["page"]
