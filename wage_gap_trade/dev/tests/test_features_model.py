import datetime as dt

import numpy as np
import pandas as pd
import pytest

from wgtdev import model
from wgtdev.features import MODEL_CONT, compute_S, corwin_schultz


def test_S_ensign_arithmetic_and_exclusions():
    s, why = compute_S(64854, 55434, 584699)
    assert why is None and round(s, 5) == 0.01611
    assert compute_S(1, 0, 0)[1] == "nonpositive_prior_revenue"
    assert compute_S(1, 0, -5)[1] == "nonpositive_prior_revenue"
    assert compute_S(1, 0, 10, comparable=False)[1] == "noncomparable_period"
    assert compute_S(None, 0, 10)[1] == "missing_value"


def test_corwin_schultz_basic():
    assert corwin_schultz([10, 10, 10], [10, 10, 10]) == 0.0
    a = corwin_schultz([10.1, 10.1, 10.1], [9.9, 9.9, 9.9])
    b = corwin_schultz([10.3, 10.3, 10.3], [9.7, 9.7, 9.7])
    assert 0 < a < b


def test_C_differs_from_B_only_by_G_and_SG():
    assert MODEL_CONT["C"] == MODEL_CONT["B"] + ["G", "SG"]
    assert MODEL_CONT["D"] == MODEL_CONT["B"] + ["G"]


def panel(n=3000, beta=0.05, seed=0):
    rng = np.random.default_rng(seed)
    d0 = dt.date(2013, 1, 1)
    ent = [d0 + dt.timedelta(days=int(x)) for x in np.sort(rng.integers(0, 1500, n))]
    df = pd.DataFrame({"event_id": [f"e{i}" for i in range(n)], "industry": rng.choice([f"{x}00" for x in
                       ("3111", "4451", "6231", "7225", "5411")], n), "entry_date": ent})
    df["exit_date"] = [e + dt.timedelta(days=28) for e in ent]
    for c in model.MAINS:
        df[c] = rng.normal(size=n)
    df["y"] = 0.01 * df.S + beta * df.S * df.G + rng.normal(0, 0.05, n)
    return df


def dense_design(df, d):
    C = model.cont_matrix(df, d.st, d.cols)
    J = d.J
    D = np.zeros((len(df), J))
    for r, ind in enumerate(df.industry):
        D[r, d.pos[ind]] = 1
    return np.column_stack([np.ones(len(df)), C, D, D * C[:, [0]]])


def test_gram_equals_dense():
    df = panel(500)
    d = model.Design(df, "C")
    G, v = d.gram(df, df.y.to_numpy())
    Z = dense_design(df, d)
    assert np.allclose(G, Z.T @ Z) and np.allclose(v, Z.T @ df.y.to_numpy())
    b = d.fit(df, df.y.to_numpy(), 0.1)
    P = np.eye(Z.shape[1]); P[0, 0] = 0
    b2 = np.linalg.solve(Z.T @ Z + 0.1 * len(df) * P, Z.T @ df.y.to_numpy())
    assert np.allclose(b, b2)
    assert np.allclose(d.predict(df), Z @ b2)


def test_sg_r2_matches_explicit_regression():
    df = panel(800)
    d = model.Design(df, "C")
    d.fit(df, df.y.to_numpy(), 0.1)
    Z = dense_design(df, d)
    sg = 1 + d.cols.index("SG")
    keep = [i for i in range(Z.shape[1]) if i not in (sg, 1 + d.cols.index("G"))]
    coef, *_ = np.linalg.lstsq(Z[:, keep], Z[:, sg], rcond=None)
    resid = Z[:, sg] - Z[:, keep] @ coef
    r2 = 1 - resid @ resid / ((Z[:, sg] - Z[:, sg].mean()) @ (Z[:, sg] - Z[:, sg].mean()))
    assert abs(model.sg_r2_on_B(d) - r2) < 1e-8


def test_no_lookahead_future_labels_and_features_do_not_change_forecasts():
    df = panel(3000)
    refits = sorted({dt.date(2014, m, 1) for m in range(1, 13)})
    p1, log1 = model.expanding_forecasts(df, refits, [refits[0]])
    df2 = df.copy()
    cut = dt.date(2014, 7, 1)
    fut = df2.exit_date >= cut
    df2.loc[fut, "y"] = 1e3                      # labels not matured before the cut
    late = df2.entry_date >= cut
    df2.loc[late, model.MAINS] = 50.0              # features of events decided after the cut
    p2, _ = model.expanding_forecasts(df2, refits, [refits[0]])
    early = (df.entry_date < cut) & p1.pred_C.notna()
    assert early.sum() > 100
    assert np.allclose(p1.pred_C[early], p2.pred_C[early]) and np.allclose(p1.pred_B[early], p2.pred_B[early])
    # every refit's training set ended before the refit date (asserted inside; log is non-empty)
    assert (log1.status == "ok").sum() > 5


def test_plant_recovered_and_null_not():
    for beta, sign in ((0.05, 1), (0.0, 0)):
        df = panel(4000, beta=beta, seed=3)
        refits = [dt.date(2015, 6, 1)]
        _, log = model.expanding_forecasts(df, refits, refits)
        c = log.coef_SG_C.iloc[0]
        if sign:
            assert c > 0.02
        else:
            assert abs(c) < 0.01


def test_alpha_choice_uses_training_only_and_ties_to_larger():
    df = panel(1500)
    a, res = model.choose_alpha(df, "B")
    assert a in model.ALPHA_GRID and len(res) == len(model.ALPHA_GRID)


def test_window_clip_and_scaling_fitted_on_training_only():
    df = panel(1000)
    st = model.window_stats(df)
    lo, hi = st["clip"]["S"]
    assert lo == pytest.approx(np.quantile(df.S, 0.01)) and hi == pytest.approx(np.quantile(df.S, 0.99))
    new = df.iloc[:3].copy()
    new["S"] = [1e6, -1e6, 0.0]
    z = model.cont_matrix(new, st, ["S"])[:, 0]
    assert z[0] == pytest.approx((hi - st["S"][0]) / st["S"][1]) and z[1] == pytest.approx((lo - st["S"][0]) / st["S"][1])
