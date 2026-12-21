#!/usr/bin/env python3
"""Referee reconstruction, supplementary: how much of model B's forecast in each quarter comes from the national (macro) columns.
For each refit: own fit of B (same code as refit.py); for the prediction rows, the mean of the part of the prediction that comes
from D, the four controls, H x controls and D x necessity (standardized column times slope), next to B's mean signed error.
Usage: python3 -I macro_check.py <root> <referee_frame.csv> <outdir>
"""
import sys, json, importlib.util, io, contextlib
import numpy as np
import pandas as pd

ROOT, FRAME, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
LAM = 0.001
CTRL = ["ln_output_per_hour", "ln_employee_hours", "ln_real_hourly_comp", "ln_deflator"]
CLIP = ["g0", "g1", "size", "m", "dm"]
F = pd.read_csv(FRAME, dtype={"adsh": str}); F["T"] = pd.to_datetime(F["T"])
L = pd.read_csv(f"{ROOT}/acct/labels.csv", dtype={"adsh": str}, usecols=["cik", "adsh", "label_status", "label_filed", "Y"])
L["label_filed"] = pd.to_datetime(L.label_filed)
F = F.merge(L, on=["cik", "adsh"], how="left", validate="1:1")
FPS = sorted(F.fp.unique()); CATS = sorted(F.category.unique())


def design(df, bounds):
    X = {c: np.clip(df[c].values.astype(float), *bounds[c]) for c in CLIP}
    for f in FPS: X[f"fp_{f}"] = (df.fp.values == f).astype(float)
    for c in CATS: X[f"cat_{c}"] = (df.category.values == c).astype(float)
    X["H"] = df.H.values.astype(float); X["D"] = df.D.values.astype(float)
    for c in CTRL: X[c] = df[c].values.astype(float)
    for c in CTRL: X[f"H_x_{c}"] = df.H.values * df[c].values
    X["D_x_necessity"] = df.D.values * df.necessity.values
    return pd.DataFrame(X, index=df.index)


MACRO = ["D"] + CTRL + [f"H_x_{c}" for c in CTRL] + ["D_x_necessity"]
rows = []
for q in pd.period_range("2014Q1", "2018Q1", freq="Q"):
    rd = q.start_time
    tr = F[(F["T"] < rd) & (F.label_status == "scored") & (F.label_filed < rd)]
    pr = F[(F["T"] >= rd) & (F["T"] <= q.end_time)]
    bounds = {c: np.percentile(tr[c].values.astype(float), [1, 99]) for c in CLIP}
    Xt, Xp = design(tr, bounds), design(pr, bounds)
    mu, sd = Xt.mean(), Xt.std(ddof=0)
    keep = [c for c in Xt.columns if sd[c] > 0]
    Zt = ((Xt[keep] - mu[keep]) / sd[keep]).values; Zp = (Xp[keep] - mu[keep]) / sd[keep]
    y = tr.Y.values.astype(float); n = len(y)
    b = pd.Series(np.linalg.solve(Zt.T @ Zt / n + LAM * np.eye(len(keep)), Zt.T @ (y - y.mean()) / n), index=keep)
    part = Zp * b
    mk = [c for c in MACRO if c in keep]
    macro = part[mk].sum(axis=1)
    sc = pr.label_status == "scored"
    pred = y.mean() + part.sum(axis=1)
    # largest standardized distance of a prediction-row macro value from the training mean
    zmax = float(Zp[["D"] + CTRL].abs().max().max())
    rows.append(dict(quarter=str(q), mean_macro_part_of_B=float(macro.mean()), mean_other_part_of_B=float((part.sum(axis=1) - macro).mean()),
                     mean_B_signed_error_scored=float((pred[sc] - pr.Y[sc]).mean()), max_abs_z_macro_value=zmax,
                     largest_abs_std_slope_macro=float(b[mk].abs().max()), largest_abs_std_slope_other=float(b.drop(mk).abs().max())))
R = pd.DataFrame(rows)
R.to_csv(f"{OUT}/macro_check.csv", index=False)
json.dump({"corr_macro_part_with_B_signed_error": float(np.corrcoef(R.mean_macro_part_of_B, R.mean_B_signed_error_scored)[0, 1]),
           "by_quarter": R.set_index("quarter").to_dict("index")}, open(f"{OUT}/macro_check.json", "w"), indent=1)
pd.set_option("display.width", 220)
print(R.round(3).to_string())
print("corr", np.corrcoef(R.mean_macro_part_of_B, R.mean_B_signed_error_scored)[0, 1])
