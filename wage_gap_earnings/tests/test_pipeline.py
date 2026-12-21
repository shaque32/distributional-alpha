"""Tests (a)-(f) from the developer brief plus guards. All data SYNTHETIC."""
import os

import numpy as np
import pandas as pd
import pytest

import features
import forecast
import make_synthetic
import ridge
import score
from common import SealedError, check_vintage
from conftest import RELEASES, SYN


# (a) removing future rows leaves earlier predictions unchanged
def test_removing_future_rows_leaves_earlier_predictions(plant, tmp_path):
    cut = pd.Timestamp("2016-01-01")
    frame = plant["frame"]
    f2 = frame[pd.to_datetime(frame["T"]) < cut]
    lab2 = plant["labels"][plant["labels"]["adsh"].isin(f2["adsh"])]
    p = tmp_path / "labels_trunc.csv"
    lab2.to_csv(p, index=False)
    pred2, _ = forecast.run_forecast(f2, str(p))
    full = plant["pred"]
    full = full[pd.to_datetime(full["T"]) < cut]
    key = ["adsh", "model"]
    a = full.sort_values(key).reset_index(drop=True)
    b = pred2.sort_values(key).reset_index(drop=True)
    assert len(a) > 1000 and len(a) == len(b)
    assert (a["adsh"].values == b["adsh"].values).all()
    np.testing.assert_array_equal(a["yhat"].values, b["yhat"].values)
    assert (a["n_train"].values == b["n_train"].values).all()


# (b) a label filed on/after a refit date never enters that refit
def test_labels_on_or_after_refit_never_enter(plant):
    assert plant["audit"]
    for rec in plant["audit"]:
        assert pd.isna(rec["max_next_filed"]) or rec["max_next_filed"] < rec["cutoff"]
    pr = plant["pred"]
    assert (pd.to_datetime(pr["latest_train_label_date"]) < pd.to_datetime(pr["refit_date"])).all()


def test_boundary_label_excluded_from_that_refit(plant, tmp_path):
    lab = plant["labels"].copy()
    elig = plant["frame"][plant["frame"]["model_eligible"]]
    target = lab[(lab["label_status"] == "scored") & lab["adsh"].isin(elig["adsh"])].iloc[0]["adsh"]
    lab.loc[lab["adsh"] == target, "next_filed"] = "2015-01-01"   # filed exactly on a refit date
    p = tmp_path / "labels_boundary.csv"
    lab.to_csv(p, index=False)
    audit = []
    forecast.run_forecast(plant["frame"], str(p), audit=audit)
    by = {r["cutoff"]: r["adsh"] for r in audit}
    assert target not in by[pd.Timestamp("2015-01-01")]
    assert target in by[pd.Timestamp("2015-04-01")]
    assert target not in set(forecast.labels_before(str(p), "2015-01-01")["adsh"])


def test_leaky_loader_is_caught(plant, monkeypatch):
    def leaky(path, cutoff, audit=None):
        lab = pd.read_csv(path, dtype={"adsh": str})
        lab["next_filed"] = pd.to_datetime(lab["next_filed"])
        return lab[lab["label_status"] == "scored"][["adsh", "next_filed", "Y"]]
    monkeypatch.setattr(forecast, "labels_before", leaky)
    with pytest.raises(AssertionError):
        forecast.run_forecast(plant["frame"], os.path.join(plant["dir"], "labels.csv"))


def test_small_refits_skipped_and_logged(tmp_path):
    d = make_synthetic.make(str(tmp_path / "small"), gamma=0.3, seed=3, n_issuers=60, releases=RELEASES)
    inputs = pd.read_csv(os.path.join(d, "inputs.csv"), dtype={"cik": str, "adsh": str, "sic": str})
    fr = features.build_frame(inputs, os.path.join(d, "sic_to_wage.csv"), os.path.join(d, "wage_dev_cells.csv"),
                              RELEASES, os.path.join(d, "E.txt"))
    pred, log = forecast.run_forecast(fr, os.path.join(d, "labels.csv"))
    sk = log[log["status"] == "skipped_lt_500"]
    assert len(sk) > 0 and (sk["n_train"] < 500).all()
    assert not set(sk["quarter"]) & set(pred["quarter"])
    assert (pred["n_train"] >= 500).all()


# (c) sealed date / vintage refused, before any wage file is read
def test_sealed_date_refused_before_reading(plant):
    inputs = pd.read_csv(os.path.join(plant["dir"], "inputs.csv"), dtype={"cik": str, "adsh": str, "sic": str})
    inputs.loc[0, "T"] = "2019-03-29"
    with pytest.raises(SealedError):
        features.build_frame(inputs, "/nonexistent/map.csv", "/nonexistent/wage.csv", "/nonexistent/rel.csv",
                             "2018-12-31")
    with pytest.raises(SealedError):
        features.parse_E("2019-03-29")
    with pytest.raises(SealedError):
        features.parse_E("2024-02-01")


def test_sealed_vintage_refused_before_reading(tmp_path):
    for v in ("M2018", "M2019", "M2023"):
        with pytest.raises(SealedError):
            check_vintage(v)
        with pytest.raises(SealedError):
            features.load_wage_cells("/nonexistent/wage.csv", ["M2017", v])   # SealedError, not FileNotFound
    check_vintage("M2017")
    w = pd.DataFrame([{"industry": "991000", "naics4": "9910", "industry_title": "SYNTHETIC", "vintage": "M2018",
                       "naics_version": "NAICS2017", "release_date": "2019-03-29", "W": 3, "D": 0.5, "G": 0,
                       "eligible": True, "level": "4-digit"}])
    p = tmp_path / "SYNTHETIC_wage_with_sealed.csv"
    w.to_csv(p, index=False)
    with pytest.raises(SealedError):
        features.load_wage_cells(str(p), ["M2017"])


def test_sealed_label_dates_refused_in_scoring(plant):
    lab = plant["labels"].copy()
    lab.loc[lab.index[0], "next_filed"] = "2019-04-02"
    with pytest.raises(SealedError):
        score.score(plant["pred"], lab, plant["frame"], draws=10)


def test_vintage_rule_same_day_release():
    rel = features.load_releases(RELEASES)
    v, nv, _ = features.vintage_at(pd.to_datetime(["2013-03-28", "2013-03-29", "2018-12-01", "2012-03-26"]), rel)
    assert list(v[:3]) == ["M2011", "M2012", "M2017"] and v[3] is None
    assert list(nv[:3]) == ["NAICS2007", "NAICS2012", "NAICS2017"]


def test_frame_eligibility(plant):
    f = plant["frame"][plant["frame"]["model_eligible"]]
    T = pd.to_datetime(f["T"])
    assert T.min() >= pd.Timestamp("2012-03-27")
    assert T.max() <= pd.Timestamp("2018-12-31") - pd.Timedelta(days=180)
    assert (f["countryba"] == "US").all() and f["G"].notna().all() and (f["map_status"] == "accepted").all()
    assert set(f["vintage"]) <= {f"M{y}" for y in range(2011, 2018)}
    reasons = set(plant["frame"]["model_reason"])
    assert {"mapping_rejected", "no_wage_cell", "not_domestic"} <= reasons


# (d) ridge matches closed form with unpenalized intercept
def test_ridge_closed_form():
    rng = np.random.default_rng(0)
    n = 60
    X = np.column_stack([rng.normal(size=n), rng.normal(2, 3, n), np.full(n, 7.0), rng.normal(size=n)])
    X[:, 3] = X[:, 0] * X[:, 1]
    y = 1.5 + X[:, 0] - 0.2 * X[:, 1] + rng.normal(0, 0.1, n)
    lam = 0.001
    fit = ridge.ridge_fit(X, y, lam)
    assert list(fit["keep"]) == [True, True, False, True]
    keep = [0, 1, 3]
    Z = (X[:, keep] - X[:, keep].mean(0)) / X[:, keep].std(0)
    A = np.column_stack([np.ones(n), Z])
    Pen = np.diag([0.0] + [lam] * 3)
    theta = np.linalg.solve(A.T @ A / n + Pen, A.T @ y / n)
    assert np.isclose(fit["a"], theta[0])
    np.testing.assert_allclose(fit["b"], theta[1:], rtol=1e-10, atol=1e-12)
    np.testing.assert_allclose(ridge.ridge_predict(fit, X), A @ theta, rtol=1e-10)
    # objective is minimized: perturbations increase it
    def obj(a, b):
        return np.mean((y - a - Z @ b) ** 2) + lam * np.sum(b ** 2)
    base = obj(theta[0], theta[1:])
    for k in range(4):
        e = np.zeros(4); e[k] = 1e-4
        t = theta + e
        assert obj(t[0], t[1:]) > base


def test_unseen_industry_zero_contribution():
    rng = np.random.default_rng(1)
    n = 200
    df = pd.DataFrame({"S": rng.normal(size=n), "margin": rng.normal(size=n), "growth": rng.normal(size=n),
                       "size": rng.normal(size=n), "pos": rng.integers(1, 5, n),
                       "industry": rng.choice(["A", "B", "C"], n), "W": rng.normal(size=n), "G": rng.normal(size=n)})
    y = df["S"].to_numpy() + rng.normal(size=n)
    m = ridge.FittedModel("C", df, y)
    new = df.iloc[:5].copy()
    new["industry"] = "ZZZ"
    got = m.predict(new)
    X = ridge.design(new, "C", m.industries).to_numpy()
    k = m.fit["keep"]
    Z = (X[:, k] - m.fit["mean"][k]) / m.fit["sd"][k]
    names = np.array(m.columns)[k]
    Z[:, [c.startswith("ind_") or c.startswith("indS_") for c in names]] = 0
    np.testing.assert_allclose(got, m.fit["a"] + Z @ m.fit["b"])
    assert set(ridge.design(df, "C0", ["A"]).columns) - set(ridge.design(df, "B", ["A"]).columns) == {"G"}
    assert set(ridge.design(df, "C", ["A"]).columns) - set(ridge.design(df, "B", ["A"]).columns) == {"G", "SxG"}


# (e) synthetic plant and null
def test_plant_detected(plant):
    res = plant["res"][0]
    assert res["primary_bp"] > 0
    assert res["primary_ci95"][0] > 0
    assert res["mae_bp"]["C"] < res["mae_bp"]["B"] < res["mae_bp"]["P"]
    assert res["C_vs_C0_bp"] > 0


def test_null_near_zero(plant, null):
    r0, r1 = null["res"][0], plant["res"][0]
    assert abs(r0["primary_bp"]) < 0.1 * r1["primary_bp"]
    assert r0["primary_ci95"][0] <= 0 <= r0["primary_ci95"][1]


def test_scoring_outputs(plant):
    res, quarterly, lovo, miss, sc = plant["res"]
    assert (sc["label_status"] == "scored").all()
    assert res["n_quarters"] == len(quarterly) and res["n_full_blocks"] == res["n_quarters"] // 4
    assert np.isclose(res["primary_bp"], quarterly["d"].mean())
    assert np.isclose(res["mae_bp"]["B"] - res["mae_bp"]["C"], res["primary_bp"])
    assert len(lovo) == sc["vintage"].nunique()
    assert set(miss) == {"industry", "quarter", "G_tercile"}
    assert 0 < res["missing_label_rate_overall"] < 1
    assert 0 <= res["SxG_residual_variance_share"] <= 1


# (f) bootstrap reproducible with seed
def test_bootstrap_reproducible():
    a = score.block_bootstrap_idx(21, draws=10_000, seed=20261221)
    b = score.block_bootstrap_idx(21, draws=10_000, seed=20261221)
    c = score.block_bootstrap_idx(21, draws=10_000, seed=1)
    assert a.shape == (10_000, 21)
    np.testing.assert_array_equal(a, b)
    assert not np.array_equal(a, c)
    assert (np.diff(a[:, :4], axis=1) == 1).all()          # first block is 4 consecutive quarters
    assert a.max() == 20 and a.min() == 0
    v = np.random.default_rng(5).normal(size=21)
    assert score.ci(v, a) == score.ci(v, b)
