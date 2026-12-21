"""Declared diagnostics, PROTOCOL sec. 8.7 (a)-(d). Never used for the decision.

Each pair (base model, base + one term) is refit with the same refit dates, training-label guard, clipping,
standardization and penalty as predict.py, then scored with the primary weighting on scored rows.

Usage: python3 diagnostics.py [--frame out/frame.csv] [--labels ../../acct/labels.csv] [--out out/diagnostics]
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import predict as P  # noqa: E402
import score as S  # noqa: E402

TOP_ALL = 38.6  # CE 2010 top-quintile share of all aggregate expenditures
TOP_SHARE = {  # CE 2010 Table 55, highest 20 percent share of aggregate category spending (xlsx)
    "Food at home": 31.4, "Food away from home": 39.9, "Alcoholic beverages": 42.2, "Other lodging": 57.6,
    "Electricity": 26.5, "Natural gas": 31.7, "Telephone services": 28.8, "Water and other public services": 30.6,
    "Personal services": 52.5, "Housekeeping supplies": 34.5, "Household furnishings and equipment": 43.0,
    "Apparel and services": 40.8, "Vehicle purchases (net outlay)": 39.0, "Gasoline and motor oil": 30.4,
    "Maintenance and repairs": 35.4, "Vehicle rental, leases, licenses, and other charges": 46.3,
    "Public transportation": 53.1, "Medical services": 37.0, "Drugs": 26.9, "Medical supplies": 36.2,
    "Fees and admissions": 55.4, "Audio and visual equipment and services": 31.2,
    "Pets, toys, hobbies, and playground equipment": 37.3,
    "Other entertainment supplies, equipment, and services": 57.9, "Personal care products and services": 38.4,
    "Reading": 39.5, "Education": 56.0, "Tobacco products and smoking supplies": 15.0}


def add_columns(frame, vintage_path):
    v = pd.read_csv(vintage_path, dtype={"release_date": str})
    v = v[["release_date", "p", "w"]].rename(columns={"release_date": "d_release_date"})
    f = frame.copy()
    f["d_release_date"] = pd.to_datetime(f["d_release_date"]).dt.strftime("%Y-%m-%d")
    f = f.merge(v, on="d_release_date", how="left", validate="many_to_one")
    assert f["p"].notna().all() and f["w"].notna().all()
    f["Pl"] = 100 * np.log1p(f["p"].astype(float))
    f["Wl"] = 100 * np.log1p(f["w"].astype(float))
    assert np.allclose(f["Pl"] - f["Wl"], f["D"], atol=1e-4), "P - W must equal D"
    f["necessity_E"] = (f["category"].map(TOP_SHARE) < TOP_ALL).astype(float)
    assert f["category"].map(TOP_SHARE).notna().all()
    return f


def design(df, categories, bounds):
    X = P.raw_design(df, categories, bounds)
    X["P_x_H"] = df["Pl"].astype(float) * X["H"]
    X["W_x_H"] = df["Wl"].astype(float) * X["H"]
    X["D_x_necE"] = X["D"] * df["necessity_E"].astype(float)
    return X


def variants(categories):
    base = P.design_columns(categories, False)
    hctl = [f"H_x_{c}" for c in C.CONTROLS]
    b0 = [c for c in base if c not in hctl]
    be = [c for c in base if c != "D_x_nec"] + ["D_x_necE"]
    return {  # name: (base columns, added term)
        "main_reproduction": (base, "D_x_H"),
        "a_profit_leg": (base, "P_x_H"),
        "a_labor_leg": (base, "W_x_H"),
        "b_no_H_controls": (b0, "D_x_H"),
        "c_engel_necessity": (be, "D_x_H"),
    }


def run(frame, labels_obj, refits, tag_filter=None):
    categories = sorted(frame["category"].unique())
    T = pd.to_datetime(frame["T"])
    rows, coefs = [], []
    for refit in refits:
        qend = refit + pd.offsets.QuarterBegin(startingMonth=1)
        lab = labels_obj.for_refit(refit)
        tr = frame[T < refit].merge(lab[["cik", "adsh", "label_filed", "Y"]], on=["cik", "adsh"], how="inner",
                                    validate="one_to_one")
        P.TrainingLabels.check(tr.assign(label_status="scored"), refit)
        pr = frame[(T >= refit) & (T < qend)].copy()
        if len(tr) < 2 or len(pr) == 0:
            continue
        bounds = P.clip_bounds(tr)
        Xtr, Xpr = design(tr, categories, bounds), design(pr, categories, bounds)
        y = tr["Y"].astype(float).values
        out = pr[["cik", "adsh", "T", "category", "H", "D"]].copy()
        for name, (cols, term) in variants(categories).items():
            for lab_, cc in [("base", cols), ("plus", cols + [term])]:
                Ztr, Zpr, mu, sd, _ = P.standardize(Xtr, Xpr, cc)
                a, b = P.ridge_fit(Ztr.values, y)
                out[f"{name}_{lab_}"] = a + Zpr.values @ b
                if lab_ == "plus":
                    j = list(mu.index).index(term) if term in mu.index else None
                    coefs.append({"refit": refit.strftime("%Y-%m-%d"), "variant": name, "term": term,
                                  "coef_orig": float(b[j] / sd[term]) if j is not None else float("nan")})
        rows.append(out)
    return pd.concat(rows, ignore_index=True), pd.DataFrame(coefs)


def score_pairs(pred, labels, names):
    lab = labels[["cik", "adsh", "label_status", "Y"]].copy()
    r = pred.merge(lab, on=["cik", "adsh"], how="left", validate="one_to_one")
    r = r[(r["label_status"] == "scored") & r["Y"].notna()].copy()
    r["quarter"] = C.calendar_quarter(r["T"])
    res = {}
    for n in names:
        r["d"] = (r[f"{n}_base"] - r["Y"]).abs() - (r[f"{n}_plus"] - r["Y"]).abs()
        r["aeb"] = (r[f"{n}_base"] - r["Y"]).abs()
        r["aep"] = (r[f"{n}_plus"] - r["Y"]).abs()
        res[n] = {"primary_gain": S.weighted(r, "d"), "MAE_base": S.weighted(r, "aeb"),
                  "MAE_plus": S.weighted(r, "aep"), "n_rows": int(len(r)), "n_issuers": int(r["cik"].nunique())}
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", default=os.path.join(C.MODEL, "out/frame.csv"))
    ap.add_argument("--labels", default=C.DEFAULT_LABELS)
    ap.add_argument("--vintage", default=C.DEFAULT_VINTAGE)
    ap.add_argument("--out", default=os.path.join(C.MODEL, "out/diagnostics"))
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    frame = pd.read_csv(a.frame, dtype={"adsh": str, "fp": str})
    frame["cik"] = frame["cik"].astype("int64")
    frame = add_columns(frame, a.vintage)
    refits = C.refit_dates()
    labels = pd.read_csv(a.labels, dtype={"adsh": str})
    labels["cik"] = labels["cik"].astype("int64")
    lo = P.TrainingLabels(labels, horizon=refits[-1])
    names = list(variants(["x"]).keys())
    out = {}
    pred, coefs = run(frame, lo, refits)
    pred.to_csv(os.path.join(a.out, "diag_predictions.csv"), index=False)
    coefs.to_csv(os.path.join(a.out, "diag_coefficients.csv"), index=False)
    out["all_rows"] = score_pairs(pred, labels, names)
    out["coef_signs"] = {n: {"positive": int((g["coef_orig"] > 0).sum()), "negative": int((g["coef_orig"] < 0).sum()),
                             "median_coef_orig": float(g["coef_orig"].median())}
                         for n, g in coefs.groupby("variant")}
    # (d) without Gasoline and motor oil rows (train and predict)
    fg = frame[frame["category"] != "Gasoline and motor oil"]
    pred_g, coefs_g = run(fg, lo, refits)
    out["d_without_gasoline"] = score_pairs(pred_g, labels, ["main_reproduction"])["main_reproduction"]
    g = coefs_g[coefs_g["variant"] == "main_reproduction"]
    out["d_without_gasoline"]["DxH_positive_refits"] = int((g["coef_orig"] > 0).sum())
    with open(os.path.join(a.out, "diagnostics.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
