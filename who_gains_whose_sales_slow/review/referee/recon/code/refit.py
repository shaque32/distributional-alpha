#!/usr/bin/env python3
"""Referee reconstruction, optional step 5: own refit of models B and C (PROTOCOL section 4), own code.
Usage: python3 -I refit.py <root> <referee_frame.csv> <outdir>
Reads from <root>/model/out only the 17 prediction batch files (to compare own predictions with them).
Writes <outdir>/own_refit_signs.csv and <outdir>/own_predictions.csv.
"""
import sys, glob, os
import numpy as np
import pandas as pd

ROOT, FRAME, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
LAM = 0.001
CTRL = ["ln_output_per_hour", "ln_employee_hours", "ln_real_hourly_comp", "ln_deflator"]
CLIP = ["g0", "g1", "size", "m", "dm"]

F = pd.read_csv(FRAME, dtype={"adsh": str})
F["T"] = pd.to_datetime(F["T"])
L = pd.read_csv(f"{ROOT}/acct/labels.csv", dtype={"adsh": str}, usecols=["cik", "adsh", "label_status", "label_filed", "Y"])
L["label_filed"] = pd.to_datetime(L.label_filed)
F = F.merge(L, on=["cik", "adsh"], how="left", validate="1:1")
FPS = sorted(F.fp.unique()); CATS = sorted(F.category.unique())


def design(df, bounds, with_dxh):
    X = {}
    for c in CLIP:
        X[c] = np.clip(df[c].values.astype(float), bounds[c][0], bounds[c][1])
    for f in FPS:
        X[f"fp_{f}"] = (df.fp.values == f).astype(float)
    for c in CATS:
        X[f"cat_{c}"] = (df.category.values == c).astype(float)
    X["H"] = df.H.values.astype(float)
    X["D"] = df.D.values.astype(float)
    for c in CTRL:
        X[c] = df[c].values.astype(float)
    for c in CTRL:
        X[f"H_x_{c}"] = df.H.values * df[c].values
    X["D_x_necessity"] = df.D.values * df.necessity.values
    if with_dxh:
        X["D_x_H"] = df.D.values * df.H.values
    return pd.DataFrame(X, index=df.index)


def fit_predict(tr, pr, with_dxh):
    bounds = {c: np.percentile(tr[c].values.astype(float), [1, 99]) for c in CLIP}
    Xt, Xp = design(tr, bounds, with_dxh), design(pr, bounds, with_dxh)
    mu, sd = Xt.mean(axis=0), Xt.std(axis=0, ddof=0)
    keep = [c for c in Xt.columns if sd[c] > 0]
    Zt = ((Xt[keep] - mu[keep]) / sd[keep]).values
    Zp = ((Xp[keep] - mu[keep]) / sd[keep]).values
    y = tr.Y.values.astype(float)
    n = len(y); ybar = y.mean()
    b = np.linalg.solve(Zt.T @ Zt / n + LAM * np.eye(len(keep)), Zt.T @ (y - ybar) / n)
    pred = ybar + Zp @ b
    mse = float(np.mean((y - ybar - Zt @ b) ** 2))
    coef = dict(zip(keep, b))
    r2 = np.nan
    if with_dxh and "D_x_H" in keep:
        # R-squared of D x H on B's columns in the training set (OLS with intercept, least squares)
        k2 = [c for c in keep if c != "D_x_H"]
        Zb = np.column_stack([np.ones(n), ((Xt[k2] - mu[k2]) / sd[k2]).values])
        t = Xt["D_x_H"].values
        beta, *_ = np.linalg.lstsq(Zb, t, rcond=None)
        r2 = 1 - ((t - Zb @ beta) ** 2).sum() / ((t - t.mean()) ** 2).sum()
    return pred, coef, sd, len(keep), mse, r2


batches = {os.path.basename(f).replace("predictions_batch_", "").replace(".csv", ""): pd.read_csv(f, dtype={"adsh": str})
           for f in sorted(glob.glob(f"{ROOT}/model/out/predictions_batch_*.csv"))}
rows, preds = [], []
for q in pd.period_range("2014Q1", "2018Q1", freq="Q"):
    rd = q.start_time; key = str(rd.date())
    tr = F[(F["T"] < rd) & (F.label_status == "scored") & (F.label_filed < rd)]
    pr = F[(F["T"] >= rd) & (F["T"] <= q.end_time)]
    assert np.isfinite(tr.Y.values).all()
    pB, cB, sdB, kB, mseB, _ = fit_predict(tr, pr, False)
    pC, cC, sdC, kC, mseC, r2 = fit_predict(tr, pr, True)
    own = pr[["cik", "adsh"]].assign(B_own=pB, C_own=pC, refit=key)
    preds.append(own)
    dev = batches[key]
    mm = own.merge(dev[["cik", "adsh", "B_hat", "C_hat"]], on=["cik", "adsh"], how="outer", indicator=True)
    rows.append(dict(refit=key, n_train=len(tr), train_issuers=tr.cik.nunique(), train_categories=tr.category.nunique(),
                     train_distinct_D=tr.D.round(6).nunique(), train_distinct_H=tr.H.nunique(), n_pred=len(pr),
                     rows_only_own=int((mm._merge == "left_only").sum()), rows_only_dev=int((mm._merge == "right_only").sum()),
                     B_n_cols=kB, C_n_cols=kC, B_train_mse=mseB, C_train_mse=mseC,
                     DxH_coef_std=cC.get("D_x_H", np.nan), DxH_coef_orig=cC.get("D_x_H", np.nan) / sdC["D_x_H"] if "D_x_H" in cC else np.nan,
                     R2_DxH_on_B=r2,
                     max_abs_B_diff=float((mm.B_own - mm.B_hat).abs().max()), max_abs_C_diff=float((mm.C_own - mm.C_hat).abs().max())))
R = pd.DataFrame(rows)
R.to_csv(f"{OUT}/own_refit_signs.csv", index=False)
pd.concat(preds).to_csv(f"{OUT}/own_predictions.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(R[["refit", "n_train", "train_distinct_D", "n_pred", "rows_only_own", "rows_only_dev", "B_n_cols", "C_n_cols", "DxH_coef_orig",
         "R2_DxH_on_B", "max_abs_B_diff", "max_abs_C_diff"]].to_string())
print("positive", int((R.DxH_coef_orig > 0).sum()), "negative", int((R.DxH_coef_orig < 0).sum()))
