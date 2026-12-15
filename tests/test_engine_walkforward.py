"""Engine tests for src/models/walkforward.py (builder, Wave 4). All data are synthetic and dated before the holdout."""
import numpy as np
import pandas as pd
import pytest

from src.asof import LeakageError
from src.evaluation import inference as inf
from src.models import walkforward as wf


def _quarterly(n, start="1900-01-31", seed=0, b=0.8, h=4, noise=0.5, c_share=None):
    """Decision dates every three months; y = 0.5 + 0.3 b1 + b x + e, e a sum of h one-period shocks (overlap)."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range(start, periods=n, freq="3ME")
    x = rng.standard_normal(n)
    b1 = rng.standard_normal(n)
    shocks = rng.standard_normal(n + h) * noise / np.sqrt(h)
    e = np.array([shocks[t + 1: t + h + 1].sum() for t in range(n)])
    df = pd.DataFrame({"y": 0.5 + 0.3 * b1 + b * x + e, "b1": b1, "x": x}, index=dates)
    if c_share is not None:
        df["C"] = (rng.random(n) < c_share).astype(int)
    return df


def _start_after(n_train):
    return lambda train, test_date: len(train) >= n_train


def test_planted_coefficient_recovered_through_walk_forward():
    df = _quarterly(400, seed=1)
    res = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(40), cw_lags=6)
    last = res.coefs_unrestricted.iloc[-1]
    # standard error of the final-window fit, Newey-West with 6 lags (overlap of 3)
    tr = df[df.index + pd.DateOffset(months=12) < res.predictions.index[-1]]
    X = np.column_stack([np.ones(len(tr)), tr["b1"], tr["x"]])
    beta = np.linalg.lstsq(X, tr["y"].to_numpy(), rcond=None)[0]
    se = np.sqrt(np.diag(inf.newey_west_cov(X, tr["y"].to_numpy() - X @ beta, 6)))
    np.testing.assert_allclose(last[["const", "b1", "x"]].to_numpy(), beta, atol=1e-10)
    assert abs(last["x"] - 0.8) < 4 * se[2]
    assert abs(last["b1"] - 0.3) < 4 * se[1]
    assert res.oos_r2 > 0 and res.clark_west["p_value"] < 0.01


def test_training_windows_respect_the_embargo():
    df = _quarterly(120, start="1950-01-01", seed=2)
    df.index = pd.date_range("1950-01-01", periods=120, freq="QS-JAN")   # date + 12 months lands on an origin
    res = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(20))
    pos = {d: i for i, d in enumerate(df.index)}
    for d, row in res.predictions.iterrows():
        assert row["train_end"] + pd.DateOffset(months=12) < d
        assert row["n_train"] == pos[d] - 4            # origins 0..t-5: the origin four quarters back is excluded
    # an embargo longer than one quarter (but shorter than two) drops exactly one more origin
    with_embargo = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(20), embargo_days=100)
    for d, row in with_embargo.predictions.iterrows():
        assert row["n_train"] == pos[d] - 5


def test_embargo_check_is_called(monkeypatch):
    calls = []

    def spy(train_end, test_start, horizon_months, embargo_days=0):
        calls.append((train_end, test_start, horizon_months, embargo_days))
        raise LeakageError("planted")

    monkeypatch.setattr(wf, "assert_embargo", spy)
    with pytest.raises(LeakageError):
        wf.walk_forward(_quarterly(60, seed=3), "y", ["b1"], ["x"], 12, _start_after(10))
    assert calls and calls[0][2] == 12


def test_unrealized_targets_are_not_used_for_training_or_scoring():
    df = _quarterly(100, seed=4)
    df.iloc[-6:, df.columns.get_loc("y")] = np.nan
    df.iloc[30, df.columns.get_loc("y")] = np.nan
    res = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(20))
    assert res.n_test == res.predictions["y"].notna().sum()
    assert res.predictions["f_unrestricted"].notna().all()       # forecasts are still made
    d35 = df.index[35]
    assert res.predictions.loc[d35, "n_train"] == (35 - 4) - 1     # origins 0..30, less row 30 (no target)


def test_first_origin_rule_counts_nonoverlapping_condition_origins():
    df = _quarterly(200, seed=5, c_share=0.4)
    rule = wf.min_nonoverlapping_rule(10, 12, condition=lambda tr: tr["C"] == 0)
    res = wf.walk_forward(df, "y", ["b1", "C"], ["x"], 12, rule)

    def brute(dates):
        # largest set of C = 0 origins at least 12 months apart, by dynamic programming
        dates = list(dates)
        best = [0] * (len(dates) + 1)
        for i in range(len(dates) - 1, -1, -1):
            j = i + 1
            while j < len(dates) and dates[j] < dates[i] + pd.DateOffset(months=12):
                j += 1
            best[i] = max(best[i + 1], 1 + best[j])
        return best[0]

    expected = None
    for d in df.index:
        train = df[df.index + pd.DateOffset(months=12) < d]
        if len(train) and brute(train.index[train["C"] == 0]) >= 10:
            expected = d
            break
    assert res.first_origin == expected
    assert res.predictions.index[0] == expected


def test_holdout_dates_are_refused():
    df = _quarterly(40, start="2015-01-31", seed=6)                 # runs into 2024
    with pytest.raises(wf.HoldoutError):
        wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(8))
    df = df[df.index < wf.holdout_start()]
    with pytest.raises(wf.HoldoutError):                            # 2023 targets reach the holdout
        wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(8))
    reaches = df.index + pd.DateOffset(months=12) >= wf.holdout_start()
    df.loc[reaches, "y"] = np.nan
    wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(8))   # unrealized 2023 targets are fine


def test_allow_holdout_requires_gate_3(monkeypatch, tmp_path):
    monkeypatch.setattr(wf, "GATE_3", tmp_path / "gate_3.yaml")
    with pytest.raises(wf.HoldoutError):
        wf.walk_forward(_quarterly(40, seed=7), "y", ["b1"], ["x"], 12, _start_after(8), allow_holdout=True)


def test_feature_fn_sees_only_embargoed_training_rows_and_no_test_target():
    df = _quarterly(80, seed=8)
    seen = []

    def feature_fn(train, test):
        assert "y" not in test.columns
        assert train.index.max() + pd.DateOffset(months=12) < test.index[0]
        mu, sd = train["x"].mean(), train["x"].std()
        train["xz"] = (train["x"] - mu) / sd
        test["xz"] = (test["x"] - mu) / sd
        seen.append(test.index[0])
        return train, test

    res = wf.walk_forward(df, "y", ["b1"], ["xz"], 12, _start_after(20), feature_fn=feature_fn)
    assert seen == list(res.predictions.index)


def test_shuffled_target_placebo_has_no_walk_forward_skill():
    df = _quarterly(240, seed=9)
    df["y"] = np.random.default_rng(10).permutation(df["y"].to_numpy())
    res = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(40))
    assert res.oos_r2 < 0.02 and res.clark_west["p_value"] > 0.05


def test_leave_one_cycle_out_returns_one_row_per_policy_cycle():
    df = _quarterly(152, start="1985-01-31", seed=11, noise=1.0)      # through 2022-10, targets realized by 2023-10
    assert df.index.max() == pd.Timestamp("2022-10-31")
    rule = wf.min_nonoverlapping_rule(10, 12)
    loco = wf.leave_one_cycle_out(df, "y", ["b1"], ["x"], 12, rule, cw_lags=6)
    cycles = wf.load_policy_cycles()
    t = loco.table
    assert list(t["cycle"]) == [c["name"] for c in cycles]
    for c, row in zip(cycles, t.itertuples()):
        inside = ((df.index >= c["start"]) & (df.index <= c["end"])).sum()
        assert row.n_dropped == inside
        assert row.status == "ok"
        res = loco.results[c["name"]]
        assert not ((res.predictions.index >= c["start"]) & (res.predictions.index <= c["end"])).any()
        assert row.oos_r2 == res.oos_r2
    assert (t["oos_r2"] > 0).all() and (t["beta_x"] > 0).all()        # a planted effect survives every deletion
    window = wf.leave_one_cycle_out(df, "y", ["b1"], ["x"], 12, rule, cw_lags=6, drop="window")
    assert (window.table["n_dropped"] >= t["n_dropped"]).all()


def test_leave_one_cycle_out_records_cycles_without_forecasts():
    df = _quarterly(60, start="1990-01-31", seed=12)
    rule = wf.min_nonoverlapping_rule(12, 12)                          # needs twelve years of training
    cycles = [{"name": "early", "start": pd.Timestamp("1990-01-01"), "end": pd.Timestamp("1994-12-31")}]
    loco = wf.leave_one_cycle_out(df, "y", ["b1"], ["x"], 12, rule, cycles=cycles)
    assert loco.table.loc[0, "status"].startswith("no forecasts") and "early" not in loco.results


def test_leaky_feature_fn_is_refused():
    df = _quarterly(60, seed=13)

    def leaky(train, test):                      # reaches past the embargoed window through the closure
        return df.loc[: test.index[0] - pd.Timedelta(days=1)].copy(), test

    with pytest.raises(LeakageError):
        wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(10), feature_fn=leaky)


def test_feature_fn_path_matches_fixed_feature_path():
    df = _quarterly(90, seed=14)
    df.iloc[40, df.columns.get_loc("b1")] = np.nan
    a = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(20))
    b = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(20), feature_fn=lambda tr, te: (tr, te))
    pd.testing.assert_frame_equal(a.predictions, b.predictions)
    pd.testing.assert_frame_equal(a.coefs_unrestricted, b.coefs_unrestricted)
    assert a.clark_west == b.clark_west
