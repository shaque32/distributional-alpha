from datetime import date

import numpy as np
import pandas as pd
import pytest

from nowcast import score as score_mod
from nowcast.asof import (
    AsofError,
    SealError,
    VintageStore,
    load_vintage_meta,
    mts_asof,
    mts_frame,
    origin_date,
)
from nowcast.build import (
    feature_row,
    first_release,
    lagged_value,
    mts_features,
    public_outcome,
    training_rows,
)
from nowcast.forecast import (
    COLUMNS,
    forecast_at,
    ridge_fit,
    ridge_predict,
    write_with_hash,
)

from conftest import make_world


# ------------------------------------------------------------------ ridge
def _objective(b0, b, Z, y, lam=0.1):
    r = y - b0 - Z @ b
    return float(np.mean(r**2) + lam * np.sum(b**2))


def _brute(Z, y, lam=0.1, iters=200000):
    n, k = Z.shape
    Zi = np.hstack([np.ones((n, 1)), Z])
    H = 2 * (Zi.T @ Zi) / n + 2 * lam * np.diag([0.0] + [1.0] * k)
    step = 1.0 / np.linalg.eigvalsh(H).max()
    th = np.zeros(k + 1)
    for _ in range(iters):
        g = -2 * Zi.T @ (y - Zi @ th) / n + 2 * lam * np.r_[0.0, th[1:]]
        th = th - step * g
    return th


def test_ridge_matches_bruteforce_minimiser():
    rng = np.random.default_rng(0)
    X = rng.normal(2, 3, (12, 3))
    y = 1 + X @ np.array([0.5, -1.0, 2.0]) + rng.normal(0, 1, 12)
    fit = ridge_fit(X, y)
    Z = (X - X.mean(0)) / X.std(0, ddof=0)
    th = _brute(Z, y)
    assert th[0] == pytest.approx(fit["intercept"], abs=1e-6)
    assert th[1:] == pytest.approx(fit["beta"], abs=1e-6)
    # closed form is a minimum: perturbations raise the objective
    base = _objective(fit["intercept"], fit["beta"], Z, y)
    for _ in range(50):
        d = rng.normal(0, 0.05, 3)
        assert _objective(fit["intercept"], fit["beta"] + d, Z, y) > base
    # prediction in raw units
    xn = np.array([1.0, 2.0, 3.0])
    z = (xn - X.mean(0)) / X.std(0, ddof=0)
    assert ridge_predict(fit, xn) == pytest.approx(th[0] + z @ th[1:], abs=1e-6)


def test_population_sd_not_sample_sd():
    rng = np.random.default_rng(1)
    X = rng.normal(0, 1, (6, 2))
    y = rng.normal(0, 1, 6)
    fit = ridge_fit(X, y)
    assert fit["sd"] == pytest.approx(X.std(0, ddof=0))
    assert not np.allclose(fit["sd"], X.std(0, ddof=1))
    Z = (X - X.mean(0)) / X.std(0, ddof=0)
    b = np.linalg.solve(Z.T @ Z / 6 + 0.1 * np.eye(2), Z.T @ (y - y.mean()) / 6)
    assert fit["beta"] == pytest.approx(b)
    # sample-sd standardisation would give a different answer
    Z1 = (X - X.mean(0)) / X.std(0, ddof=1)
    b1 = np.linalg.solve(Z1.T @ Z1 / 6 + 0.1 * np.eye(2), Z1.T @ (y - y.mean()) / 6)
    assert not np.allclose(b, b1)


def test_constant_column_dropped_and_flagged():
    rng = np.random.default_rng(2)
    X = rng.normal(0, 1, (8, 3))
    X[:, 2] = 0.1  # constant X column
    y = rng.normal(0, 1, 8)
    fit = ridge_fit(X, y)
    assert list(fit["keep"]) == [True, True, False]
    assert fit["beta"][2] == 0.0
    # equals the two-column fit
    fit2 = ridge_fit(X[:, :2], y)
    assert ridge_predict(fit, np.array([0.3, 0.2, 99.0])) == pytest.approx(ridge_predict(fit2, np.array([0.3, 0.2])))
    # all constant -> training mean
    fit3 = ridge_fit(np.ones((5, 2)), y[:5])
    assert ridge_predict(fit3, np.array([1.0, 1.0])) == pytest.approx(y[:5].mean())


def test_forecast_flags_constant_x(world):
    w = world
    mts = w["mts"].copy()
    t = 2008
    f = forecast_at(w["store"], mts, t)
    assert f["ok"] and not f["x_dropped"]
    # force X constant everywhere
    m2 = mts.copy()
    m2["O"] = m2["W"] * 0.5
    f2 = forecast_at(w["store"], m2, t)
    assert f2["ok"] and f2["x_dropped"] and f2["X_coef_sign"] == 0
    assert f2["C"] == pytest.approx(f2["B"])


# ------------------------------------------------------------ as-of guard
def test_guard_refuses_future_vintage(world):
    store = world["store"]
    assert store.asof("V2005") == date(2007, 6, 30)
    with pytest.raises(AsofError):
        store.series("V2005", 2006)
    store.series("V2005", 2007)  # allowed at 2007-12-31
    assert "V2005" not in store.usable_ids(2006)
    assert "V2005" in store.usable_ids(2007)


def test_guard_asof_is_max_of_known_and_note(tmp_path):
    p = tmp_path / "m.csv"
    pd.DataFrame(
        [
            dict(vintage_id="A", known_public_date="2008-06-17", note_date="2008-03-15", internal_save_date="",
                 tier_a="no", earlier_release_evidence_years="", admitted_primary="yes"),
            dict(vintage_id="B", known_public_date="2013-01-23", note_date="2013-01-31", internal_save_date="",
                 tier_a="yes", earlier_release_evidence_years="2007; 2009", admitted_primary="yes"),
        ]
    ).to_csv(p, index=False)
    m = load_vintage_meta(p).set_index("vintage_id")
    assert m.loc["A", "asof"] == date(2008, 6, 17)
    assert m.loc["B", "asof"] == date(2013, 1, 31)
    assert m.loc["B", "earlier"] == frozenset({2007, 2009})


def test_guard_refuses_sealed_vintage_and_origin():
    meta = pd.DataFrame(
        [dict(vintage_id="S", known=date(2019, 3, 29), note=None, save=None, tier_a=True,
              earlier=frozenset(), admitted=True, asof=date(2019, 3, 29)),
         dict(vintage_id="OK", known=date(2018, 6, 28), note=None, save=None, tier_a=True,
              earlier=frozenset(), admitted=True, asof=date(2018, 6, 28))]
    )
    raw = pd.DataFrame(dict(vintage_id=["S", "OK"], year=[2017, 2016], top1_incl_cg=[5.0, 5.0], top1_excl_cg=[1.0, 1.0]))
    st = VintageStore(meta, raw)
    with pytest.raises(SealError):
        st.series("S", 2025)
    with pytest.raises(SealError):
        st.series("OK", 2019)  # origin Dec 31 2019 is past the seal
    assert "S" not in st.usable_ids(2018)
    with pytest.raises(SealError):
        st.usable_ids(2019)
    with pytest.raises(PermissionError):
        st.scorer_series("OK")  # only score.py may


def test_guard_refuses_sealed_mts_rows():
    raw = pd.DataFrame(dict(year=[2018, 2019], month=[6, 6], withheld_gross_musd=[1.0, 1.0],
                            other_gross_musd=[1.0, 1.0], release_date=[None, None]))
    with pytest.raises(SealError):
        mts_frame(raw)
    ok = mts_frame(raw.iloc[:1])
    with pytest.raises(SealError):
        mts_asof(ok, 2019)


def test_mts_unresolved_rows_excluded_via_loader_semantics(world):
    mts = world["mts"]
    m = mts[mts["year"] != 1989]  # missing year => G(1989), G(1990) missing, X too
    assert np.isnan(mts_features(m, 1989)[0]) and np.isnan(mts_features(m, 1990)[0])
    assert np.isfinite(mts_features(m, 1991)[0])
    # non-positive values are missing
    m2 = mts.copy()
    m2.loc[(m2.year == 1995) & (m2.month == 6), "W"] = -1.0
    assert np.isnan(mts_features(m2, 1995)[0]) and np.isnan(mts_features(m2, 1996)[0])


# --------------------------------------------------------------- L, rows
def test_L_never_from_later_vintage(world):
    w = world
    store = w["store"]
    s = 2005
    L, Ly, Lv = lagged_value(store, s)
    # latest vintage usable at 2005-12-31: asof <= 2005-12-31 -> V2003 (asof 2005-06-30)
    assert Lv == "V2003" and Ly == 2003
    assert L == pytest.approx(store.series("V2003", s).loc[2003])
    # corrupt every later vintage: L unchanged
    raw = w["raw"].copy()
    later = raw["vintage_id"].isin([f"V{v}" for v in range(2004, 2019)])
    raw.loc[later, "top1_incl_cg"] += 1000.0
    st2 = VintageStore(w["meta"], raw)
    assert lagged_value(st2, s) == (L, Ly, Lv)
    # L year <= s-1 even if the vintage holds year s
    raw = w["raw"].copy()
    st3 = VintageStore(w["meta"], raw)
    assert lagged_value(st3, 2004)[1] <= 2003


def test_paper_vintages_only_in_S2_for_L_and_never_outcomes(world):
    w = world
    store = w["store"]
    # before the first TabFig-like vintage (asof 1998-06-30) only the paper vintage exists
    L1, y1, v1 = lagged_value(store, 1996, include_paper=False)
    L2, y2, v2 = lagged_value(store, 1996, include_paper=True)
    assert np.isnan(L1) and v1 is None
    assert v2 == "PAPER1" and y2 == 1992
    # outcomes never from paper
    yv, vv = public_outcome(store, 1990, 2003)
    assert vv != "PAPER1"
    rows = training_rows(store, w["mts"], 2006, include_paper=True)
    assert all(r["y_vintage"] != "PAPER1" for r in rows)


def test_training_rows_use_only_public_outcomes(world):
    w = world
    t = 2006
    rows = training_rows(w["store"], w["mts"], t)
    for r in rows:
        assert r["year"] < t
        assert w["store"].asof(r["y_vintage"]) <= origin_date(t)
        # outcome year must be contained in a usable vintage (V2004 holds <=2004)
        assert r["year"] <= 2004
    # latest vintage that contains the year
    assert all(r["y_vintage"] == "V2004" for r in rows)


def test_first_release_and_tier(tmp_path):
    p = tmp_path / "m.csv"
    pd.DataFrame(
        [
            dict(vintage_id="P", known_public_date="2006-07-16", note_date="", internal_save_date="2006-07-16",
                 tier_a="no", earlier_release_evidence_years="2003", admitted_primary="yes"),
            dict(vintage_id="Q", known_public_date="2009-08-03", note_date="2009-08-05", internal_save_date="2009-08-03",
                 tier_a="yes", earlier_release_evidence_years="2007", admitted_primary="yes"),
            dict(vintage_id="R", known_public_date="2010-07-17", note_date="2010-07-17", internal_save_date="2010-07-17",
                 tier_a="yes", earlier_release_evidence_years="", admitted_primary="yes"),
            dict(vintage_id="PAPER", known_public_date="2001-09-30", note_date="", internal_save_date="",
                 tier_a="yes", earlier_release_evidence_years="", admitted_primary="no"),
        ]
    ).to_csv(p, index=False)
    meta = load_vintage_meta(p)
    raw = pd.DataFrame(
        [(v, y, 5.0, 1.0) for v, ys in {"P": [2003, 2004], "Q": [2004, 2007], "R": [2007, 2008], "PAPER": [1998, 2003]}.items() for y in ys],
        columns=["vintage_id", "year", "top1_incl_cg", "top1_excl_cg"],
    )
    st = VintageStore(meta, raw)
    idx = st.release_index()
    r03 = first_release(st, idx, 2003)
    assert r03["rel_vintage"] == "P" and r03["tier"] == "unverified"  # paper vintage ignored
    assert r03["rel_date"] == date(2006, 7, 16)
    r07 = first_release(st, idx, 2007)
    assert r07["rel_vintage"] == "Q" and r07["tier"] == "unverified" and r07["evidence"]
    assert r07["rel_date"] == date(2009, 8, 5)  # note date because tier-A vintage
    r08 = first_release(st, idx, 2008)
    assert r08["rel_vintage"] == "R" and r08["tier"] == "A"


# ----------------------------------------------------- deletion invariance
def test_deletion_invariance(world):
    w = world
    for t in (2005, 2009, 2013):
        full = forecast_at(w["store"], w["mts"], t)
        trunc_store = w["store"].truncated(t)
        trunc_mts = w["mts"][w["mts"]["year"] <= t].reset_index(drop=True)
        part = forecast_at(trunc_store, trunc_mts, t)
        for k in ("n_train", "L", "G", "X", "carry", "median", "B", "C", "train_years", "x_dropped"):
            assert full[k] == pytest.approx(part[k]) if isinstance(full[k], float) else full[k] == part[k]
    # corrupting future vintages and future MTS values leaves forecasts unchanged
    t = 2009
    base = forecast_at(w["store"], w["mts"], t)
    raw = w["raw"].copy()
    fut = raw["vintage_id"].isin([f"V{v}" for v in range(2008, 2019)])
    raw.loc[fut, "top1_incl_cg"] = 999.0
    mts2 = w["mts"].copy()
    mts2.loc[mts2.year > t, "W"] = 1.0
    again = forecast_at(VintageStore(w["meta"], raw), mts2, t)
    for k in ("L", "G", "X", "carry", "median", "B", "C"):
        assert base[k] == again[k]


# ------------------------------------------------------------ end to end
def _run_origins(w, origins):
    rows = []
    for t in origins:
        f = forecast_at(w["store"], w["mts"], t)
        if f["ok"]:
            f["actual"] = w["truth"][t]
            rows.append(f)
    return pd.DataFrame(rows)


def test_synthetic_end_to_end_C_beats_when_X_drives():
    w = make_world(seed=11, x_drives=True, kx=6.0, noise=0.2)
    df = _run_origins(w, range(2004, 2019))
    assert len(df) >= 12
    mae = {m: (df[m] - df["actual"]).abs().mean() for m in ("carry", "median", "B", "C")}
    assert mae["C"] < mae["B"] and mae["C"] < mae["carry"] and mae["C"] < mae["median"]
    assert (df["X_coef_sign"] > 0).sum() > len(df) / 2


def test_synthetic_null_does_not_favour_C():
    w = make_world(seed=12, x_drives=False)
    df = _run_origins(w, range(2004, 2019))
    mae = {m: (df[m] - df["actual"]).abs().mean() for m in ("B", "C")}
    assert mae["C"] > mae["B"] - 0.05  # no real gain when X is irrelevant


# ----------------------------------------------------------------- scorer
def _fake_forecasts(tmp_path, w, origins):
    rows = []
    for t in origins:
        f = forecast_at(w["store"], w["mts"], t)
        if not f["ok"]:
            continue
        rel = f"V{t}"
        rows.append(
            dict(year=t, origin_date=f"{t}-12-31", rel_date=f"{t + 2}-06-30",
                 days_gained=(date(t + 2, 6, 30) - date(t, 12, 31)).days, batch=rel,
                 n_train=f["n_train"], L=f["L"], G=f["G"], X=f["X"], carry=f["carry"], median=f["median"],
                 B=f["B"], C=f["C"], X_coef_sign=f["X_coef_sign"], x_dropped=f["x_dropped"],
                 train_years=f["train_years"], tier="A", L_year=f["L_year"], L_vintage=f["L_vintage"],
                 rel_date_basis="asof")
        )
    df = pd.DataFrame(rows, columns=COLUMNS)
    write_with_hash(df, tmp_path, "primary")
    return df


def test_scorer_refuses_on_hash_mismatch(tmp_path, world):
    _fake_forecasts(tmp_path, world, range(2004, 2012))
    # untouched passes
    s = score_mod.score_mode("primary", world["store"], out_dir=tmp_path, root=tmp_path)
    assert s["n_years"] > 0
    # tamper with the frozen file
    p = tmp_path / "forecasts_primary.csv"
    txt = p.read_text()
    p.write_text(txt.replace(",", ",", 1) + " ")
    with pytest.raises(score_mod.HashMismatch):
        score_mod.score_mode("primary", world["store"], out_dir=tmp_path, root=tmp_path)
    # missing hash file also refuses
    (tmp_path / "forecasts_primary.sha256").unlink()
    with pytest.raises(score_mod.HashMismatch):
        score_mod.score_mode("primary", world["store"], out_dir=tmp_path, root=tmp_path)


def test_scorer_outputs_and_verdict_logic(tmp_path):
    w = make_world(seed=11, x_drives=True, kx=6.0, noise=0.2)
    df = _fake_forecasts(tmp_path, w, range(2004, 2017))
    s = score_mod.score_mode("primary", w["store"], out_dir=tmp_path, root=tmp_path)
    sc = pd.read_csv(tmp_path / "scores_primary.csv")
    rv = pd.read_csv(tmp_path / "revisions_primary.csv")
    assert len(sc) == len(df) == len(rv) == s["n_years"]
    assert s["n_batches"] == s["n_years"]
    # actual is first-release value from the batch vintage
    t = int(sc["year"].iloc[0])
    assert sc.loc[0, "actual"] == pytest.approx(w["truth"][t], abs=0.5)
    # gains recomputed by hand
    mae = {m: (sc[m] - sc["actual"]).abs().mean() for m in ("carry", "median", "B", "C")}
    assert s["gain_B_minus_C"] == pytest.approx(mae["B"] - mae["C"])
    assert s["gain_carry_minus_C"] == pytest.approx(mae["carry"] - mae["C"])
    assert s["gain_median_minus_C"] == pytest.approx(mae["median"] - mae["C"])
    # leave-one-year-out min is the min over drops
    drops = []
    for y in sc["year"]:
        r = sc[sc["year"] != y]
        drops.append(((r["B"] - r["actual"]).abs().mean() - (r["C"] - r["actual"]).abs().mean()))
    assert s["loyo_min_B_minus_C"] == pytest.approx(min(drops))
    assert s["median_lead_days"] == pytest.approx(sc["days_gained"].median())
    assert s["verdict"].split(" (")[0] in {"worth independent replication", "inconclusive", "no support"}
    assert s["manifest_ok"] is False  # no manifest in tmp dir


def test_verdict_rules():
    base = dict(n_years=10, n_batches=10, gain_B_minus_C=1.0, gain_carry_minus_C=1.0, gain_median_minus_C=1.0,
                x_positive_count=8,
                **{f"{k}_min_{g}": 0.5 for k in ("loyo", "lobo") for g in ("B_minus_C", "carry_minus_C", "median_minus_C")})
    assert score_mod.verdict(base).startswith("worth")
    assert score_mod.verdict({**base, "n_years": 7}).startswith("inconclusive")
    assert score_mod.verdict({**base, "n_batches": 7}).startswith("inconclusive")
    assert score_mod.verdict({**base, "gain_median_minus_C": -0.1}).startswith("no support")
    assert score_mod.verdict({**base, "x_positive_count": 3}).startswith("no support")
    assert score_mod.verdict({**base, "lobo_min_B_minus_C": -0.1}).startswith("inconclusive")
