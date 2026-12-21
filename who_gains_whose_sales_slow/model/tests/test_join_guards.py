import numpy as np
import pandas as pd

import join as J


def _vintage():
    v = pd.DataFrame({
        "release_date": ["2012-11-01", "2012-12-05", "2013-02-07", "2013-08-16", "2013-09-05", "2017-02-02",
                         "2017-03-02"],
        "values_public_from": ["2012-11-01", "2012-12-17", "2013-02-07", None, "2013-09-05", "2017-02-02",
                               "2017-03-02"],
        "usable": [True, True, True, False, True, True, True],
        "latest_reference_quarter": ["2012Q2", "2012Q3", "2012Q3", None, "2013Q2", "2016Q3", "2016Q3"],
        "D": [1., 2., 3., np.nan, 5., 6., 7.]})
    for c in ["ln_output_per_hour", "ln_employee_hours", "ln_real_hourly_comp", "ln_deflator"]:
        v[c] = v["D"] / 10
    p = "/tmp/_vint_test.csv"
    v.to_csv(p, index=False)
    return J.load_vintage(p)


def test_D_vintage_guard():
    v = _vintage()
    dates = pd.Series(pd.to_datetime(["2012-11-01", "2012-12-04", "2012-12-05", "2012-12-16", "2012-12-17",
                                      "2013-08-16", "2013-09-04", "2013-09-05", "2017-02-02", "2017-02-07",
                                      "2017-02-08", "2012-10-31"]))
    out = J.attach_D(dates, v)
    exp_reason = ["", "", "d_release_not_yet_public", "d_release_not_yet_public", "", "d_release_unusable",
                  "d_release_unusable", "", "d_release_not_yet_public", "d_release_not_yet_public", "",
                  "d_no_release_before_T"]
    assert out["d_reason"].tolist() == exp_reason
    # no substitution of the previous release
    assert np.isnan(out["D"].iloc[2]) and np.isnan(out["D"].iloc[6]) and np.isnan(out["D"].iloc[9])
    assert out["D"].iloc[0] == 1 and out["D"].iloc[1] == 1 and out["D"].iloc[4] == 2
    assert out["D"].iloc[7] == 5 and out["D"].iloc[10] == 6
    ok = out["d_reason"] == ""
    assert (out.loc[ok, "d_public_from"] <= dates[ok]).all()


def test_assignment_guard():
    a = pd.DataFrame({"cik": [1, 1, 1, 2], "adsh": ["a1", "a2", "a3", "b1"],
                      "filed": pd.to_datetime(["2013-03-01", "2014-03-01", "2015-03-01", "2013-03-01"]),
                      "period": pd.to_datetime(["2012-12-31", "2013-12-31", "2014-12-31", "2012-12-31"]),
                      "category": ["Drugs", "Drugs", "Drugs", "Reading"],
                      "decision": ["accept", "reject", "accept", "accept"], "flags": "",
                      "assign_source": "t"})
    ciks = pd.Series([1, 1, 1, 1, 1, 2, 2, 3])
    dates = pd.Series(pd.to_datetime(["2013-02-28", "2013-03-01", "2014-02-28", "2014-03-01", "2015-03-01",
                                      "2014-04-05", "2014-04-06", "2014-01-01"]))
    r = J.attach_assignment(ciks, dates, a)
    assert r["a_reason"].tolist() == ["no_listed_10k_on_or_before_T", "", "", "assignment_reject", "",
                                      "", "assignment_stale_over_400d", "issuer_not_in_assignments"]
    # 2014-04-05 minus 2013-03-01 = 400 days (kept); 401 days -> stale
    assert r["a_age_days"].iloc[5] == 400 and r["a_age_days"].iloc[6] == 401
    # a later filing never classifies an earlier date
    assert r["a_adsh"].iloc[2] == "a1"
    ok = r["a_reason"] == ""
    assert (pd.to_datetime(r.loc[ok, "a_filed"]) <= dates[ok]).all()


def test_assignment_same_day_conflict():
    a = pd.DataFrame({"cik": [1, 1], "adsh": ["x", "y"], "filed": pd.to_datetime(["2016-08-18"] * 2),
                      "period": pd.to_datetime(["2014-12-31", "2015-12-31"]), "category": ["Drugs", "Reading"],
                      "decision": ["accept", "accept"], "flags": "", "assign_source": "t"})
    r = J.attach_assignment(pd.Series([1]), pd.Series(pd.to_datetime(["2016-09-01"])), a)
    assert r["a_reason"].iloc[0] == "assignment_conflict_same_day"


def test_growth_units_detected():
    df = pd.DataFrame({"R_q": [110., 90.], "R_qm4": [100., 100.], "R_qm1": [105., 100.], "R_qm5": [100., 80.]})
    pp = df.assign(g0=[10., -10.], g1=[5., 25.])
    g0, g1, u = J.growth_in_pp(pp)
    assert u == "percentage_points" and g0.tolist() == [10., -10.]
    fr = df.assign(g0=[0.1, -0.1], g1=[0.05, 0.25])
    g0, g1, u = J.growth_in_pp(fr)
    assert u == "fractions" and np.allclose(g0, [10., -10.]) and np.allclose(g1, [5., 25.])
