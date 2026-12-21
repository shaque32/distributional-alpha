"""Expanding ridge forecasts per PROTOCOL sec. 4: Reference (g0), B (conventional), C (B + D x H).

Refits on the first day of each calendar quarter 2014-01-01..2018-01-01. Training rows: frame origins with
T < refit date whose label is 'scored' and was filed before the refit date (labels reached ONLY through
TrainingLabels.for_refit, which refuses anything filed on or after the refit date). Predictions for every
frame origin with T inside the refit's calendar quarter. Each batch is written and hashed into
PREDICTIONS_MANIFEST.txt; this script computes no statistic of evaluation labels.

Usage: python3 predict.py [--frame out/frame.csv] [--labels ../../acct/labels.csv] [--out out]
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402


class LabelGuardError(RuntimeError):
    pass


class TrainingLabels:
    """The only path from labels.csv into model fitting.

    On load, Y is discarded for every row whose label was filed on or after `horizon` (the last refit date):
    such labels can never enter any refit. for_refit(d) returns scored labels filed strictly before d and
    re-checks that condition, raising LabelGuardError otherwise."""

    COLS = ["cik", "adsh", "T", "label_status", "label_filed", "Y"]

    def __init__(self, path_or_df, horizon):
        if isinstance(path_or_df, pd.DataFrame):
            df = path_or_df[self.COLS].copy()
        else:
            df = pd.read_csv(path_or_df, usecols=self.COLS, dtype={"adsh": str, "label_status": str})
        df["cik"] = df["cik"].astype("int64")
        df["label_filed"] = pd.to_datetime(df["label_filed"], errors="coerce")
        self.horizon = pd.Timestamp(horizon)
        late = ~(df["label_filed"] < self.horizon)
        df.loc[late, "Y"] = np.nan
        df.loc[late, "label_status"] = "beyond_horizon"
        self._df = df

    @staticmethod
    def check(labels, refit):
        refit = pd.Timestamp(refit)
        lf = pd.to_datetime(labels["label_filed"])
        if not (lf < refit).all():
            raise LabelGuardError(f"label filed on/after refit date {refit.date()} offered to training")
        if not (labels["label_status"] == "scored").all():
            raise LabelGuardError("non-scored label offered to training")
        return labels

    def for_refit(self, refit):
        refit = pd.Timestamp(refit)
        if refit > self.horizon:
            raise LabelGuardError(f"refit {refit.date()} beyond label horizon {self.horizon.date()}")
        d = self._df
        sel = d[(d["label_status"] == "scored") & (d["label_filed"] < refit) & d["Y"].notna()].copy()
        return self.check(sel, refit)


# ------------------------------------------------------------------------------------------- design

def design_columns(categories, include_dh):
    cols = list(C.CONT) + [f"fq_{q}" for q in C.FQ] + [C.cat_col(k) for k in categories] + ["H", "D"] \
        + list(C.CONTROLS) + [f"H_x_{c}" for c in C.CONTROLS] + ["D_x_nec"]
    if include_dh:
        cols.append("D_x_H")
    return cols


def raw_design(df, categories, bounds):
    """Clip continuous company predictors at the given bounds, then build indicators and interactions."""
    X = pd.DataFrame(index=df.index)
    for c in C.CONT:
        lo, hi = bounds[c]
        X[c] = df[c].astype(float).clip(lo, hi)
    for q in C.FQ:
        X[f"fq_{q}"] = (df["fp"] == q).astype(float)
    for k in categories:
        X[C.cat_col(k)] = (df["category"] == k).astype(float)
    X["H"] = df["H"].astype(float)
    X["D"] = df["D"].astype(float)
    for c in C.CONTROLS:
        X[c] = df[c].astype(float)
    for c in C.CONTROLS:
        X[f"H_x_{c}"] = X["H"] * X[c]
    X["D_x_nec"] = X["D"] * df["necessity"].astype(float)
    X["D_x_H"] = X["D"] * X["H"]
    return X


def clip_bounds(train):
    return {c: (float(np.percentile(train[c].astype(float), 1)), float(np.percentile(train[c].astype(float), 99)))
            for c in C.CONT}


def standardize(Xtr, Xpr, cols):
    mu = Xtr[cols].mean(axis=0)
    sd = Xtr[cols].std(axis=0, ddof=0)
    scale = np.maximum(1.0, mu.abs())
    keep = [c for c in cols if sd[c] > 1e-12 * scale[c]]
    Ztr = (Xtr[keep] - mu[keep]) / sd[keep]
    Zpr = (Xpr[keep] - mu[keep]) / sd[keep]
    return Ztr, Zpr, mu[keep], sd[keep], [c for c in cols if c not in keep]


def ridge_fit(Z, y, lam=C.PENALTY):
    """min (1/n)||y - a - Zb||^2 + lam ||b||^2, intercept unpenalized; Z columns have training mean 0."""
    Z = np.asarray(Z, float)
    y = np.asarray(y, float)
    n, p = Z.shape
    a = y.mean()
    if p == 0:
        return a, np.zeros(0)
    A = Z.T @ Z / n + lam * np.eye(p)
    b = np.linalg.solve(A, Z.T @ (y - a) / n)
    return a, b


def r2_on(Z, target):
    """OLS R-squared of target on the columns of Z plus intercept (minimum-norm least squares)."""
    Z = np.asarray(Z, float)
    t = np.asarray(target, float)
    M = np.column_stack([np.ones(len(t)), Z])
    coef, *_ = np.linalg.lstsq(M, t, rcond=None)
    res = t - M @ coef
    sst = ((t - t.mean()) ** 2).sum()
    return float(1 - (res ** 2).sum() / sst) if sst > 0 else float("nan")


def fit_refit(frame, labels_obj, refit, categories):
    """One refit. Returns predictions DataFrame and a dict of diagnostics plus coefficient rows."""
    refit = pd.Timestamp(refit)
    qend = refit + pd.offsets.QuarterBegin(startingMonth=1)
    T = pd.to_datetime(frame["T"])
    lab = labels_obj.for_refit(refit)
    tr = frame[T < refit].merge(lab[["cik", "adsh", "T", "label_filed", "Y"]], on=["cik", "adsh"], how="inner",
                                suffixes=("", "_lab"), validate="one_to_one")
    assert (tr["T"].astype(str) == tr["T_lab"].astype(str)).all(), "T mismatch between frame and labels"
    TrainingLabels.check(tr.assign(label_status="scored"), refit)
    assert (pd.to_datetime(tr["T"]) < refit).all()
    pr = frame[(T >= refit) & (T < qend)].copy()
    out_cols = ["cik", "name", "adsh", "T", "fp", "category", "H", "necessity", "D", "g0", "g1", "size", "m", "dm"]
    preds = pr[out_cols].copy()
    preds["refit"] = refit.strftime("%Y-%m-%d")
    preds["ref_hat"] = pr["g0"].astype(float)
    diag = {"refit": refit.strftime("%Y-%m-%d"), "n_train": len(tr), "train_issuers": int(tr["cik"].nunique()),
            "train_categories": int(tr["category"].nunique()), "n_pred": len(pr),
            "pred_issuers": int(pr["cik"].nunique()),
            "train_T_max": str(pd.to_datetime(tr["T"]).max().date()) if len(tr) else None,
            "train_label_filed_max": str(pd.to_datetime(tr["label_filed"]).max().date()) if len(tr) else None}
    coef_rows = []
    if len(tr) < 2:
        preds["B_hat"] = np.nan
        preds["C_hat"] = np.nan
        diag["note"] = "too few training rows"
        return preds, diag, coef_rows
    bounds = clip_bounds(tr)
    Xtr = raw_design(tr, categories, bounds)
    Xpr = raw_design(pr, categories, bounds)
    y = tr["Y"].astype(float).values
    diag["clip_bounds"] = bounds
    for model, dh in [("B", False), ("C", True)]:
        cols = design_columns(categories, dh)
        Ztr, Zpr, mu, sd, dropped = standardize(Xtr, Xpr, cols)
        a, b = ridge_fit(Ztr.values, y)
        preds[f"{model}_hat"] = a + Zpr.values @ b if len(pr) else np.array([])
        diag[f"{model}_n_cols"] = len(mu)
        diag[f"{model}_dropped_constant"] = dropped
        diag[f"{model}_intercept"] = float(a)
        diag[f"{model}_train_mse"] = float(((y - a - Ztr.values @ b) ** 2).mean())
        for c, bc in zip(mu.index, b):
            coef_rows.append({"refit": diag["refit"], "model": model, "column": c, "coef_std": float(bc),
                              "train_mean": float(mu[c]), "train_sd": float(sd[c]),
                              "coef_orig": float(bc / sd[c])})
        if dh:
            if "D_x_H" in mu.index:
                j = list(mu.index).index("D_x_H")
                diag["DxH_coef_std"] = float(b[j])
                diag["DxH_coef_orig"] = float(b[j] / sd["D_x_H"])
                diag["DxH_sign"] = int(np.sign(b[j]))
            else:
                diag["DxH_coef_std"] = diag["DxH_coef_orig"] = float("nan")
                diag["DxH_sign"] = 0
    # R-squared of D x H on B's (clipped, standardized, non-constant) columns in this training set
    colsB = design_columns(categories, False)
    ZtrB, _, _, _, _ = standardize(Xtr, Xpr, colsB)
    diag["R2_DxH_on_B"] = r2_on(ZtrB.values, Xtr["D_x_H"].values)
    return preds, diag, coef_rows


def run(frame, labels_obj, refits, categories=None):
    if categories is None:
        categories = sorted(frame["category"].unique())
    batches, diags, coefs = [], [], []
    for r in refits:
        p, d, c = fit_refit(frame, labels_obj, r, categories)
        batches.append(p)
        diags.append(d)
        coefs.extend(c)
    return batches, diags, coefs


def write_outputs(batches, diags, coefs, out, frame_path=None, labels_path=None):
    os.makedirs(out, exist_ok=True)
    lines = []
    for p, d in zip(batches, diags):
        fn = f"predictions_batch_{d['refit']}.csv"
        path = os.path.join(out, fn)
        p.sort_values(["T", "cik", "adsh"]).to_csv(path, index=False, float_format="%.12g")
        lines.append(f"{C.sha256_file(path)}  {fn}  rows={len(p)}")
    pd.DataFrame(coefs).to_csv(os.path.join(out, "coefficients.csv"), index=False, float_format="%.12g")
    dd = pd.DataFrame([{k: v for k, v in d.items() if k != "clip_bounds"} for d in diags])
    dd.to_csv(os.path.join(out, "refits.csv"), index=False)
    with open(os.path.join(out, "refits.json"), "w") as f:
        json.dump(diags, f, indent=1, default=str)
    code_dir = os.path.dirname(os.path.abspath(__file__))
    hdr = ["# PREDICTIONS_MANIFEST (written by predict.py before any scoring code reads evaluation labels)",
           f"# created_utc {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%dT%H:%M:%SZ')}"]
    if frame_path:
        hdr.append(f"# frame {frame_path} sha256 {C.sha256_file(frame_path)}")
    if labels_path:
        hdr.append(f"# labels {labels_path} sha256 {C.sha256_file(labels_path)} (training labels only, guard: label_filed < refit)")
    for fn in ["common.py", "join.py", "predict.py"]:
        hdr.append(f"# code {fn} sha256 {C.sha256_file(os.path.join(code_dir, fn))}")
    with open(os.path.join(out, "PREDICTIONS_MANIFEST.txt"), "w") as f:
        f.write("\n".join(hdr + lines) + "\n")
    return dd


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", default=os.path.join(C.MODEL, "out/frame.csv"))
    ap.add_argument("--labels", default=C.DEFAULT_LABELS)
    ap.add_argument("--out", default=os.path.join(C.MODEL, "out"))
    ap.add_argument("--refit-start", default=C.REFIT_START)
    ap.add_argument("--refit-end", default=C.REFIT_END)
    a = ap.parse_args(argv)
    frame = pd.read_csv(a.frame, dtype={"adsh": str, "fp": str})
    frame["cik"] = frame["cik"].astype("int64")
    refits = C.refit_dates(a.refit_start, a.refit_end)
    labels_obj = TrainingLabels(a.labels, horizon=refits[-1])
    batches, diags, coefs = run(frame, labels_obj, refits)
    dd = write_outputs(batches, diags, coefs, a.out, a.frame, a.labels)
    cols = ["refit", "n_train", "train_issuers", "train_categories", "n_pred", "DxH_sign", "DxH_coef_orig",
            "R2_DxH_on_B"]
    print(dd[cols].to_string(index=False))


if __name__ == "__main__":
    main()
