"""Known-answer tests for Wave R3 code: QWI stream filter and release metadata, R4-M years-needed arithmetic, R4-L
cell construction, weight cap, CR2 / Satterthwaite inference, stacked-regression equivalence, calibration moments,
and the power-run test path. Synthetic data only (no QWI or French values)."""
import io
import math
import zipfile

import numpy as np
import pandas as pd
import pytest

from src.round4 import r4m_years as M
from src.round4.qwi import ingest as I
from src.round4.qwi import release_meta as RM
from src.round4.r4l import cells as C
from src.round4.r4l.calib import pair_moments, wls_resid
from src.round4.r4l.cr2 import CR2Design, cr2_generic


# ------------------------------------------------------------------------------------------------ QWI ingest
HEADER = ("periodicity,seasonadj,geo_level,geography,ind_level,industry,ownercode,sex,agegrp,race,ethnicity,"
          "education,firmage,firmsize,year,quarter,agg_level,Emp,sEmp")


def _row(year, age="A03", emp="50", sex="0", own="A05", ind="5411"):
    return f"Q,U,S,44,4,{ind},{own},{sex},{age},A0,A0,E0,0,0,{year},1,1,{emp},1"


def test_stream_filter_skips_sealed_years_before_parsing():
    lines = [HEADER, _row(2004), _row(2005), _row(2019, "A06"), _row(2020), _row(2024, emp="NOT-A-NUMBER"),
             _row("2025", emp="x"), _row(2010, sex="1"), _row(2010, age="A00"), _row(2010, own="A01")]
    kept, st = I.filter_lines(lines, None)
    assert [r[4] for r in kept] == ["2005", "2019"]
    assert st["rows_outside_years"] == 4 and st["rows_kept"] == 2 and st["rows_seen"] == 9
    assert not I.year_ok("2024") and not I.year_ok("2020") and I.year_ok("2005") and not I.year_ok("20x5")


def test_n3_filter_keeps_only_listed_codes():
    kept, _ = I.filter_lines([HEADER, _row(2010, ind="531"), _row(2010, ind="532")], {"531"})
    assert [r[2] for r in kept] == ["531"]


def test_release_metadata_rules():
    v = RM.parse_version("QWI_F CA 06 1991:3-2026:1 V4.14.0 R2026Q4 qwipu_ca\nQWI_FA CA 06 1991:3-2025:4 V4.14.0 "
                         "R2026Q4 qwipu_ca\n")
    assert v["QWI_F"]["last"] == "2026Q1" and v["QWI_FA"]["last"] == "2025Q4" and v["QWI_F"]["release"] == "R2026Q4"
    assert RM.release_for_quarter("2013Q1") == "R2013Q4"          # Census QWI 101 example
    assert RM.release_for_quarter("2029Q1") == "R2029Q4"
    assert RM.release_for_quarter("2026Q2") == "R2027Q1"
    import datetime as dt
    assert RM.add_months(dt.date(2026, 12, 17), 36) - dt.timedelta(days=7) == dt.date(2029, 12, 10)


# ------------------------------------------------------------------------------------------------ R4-M
def _french_csv(rows_after_cutoff_garbage=True):
    names = ["A", "B", "C", "D", "E", "F"]
    s = io.StringIO()
    s.write("This file was created by ...\n\n  Average Value Weighted Returns -- Monthly\n")
    s.write("," + ",".join(names) + "\n")
    rng = np.random.default_rng(0)
    for y in (2022,):
        for m in range(1, 11):
            s.write(f"{y}{m:02d}," + ",".join(f"{v:.2f}" for v in rng.normal(0, 4, 6)) + "\n")
    s.write("202211,garbage,1,1,1,1,1\n202401,x,y,z,1,1,1\n")
    s.write("\n  Average Equal Weighted Returns -- Monthly\n,A,B\n202001,1,2\n")
    return names, s.getvalue().splitlines(True)


def test_french_reader_date_filter_before_parse():
    names, lines = _french_csv()
    got_names, dates, R, skipped = M.read_vw_monthly(lines, end_yyyymm=202210)
    assert got_names == names and dates.max() == 202210 and len(dates) == 10 and skipped == 2
    with pytest.raises(ValueError):
        M.read_vw_monthly(lines, end_yyyymm=202212)          # would parse the garbage row: proves order matters


def test_spread_vols_known_answer():
    rng = np.random.default_rng(1)
    names = list("ABCDEF")
    R = rng.standard_normal((200000, 6)) * 2.0               # monthly % with sd 2 -> 0.02 decimal, iid
    out = M.spread_vols(R, names, consumer=tuple(names))
    assert len(out["vols"]) == 10                            # C(6,3) / 2
    # var of (sum3 - sum3)/3 = 6 * 0.02^2 / 9 per month
    assert np.allclose(out["vols"], math.sqrt(12 * 6 * 0.0004 / 9), rtol=0.01)


def test_years_needed_formula():
    assert M.years_needed(0.02, 0.10) == pytest.approx(370.0)
    s = M.summarise(np.array([0.1, 0.2]), 0.02, 0.58, 0.5)
    assert s["after_decay_and_cost"]["spread"] == pytest.approx(0.0042)
    assert s["gross_2pct"]["max"]["years_needed"] == pytest.approx(14.8 / 0.01)


# ------------------------------------------------------------------------------------------------ R4-L cells
def test_cap_unit_weights():
    rng = np.random.default_rng(2)
    unit = np.repeat(np.arange(40), 5)
    w = rng.uniform(1, 2, 200)
    w[unit == 0] *= 50
    w[unit == 1] *= 20
    out = C.cap_unit_weights(w, unit)
    sh = np.bincount(unit, out) / out.sum()
    assert out.sum() == pytest.approx(1) and sh.max() <= 0.05 + 1e-12
    assert sh[0] == pytest.approx(0.05) and sh[1] == pytest.approx(0.05)
    free = unit >= 2
    assert np.allclose(out[free] / w[free], (out[free] / w[free])[0])      # uncapped cells keep relative weights
    with pytest.raises(ValueError):
        C.cap_unit_weights(np.ones(10), np.arange(10))


def _qwi(rows):
    return pd.DataFrame(rows, columns=["state", "ind_level", "industry", "agegrp", "year", "quarter", "Emp", "sEmp"])


def test_build_window_known_answer():
    rows = []
    def add(st, ind, y, a3, a5, a6, f=1):
        for a, e in (("A03", a3), ("A05", a5), ("A06", a6)):
            rows.append([st, "4", ind, a, y, 1, e, f])
    add("01", "1111", 2010, 40, 60, 80); add("01", "1111", 2012, 20, 60, 40)      # passes, end ok
    add("02", "1111", 2010, 29, 60, 80); add("02", "1111", 2012, 20, 60, 40)      # A03 < 30: filtered
    add("03", "1111", 2010, 40, 40, 50); add("03", "1111", 2012, 20, 60, 40)      # prime 90 < 100: filtered
    add("04", "1111", 2010, 40, 60, 80, f=9); add("04", "1111", 2012, 20, 60, 40)  # flagged base: filtered
    add("05", "1111", 2010, 40, 60, 80); add("05", "1111", 2012, None, 60, 40)     # end suppressed: dropped
    add("06", "2222", 2010, 100, 100, 100); add("06", "2222", 2012, 100, 100, 100)
    q = _qwi(rows)
    units = pd.DataFrame({"unit": ["111100", "222200"], "NAICS_TITLE": ["a", "b"], "sector": ["11", "22"],
                          "naics3": ["111", "222"], "emp_total": [1, 1], "rti": [0.0, 1.0], "log_wage": [10.0, 11.0]})
    conc = pd.DataFrame({"unit": ["111100", "222200"], "industry": ["1111", "2222"], "ind_level": ["4", "4"]})
    cells, counts = C.build_window(q, 2010, units, conc, unit_cap=0.6)     # two units: 5% cap infeasible
    assert counts["cells_pass_base_filter"] == 3 and counts["cells_end_dropped"] == 1
    c1 = cells.set_index("state").loc["01"]
    assert c1.Y == pytest.approx((math.log(20) - math.log(100)) - (math.log(40) - math.log(140)))
    assert c1.P == pytest.approx((math.log(60) - math.log(40)) - (math.log(60) - math.log(80)))
    assert c1.D == pytest.approx(c1.Y - c1.P)
    assert np.isnan(cells.set_index("state").loc["05"].Y)
    assert cells.w.sum() == pytest.approx(1)


# ------------------------------------------------------------------------------------------------ CR2
def _toy(n=240, seed=3):
    rng = np.random.default_rng(seed)
    st = rng.integers(0, 6, n)
    un = rng.integers(0, 20, n)
    X = np.column_stack([rng.standard_normal(n) + 0.1 * un, np.eye(6)[st], rng.standard_normal(n)])
    w = rng.uniform(0.5, 2, n)
    y = rng.standard_normal(n) + 0.2 * X[:, 0]
    return X, w, y, un, st


@pytest.mark.parametrize("which", ["unit", "naics3", "twoway"])
def test_fast_cr2_matches_explicit(which):
    X, w, y, un, st = _toy()
    cl = {"unit": un, "naics3": un // 4, "twoway": ("twoway", un, st)}[which]
    d = CR2Design(X, w, {which: cl})
    f = d.fit(y)
    e = np.zeros(X.shape[1]); e[0] = 1
    g = cr2_generic(X, w, y, cl, e)
    assert f["b"] == pytest.approx(g["b"], rel=1e-10)
    assert f[f"se_{which}"] == pytest.approx(g["se"], rel=1e-9)
    assert d.df[which] == pytest.approx(g["df"], rel=1e-9)


def test_cr2_known_answers_intercept_only():
    rng = np.random.default_rng(4)
    n = 50
    y = rng.standard_normal(n)
    X = np.ones((n, 1))
    d = CR2Design(X, np.ones(n), {"hc2": np.arange(n)})
    # HC2 with an intercept only: V = sum u^2 / (n (n - 1)) = s^2 / n; Satterthwaite df = n - 1
    assert d.fit(y)["se_hc2"] == pytest.approx(y.std(ddof=1) / math.sqrt(n), rel=1e-10)
    assert d.df["hc2"] == pytest.approx(n - 1, rel=1e-10)
    G, m = 10, 7                                  # balanced clusters, intercept only: df = G - 1
    g = np.repeat(np.arange(G), m)
    d2 = CR2Design(np.ones((G * m, 1)), np.ones(G * m), {"cl": g})
    assert d2.df["cl"] == pytest.approx(G - 1, rel=1e-10)
    yy = rng.standard_normal(G * m)
    gm = np.bincount(g, yy) / m
    assert d2.fit(yy)["se_cl"] == pytest.approx(gm.std(ddof=1) / math.sqrt(G), rel=1e-10)


def test_stacked_full_interaction_equals_difference_regression():
    X, w, y, un, st = _toy(n=150, seed=5)
    rng = np.random.default_rng(6)
    P = rng.standard_normal(len(y)) + 0.3 * y
    K = X.shape[1]
    Xs = np.block([[X, np.zeros_like(X)], [np.zeros_like(X), X]])
    con = np.zeros(2 * K); con[0], con[K] = 1, -1
    fast = CR2Design(X, w, {"u": un, "tw": ("twoway", un, st)})
    f = fast.fit(y - P)
    for name, cl in (("u", un), ("tw", ("twoway", un, st))):
        cls = np.tile(cl, 2) if not isinstance(cl, tuple) else ("twoway", np.tile(un, 2), np.tile(st, 2))
        g = cr2_generic(Xs, np.concatenate([w, w]), np.concatenate([y, P]), cls, con)
        assert g["b"] == pytest.approx(f["b"], rel=1e-10)
        assert g["se"] == pytest.approx(f[f"se_{name}"], rel=1e-9)
        assert g["df"] == pytest.approx(fast.df[name], rel=1e-9)


def test_cr2_handles_fe_nested_in_cluster():
    X, w, y, un, st = _toy(n=200, seed=7)
    d = CR2Design(X, w, {"state": st})                         # state FE nested in state clusters
    e = np.zeros(X.shape[1]); e[0] = 1
    g = cr2_generic(X, w, y, st, e)
    assert d.fit(y)["se_state"] == pytest.approx(g["se"], rel=1e-9) and np.isfinite(d.df["state"])


# ------------------------------------------------------------------------------------------------ calibration
def test_pair_moments_known_answer():
    rng = np.random.default_rng(8)
    n_u, n_s = 400, 30
    unit = np.repeat(np.arange(n_u), n_s)
    state = np.tile(np.arange(n_s), n_u)
    n3 = unit // 4
    r = (0.5 * rng.standard_normal(n_u // 4)[n3] + 1.0 * rng.standard_normal(n_u)[unit]
         + 0.7 * rng.standard_normal(n_s)[state] + 2.0 * rng.standard_normal(n_u * n_s))
    w = np.ones_like(r)
    m = pair_moments(r, r, w, unit, state, n3)
    assert m["c_n3"] == pytest.approx(0.25, abs=0.08)
    assert m["unit_only"] == pytest.approx(1.0, abs=0.15)
    assert m["c_state"] == pytest.approx(0.49, abs=0.2)
    assert m["idio"] == pytest.approx(4.0, abs=0.15)


def test_wls_resid_orthogonal():
    X, w, y, *_ = _toy()
    r = wls_resid(X, w, y[:, None])[:, 0]
    assert np.allclose(X.T @ (w * r), 0, atol=1e-8)


# ------------------------------------------------------------------------------------------------ power path
def test_power_design_pass_rule_and_noise_on_synthetic_cells():
    from src.round4.r4l import power_run as PR
    rng = np.random.default_rng(9)
    rows = []
    sectors = ["11", "22", "33", "44"]
    for j in range(24):
        for s in range(12):
            rows.append({"unit": f"{j:04d}00", "state": f"{s:02d}", "industry": f"{j:04d}", "ind_level": "4",
                         "sector": sectors[j % 4], "naics3": f"{j // 2:03d}", "rti": rng.normal(),
                         "log_wage": 10 + rng.normal(), "log_a03": rng.normal(4, 0.5), "log_prime": rng.normal(6, .5),
                         "w": rng.uniform(1, 2), "x_std": 0.0})
    c = pd.DataFrame(rows)
    xs = rng.standard_normal(24)
    c["x_std"] = xs[c.unit.str[:4].astype(int)]
    d = PR.Design(c)
    assert len(d.top) == 5 and d.lev.sum() == pytest.approx(1) and 1 < d.eff_units <= 24
    resid = pd.concat([pd.DataFrame({"base_year": y, "state": c.state, "industry": c.industry,
                                     "ind_level": c.ind_level, "unit": c.unit,
                                     "rD": 0.01 * rng.standard_normal(len(c))}) for y in (2015, 2016)])
    nz = PR.Noise(c, resid)
    assert nz.M.shape == (len(c), 2) and np.isfinite(nz.M).all()
    big = PR.power_at(d, nz, 0.05, 200, 1)          # effect 5x the noise scale: always passes
    zero = PR.power_at(d, nz, 0.0, 200, 1)
    assert big["power"] > 0.95 and zero["power"] < 0.05
    assert big["median_effect"] == pytest.approx(0.05, abs=0.005)
