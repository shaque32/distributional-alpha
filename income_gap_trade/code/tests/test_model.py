import datetime as dt
import numpy as np
import pandas as pd
import pytest
from model import fit_ridge, walk_forward, build_design
from guard import Seal, LabelStore
from stats import clustered_t

D = dt.date


def test_ridge_matches_closed_form_with_unpenalized_intercept():
    rng = np.random.default_rng(0)
    X = rng.normal(2, 3, (50, 4)); y = 1 + X @ [1, 0, -2, .5] + rng.normal(0, .1, 50)
    f = fit_ridge(X, y)
    assert f.lam == 50
    Z = (X - X.mean(0)) / X.std(0)
    A = np.column_stack([np.ones(50), Z]); P = np.diag([0, 50, 50, 50, 50])
    sol = np.linalg.solve(A.T @ A + P, A.T @ y)
    assert f.a == pytest.approx(sol[0]) and np.allclose(f.b, sol[1:])


def test_ridge_standardization_uses_training_stats_only():
    rng = np.random.default_rng(1)
    Xtr = rng.normal(0, 1, (80, 3)); ytr = Xtr[:, 0] + rng.normal(0, .1, 80)
    Xte = rng.normal(0, 1, (20, 3))
    f1 = fit_ridge(Xtr, ytr)
    Xte_changed = Xte * 100 + 50  # test period values changed -> must not affect the fit
    f2 = fit_ridge(Xtr, ytr)
    assert np.array_equal(f1.b, f2.b) and np.array_equal(f1.mu, f2.mu) and np.array_equal(f1.sd, f2.sd)
    assert np.allclose(f1.mu, Xtr.mean(0)) and np.allclose(f1.sd, Xtr.std(0))
    p1, p2 = f1.predict(Xte), f1.predict(Xte_changed)
    assert not np.allclose(p1, p2)  # predictions use the changed X but coefficients are untouched


def test_constant_column_is_safe():
    X = np.column_stack([np.ones(10), np.arange(10.0)]); y = np.arange(10.0)
    f = fit_ridge(X, y)
    assert np.isfinite(f.b).all() and f.b[0] == 0


def mini_rows(n=60, months_per=1):
    """Hand-made rows: one event per day, exit 20 days later, release month = event month."""
    start = D(2020, 1, 1)
    rng = np.random.default_rng(5)
    recs = []
    for i in range(n):
        d = start + dt.timedelta(days=15 * i)
        recs.append(dict(event_id=f"e{i}", decision_date=d, exit_date=d + dt.timedelta(days=28),
                         release_month=d.strftime("%Y-%m"), hurdle=0.0045, f1=float(rng.normal()), f2=float(rng.normal())))
    rows = pd.DataFrame(recs)
    sets = {"B": ["f1"], "C": ["f1", "f2"], "D": ["f1", "f2"]}
    labels = pd.DataFrame(dict(event_id=rows.event_id, entry_open=100.0,
                               exit_close=100 * (1 + 0.02 * rows.f1 + 0.05 * rows.f2 + rng.normal(0, .01, n)), dividend=0.0))
    seal = Seal(D(2100, 1, 1), [], {e: "dev" for e in rows.event_id})
    return rows, sets, labels, seal


def test_label_maturity_strict_and_n_train():
    rows, sets, labels, seal = mini_rows()
    store = LabelStore.from_synthetic(labels, seal)
    wf = walk_forward(rows, sets, store, min_months=1)
    for i, r in rows.iterrows():
        expect = int(((rows.exit_date < r.decision_date) & (rows.index != i)).sum())
        assert wf.loc[i, "n_train"] == expect
    # boundary case: exit == decision is NOT matured
    rows2 = rows.copy(); rows2.loc[5, "exit_date"] = rows2.loc[10, "decision_date"]
    wf2 = walk_forward(rows2, sets, store, min_months=1)
    assert rows2.loc[5, "exit_date"] == rows2.loc[10, "decision_date"]
    assert wf2.loc[10, "n_train"] == wf.loc[10, "n_train"] + (0 if rows.loc[5, "exit_date"] >= rows.loc[10, "decision_date"] else -1)
    assert wf2.loc[10, "n_train"] == int(((rows2.exit_date < rows2.loc[10, "decision_date"]) & (rows2.index != 10)).sum())


def test_walk_forward_ignores_future_labels_and_features():
    rows, sets, labels, seal = mini_rows()
    wf = walk_forward(rows, sets, LabelStore.from_synthetic(labels, seal), min_months=1)
    k = 30
    cut = rows.loc[k, "decision_date"]
    lab2 = labels.copy()
    later = rows.event_id[rows.exit_date >= cut]  # not matured at event k (incl. k itself)
    lab2.loc[lab2.event_id.isin(later), "exit_close"] *= 3.0
    rows2 = rows.copy()
    rows2.loc[rows2.exit_date >= cut, ["f1", "f2"]] += 7.0
    rows2.loc[k, ["f1", "f2"]] = rows.loc[k, ["f1", "f2"]]  # event k's own features unchanged
    wf2 = walk_forward(rows2, sets, LabelStore.from_synthetic(lab2, seal), min_months=1)
    assert wf.loc[k, "predB"] == wf2.loc[k, "predB"] and wf.loc[k, "predC"] == wf2.loc[k, "predC"]


def test_min_24_months_else_no_forecast():
    rows, sets, labels, seal = mini_rows(n=120)
    wf = walk_forward(rows, sets, LabelStore.from_synthetic(labels, seal), min_months=24)
    assert (wf.loc[wf.n_train_months < 24, "predC"].isna()).all()
    assert (~wf.loc[wf.n_train_months < 24, "have_forecast"]).all()
    ok = wf.n_train_months >= 24
    assert ok.any() and wf.loc[ok, "predC"].notna().all()


def test_design_matrix_columns_and_missing_dD_dropped(world_planted):
    prep, _, _ = world_planted
    sets = prep["sets"]
    assert sets["B"][:3] == ["S", "dU", "S_x_dU"]
    assert sets["C"] == sets["B"] + ["dD", "S_x_dD"] and sets["D"] == sets["B"] + ["dD"]
    assert any(c.startswith("sec_") for c in sets["B"]) and any(c.startswith("qtr_") for c in sets["B"])
    assert any(c.startswith("x_conv_") for c in sets["B"])
    rows = prep["rows"]
    assert rows[sets["C"]].notna().all().all()        # identical complete-case rows for B and C
    assert prep["n_dropped_missing_feature"] > 0      # missing months in the fixture produced drops


def test_planted_signal_C_beats_B_code_check(world_planted):
    prep, store, out = world_planted
    wf = out["wf"]; m = wf.have_forecast.to_numpy()
    y = pd.Series(store.y(prep["dev"].event_id), index=prep["dev"].event_id.values).reindex(wf.event_id).to_numpy()
    mseB = np.mean((y[m] - wf.predB.to_numpy()[m]) ** 2); mseC = np.mean((y[m] - wf.predC.to_numpy()[m]) ** 2)
    assert m.sum() > 100 and mseC < 0.9 * mseB   # code check on SYNTHETIC data, not evidence


def test_null_synthetic_no_spurious_gain_code_check(world_null):
    prep, store, out = world_null
    wf = out["wf"]; m = wf.have_forecast.to_numpy()
    y = pd.Series(store.y(prep["dev"].event_id), index=prep["dev"].event_id.values).reindex(wf.event_id).to_numpy()
    mseB = np.mean((y[m] - wf.predB.to_numpy()[m]) ** 2); mseC = np.mean((y[m] - wf.predC.to_numpy()[m]) ** 2)
    assert mseC > 0.98 * mseB                      # no material improvement under the null
    sig = out["signals"]
    dev = prep["dev"].merge(sig[["event_id", "buy_B", "buy_C"]], on="event_id")
    yy = pd.Series(y, index=wf.event_id).reindex(dev.event_id).to_numpy()
    d = pd.DataFrame(dict(event_id=dev.event_id, value=(dev.buy_C.astype(float) - dev.buy_B.astype(float)) * (yy - dev.rt_cost),
                          cluster=dev.release_month))
    assert abs(clustered_t(d, prep["seal"])["t"]) < 2.58
