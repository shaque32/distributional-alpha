"""Tests for window linking, the timing rule, the public-before-T guard and label statuses (origins_lib.py), plus
the date guards of the reused accounting.py. All data are synthetic."""
import io, os, zipfile
import numpy as np
import pandas as pd
import pytest

import origins_lib as L
import accounting as A

TS = pd.Timestamp


def make_panel(cik=1, start="2010-12-31", n=40, lag_days=40, R=100e6, growth=0.0, skip=(), filed_override=None,
               shift_period=None):
    """Calendar-year issuer, quarterly rows; period k at start + 3k months; filed = period + lag_days."""
    per = pd.date_range(start, periods=n, freq="3ME")
    rows = []
    for k, p in enumerate(per):
        if k in skip:
            continue
        pos = (k % 4) + 4 if False else ((k + 3) % 4) + 1      # start is Dec-31 => position 4
        rows.append(dict(cik=cik, adsh=f"a{cik}-{k}", form="10-K" if pos == 4 else "10-Q", period_dt=p,
                         filed=p + pd.Timedelta(days=lag_days), pos=pos, R=R * (1 + growth) ** k, O=0.1 * R * (1 + growth) ** k,
                         R_status="ok", O_status="ok"))
    P = pd.DataFrame(rows).sort_values("period_dt").reset_index(drop=True)
    prev = P["period_dt"].shift(1)
    P["qlen"] = (P["period_dt"] - prev).dt.days.where(lambda s: s.between(80, 100))
    P["qlen_raw"] = P["qlen"]
    if filed_override:
        for adsh, f in filed_override.items():
            P.loc[P["adsh"] == adsh, "filed"] = TS(f)
    return P


def origin_row(o, adsh):
    return o[o["adsh"] == adsh].iloc[0]


# ------------------------------------------------------------------ window linking
def test_windows_inclusive_and_exact():
    P = make_panel()
    o, R = L.build_origins(P)
    r = origin_row(o, "a1-20")                      # period 2015-12-31
    assert r["adsh_qm1"] == "a1-19" and r["adsh_qm2"] == "a1-18"
    assert r["adsh_qm4"] == "a1-16" and r["adsh_qm5"] == "a1-15"
    assert r["input_status"] == "eligible"
    # boundary behaviour of link(): -100 and -80 inclusive, -101/-79 excluded
    left = pd.DataFrame({"cik": [1], "period_dt": [TS("2015-12-31")]}, index=[0])
    right = pd.DataFrame({"cik": [1, 1, 1, 1], "period_dt": [TS("2015-12-31") + pd.Timedelta(days=d) for d in (-101, -100, -80, -79)]})
    lk = L.link(left, right, L.WIN["qm1"])
    assert lk.loc[0, "n"] == 2 and np.isnan(lk.loc[0, "idx"])      # two candidates => ambiguous, not linked
    right2 = right.iloc[[0, 1]]
    lk = L.link(left, right2, L.WIN["qm1"])
    assert lk.loc[0, "n"] == 1 and lk.loc[0, "idx"] == 1
    lk = L.link(left, right.iloc[[0, 3]], L.WIN["qm1"])
    assert lk.loc[0, "n"] == 0


def test_never_next_available():
    P = make_panel(skip={16})                       # q-4 of row 20 missing; 2014-12-31 absent
    o, _ = L.build_origins(P)
    r = origin_row(o, "a1-20")
    assert pd.isna(r["adsh_qm4"]) and "missing_qm4" in r["input_reasons"]
    assert r["input_status"] != "eligible"
    # neighbours 360 days away on either side must not be substituted
    assert pd.isna(r["period_dt_qm4"])


def test_window_edges_for_each_lag():
    for lag, (lo, hi) in L.WIN.items():
        for d, exp in [(lo - 1, 0), (lo, 1), (hi, 1), (hi + 1, 0)]:
            left = pd.DataFrame({"cik": [7], "period_dt": [TS("2016-06-30")]}, index=[5])
            right = pd.DataFrame({"cik": [7], "period_dt": [TS("2016-06-30") + pd.Timedelta(days=d)]})
            assert L.link(left, right, (lo, hi)).loc[5, "n"] == exp, (lag, d)


# ------------------------------------------------------------------ public-before-T guard
def test_public_before_T_guard():
    T = pd.Series([TS("2016-02-10")])
    assert L.public_before_T(pd.Series([TS("2016-02-10")]), T).iloc[0]          # filed on T: public by end of T
    assert not L.public_before_T(pd.Series([TS("2016-02-11")]), T).iloc[0]
    assert not L.public_before_T(pd.Series([pd.NaT]), T).iloc[0]


def test_input_filed_after_T_is_excluded_and_masked():
    base = make_panel()
    r0 = origin_row(L.build_origins(base)[0], "a1-20")
    late = make_panel(filed_override={"a1-16": (r0["T"] + pd.Timedelta(days=3)).strftime("%Y-%m-%d")})   # q-4 filed after T
    o, _ = L.build_origins(late)
    r = origin_row(o, "a1-20")
    assert "qm4_not_public" in r["input_reasons"] and r["input_status"] == "qm4_not_public"
    assert pd.isna(r["R_qm4"]) and pd.isna(r["g0"]) and pd.isna(r["dm"])            # value not exposed
    edge = make_panel(filed_override={"a1-16": r0["T"].strftime("%Y-%m-%d")})         # filed exactly on T: allowed
    r = origin_row(L.build_origins(edge)[0], "a1-20")
    assert "qm4_not_public" not in r["input_reasons"]


# ------------------------------------------------------------------ T window
def test_T_window_boundaries():
    P = make_panel(n=40)
    P.loc[P["adsh"] == "a1-20", "filed"] = TS("2012-03-31")
    P.loc[P["adsh"] == "a1-21", "filed"] = TS("2012-03-30")
    P.loc[P["adsh"] == "a1-22", "filed"] = TS("2018-03-30")
    P.loc[P["adsh"] == "a1-23", "filed"] = TS("2018-03-31")
    o, _ = L.build_origins(P)
    got = set(o["adsh"]) & {"a1-20", "a1-21", "a1-22", "a1-23"}
    assert got == {"a1-20", "a1-22"}               # T = filed + 1: 2012-04-01 and 2018-03-31 inclusive
    assert (o["T"] >= TS("2012-04-01")).all() and (o["T"] <= TS("2018-03-31")).all()


# ------------------------------------------------------------------ timing rule
def test_timing_rule_uses_calendar_and_91_default():
    per_q = pd.Series([TS("2016-06-30")])
    qm4 = pd.Series([TS("2015-06-30")])
    qm3 = pd.Series([TS("2015-09-30")])                       # 92 days later
    ok, end = L.timing_ok(pd.Series([TS("2016-09-30")]), per_q, qm4, qm3)
    assert end.iloc[0] == TS("2016-09-30") and ok.iloc[0]      # T on the predicted end: inside q+1
    ok, _ = L.timing_ok(pd.Series([TS("2016-10-01")]), per_q, qm4, qm3)
    assert not ok.iloc[0]                                      # after q+1 ends => q+2 has begun
    ok, end = L.timing_ok(pd.Series([TS("2016-09-29")]), per_q, qm4, pd.Series([pd.NaT]))
    assert end.iloc[0] == TS("2016-06-30") + pd.Timedelta(days=91) == TS("2016-09-29") and ok.iloc[0]
    ok, _ = L.timing_ok(pd.Series([TS("2016-09-30")]), per_q, qm4, pd.Series([pd.NaT]))
    assert not ok.iloc[0]                                      # default 91 days, so 09-30 is too late
    ok, _ = L.timing_ok(pd.Series([TS("2016-06-30")]), per_q, qm4, qm3)
    assert not ok.iloc[0]                                      # T must be strictly after the end of q


def test_late_filer_fails_timing_in_pipeline():
    # a1-20 has period 2015-12-31; q-4 = 2014-12-31 and q-3 = 2015-03-31 (90 days), so the calendar rule predicts
    # q+1 ends 2015-12-31 + 90 days = 2016-03-30 (the rule is mechanical: it ignores the 2016 leap day)
    P = make_panel()
    P.loc[P["adsh"] == "a1-20", "filed"] = TS("2016-03-29")            # T = 2016-03-30 = predicted end of q+1: allowed
    r = origin_row(L.build_origins(P)[0], "a1-20")
    assert r["input_status"] == "eligible" and r["T"] == TS("2016-03-30")
    P.loc[P["adsh"] == "a1-20", "filed"] = TS("2016-03-30")            # T = 2016-03-31: after the predicted end, rejected
    r = origin_row(L.build_origins(P)[0], "a1-20")
    assert r["input_status"] == "timing_T_after_q1_end"


# ------------------------------------------------------------------ features and screens
def test_features_and_screens():
    P = make_panel(growth=0.02)
    o, _ = L.build_origins(P)
    r = origin_row(o, "a1-20")
    assert r["input_status"] == "eligible"
    assert r["g0"] == pytest.approx(100 * (1.02 ** 4 - 1))
    assert r["g1"] == pytest.approx(100 * (1.02 ** 4 - 1))
    assert r["dm"] == pytest.approx(0.0, abs=1e-12)
    small = make_panel(R=5e6)
    r = origin_row(L.build_origins(small)[0], "a1-20")
    assert r["input_status"] == "R_qm4_below_10m"
    P3 = make_panel()
    P3.loc[P3["adsh"] == "a1-16", "R"] = 9.99e6
    assert origin_row(L.build_origins(P3)[0], "a1-20")["input_status"] == "R_qm4_below_10m"
    P4 = make_panel()
    P4.loc[P4["adsh"] == "a1-19", "R"] = 0.0
    assert origin_row(L.build_origins(P4)[0], "a1-20")["input_status"] == "nonpositive_R_qm1"


def test_comparable_weeks_and_irregular_length():
    P = make_panel()
    P.loc[P["adsh"] == "a1-16", "qlen"] = 84.0          # q-4 is 12 weeks vs q 91 days: |91-84| = 7 > 5
    o, _ = L.build_origins(P)
    assert origin_row(o, "a1-20")["input_status"] == "weeks_mismatch_g0"
    P = make_panel()
    P.loc[P["adsh"] == "a1-16", "qlen"] = 96.0          # |91-96| = 5 passes
    assert origin_row(L.build_origins(P)[0], "a1-20")["input_status"] == "eligible"
    P = make_panel()
    P.loc[P["adsh"] == "a1-20", ["qlen", "qlen_raw"]] = [np.nan, 112.0]    # 16-week first quarter
    assert origin_row(L.build_origins(P)[0], "a1-20")["input_status"] == "irregular_length_q"
    P = make_panel()
    P.loc[P["adsh"] == "a1-20", ["qlen", "qlen_raw"]] = [np.nan, np.nan]
    assert origin_row(L.build_origins(P)[0], "a1-20")["input_status"] == "length_unknown_q"


def test_ambiguous_duplicate_window_candidates():
    P = make_panel()
    dup = P[P["adsh"] == "a1-16"].copy()
    dup["adsh"] = "dup"
    dup["period_dt"] = dup["period_dt"] + pd.Timedelta(days=3)
    P = pd.concat([P, dup]).sort_values("period_dt").reset_index(drop=True)
    r = origin_row(L.build_origins(P)[0], "a1-20")
    assert "ambiguous_qm4" in r["input_reasons"] and pd.isna(r["adsh_qm4"])


# ------------------------------------------------------------------ labels
def labels_for(P, adsh="a1-20", later=None, holes=None):
    o, _ = L.build_origins(P)
    if later is None:
        later = P[["cik", "filed"]]
    lab = L.build_labels(o, P, later, holes)
    return lab[lab["adsh"] == adsh].iloc[0], o


def test_label_scored_and_Y_formula():
    P = make_panel(growth=0.01)
    lab, o = labels_for(P)
    assert lab["label_status"] == "scored" and lab["q2_adsh"] == "a1-22" and lab["adsh_qm2"] == "a1-18"
    assert lab["Y"] == pytest.approx(100 * (1.01 ** 4 - 1))
    assert lab["label_filed"] > lab["T"]


def test_label_statuses():
    P = make_panel()
    P.loc[P["adsh"] == "a1-22", "filed"] = TS("2016-12-31") + pd.Timedelta(days=400)     # way beyond 270 days
    lab, _ = labels_for(P)
    assert lab["label_status"] == "late" and np.isnan(lab["Y"])
    P = make_panel(skip={22})
    lab, _ = labels_for(P, later=P[["cik", "filed"]].iloc[0:0])
    assert lab["label_status"] == "exited" and lab["label_reason"] == "no_later_periodic_filing"
    P = make_panel(skip={22})
    lab, _ = labels_for(P)
    assert lab["label_status"] == "missing" and lab["label_reason"] == "no_filing_for_q2"
    P = make_panel()
    P.loc[P["adsh"] == "a1-22", "qlen"] = 105.0
    lab, _ = labels_for(P)
    assert lab["label_status"] == "noncomparable" and lab["label_reason"] == "week_length_mismatch"
    P = make_panel()
    P.loc[P["adsh"] == "a1-22", "R"] = np.nan
    lab, _ = labels_for(P)
    assert lab["label_status"] == "noncomparable" and lab["label_reason"] == "R_q2_unavailable"
    P = make_panel(skip={22})
    holes = pd.DataFrame({"cik": [1], "filed": [TS("2016-08-10")]})
    lab, _ = labels_for(P, holes=holes)
    assert lab["label_status"] == "missing" and lab["label_reason"] == "unresolved_hole_in_window"


def test_label_inputs_exposed_only_when_public():
    P = make_panel()
    r0 = origin_row(L.build_origins(P)[0], "a1-20")
    P2 = make_panel(filed_override={"a1-18": (r0["T"] + pd.Timedelta(days=5)).strftime("%Y-%m-%d")})  # q-2 filed after T
    lab, o = labels_for(P2)
    assert pd.isna(lab["R_qm2"]) and lab["label_status"] == "noncomparable" and lab["label_reason"] == "R_qm2_unavailable"


# ------------------------------------------------------------------ reused guards (archive range, sealed dates)
def _zip(path, filed):
    sub = "adsh\tcik\tname\tsic\tcountryba\tfye\tform\tperiod\tfy\tfp\tfiled\taccepted\tprevrpt\tnciks\n" + \
          f"0000000001-18-000001\t1\tX\t5812\tUS\t1231\t10-Q\t20180930\t2018\tQ3\t{filed}\t2018-12-31 10:00:00.0\t0\t1\n"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("sub.txt", sub)


def test_archive_range_refusal(tmp_path):
    _zip(tmp_path / "2018q4.zip", "20181231")
    assert A.archive_list(str(tmp_path)) == ["2018q4"]
    _zip(tmp_path / "2019q1.zip", "20190102")
    with pytest.raises(SystemExit):
        A.archive_list(str(tmp_path))


def test_sealed_filing_date_refused(tmp_path):
    _zip(tmp_path / "2018q4.zip", "20190329")
    with pytest.raises(SystemExit):
        A.load_subs(str(tmp_path), ["2018q4"])
    _zip(tmp_path / "2018q4.zip", "20190328")
    subs, _ = A.load_subs(str(tmp_path), ["2018q4"])
    assert len(subs) == 1


# ------------------------------------------------------------------ separation of input side and outcome side
def test_origins_file_has_no_outcome_columns():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "origins.csv")
    if not os.path.exists(path):
        pytest.skip("origins.csv not built")
    cols = set(pd.read_csv(path, nrows=1).columns)
    forbidden = {"Y", "label_status", "R_q2", "O_q2", "q2_adsh", "label_filed", "R_q1", "O_q1"}
    assert not (cols & forbidden)
    assert not any(c.endswith("_q2") for c in cols)


def test_build_origins_features_use_only_public_inputs():
    # an input that is filed after T contributes NaN to every feature built from it
    P = make_panel(growth=0.01)
    r0 = origin_row(L.build_origins(P)[0], "a1-20")
    P2 = make_panel(growth=0.01, filed_override={"a1-19": (r0["T"] + pd.Timedelta(days=1)).strftime("%Y-%m-%d")})   # q-1 filed after T
    r = origin_row(L.build_origins(P2)[0], "a1-20")
    assert pd.isna(r["g1"]) and pd.notna(r["g0"]) and r["input_status"] == "qm1_not_public"
