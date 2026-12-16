"""Point-in-time feature and target tests on SYNTHETIC fixtures (tests/test_pipeline_synthetic.py)."""
import numpy as np
import pandas as pd
import pytest
import yaml

from src.asof import LeakageError, validate_store
from src.features import curve, labor, prices
from src.features.calendar import decision_dates, decision_ts, last_weekday, shift_decision_date
from src.features.design import AUX, FWD, build_features, build_targets, make_cp_feature_fn
from src.features.pit import PointInTime
from src.ingestion import common as C
from tests.test_pipeline_synthetic import HOLDOUT, REPO, synthetic_world  # noqa: F401


def _cfg(name="C1"):
    return yaml.safe_load((REPO / "experiments" / name / "config.yaml").read_text())


def test_decision_dates_are_last_weekdays_before_holdout():
    dd = decision_dates("1990-01-01", HOLDOUT - pd.Timedelta(days=1))
    assert set(dd.month) == {1, 4, 7, 10}
    assert (dd.day_of_week < 5).all() and dd.max() < HOLDOUT
    assert all((d + pd.offsets.BDay(1)).month != d.month for d in dd)
    assert last_weekday(2022, 7) == pd.Timestamp("2022-07-29")          # 2022-07-31 is a Sunday
    assert shift_decision_date(pd.Timestamp("2021-07-30"), 12) == pd.Timestamp("2022-07-29")


def test_svensson_formula_matches_published_columns(synthetic_world):
    root, world, tr = synthetic_world
    pit = PointInTime(C.read_store(root))
    p = pd.DataFrame({k: pit.final(f"GSW_{k}") for k in curve.PARAMS})
    y = pd.DataFrame({n: pit.final(f"GSW_SVENY{n:02d}") for n in (1, 2, 5)})
    out = curve.check_svensson(p, y)
    assert out["share_over_tol"] == 0.0 and out["n_compared"] > 1000
    with pytest.raises(curve.CurveContractError):
        curve.check_svensson(p, y * 100.0)                                # wrong units are caught


def test_r1q_pieces_telescope_to_rx12(synthetic_world):
    root, world, tr = synthetic_world
    cf = world.curve
    dd = decision_dates("1990-01-01", "2010-12-31")
    for i in (3, 40, 77):
        t = dd[i]
        legs = [cf.loc[shift_decision_date(t, 3 * j)] for j in range(5)]
        total = sum(curve.piece(legs[j], legs[j + 1], j) for j in range(4))
        rx12 = 2 * curve.svensson(legs[0], 2) - curve.svensson(legs[4], 1) - curve.svensson(legs[0], 1)
        assert abs(total - float(rx12)) < 1e-9
    # and r1q is the equal-weight average of the four live trades' quarter returns
    a, b = cf.loc[dd[10]], cf.loc[dd[11]]
    assert abs(curve.r1q_from_params(a, b) - np.mean([curve.piece(a, b, j) for j in range(4)])) < 1e-12


def test_targets_respect_the_holdout(synthetic_world):
    root, world, tr = synthetic_world
    pit = PointInTime(C.read_store(root))
    dd = decision_dates("2022-01-01", "2023-12-31")
    tg = build_targets(pit, dd, _cfg(), HOLDOUT)
    assert tg.loc[pd.Timestamp("2022-10-31"), "rx12"] == pytest.approx(world.planted[pd.Timestamp("2022-10-31")],
                                                                       abs=1e-3)
    assert tg.loc[tg.index >= pd.Timestamp("2023-01-01"), "rx12"].isna().all()
    assert tg.loc[tg["target_end"] >= HOLDOUT, ["rx12", "rx2", "rx3", "rx4", "rx5"]].isna().all().all()
    assert np.isnan(tg.loc[pd.Timestamp("2023-10-31"), "r1q"])
    assert np.isfinite(tg.loc[pd.Timestamp("2023-07-31"), "r1q"])


def _truncate(store, ts):
    return store[store["available_at"] <= ts].copy()


def test_features_are_point_in_time(synthetic_world):
    """Features at a decision date are identical when built from the full store and from the store truncated to rows
    available at decision_ts; a future-dated revision does not change them."""
    root, world, tr = synthetic_world
    store = C.read_store(root)
    cfg = _cfg("C2")
    mapping = cfg["mapping_proposal"]
    for d in (pd.Timestamp("1996-04-30"), pd.Timestamp("2009-01-30"), pd.Timestamp("2021-10-29")):
        ts = decision_ts(d)
        full = build_features(PointInTime(store), pd.DatetimeIndex([d]), cfg, mapping)
        trunc = build_features(PointInTime(_truncate(store, ts)), pd.DatetimeIndex([d]), cfg, mapping)
        pd.testing.assert_frame_equal(full, trunc)
        # a revision of every series' latest observation, published one day after the decision
        rev = store.sort_values("obs_date").groupby("series_id").tail(1).copy()
        later = ts + pd.Timedelta(days=1)
        rev["value"] = rev["value"] * 1.5 + 1.0
        rev["realtime_start"] = rev["available_at"] = rev["ingested_at"] = later
        s2 = pd.concat([store, rev], ignore_index=True)
        validate_store(s2)
        pd.testing.assert_frame_equal(full, build_features(PointInTime(s2), pd.DatetimeIndex([d]), cfg, mapping))
        assert (full["curve_date"] <= ts).all()


@pytest.mark.parametrize("name", ["C1", "C2"])
def test_c_rule_uses_the_published_one_decimal_change_through_build_features(synthetic_world, name):
    """Director decisions 8 and 9 (audit R1, R3), through build_features with each confirmatory config: a core 12-month
    change of 3.04 gives C = 0 and 3.06 gives C = 1 (K = C for C2); an exact tie of 3.05 rounds up in decimal arithmetic
    although the change computed in binary floating point is just below 3.05. The unrounded reading gives C = 1 for
    3.04, so the test separates the two readings."""
    root, world, tr = synthetic_world
    store = C.read_store(root)
    cfg = _cfg(name)
    assert cfg["features"]["C"]["rounding"] == "one_decimal"
    mapping = cfg["mapping_proposal"] if name == "C2" else None
    dates = pd.DatetimeIndex([pd.Timestamp("2000-01-31"), pd.Timestamp("2005-01-31"), pd.Timestamp("2010-01-29")])
    pit0 = PointInTime(store)
    core = store["series_id"] == prices.CPI_CORE
    for d, level in zip(dates, (103.04, 103.06, 103.05)):     # base level 100.0 twelve months earlier
        month = prices.cpi_at(pit0, decision_ts(d))["core_month"]
        for obs, v in ((month - pd.DateOffset(months=12), 100.0), (month, level)):
            sel = core & (store["obs_date"] == obs)
            assert sel.any()
            store.loc[sel, "value"] = v
    feats = build_features(PointInTime(store), dates, cfg, mapping)
    assert feats["core_g12_published"].tolist() == [3.0, 3.1, 3.1]
    assert feats["C"].tolist() == [0.0, 1.0, 1.0]
    if name == "C2":
        assert feats["K"].tolist() == [0.0, 1.0, 1.0]
    tie = float(feats["core_g12"].iloc[2])
    assert tie < 3.05 and np.floor(tie * 10.0 + 0.5) / 10.0 == 3.0     # what binary half-up would have given
    unrounded = dict(cfg, features=dict(cfg["features"], C=dict(cfg["features"]["C"], rounding="none")))
    assert build_features(PointInTime(store), dates, unrounded, mapping)["C"].tolist() == [1.0, 1.0, 1.0]


def test_published_change_rounds_half_up_in_decimal_arithmetic():
    from src.regimes.core_cpi import published_pct_change
    assert published_pct_change(204.1, 200.0) == 2.1          # binary: 2.0499999999999963
    assert published_pct_change(103.05, 100.0) == 3.1        # binary: 3.049999999999997
    assert published_pct_change(103.04, 100.0) == 3.0 and published_pct_change(103.06, 100.0) == 3.1
    assert published_pct_change(96.95, 100.0) == -3.1        # ROUND_HALF_UP: a tie goes away from zero
    assert np.isnan(published_pct_change(np.nan, 100.0)) and np.isnan(published_pct_change(101.0, 0.0))


def test_w_uses_only_quarters_released_before_the_decision(synthetic_world):
    root, world, tr = synthetic_world
    store = C.read_store(root)
    pit = PointInTime(store)
    rows = store[(store["series_id"] == labor.D1) & (store["obs_date"] == pd.Timestamp("2012-10-01"))]
    rel = rows["available_at"].iloc[0]
    before = labor.w_at(pit, rel - pd.Timedelta(minutes=1))
    after = labor.w_at(pit, rel)
    assert before["W_quarter"] == pd.Timestamp("2012-07-01")
    assert after["W_quarter"] == pd.Timestamp("2012-10-01")
    # W equals the expanding standardization of every W_raw known at the decision date, winsorized at 3
    hist = labor.w_history(pit.series(labor.D1, rel), pit.series(labor.MED, rel))
    z = (hist["w_raw"].iloc[-1] - hist["w_raw"].mean()) / hist["w_raw"].std(ddof=1)
    assert after["W"] == pytest.approx(float(np.clip(z, -3, 3)))
    # the synthetic world plants W_raw(q) = s(q) exactly: check the sign convention (first decile below median growth
    # gives positive W)
    d1 = world.series[labor.D1]
    med = world.series[labor.MED]
    q, q4 = pd.Timestamp("2012-10-01"), pd.Timestamp("2011-10-01")
    expect = -100 * ((np.log(d1[q]) - np.log(d1[q4])) - (np.log(med[q]) - np.log(med[q4])))
    assert after["W_raw"] == pytest.approx(expect)


def test_cp_feature_fn_never_sees_test_row_outcomes(synthetic_world):
    root, world, tr = synthetic_world
    pit = PointInTime(C.read_store(root))
    cfg = _cfg()
    dd = decision_dates("1995-01-01", "2005-12-31")
    data = build_features(pit, dd, cfg).join(build_targets(pit, dd, cfg, HOLDOUT))
    train, test = data.iloc[:30].copy(), data.iloc[[40]].drop(columns=["rx12"]).copy()
    fn = make_cp_feature_fn()
    tr1, te1 = fn(train, test)
    poisoned = test.copy()
    poisoned[AUX] = 1e6
    poisoned["cp"] = -1e6
    tr2, te2 = fn(train, poisoned)
    assert te1["cp"].iloc[0] == pytest.approx(te2["cp"].iloc[0])
    assert not set(AUX) & set(te1.columns) and not set(AUX) & set(tr1.columns)
    pd.testing.assert_series_equal(tr1["cp"], tr2["cp"])
    # changing a training outcome changes gamma (the factor is estimated on training rows)
    t3 = train.copy()
    t3.iloc[0, t3.columns.get_loc("rx3")] += 5.0
    assert fn(t3, test)[1]["cp"].iloc[0] != pytest.approx(te1["cp"].iloc[0])


def test_q_ce_matches_a_hand_computation(synthetic_world):
    root, world, tr = synthetic_world
    store = C.read_store(root)
    pit = PointInTime(store)
    mapping = _cfg("C2")["mapping_proposal"]
    d = pd.Timestamp("2015-07-31")
    ts = decision_ts(d)
    got = prices.q_ce_at(pit, ts, mapping)
    ce = store[store["source"] == "BLS_CE_QUINTILE_SHARES"]
    year = ce.loc[ce["available_at"] <= ts, "obs_date"].max()
    assert got["ce_year"] == year and got["ce_documented"]

    def share(items, q):
        tot = world.series[f"CE_TOTAL_{q}"][year]
        return sum(world.series[f"CE_{i}_{q}"][year] for i in items) / tot

    def g12(name):
        cpi = store[(store["series_id"] == name) & (store["available_at"] <= ts)]
        m = cpi["obs_date"].max()
        s = world.series[name]
        return 100 * (s[m] / s[m - pd.DateOffset(months=12)] - 1)
    q = 0.0
    mapped_lo = mapped_hi = 0.0
    for g, spec in mapping["groups"].items():
        lo, hi = share(spec["ce_items"], "Q1"), share(spec["ce_items"], "Q5")
        mapped_lo, mapped_hi = mapped_lo + lo, mapped_hi + hi
        q += (lo - hi) * g12(spec["cpi"])
    q += ((1 - mapped_lo) - (1 - mapped_hi)) * g12(mapping["residual"]["cpi"])
    assert got["q_CE"] == pytest.approx(q, rel=1e-9)


def test_as_of_lookahead_guard_still_fires():
    rows = pd.DataFrame({"available_at": [pd.Timestamp("2020-01-10"), pd.Timestamp("2020-03-10")]})
    from src.asof import assert_no_lookahead
    with pytest.raises(LeakageError):
        assert_no_lookahead(rows, pd.Timestamp("2020-02-01"))
