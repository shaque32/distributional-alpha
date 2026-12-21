"""Scoring per PROTOCOL sec. 5 and decision per sec. 6.

NOT to be run on real labels by the quant developer. The director runs it after the prediction freeze:
  python3 score.py --pred-dir /home/user/wgs/model/out --labels /home/user/wgs/acct/labels.csv \
                   --out /home/user/wgs/model/out/score
--labels has no default on purpose. The prediction manifest is verified (sha256 of every batch) BEFORE the
labels file is opened; a mismatch aborts.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402


# ----------------------------------------------------------------------------------------- inputs

def verify_manifest(pred_dir):
    path = os.path.join(pred_dir, "PREDICTIONS_MANIFEST.txt")
    files = []
    with open(path) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            h, fn = line.split()[:2]
            got = C.sha256_file(os.path.join(pred_dir, fn))
            if got != h:
                raise RuntimeError(f"manifest hash mismatch for {fn}")
            files.append(fn)
    if not files:
        raise RuntimeError("empty manifest")
    return files


def load_predictions(pred_dir):
    files = verify_manifest(pred_dir)
    p = pd.concat([pd.read_csv(os.path.join(pred_dir, f), dtype={"adsh": str}) for f in files], ignore_index=True)
    p["cik"] = p["cik"].astype("int64")
    assert not p.duplicated(["cik", "adsh"]).any(), "origin predicted twice"
    return p


def attach_labels(preds, labels):
    lab = labels[["cik", "adsh", "label_status", "Y"]].copy()
    lab["cik"] = lab["cik"].astype("int64")
    r = preds.merge(lab, on=["cik", "adsh"], how="left", validate="one_to_one")
    r["label_status"] = r["label_status"].fillna("no_label_row")
    r["quarter"] = C.calendar_quarter(r["T"])
    r["year"] = pd.to_datetime(r["T"]).dt.year
    for m in ["ref", "B", "C"]:
        r[f"e_{m}"] = r[f"{m}_hat"] - r["Y"]          # signed error: prediction minus actual
        r[f"ae_{m}"] = r[f"e_{m}"].abs()
    r["d"] = r["ae_B"] - r["ae_C"]                     # positive favours C
    r["scored"] = (r["label_status"] == "scored") & r["Y"].notna() & r["B_hat"].notna() & r["C_hat"].notna()
    return r


# ----------------------------------------------------------------------------------------- metrics

def quarter_means(rows, col):
    """Mean within issuer within quarter, then equal weight across issuers -> one value per quarter."""
    if rows.empty:
        return pd.Series(dtype=float)
    iq = rows.groupby(["quarter", "cik"])[col].mean()
    return iq.groupby(level=0).mean()


def weighted(rows, col):
    """Primary weighting: issuer within quarter -> issuers -> quarters (equal)."""
    q = quarter_means(rows, col)
    return float(q.mean()) if len(q) else float("nan")


def issuer_contributions(rows, col="d"):
    iq = rows.groupby(["quarter", "cik"])[col].mean().reset_index()
    nq = iq.groupby("quarter")["cik"].transform("count")
    Q = iq["quarter"].nunique()
    iq["contrib"] = iq[col] / nq / Q
    return iq


def equal_category(rows, col="d"):
    iq = rows.groupby(["quarter", "category", "cik"])[col].mean()
    cq = iq.groupby(level=[0, 1]).mean()
    q = cq.groupby(level=0).mean()
    return float(q.mean()) if len(q) else float("nan")


def block_bootstrap(qmeans, index, draws=C.BOOT_DRAWS, block=C.BOOT_BLOCK, seed=C.BOOT_SEED):
    """Moving-block bootstrap of the mean of quarter means on the full quarter index (empty quarters are NaN
    and contribute nothing). Blocks of `block` consecutive quarters; ceil(L/block) blocks per draw, truncated
    to L quarters."""
    vals = np.array([qmeans.get(q, np.nan) for q in index], dtype=float)
    L = len(index)
    n_starts = L - block + 1
    n_blocks = math.ceil(L / block)
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n_starts, size=(draws, n_blocks))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(draws, -1)[:, :L]
    sample = vals[idx]
    cnt = np.isfinite(sample).sum(axis=1)
    stat = np.where(cnt > 0, np.nansum(sample, axis=1) / np.maximum(cnt, 1), np.nan)
    ok = np.isfinite(stat)
    lo, hi = (np.percentile(stat[ok], [2.5, 97.5]) if ok.any() else (np.nan, np.nan))
    return {"draws": draws, "block_length": block, "seed": seed, "quarter_index_length": L,
            "possible_block_starts": n_starts, "blocks_per_draw": n_blocks, "full_blocks_per_draw": L // block,
            "partial_block_length": L - (L // block) * block, "draws_all_empty": int((~ok).sum()),
            "p2_5": float(lo), "p97_5": float(hi), "stats": stat}


def slope_on_H(rows):
    """Per quarter: OLS slope of B's issuer-mean signed error on issuer H (needs >= 3 distinct H)."""
    out = []
    for q, g in rows.groupby("quarter"):
        iss = g.groupby("cik").agg(e=("e_B", "mean"), H=("H", "mean"), D=("D", "mean"))
        meanD = float(iss["D"].mean())
        if iss["H"].round(12).nunique() >= 3:
            x = iss["H"].values - iss["H"].mean()
            slope = float((x * (iss["e"].values - iss["e"].mean())).sum() / (x ** 2).sum())
        else:
            slope = float("nan")
        out.append({"quarter": q, "n_issuers": len(iss), "distinct_H": int(iss["H"].round(12).nunique()),
                    "slope_eB_on_H": slope, "mean_D": meanD})
    df = pd.DataFrame(out)
    ok = df["slope_eB_on_H"].notna() if len(df) else pd.Series(dtype=bool)
    corr = float(np.corrcoef(df.loc[ok, "slope_eB_on_H"], df.loc[ok, "mean_D"])[0, 1]) if ok.sum() >= 3 else float("nan")
    return df, corr


def missing_rates(r):
    out = {}
    h = r["H"].astype(float)
    p1, p2 = np.percentile(h, [100 / 3, 200 / 3]) if len(h) else (np.nan, np.nan)
    terc = np.where(h <= p1, "low", np.where(h <= p2, "mid", "high"))
    rr = r.assign(H_tercile=terc, not_scored=~r["scored"])
    for key in ["category", "quarter", "H_tercile"]:
        g = rr.groupby(key)
        t = g["not_scored"].agg(["size", "mean"]).rename(columns={"size": "n_predicted", "mean": "not_scored_rate"})
        st = pd.crosstab(rr[key], rr["label_status"], normalize="index")
        out[key] = t.join(st).reset_index().to_dict(orient="records")
    out["H_tercile_cutpoints"] = [float(p1), float(p2)]
    return out


def decide(res):
    """PROTOCOL sec. 6, applied in order."""
    if res["n_pred_quarters"] == 0:
        return "Unmeasured", "no forecast quarter has D, H and revenue inputs"
    if res["n_scored_categories"] < 3 or res["n_scored_quarters"] < 8:
        return "Inconclusive (coverage)", (f"{res['n_scored_categories']} categories, "
                                           f"{res['n_scored_quarters']} forecast quarters with scored rows")
    n_ref = res["dxh_refits_with_coef"]
    pos, neg = res["dxh_positive_refits"], res["dxh_negative_refits"]
    if res["primary"] <= 0 or pos > n_ref / 2:
        return "No support", f"primary {res['primary']:.4g}; D x H positive in {pos} of {n_ref} refits"
    checks = {"primary > 0": res["primary"] > 0,
              "MAE_C < MAE_reference": res["MAE_C"] < res["MAE_ref"],
              "D x H negative in a majority of refits": neg > n_ref / 2,
              "interval 2.5th percentile > 0": res["bootstrap"]["p2_5"] > 0,
              "every leave-one-year-out > 0": all(v > 0 for v in res["leave_one_year_out"].values()),
              "every leave-one-category-out > 0": all(v > 0 for v in res["leave_one_category_out"].values())}
    if all(checks.values()):
        return "Replication candidate", "all conditions met"
    failed = [k for k, v in checks.items() if not v]
    return "Inconclusive", "failed: " + "; ".join(failed)


def score(r, refits, quarter_idx=None, draws=C.BOOT_DRAWS, seed=C.BOOT_SEED):
    quarter_idx = quarter_idx or C.quarter_index()
    s = r[r["scored"]].copy()
    res = {"n_predicted": int(len(r)), "n_scored": int(len(s)), "n_pred_quarters": int(r["quarter"].nunique()),
           "n_scored_quarters": int(s["quarter"].nunique()), "n_scored_issuers": int(s["cik"].nunique()),
           "n_scored_categories": int(s["category"].nunique()),
           "label_status_counts": r["label_status"].value_counts().to_dict(),
           "n_missing_model_prediction": int((r["B_hat"].isna() | r["C_hat"].isna()).sum())}
    qd = quarter_means(s, "d")
    res["primary"] = float(qd.mean()) if len(qd) else float("nan")
    for m in ["ref", "B", "C"]:
        res[f"MAE_{m}"] = weighted(s, f"ae_{m}")
    res["pct_reduction_B_to_C"] = 100 * (res["MAE_B"] - res["MAE_C"]) / res["MAE_B"] if res["MAE_B"] else float("nan")
    res["share_quarters_positive"] = float((qd > 0).mean()) if len(qd) else float("nan")
    res["quarter_means_d"] = {k: float(v) for k, v in qd.items()}
    # D x H per refit (training-only quantities from predict.py)
    rf = refits.copy()
    has = rf["DxH_coef_orig"].notna() & (rf["DxH_sign"] != 0)
    res["dxh_refits_with_coef"] = int(has.sum())
    res["dxh_positive_refits"] = int((rf.loc[has, "DxH_coef_orig"] > 0).sum())
    res["dxh_negative_refits"] = int((rf.loc[has, "DxH_coef_orig"] < 0).sum())
    res["dxh_by_refit"] = rf[["refit", "n_train", "DxH_coef_std", "DxH_coef_orig", "R2_DxH_on_B"]].to_dict(orient="records")
    bs = block_bootstrap(qd, quarter_idx, draws=draws, seed=seed)
    res["bootstrap"] = {k: v for k, v in bs.items() if k != "stats"}
    res["bootstrap"]["nonempty_quarters_in_index"] = int(sum(q in qd.index for q in quarter_idx))
    res["leave_one_year_out"] = {int(y): weighted(s[s["year"] != y], "d") for y in sorted(s["year"].unique())}
    res["leave_one_category_out"] = {k: weighted(s[s["category"] != k], "d") for k in sorted(s["category"].unique())}
    res["equal_category"] = equal_category(s, "d")
    ic = issuer_contributions(s, "d")
    by_iss = ic.groupby("cik")["contrib"].sum().sort_values()
    names = s.drop_duplicates("cik").set_index("cik")[["name", "category"]]
    top = pd.concat([by_iss.head(5), by_iss.tail(5)]).drop_duplicates()
    res["largest_contributors"] = [{"cik": int(k), "name": names.at[k, "name"], "category": names.at[k, "category"],
                                    "contribution": float(v)} for k, v in top.items()]
    res["contribution_by_category"] = {k: float(v) for k, v in
                                       ic.merge(names, left_on="cik", right_index=True).groupby("category")["contrib"].sum().items()}
    sl, corr = slope_on_H(s)
    res["slope_eB_on_H_by_quarter"] = sl.to_dict(orient="records")
    res["corr_slope_with_meanD"] = corr
    sub = (s["dm"] > 0) & (s["g0"] <= 0)
    res["margin_story"] = {"n_rows": int(sub.sum()),
                           "contribution_to_primary": weighted(s.assign(d=s["d"].where(sub, 0.0)), "d")}
    res["missing_label_rates"] = missing_rates(r)
    res["decision"], res["decision_detail"] = decide(res)
    return res, bs["stats"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred-dir", required=True)
    ap.add_argument("--labels", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--draws", type=int, default=C.BOOT_DRAWS)
    a = ap.parse_args(argv)
    preds = load_predictions(a.pred_dir)          # manifest verified before labels are opened
    refits = pd.read_csv(os.path.join(a.pred_dir, "refits.csv"))
    labels = pd.read_csv(a.labels, dtype={"adsh": str, "label_status": str})
    r = attach_labels(preds, labels)
    res, stats = score(r, refits, draws=a.draws)
    os.makedirs(a.out, exist_ok=True)
    cols = ["cik", "name", "adsh", "T", "quarter", "refit", "category", "H", "necessity", "D", "g0", "dm",
            "label_status", "Y", "ref_hat", "B_hat", "C_hat", "e_ref", "e_B", "e_C", "d", "scored"]
    r[cols].to_csv(os.path.join(a.out, "rows.csv"), index=False, float_format="%.12g")
    with open(os.path.join(a.out, "results.json"), "w") as f:
        json.dump(res, f, indent=1, default=str)
    print(json.dumps({k: res[k] for k in ["decision", "decision_detail", "primary", "MAE_ref", "MAE_B", "MAE_C",
                                          "n_scored", "n_scored_quarters", "n_scored_categories"]}, indent=1))


if __name__ == "__main__":
    main()
