"""Leakage tests (spec section 7). Must pass before any run is recorded. Protected file."""
import numpy as np
import pandas as pd
import pytest

from src.asof import LeakageError, as_of, assert_embargo, assert_no_lookahead, validate_store


def _store():
    # Two vintages of a monthly series: first release, then a revision published later.
    rows = []
    for m in range(1, 7):
        obs = pd.Timestamp(2020, m, 1)
        first = obs + pd.DateOffset(months=1) + pd.Timedelta(days=14)
        rows.append(dict(series_id="X", obs_date=obs, realtime_start=first, realtime_end=pd.Timestamp("2099-01-01"),
                         ingested_at=first, available_at=first, value=float(m)))
    return pd.DataFrame(rows)


def test_store_contract():
    validate_store(_store())


def test_available_at_before_decision_ts():
    s = _store()
    d = pd.Timestamp("2020-04-01")
    out = as_of(s, "X", d)
    assert out.index.max() < pd.Timestamp("2020-03-01")  # Feb obs released mid-March; Mar obs not yet
    used = s[s["obs_date"].isin(out.index)]
    assert (used["available_at"] <= d).all()


def test_leaky_fixture_must_fail():
    s = _store()
    with pytest.raises(LeakageError):
        assert_no_lookahead(s, pd.Timestamp("2020-02-01"))


def test_future_dated_revision_does_not_change_earlier_feature():
    s = _store()
    d = pd.Timestamp("2020-05-01")
    before = as_of(s, "X", d)
    rev_time = pd.Timestamp("2021-06-01")
    rev = dict(series_id="X", obs_date=pd.Timestamp(2020, 2, 1), realtime_start=rev_time,
               realtime_end=pd.Timestamp("2099-01-01"), ingested_at=rev_time, available_at=rev_time, value=999.0)
    s2 = pd.concat([s, pd.DataFrame([rev])], ignore_index=True)
    after = as_of(s2, "X", d)
    pd.testing.assert_series_equal(before, after)
    assert as_of(s2, "X", pd.Timestamp("2021-07-01")).loc[pd.Timestamp(2020, 2, 1)] == 999.0


def test_embargo():
    assert_embargo(pd.Timestamp("2015-12-31"), pd.Timestamp("2017-02-01"), horizon_months=12, embargo_days=30)
    with pytest.raises(LeakageError):
        assert_embargo(pd.Timestamp("2015-12-31"), pd.Timestamp("2016-06-01"), horizon_months=12)


def test_shuffled_target_placebo_has_no_oos_skill():
    rng = np.random.default_rng(20261215)
    n = 600
    x = rng.standard_normal(n)
    y = 0.5 * x + rng.standard_normal(n)
    y_shuf = rng.permutation(y)
    train, test = slice(0, 300), slice(300, n)
    b = np.polyfit(x[train], y_shuf[train], 1)
    pred = np.polyval(b, x[test])
    bench = np.full(n - 300, y_shuf[train].mean())
    r2 = 1 - np.sum((y_shuf[test] - pred) ** 2) / np.sum((y_shuf[test] - bench) ** 2)
    assert r2 < 0.02


@pytest.mark.skip(reason="per-source schema contracts are written with each ingestor in Wave 4")
def test_schema_contract_drift():
    pass
