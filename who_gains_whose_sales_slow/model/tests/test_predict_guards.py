import numpy as np
import pandas as pd
import pytest

import common as C
import make_synthetic as MS
import predict as P


def _run(frame, labels, refits):
    lo = P.TrainingLabels(labels, horizon=refits[-1])
    b, d, _ = P.run(frame, lo, refits, categories=sorted(MS.synth_frame()["category"].unique()))
    return b, d


@pytest.fixture(scope="module")
def synth():
    fr = MS.synth_frame()
    lab = MS.synth_labels(fr)
    return fr, lab


def test_future_rows_do_not_change_earlier_predictions(synth):
    fr, lab = synth
    refits = C.refit_dates()
    full, _ = _run(fr, lab, refits)
    cut = pd.Timestamp("2016-01-01")
    keep = pd.to_datetime(fr["T"]) < cut
    fr2 = fr[keep].reset_index(drop=True)
    lab2 = lab[keep.values].reset_index(drop=True)
    short_refits = [r for r in refits if r < cut]
    part, _ = _run(fr2, lab2, short_refits)
    assert len(short_refits) == 8
    for a, b in zip(full[:len(short_refits)], part):
        a = a.sort_values(["cik", "adsh"]).reset_index(drop=True)
        b = b.sort_values(["cik", "adsh"]).reset_index(drop=True)
        assert len(a) > 0
        pd.testing.assert_frame_equal(a, b)


def test_label_filed_on_refit_date_cannot_enter(synth):
    fr, lab = synth
    refit = pd.Timestamp("2015-01-01")
    lo = P.TrainingLabels(lab, horizon="2018-01-01")
    got = lo.for_refit(refit)
    assert (pd.to_datetime(got["label_filed"]) < refit).all()
    # guard refuses a label filed on the refit date
    bad = got.head(1).copy()
    bad["label_filed"] = refit
    with pytest.raises(P.LabelGuardError):
        P.TrainingLabels.check(bad, refit)
    # integration: a label filed exactly on the refit date with an absurd Y must not move that refit
    fr_cats = sorted(fr["category"].unique())
    p0, _, _ = P.fit_refit(fr, P.TrainingLabels(lab, "2018-01-01"), refit, fr_cats)
    lab2 = lab.copy()
    T = pd.to_datetime(fr["T"])
    lf = pd.to_datetime(lab2["label_filed"])
    j = np.where((T < refit) & (lab2["label_status"] == "scored") & (lf > refit))[0][0]
    lab2.loc[j, "label_filed"] = refit.strftime("%Y-%m-%d")
    lab2.loc[j, "Y"] = 1e9
    p1, _, _ = P.fit_refit(fr, P.TrainingLabels(lab2, "2018-01-01"), refit, fr_cats)
    np.testing.assert_array_equal(p0["C_hat"].values, p1["C_hat"].values)
    # and one day earlier it would enter (sanity that the test can detect leakage)
    lab2.loc[j, "label_filed"] = (refit - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    p2, _, _ = P.fit_refit(fr, P.TrainingLabels(lab2, "2018-01-01"), refit, fr_cats)
    assert not np.allclose(p0["C_hat"].values, p2["C_hat"].values)


def test_labels_beyond_horizon_are_discarded_on_load(synth):
    fr, lab = synth
    lo = P.TrainingLabels(lab, horizon="2015-01-01")
    assert lo._df.loc[~(lo._df["label_filed"] < pd.Timestamp("2015-01-01")), "Y"].isna().all()
    with pytest.raises(P.LabelGuardError):
        lo.for_refit("2015-04-01")


def test_training_rows_have_T_before_refit(synth):
    fr, lab = synth
    _, d = _run(fr, lab, C.refit_dates())
    for x in d:
        assert pd.Timestamp(x["train_T_max"]) < pd.Timestamp(x["refit"])
        assert pd.Timestamp(x["train_label_filed_max"]) < pd.Timestamp(x["refit"])


def test_ridge_closed_form_matches_objective():
    rng = np.random.default_rng(0)
    Z = rng.normal(size=(200, 5))
    Z = (Z - Z.mean(0)) / Z.std(0)
    y = Z @ np.array([1., -2., 0., .5, 3.]) + 4 + rng.normal(size=200)
    a, b = P.ridge_fit(Z, y, lam=0.001)
    def obj(a, b):
        return ((y - a - Z @ b) ** 2).mean() + 0.001 * (b ** 2).sum()
    base = obj(a, b)
    for k in range(6):
        e = np.zeros(6); e[k] = 1e-4
        assert obj(a + e[0], b + e[1:]) >= base and obj(a - e[0], b - e[1:]) >= base
