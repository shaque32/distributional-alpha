"""Known-answer tests for src/round4/exposure (SPEC_R4 s5.2, s5.7)."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.round4.exposure import core, felten

REPO = Path(__file__).resolve().parents[2]
EXP = REPO / "round4" / "exposure"


def test_weighted_mean_toy():
    d = pd.DataFrame({"ind": ["A", "A", "A", "B"], "s": [1.0, 3.0, np.nan, 5.0], "e": [10.0, 30.0, 50.0, np.nan]})
    r = core.weighted_mean_by(d, "ind", "s", "e").set_index("ind")
    assert r.loc["A", "mean"] == pytest.approx((10 * 1 + 30 * 3) / 40)
    assert r.loc["A", "w_matched"] == 40
    assert "B" not in r.index  # suppressed employment never imputed


def test_crosswalk_split_weights_sum_to_one_and_merge():
    xw = pd.DataFrame({"soc2010": ["a", "b", "b", "c", "d"], "soc2018": ["X", "Y", "Z", "Z", "W"]})
    w = core.crosswalk_weights(xw)
    assert np.allclose(w.groupby("soc2010").w.sum(), 1.0)
    assert dict(zip(w.soc2018 + w.soc2010, w.relation))["Yb"] == "split"
    assert dict(zip(w.soc2018 + w.soc2010, w.relation))["Zb"] == "split+merge"
    s = core.score_2018(pd.Series({"a": 1.0, "b": 2.0, "c": 4.0}), w).set_index("soc2018")["score"]
    assert s["X"] == 1.0 and s["Y"] == 2.0
    assert s["Z"] == pytest.approx((0.5 * 2 + 1.0 * 4) / 1.5)  # b splits 1/2, c whole
    assert "W" not in s.index  # unscored source gives no score


def test_oews_aggregate_rule():
    m = core.oews_code_map(["31-1120", "21-1012", "21-1018"],
                           ["31-1121", "31-1122", "21-1011", "21-1012", "21-1014"])
    agg = m[m.oews_occ == "31-1120"]
    assert set(agg.soc2018) == {"31-1121", "31-1122"} and np.allclose(agg.w, 0.5)
    assert set(m[m.oews_occ == "21-1018"].soc2018) == {"21-1011", "21-1014"}  # 21-1012 is published separately
    assert m[m.oews_occ == "21-1012"].map_type.tolist() == ["exact"]
    v = core.occ_values(m, pd.Series({"31-1121": 1.0, "31-1122": 3.0, "21-1012": 0.5}))
    assert v["31-1120"] == 2.0 and v["21-1012"] == 0.5 and "21-1018" not in v.index


def test_variance_kept_known_answer():
    d = pd.DataFrame({"ind": ["A", "A", "B", "B"], "s": [0.0, 2.0, 2.0, 4.0], "e": [1.0, 1.0, 1.0, 1.0]})
    r = core.variance_kept(d, "ind", "s", "e")
    # grand mean 2; total = (4+0+0+4)/4 = 2; industry means 1 and 3; between = (1+1)/2 = 1
    assert r["total_variance"] == pytest.approx(2.0)
    assert r["between_variance"] == pytest.approx(1.0)
    assert r["variance_kept"] == pytest.approx(0.5)
    one = d.assign(ind="A")
    assert core.variance_kept(one, "ind", "s", "e")["variance_kept"] == pytest.approx(0.0)


def test_weighted_deciles_and_corr():
    x = pd.Series(np.arange(10.0))
    b = core.weighted_quantile_bins(x, pd.Series(np.ones(10)), 10)
    assert b.tolist() == list(range(1, 11))
    b2 = core.weighted_quantile_bins(pd.Series([1.0, 2.0]), pd.Series([9.0, 1.0]), 10)
    assert b2.tolist() == [5, 10]
    assert core.wcorr([1, 2, 3], [2, 4, 6]) == pytest.approx(1.0)
    assert core.wcorr([1, 2, 3], [3, 2, 1], [1, 5, 1]) == pytest.approx(-1.0)


def test_oews_to_qwi_rules():
    assert core.oews_to_qwi("541100", "Legal Services") == ("4digit", ["5411"])
    assert core.oews_to_qwi("484000", "Truck Transportation") == ("oews_3digit_to_3digit", ["484"])
    assert core.oews_to_qwi("3250A1", "Chemical Manufacturing (3251, 3252, 3253, and 3259 only)") == (
        "oews_aggregate_to_4digit_set", ["3251", "3252", "3253", "3259"])
    assert core.oews_to_qwi("999100", "Federal Executive Branch (OES Designation)")[1] == []
    assert core.sector_of("445300") == "44-45" and core.sector_of("541100") == "54"


def test_felten_parser_wrap_and_pages():
    text = "\n".join([
        "intro", "          FULL LIST OF OCCUPATIONS", "SORTED BY LANGUAGE MODELING EXPOSURE SCORE", "",
        "                    16", "           SOC                Language", "Rank      Code   Occupation Title   AIOE",
        "   1   41-9041   Telemarketers                                  1.926",
        "   2   25-1051   Atmospheric, Earth, Marine, and Space Sciences Teachers,   1.522",
        "                 Postsecondary", "", "                     17",
        "3   47-3011 Helpers--Brickmasons, Blockmasons, Stonemasons, and Tile and     -1.822",
        "              Marble Setters"])
    df = felten.parse_text(text)
    assert df.soc2010.tolist() == ["41-9041", "25-1051", "47-3011"]
    assert df.score.tolist() == [1.926, 1.522, -1.822]
    assert df.title[1].endswith("Teachers, Postsecondary")
    with pytest.raises(felten.ParseError):
        felten.check(df)  # 3 rows, not 774


def test_committed_outputs_row_counts():
    f = pd.read_csv(EXP / "felten_lm_aioe_occ.csv", dtype={"soc2010": str})
    assert len(f) == 774 and f.soc2010.nunique() == 774 and f["rank"].tolist() == list(range(1, 775))
    row = f[f.soc2010 == "41-9041"].iloc[0]
    assert row.score == 1.926 and row["rank"] == 1
    w = pd.read_csv(EXP / "soc2010_2018_split_weights.csv")
    assert np.allclose(w.groupby("soc2010").w.sum(), 1.0)
    t = pd.read_csv(EXP / "industry_exposure_naics4.csv", dtype={"NAICS": str})
    assert len(t) == t.NAICS.nunique()
    assert ((t.coverage > 0) & (t.coverage <= 1 + 1e-9)).all()


@pytest.mark.skipif(not (REPO / felten.PDF).exists(), reason="raw PDF is gitignored")
def test_felten_pdf_reparse_matches_committed():
    df = felten.build(REPO)
    f = pd.read_csv(EXP / "felten_lm_aioe_occ.csv", dtype={"soc2010": str})
    assert df.soc2010.tolist() == f.soc2010.tolist()
    assert np.allclose(df.score, f.score)
