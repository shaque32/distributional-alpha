"""Unit tests for code/accounting.py on small synthetic frames."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
import accounting as A  # noqa: E402

TS = pd.Timestamp


def prow(cik, adsh, form, period, filed, pos, O=np.nan, R=np.nan, O9m=np.nan, rev_tag="Revenues",
         O_conflict=False, R_conflict=False, O9m_conflict=False, sic="3674", countryba="US"):
    return dict(cik=cik, adsh=adsh, form=form, period=period.replace("-", ""), period_dt=TS(period),
                filed=TS(filed), pos=pos, O=O, R=R, O9m=O9m, rev_tag=rev_tag, O_conflict=O_conflict,
                R_conflict=R_conflict, O9m_conflict=O9m_conflict, sic=sic, countryba=countryba)


def quarterly_issuer(cik=1, start_year=2012, years=4, skip=(), O=10.0, R=100.0):
    """Calendar-year issuer: Q1..Q3 10-Qs and 10-K, each filed 40/60 days after period end."""
    rows, ytd = [], []
    for y in range(start_year, start_year + years):
        o9, r9 = 0.0, 0.0
        for pos, pe in [(1, f"{y}-03-31"), (2, f"{y}-06-30"), (3, f"{y}-09-30"), (4, f"{y}-12-31")]:
            o, r = O + pos + (y - start_year), R + 10 * pos + 5 * (y - start_year)
            adsh = f"{cik}-{y}-{pos}"
            if pos < 4:
                o9 += o
                r9 += r
                if (y, pos) in skip:
                    continue
                rows.append(prow(cik, adsh, "10-Q", pe, str((TS(pe) + pd.Timedelta(days=40)).date()), pos,
                                 O=o, R=r, O9m=o9 if pos == 3 else np.nan))
                if pos == 3:
                    ytd.append(dict(adsh=adsh, tag="Revenues", value=r9, conflict=False))
            else:
                if (y, pos) in skip:
                    continue
                rows.append(prow(cik, adsh, "10-K", pe, str((TS(pe) + pd.Timedelta(days=60)).date()), 4,
                                 O=o9 + o, R=r9 + r))
    return pd.DataFrame(rows), pd.DataFrame(ytd, columns=["adsh", "tag", "value", "conflict"])


# ------------------------------------------------------------------ Q4 derivation
def test_q4_derivation_annual_minus_q3_ytd():
    p, ytd = quarterly_issuer(years=1)
    q = A.build_quarters(p, ytd)
    k = q[q["form"] == "10-K"].iloc[0]
    assert k["O_status"] == "ok" and k["R_status"] == "ok"
    assert k["O_q"] == pytest.approx(10.0 + 4)          # standalone Q4 O
    assert k["R_q"] == pytest.approx(100.0 + 40)        # standalone Q4 R
    assert k["adsh_q3"] == "1-2012-3"


def test_q4_noncomparable_when_q3_filed_after_10k():
    p, ytd = quarterly_issuer(years=1)
    p.loc[p["adsh"] == "1-2012-3", "filed"] = TS("2013-04-01")   # after the 10-K (2013-03-01)
    q = A.build_quarters(p, ytd)
    k = q[q["form"] == "10-K"].iloc[0]
    assert k["O_status"] == "q3_filed_after_10k" and np.isnan(k["O_q"]) and np.isnan(k["R_q"])


def test_q4_noncomparable_when_q3_tag_differs():
    p, ytd = quarterly_issuer(years=1)
    p.loc[p["form"] == "10-K", "rev_tag"] = "SalesRevenueNet"     # Q3 YTD only has Revenues
    q = A.build_quarters(p, ytd)
    k = q[q["form"] == "10-K"].iloc[0]
    assert k["R_status"] == "q3_ytd_same_tag_missing" and np.isnan(k["R_q"])
    assert k["O_status"] == "ok"


def test_q4_noncomparable_without_q3():
    p, ytd = quarterly_issuer(years=1, skip={(2012, 3)})
    q = A.build_quarters(p, ytd)
    k = q[q["form"] == "10-K"].iloc[0]
    assert k["O_status"] == "no_original_q3_10q"


# ------------------------------------------------------------------ matching across a fiscal gap
def test_lags_and_next_do_not_match_nonconsecutive_rows():
    # issuer skips all of 2013 Q2..2014 Q1: no 'next available row' substitutions allowed
    skip = {(2013, 2), (2013, 3), (2013, 4), (2014, 1)}
    p, ytd = quarterly_issuer(years=3, skip=skip)
    q = A.build_quarters(p, ytd).reset_index(drop=True)
    E = TS("2018-12-31")
    inp = A.build_inputs(q, {"3674"}, E, start=TS("2010-01-01"))
    lab = A.build_labels(inp, q, q[["cik", "filed"]], E)
    by = inp.set_index("adsh")
    lb = lab.set_index("adsh")
    # 2013 Q1: q+1 would be 2013 Q2 (missing); the next row (2014 Q2) must NOT be used
    assert pd.isna(lb.loc["1-2013-1", "adsh_next"])
    assert lb.loc["1-2013-1", "label_status"] == "missing"
    # 2014 Q2: q-4 is 2013 Q2 (missing); 2012 Q2 (two years earlier) must NOT be used
    assert pd.isna(by.loc["1-2014-2", "adsh_qm4"])
    assert "missing_qm4" in by.loc["1-2014-2", "input_reasons"]
    # 2014 Q3: q-3 is 2013 Q4 (missing) -> not 2013 Q1 or 2014 Q1
    assert pd.isna(by.loc["1-2014-3", "adsh_qm3"])
    assert "missing_qm3" in by.loc["1-2014-3", "input_reasons"]
    # 2014 Q4 (10-K): q-4 (2013 10-K) and q-3 (2014 Q1) are both absent -> no substitutes
    assert pd.isna(by.loc["1-2014-4", "adsh_qm4"]) and pd.isna(by.loc["1-2014-4", "adsh_qm3"])
    # rows on either side of the gap still match their true consecutive neighbours
    assert pd.isna(by.loc["1-2014-3", "adsh_qm4"])
    assert lb.loc["1-2014-2", "adsh_next"] == "1-2014-3"
    assert by.loc["1-2013-1", "adsh_qm4"] == "1-2012-1" and by.loc["1-2013-1", "adsh_qm3"] == "1-2012-2"


def test_consecutive_matches_and_S_Y():
    p, ytd = quarterly_issuer(years=3)
    q = A.build_quarters(p, ytd).reset_index(drop=True)
    E = TS("2018-12-31")
    inp = A.build_inputs(q, {"3674"}, E, start=TS("2010-01-01")).set_index("adsh")
    lab = A.build_labels(inp.reset_index(), q, q[["cik", "filed"]], E).set_index("adsh")
    r = inp.loc["1-2013-2"]
    assert r["adsh_qm4"] == "1-2012-2" and r["adsh_qm3"] == "1-2012-3"
    assert r["S"] == pytest.approx((r["O"] - r["O_qm4"]) / r["R_qm4"])
    lr = lab.loc["1-2013-2"]
    assert lr["adsh_next"] == "1-2013-3" and lr["label_status"] == "scored"
    assert lr["Y"] == pytest.approx((lr["O_next"] - r["O_qm3"]) / r["R_qm3"])
    # Q3 row: q+1 is a derived Q4 from the 10-K
    l3 = lab.loc["1-2013-3"]
    assert l3["adsh_next"] == "1-2013-4" and l3["next_adsh_q3"] == "1-2013-3"
    # inputs carry no q+1-derived columns
    assert not any(c in inp.columns for c in ["O_next", "Y", "adsh_next", "next_filed", "label_status"])


def test_label_statuses_late_exited_already_public():
    p, ytd = quarterly_issuer(years=2)
    p.loc[p["adsh"] == "1-2012-3", "filed"] = TS("2013-02-15")    # q+1 of 2012 Q2 filed > T+180 -> late
    p.loc[p["adsh"] == "1-2013-2", "filed"] = TS("2013-05-02")    # 2013 Q2 filed 1 day after Q1 -> already public
    q = A.build_quarters(p, ytd).reset_index(drop=True)
    E = TS("2018-12-31")
    inp = A.build_inputs(q, {"3674"}, E, start=TS("2010-01-01"))
    lab = A.build_labels(inp, q, q[["cik", "filed"]], E).set_index("adsh")
    assert lab.loc["1-2012-2", "label_status"] == "late"
    assert lab.loc["1-2013-1", "label_status"] == "already_public"
    assert inp.set_index("adsh").loc["1-2013-1", "input_status"] in ("next_already_public",
                                                                     "before_origin_window")
    assert "next_already_public" in inp.set_index("adsh").loc["1-2013-1", "input_reasons"]
    assert lab.loc["1-2013-4", "label_status"] == "exited"        # nothing filed afterwards


# ------------------------------------------------------------------ amendments / originals
def test_amendments_and_transition_forms_excluded_and_first_archive_wins():
    subs = pd.DataFrame({
        "adsh": ["a1", "a2", "a3", "a4", "a1"],
        "form": ["10-Q", "10-Q/A", "10-K/A", "10-KT", "10-Q"],
        "archive": ["2014q1", "2014q2", "2014q2", "2014q2", "2014q2"],
        "cik": [1, 1, 1, 1, 1],
    })
    orig, ndup = A.select_originals(subs)
    assert list(orig["adsh"]) == ["a1"] and orig["archive"].iloc[0] == "2014q1" and ndup == 1


# ------------------------------------------------------------------ duplicate conflicts
def test_duplicate_conflict_and_identical_duplicate():
    num = pd.DataFrame({
        "adsh": ["x", "x", "y", "y", "z", "z"],
        "tag": ["OperatingIncomeLoss"] * 2 + ["Revenues"] * 2 + ["Revenues", "SalesRevenueNet"],
        "qtrs": [1, 1, 1, 1, 1, 1],
        "value": [5.0, 6.0, 7.0, 7.0, np.nan, 9.0],
    })
    fl = A.collapse_facts(num).set_index(["adsh", "tag", "qtrs"])
    assert fl.loc[("x", "OperatingIncomeLoss", 1), "conflict"]
    assert np.isnan(fl.loc[("x", "OperatingIncomeLoss", 1), "value"])
    assert not fl.loc[("y", "Revenues", 1), "conflict"] and fl.loc[("y", "Revenues", 1), "identical_dup"]
    assert fl.loc[("y", "Revenues", 1), "value"] == 7.0


def test_revenue_priority_does_not_fall_through_conflict():
    fl = pd.DataFrame({
        "adsh": ["x", "x", "w", "w"],
        "tag": ["Revenues", "SalesRevenueNet", "SalesRevenueGoodsNet", "SalesRevenueNet"],
        "qtrs": [1, 1, 1, 1],
        "value": [np.nan, 50.0, 3.0, 4.0],
        "conflict": [True, False, False, False],
    })
    r = A.pick_revenue(fl, 1)
    assert r.loc["x", "tag"] == "Revenues" and bool(r.loc["x", "conflict"]) and np.isnan(r.loc["x", "value"])
    assert r.loc["w", "tag"] == "SalesRevenueNet" and r.loc["w", "value"] == 4.0


def test_conflict_in_quarter_makes_row_noncomparable():
    p, ytd = quarterly_issuer(years=1)
    p.loc[p["adsh"] == "1-2012-2", ["O", "O_conflict"]] = [np.nan, True]
    q = A.build_quarters(p, ytd).set_index("adsh")
    assert q.loc["1-2012-2", "O_status"] == "conflict" and np.isnan(q.loc["1-2012-2", "O_q"])


# ------------------------------------------------------------------ fiscal position
def test_fiscal_position_spacing_overrides_wrong_fp():
    panel = pd.DataFrame({
        "adsh": ["k", "q"], "cik": [1, 1], "form": ["10-K", "10-Q"],
        "period_dt": [TS("2013-06-30"), TS("2013-12-31")], "filed": [TS("2013-08-30"), TS("2014-02-10")],
        "fp": ["FY", "Q1"], "fye": ["0630", "0630"],
    })
    anchors = panel[panel["form"] == "10-K"]
    p = A.assign_positions(panel, anchors).set_index("adsh")
    assert p.loc["q", "pos"] == 2 and p.loc["q", "pos_conflict"] and p.loc["q", "pos_source"] == "anchor_10K"
    assert p.loc["k", "pos"] == 4
