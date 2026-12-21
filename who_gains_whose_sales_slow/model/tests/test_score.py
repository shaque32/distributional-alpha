import numpy as np
import pandas as pd
import pytest

import score as S


def _rows():
    # quarter 2014Q1: issuer 1 rows d = 2, 4 (mean 3); issuer 2 d = -1 -> quarter mean 1
    # quarter 2014Q2: issuer 1 d = 5 -> quarter mean 5;  primary = (1 + 5) / 2 = 3
    Y = np.array([10., 10., 0., 0.])
    B = np.array([14., 16., 1., 6.])    # |e_B| = 4, 6, 1, 6
    Cc = np.array([12., 12., -2., 1.])  # |e_C| = 2, 2, 2, 1 -> d = 2, 4, -1, 5
    p = pd.DataFrame({"cik": [1, 1, 2, 1], "adsh": ["a", "b", "c", "d"], "name": ["A", "A", "B", "A"],
                      "T": ["2014-01-10", "2014-02-10", "2014-03-01", "2014-05-01"],
                      "category": ["Drugs", "Drugs", "Reading", "Drugs"], "H": [0.1, 0.1, 0.01, 0.1],
                      "D": [1., 1., 1., 2.], "g0": [10., 10., 0., -1.], "dm": [0.1, -0.1, 0., 0.2],
                      "ref_hat": [10., 10., 0., -1.], "B_hat": B, "C_hat": Cc})
    lab = pd.DataFrame({"cik": [1, 1, 2, 1, 9], "adsh": ["a", "b", "c", "d", "z"],
                        "label_status": ["scored"] * 4 + ["missing"], "Y": list(Y) + [np.nan]})
    return S.attach_labels(p, lab)


def test_primary_known_answer():
    r = _rows()
    assert r["d"].tolist() == [2., 4., -1., 5.]
    q = S.quarter_means(r, "d")
    assert q.to_dict() == {"2014Q1": 1.0, "2014Q2": 5.0}
    assert S.weighted(r, "d") == pytest.approx(3.0)
    # MAE_B: Q1 issuer1 mean 5, issuer2 1 -> 3; Q2 6 -> MAE_B = 4.5; MAE_C: Q1 (2+2)/2=2 -> Q2 1 -> 1.5
    assert S.weighted(r, "ae_B") == pytest.approx(4.5)
    assert S.weighted(r, "ae_C") == pytest.approx(1.5)
    refits = pd.DataFrame({"refit": ["2014-01-01", "2014-04-01"], "n_train": [10, 12],
                           "DxH_coef_std": [-1., -2.], "DxH_coef_orig": [-1., -2.], "DxH_sign": [-1, -1],
                           "R2_DxH_on_B": [0.5, 0.5]})
    res, _ = S.score(r, refits, draws=200)
    assert res["primary"] == pytest.approx(3.0)
    assert res["pct_reduction_B_to_C"] == pytest.approx(100 * 3 / 4.5)
    assert res["share_quarters_positive"] == 1.0
    # margin story: rows with dm>0 and g0<=0 -> only row d (d=5, Q2) -> contribution 5/2 = 2.5
    assert res["margin_story"]["n_rows"] == 1
    assert res["margin_story"]["contribution_to_primary"] == pytest.approx(2.5)
    # issuer contributions sum to primary
    assert sum(x["contribution"] for x in res["largest_contributors"]) == pytest.approx(3.0)
    # leave-one-year-out: only 2014 -> nothing left
    assert res["leave_one_category_out"]["Reading"] == pytest.approx((3 + 5) / 2)
    assert res["decision"].startswith("Inconclusive (coverage)")


def test_bootstrap_deterministic_and_structure():
    idx = [str(p) for p in pd.period_range("2014Q1", "2018Q1", freq="Q")]
    qm = pd.Series({q: float(i) for i, q in enumerate(idx) if i % 5 != 2})   # some empty quarters
    a = S.block_bootstrap(qm, idx, draws=1000, seed=20261221)
    b = S.block_bootstrap(qm, idx, draws=1000, seed=20261221)
    np.testing.assert_array_equal(a["stats"], b["stats"])
    assert a["p2_5"] == b["p2_5"] and a["p97_5"] == b["p97_5"]
    assert a["quarter_index_length"] == 17 and a["possible_block_starts"] == 14
    assert a["blocks_per_draw"] == 5 and a["full_blocks_per_draw"] == 4
    c = S.block_bootstrap(qm, idx, draws=1000, seed=1)
    assert not np.array_equal(a["stats"], c["stats"])
    # constant quarter means -> degenerate interval at that constant
    k = S.block_bootstrap(pd.Series({q: 2.0 for q in idx}), idx, draws=100)
    assert k["p2_5"] == pytest.approx(2.0) and k["p97_5"] == pytest.approx(2.0)


def test_manifest_verification(tmp_path):
    p = tmp_path / "predictions_batch_2014-01-01.csv"
    p.write_text("cik,adsh\n1,a\n")
    import common as C
    (tmp_path / "PREDICTIONS_MANIFEST.txt").write_text(f"# x\n{C.sha256_file(p)}  {p.name}  rows=1\n")
    assert S.verify_manifest(str(tmp_path)) == [p.name]
    p.write_text("cik,adsh\n1,b\n")
    with pytest.raises(RuntimeError):
        S.verify_manifest(str(tmp_path))
