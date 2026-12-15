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
    res = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(40), cw_lags=6, embargo_days=0)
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
    res = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(20), embargo_days=0)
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
        wf.walk_forward(_quarterly(60, seed=3), "y", ["b1"], ["x"], 12, _start_after(10), embargo_days=0)
    assert calls and calls[0][2] == 12


def test_unrealized_targets_are_not_used_for_training_or_scoring():
    df = _quarterly(100, seed=4)
    df.iloc[-6:, df.columns.get_loc("y")] = np.nan
    df.iloc[30, df.columns.get_loc("y")] = np.nan
    res = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(20), embargo_days=0)
    assert res.n_test == res.predictions["y"].notna().sum()
    assert res.predictions["f_unrestricted"].notna().all()       # forecasts are still made
    d35 = df.index[35]
    assert res.predictions.loc[d35, "n_train"] == (35 - 4) - 1     # origins 0..30, less row 30 (no target)


def test_first_origin_rule_counts_nonoverlapping_condition_origins():
    df = _quarterly(200, seed=5, c_share=0.4)
    rule = wf.min_nonoverlapping_rule(10, 12, condition=lambda tr: tr["C"] == 0)
    res = wf.walk_forward(df, "y", ["b1", "C"], ["x"], 12, rule, embargo_days=0)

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
        wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(8), embargo_days=0)
    df = df[df.index < wf.holdout_start()]
    with pytest.raises(wf.HoldoutError):                            # 2023 targets reach the holdout
        wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(8), embargo_days=0)
    reaches = df.index + pd.DateOffset(months=12) >= wf.holdout_start()
    df.loc[reaches, "y"] = np.nan
    wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(8), embargo_days=0)   # unrealized 2023 targets are fine


def test_allow_holdout_requires_gate_3(monkeypatch, tmp_path):
    monkeypatch.setattr(wf, "GATE_3", tmp_path / "gate_3.yaml")
    with pytest.raises(wf.HoldoutError):
        wf.walk_forward(_quarterly(40, seed=7), "y", ["b1"], ["x"], 12, _start_after(8), allow_holdout=True,
                        embargo_days=0)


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

    res = wf.walk_forward(df, "y", ["b1"], ["xz"], 12, _start_after(20), feature_fn=feature_fn, embargo_days=0)
    assert seen == list(res.predictions.index)


def test_shuffled_target_placebo_has_no_walk_forward_skill():
    df = _quarterly(240, seed=9)
    df["y"] = np.random.default_rng(10).permutation(df["y"].to_numpy())
    res = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(40), embargo_days=0)
    assert res.oos_r2 < 0.02 and res.clark_west["p_value"] > 0.05


def test_leave_one_cycle_out_returns_one_row_per_policy_cycle():
    df = _quarterly(152, start="1985-01-31", seed=11, noise=1.0)      # through 2022-10, targets realized by 2023-10
    assert df.index.max() == pd.Timestamp("2022-10-31")
    rule = wf.min_nonoverlapping_rule(10, 12)
    loco = wf.leave_one_cycle_out(df, "y", ["b1"], ["x"], 12, rule, cw_lags=6, drop="origin", embargo_days=0)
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
    window = wf.leave_one_cycle_out(df, "y", ["b1"], ["x"], 12, rule, cw_lags=6, drop="window", embargo_days=0)
    assert (window.table["n_dropped"] >= t["n_dropped"]).all()


def test_leave_one_cycle_out_records_cycles_without_forecasts():
    df = _quarterly(60, start="1990-01-31", seed=12)
    rule = wf.min_nonoverlapping_rule(12, 12)                          # needs twelve years of training
    cycles = [{"name": "early", "start": pd.Timestamp("1990-01-01"), "end": pd.Timestamp("1994-12-31")}]
    loco = wf.leave_one_cycle_out(df, "y", ["b1"], ["x"], 12, rule, cycles=cycles, embargo_days=0)
    assert loco.table.loc[0, "status"].startswith("no forecasts") and "early" not in loco.results


def test_leaky_feature_fn_is_refused():
    df = _quarterly(60, seed=13)

    def leaky(train, test):                      # reaches past the embargoed window through the closure
        return df.loc[: test.index[0] - pd.Timedelta(days=1)].copy(), test

    with pytest.raises(LeakageError):
        wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(10), feature_fn=leaky, embargo_days=0)


def test_feature_fn_path_matches_fixed_feature_path():
    df = _quarterly(90, seed=14)
    df.iloc[40, df.columns.get_loc("b1")] = np.nan
    a = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(20), embargo_days=0)
    b = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(20), feature_fn=lambda tr, te: (tr, te),
                        embargo_days=0)
    pd.testing.assert_frame_equal(a.predictions, b.predictions)
    pd.testing.assert_frame_equal(a.coefs_unrestricted, b.coefs_unrestricted)
    assert a.clark_west == b.clark_west


# ---------------------------------------------------------------------------------------------------------------
# Wave 4 audit fixes: calendar-safe embargo, explicit target ends, fail-closed holdout guard, gap-aware Clark-West
# ---------------------------------------------------------------------------------------------------------------
def _monthly_month_end(n, start="1990-01-31", seed=0, h=1):
    """Calendar month-end decision dates; y = b x + a sum of h one-month shocks (target window = h months)."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range(start, periods=n, freq="ME")
    x = rng.standard_normal(n)
    shocks = rng.standard_normal(n + h)
    e = np.array([shocks[t + 1: t + h + 1].sum() for t in range(n)])
    return pd.DataFrame({"y": 0.5 * x + e, "b1": rng.standard_normal(n), "x": x}, index=dates)


def test_calendar_target_end_rolls_month_end_origins():
    ends = wf.calendar_target_end(pd.DatetimeIndex(["2019-04-30", "2019-02-28", "2014-01-31", "2016-01-29",
                                                    "2000-01-01", "2019-04-29", "2019-01-15"]), 1)
    assert list(ends.strftime("%Y-%m-%d")) == ["2019-05-31", "2019-03-31", "2014-02-28", "2016-02-29",
                                               "2000-02-01", "2019-05-29", "2019-02-15"]
    leap = wf.calendar_target_end(pd.DatetimeIndex(["2019-02-28"]), 12)
    assert leap[0] == pd.Timestamp("2020-02-29")                    # the auditor's leap-year example


@pytest.mark.parametrize("h", [1, 3, 12])
def test_month_end_embargo_never_admits_a_target_ending_on_the_test_date(h):
    """Finding 3: with month-end origins, date + DateOffset(months=h) can fall before the target month's end (30 April
    + 1 month = 30 May < 31 May; 28 February 2019 + 12 months < 29 February 2020), which admitted the origin exactly h
    periods back with embargo 0. Every training target must now end strictly before the test origin."""
    df = _monthly_month_end(170, seed=40 + h, h=h)
    res = wf.walk_forward(df, "y", ["b1"], ["x"], h, _start_after(10), embargo_days=0)
    pos = {d: i for i, d in enumerate(df.index)}
    for d, row in res.predictions.iterrows():
        assert pos[row["train_end"]] <= pos[d] - h - 1                # target of train_end ends before d
        assert row["n_train"] == pos[d] - h                          # origins 0..t-h-1, nothing else
        assert row["train_target_end"] < d
    # the old rule (origin + DateOffset, no roll) admitted an extra origin for these dates
    old_end = df.index + pd.DateOffset(months=h)
    assert any((old_end[pos[d] - h] < d) for d in res.predictions.index)


def test_pipeline_calendar_seven_day_embargo_is_explicit_and_consistent():
    """Last-weekday quarterly decision dates (the cards' calendar) with explicit target ends (the decision date twelve
    months later) and the pipeline's 7-day embargo: the origin four quarters back is never used, every earlier one is,
    the calendar-safe default gives the same windows, and design_from_dates reproduces the walk-forward's windows."""
    from src.features.calendar import decision_dates
    from src.run import target_ends
    dates = decision_dates("1980-01-01", "2021-12-31")
    rng = np.random.default_rng(50)
    n = len(dates)
    df = pd.DataFrame({"y": rng.standard_normal(n), "b1": rng.standard_normal(n), "x": rng.standard_normal(n)},
                      index=dates)
    tend = target_ends(dates, 12)
    assert (tend.index == dates).all() and (tend.values > dates.values).all()
    pos = {d: i for i, d in enumerate(dates)}
    explicit = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(20), embargo_days=7, target_end=tend)
    default = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(20), embargo_days=7)
    for d, row in explicit.predictions.iterrows():
        assert row["n_train"] == pos[d] - 4
        assert row["train_target_end"] + pd.Timedelta(days=7) < d
    pd.testing.assert_series_equal(explicit.predictions["n_train"], default.predictions["n_train"])
    assert explicit.settings["embargo_days"] == 7 and explicit.settings["target_end_source"] == "explicit"
    # with no embargo the target that ends on the test date itself is still excluded (strict rule)
    no_emb = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(20), embargo_days=0, target_end=tend)
    assert all(row["n_train"] == pos[d] - 4 for d, row in no_emb.predictions.iterrows())
    # the design fixed from dates alone has the same first origin and training windows
    des = wf.design_from_dates(df.drop(columns="y"), df["y"].notna(), 12, _start_after(20), embargo_days=7,
                               target_end=tend)
    assert des["first_origin"] == explicit.first_origin
    assert list(des["train_sizes"]) == list(explicit.predictions["n_train"])


def test_embargo_days_has_no_default():
    with pytest.raises(TypeError):
        wf.walk_forward(_quarterly(60, seed=51), "y", ["b1"], ["x"], 12, _start_after(10))


def test_understated_explicit_target_end_fails_closed():
    df = _quarterly(60, seed=52)
    too_short = pd.Series(df.index + pd.Timedelta(days=1), index=df.index)
    with pytest.raises(LeakageError):                                # src.asof.assert_embargo backstop
        wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(10), embargo_days=0, target_end=too_short)


def test_count_nonoverlapping_uses_explicit_target_ends():
    from src.features.calendar import decision_dates
    from src.run import target_ends
    jan = decision_dates("1990-01-01", "2009-12-31", months=(1,))
    # 31 Jan 2014-style origins: the next January's last weekday can fall before origin + 12 calendar months
    assert wf.count_nonoverlapping(jan, 12, target_end=target_ends(jan, 12)) == len(jan)
    assert wf.count_nonoverlapping(jan, 12) <= len(jan)              # the default can only undercount


def test_holdout_lock_missing_fails_closed(tmp_path):
    with pytest.raises(wf.HoldoutError):
        wf.holdout_start(tmp_path / "holdout.lock")


def test_allow_holdout_needs_an_approved_gate_naming_the_hypothesis(monkeypatch, tmp_path):
    gate = tmp_path / "gate_3.yaml"
    monkeypatch.setattr(wf, "GATE_3", gate)
    df = _quarterly(40, seed=53)
    gate.write_text("gate: '3'\ndecision: approved\nscope: H-other-01\n")
    for allow in (True, "H-rates_front_end-01"):
        with pytest.raises(wf.HoldoutError):
            wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(8), embargo_days=0, allow_holdout=allow)
    gate.write_text("gate: '3'\ndecision: rejected\nscope: H-rates_front_end-01\n")
    with pytest.raises(wf.HoldoutError):
        wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(8), embargo_days=0,
                        allow_holdout="H-rates_front_end-01")


def test_clark_west_does_not_treat_gaps_as_adjacent():
    df = _quarterly(160, seed=54)
    df.iloc[80:100, df.columns.get_loc("y")] = np.nan                # five years of unrealized targets mid-sample
    res = wf.walk_forward(df, "y", ["b1"], ["x"], 12, _start_after(20), embargo_days=0, cw_lags=6)
    sc = res.predictions.dropna(subset=["y"])
    pos = np.array([df.index.get_loc(d) for d in sc.index])
    y, f0, f1 = (sc[c].to_numpy() for c in ("y", "f_restricted", "f_unrestricted"))
    expected = inf.clark_west(y, f0, f1, 6, positions=pos)
    assert res.clark_west["t_stat"] == pytest.approx(expected["t_stat"], rel=1e-12)
    assert res.clark_west["hac_pairs"] == "by time position"
    assert res.clark_west["t_stat"] != pytest.approx(inf.clark_west(y, f0, f1, 6)["t_stat"], rel=1e-9)


def test_leave_one_cycle_out_default_drops_whole_target_windows():
    df = _quarterly(152, start="1985-01-31", seed=55, noise=1.0)
    rule = wf.min_nonoverlapping_rule(10, 12)
    loco = wf.leave_one_cycle_out(df, "y", ["b1"], ["x"], 12, rule, cw_lags=6, embargo_days=0)
    ends = wf.calendar_target_end(df.index, 12)
    for c, row in zip(wf.load_policy_cycles(), loco.table.itertuples()):
        touches = (df.index <= c["end"]) & (ends >= c["start"])
        assert row.n_dropped == int(touches.sum())
