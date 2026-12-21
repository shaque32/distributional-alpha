"""Scoring and inference (PROTOCOL.md section 4). Separate step, run only after predictions.csv exists.

CLI:
  python3 code/score.py --pred OUT/predictions.csv --labels LABELS.csv --frame OUT/model_frame.csv \
      --outdir OUT/ [--draws 10000] [--seed 20261221]

  --pred    predictions.csv from forecast.py (all four models)
  --labels  labels.csv; only label_status == 'scored' rows enter error calculations; all statuses are used for
            missing-label rates
  --frame   model frame from features.py (input-side covariates: R_qm3, margin, growth, size, pos, W)
  --outdir  writes results.json, quarterly.csv, lovo.csv, missing_by_industry.csv, missing_by_quarter.csv,
            missing_by_G_tercile.csv, scored_rows.csv
  --draws / --seed  bootstrap settings (protocol: 10,000 draws, seed 20261221)

Definitions: d = (|Y - Bhat| - |Y - Chat|) x 1e4 (bp of prior-year same-quarter revenue). Within each forecast
calendar quarter, average per issuer then across issuers; the primary estimate is the mean of these quarter
means. MAEs of P, B, C, C0 use the same weighting on the identical scored rows. Moving-block bootstrap: blocks
of 4 consecutive observed quarters (gaps closed up), drawn with replacement (numpy default_rng(seed)),
concatenated and truncated to the observed number of quarters; the same draws are used for every statistic.
"""
import argparse
import json
import os

import numpy as np
import pandas as pd

from common import BLOCK, BOOT_DRAWS, BOOT_SEED, check_dates
from ridge import design

BP = 1e4


def quarter_means(rows, col):
    """Per-quarter mean of issuer means of `col`; returns Series indexed by quarter (sorted)."""
    iss = rows.groupby(["quarter", "cik"])[col].mean()
    return iss.groupby(level=0).mean().sort_index()


def block_bootstrap_idx(nq, draws=BOOT_DRAWS, seed=BOOT_SEED, block=BLOCK):
    """(draws, nq) index matrix of moving-block resamples."""
    rng = np.random.default_rng(seed)
    if nq == 0:
        return np.zeros((draws, 0), int)
    b = min(block, nq)
    nstart = nq - b + 1
    nblocks = int(np.ceil(nq / b))
    starts = rng.integers(0, nstart, size=(draws, nblocks))
    idx = (starts[:, :, None] + np.arange(b)[None, None, :]).reshape(draws, -1)[:, :nq]
    return idx


def ci(series_values, idx):
    if len(series_values) == 0:
        return [None, None]
    v = np.asarray(series_values, float)
    m = v[idx].mean(axis=1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return [float(lo), float(hi)]


def all_quarters(q_first, q_last):
    p = pd.period_range(pd.Period(q_first, "Q"), pd.Period(q_last, "Q"), freq="Q")
    return [str(x) for x in p]


def build_scoring_frame(pred, labels, frame):
    assert not pred.duplicated(["adsh", "model"]).any()
    meta = pred[pred["model"] == "P"][["cik", "adsh", "T", "quarter", "industry", "vintage", "S", "G"]]
    yh = pred.pivot(index="adsh", columns="model", values="yhat").reset_index()
    yh.columns.name = None
    wide = meta.merge(yh, on="adsh", how="left")
    lab = labels[["adsh", "next_filed", "Y", "label_status"]]
    sf = wide.merge(lab, on="adsh", how="left")
    sf["label_status"] = sf["label_status"].fillna("no_label_row")
    cov = frame[["adsh", "R_qm3", "margin", "growth", "size", "pos", "W"]]
    sf = sf.merge(cov, on="adsh", how="left")
    return sf


def primary_of(rows):
    return float(quarter_means(rows, "d").mean()) if len(rows) else None


def vintage_groups(quarterly_d, q_vintage, min_q=3):
    """Protocol v2 (referee item 1): group quarters by wage vintage in force; merge groups with < min_q quarters
    into the preceding group (the following one if it is first). Returns list of (label, [quarters])."""
    groups = []
    for q in quarterly_d.index:
        v = q_vintage[q]
        if groups and groups[-1][0] == v:
            groups[-1][1].append(q)
        else:
            groups.append([v, [q]])
    changed = True
    while changed and len(groups) > 1:
        changed = False
        for i, (v, qs) in enumerate(groups):
            if len(qs) < min_q:
                j = i - 1 if i > 0 else i + 1
                groups[j][1].extend(qs); groups[j][1].sort()
                groups[j][0] = "+".join(sorted(set(groups[j][0].split("+")) | set(v.split("+"))))
                del groups[i]
                changed = True
                break
    return [(v, qs) for v, qs in groups]


def vintage_t_interval(quarterly_d, q_vintage):
    from scipy import stats
    groups = vintage_groups(quarterly_d, q_vintage)
    means = np.array([quarterly_d.loc[qs].mean() for _, qs in groups])
    k = len(means)
    out = {"groups": [{"vintages": v, "quarters": qs, "mean_bp": float(quarterly_d.loc[qs].mean())}
                      for v, qs in groups], "n_groups": k}
    if k >= 2:
        se = means.std(ddof=1) / np.sqrt(k)
        tcrit = float(stats.t.ppf(0.975, k - 1))
        out.update({"mean_of_groups_bp": float(means.mean()), "se_bp": float(se), "df": k - 1, "t_crit": tcrit,
                    "ci95": [float(means.mean() - tcrit * se), float(means.mean() + tcrit * se)],
                    "mdd_80pct_bp": float((tcrit + stats.t.ppf(0.80, k - 1)) * se)})
    return out


def decide(res):
    """Protocol v2 decision rule (referee item 5 thresholds, fixed before scoring)."""
    p = res["primary_bp"]
    mae = res["mae_bp"]
    lo = res["decision_ci95"][0]
    conc = [r["primary_bp"] for r in res["leave_one_vintage_out"]]
    conc += [res["leave_out_top_industry"]["primary_bp"], res["issuer_clustered_mean_bp"],
             res["drop_top1pct_abs_d_primary_bp"]]
    checks = {
        "C_beats_B": p is not None and p > 0,
        "C_beats_P": mae["C"] < mae["P"],
        "weak_benchmark": mae["B"] >= mae["P"],
        "interval_above_zero": lo is not None and lo > 0,
        "concentration_all_positive": all(x is not None and x > 0 for x in conc),
        "one_period": res["max_group_share_of_positive"] is not None and res["max_group_share_of_positive"] > 0.5,
        "material_missing": res["missing_label_rate_overall"] > 0.20 or res["missing_gap_G_terciles_pp"] > 5,
    }
    if not checks["C_beats_B"]:
        verdict = "No improvement observed"
    elif (checks["C_beats_P"] and checks["interval_above_zero"] and checks["concentration_all_positive"]
          and not checks["one_period"] and not checks["weak_benchmark"] and not checks["material_missing"]):
        verdict = "Worth independent replication"
    else:
        verdict = "Inconclusive"
    return verdict, checks


def score(pred, labels, frame, draws=BOOT_DRAWS, seed=BOOT_SEED, primary_quarters=None):
    labels = labels.copy()
    labels["next_filed"] = pd.to_datetime(labels["next_filed"])
    check_dates(labels["next_filed"], "labels.next_filed")
    pred = pred.copy()
    pred["industry"] = pred["industry"].astype(str)
    sf = build_scoring_frame(pred, labels, frame)
    if primary_quarters is not None:
        sf = sf[sf["quarter"].isin(primary_quarters)].copy()
        pred = pred[pred["quarter"].isin(primary_quarters)]
    sc = sf[(sf["label_status"] == "scored") & sf["Y"].notna()].copy()   # only 'scored' enters errors
    sc = sc.dropna(subset=["P", "B", "C", "C0"])
    for m in ("P", "B", "C", "C0"):
        sc[f"e_{m}"] = (sc["Y"] - sc[m]).abs() * BP
    sc["d"] = sc["e_B"] - sc["e_C"]
    sc["d_C_vs_C0"] = sc["e_C0"] - sc["e_C"]
    sc["d_P_minus_C"] = sc["e_P"] - sc["e_C"]
    sc["d_P_minus_B"] = sc["e_P"] - sc["e_B"]

    qs = {c: quarter_means(sc, c) for c in ("d", "d_C_vs_C0", "d_P_minus_C", "d_P_minus_B",
                                             "e_P", "e_B", "e_C", "e_C0")}
    quarterly = pd.DataFrame(qs)
    quarterly["n_scored"] = sc.groupby("quarter").size()
    quarterly["n_issuers"] = sc.groupby("quarter")["cik"].nunique()
    obs_q = list(quarterly.index)
    nq = len(obs_q)
    pq = sorted(pred["quarter"].unique())
    span = all_quarters(min(pq), max(pq)) if pq else []
    gaps = [q for q in span if q not in obs_q]
    idx = block_bootstrap_idx(nq, draws, seed)

    mae = {m: float(quarterly[f"e_{m}"].mean()) if nq else None for m in ("P", "B", "C", "C0")}
    primary = float(quarterly["d"].mean()) if nq else None
    res = {
        "n_scored_rows": int(len(sc)), "n_issuers": int(sc["cik"].nunique()), "n_quarters": nq,
        "quarters": obs_q, "gaps": gaps, "n_gaps": len(gaps), "n_full_blocks": nq // BLOCK,
        "primary_bp": primary, "primary_ci95": ci(quarterly["d"].values, idx),
        "mae_bp": mae,
        "relative_reduction_pct": (100 * (mae["B"] - mae["C"]) / mae["B"]) if nq and mae["B"] else None,
        "C_vs_C0_bp": float(quarterly["d_C_vs_C0"].mean()) if nq else None,
        "C_vs_C0_ci95": ci(quarterly["d_C_vs_C0"].values, idx),
        "mae_diff_bp": {"B_minus_C": primary, "P_minus_C": float(quarterly["d_P_minus_C"].mean()) if nq else None,
                        "P_minus_B": float(quarterly["d_P_minus_B"].mean()) if nq else None,
                        "C0_minus_C": float(quarterly["d_C_vs_C0"].mean()) if nq else None},
        "mae_diff_ci95": {"B_minus_C": ci(quarterly["d"].values, idx),
                          "P_minus_C": ci(quarterly["d_P_minus_C"].values, idx),
                          "P_minus_B": ci(quarterly["d_P_minus_B"].values, idx),
                          "C0_minus_C": ci(quarterly["d_C_vs_C0"].values, idx)},
        "bootstrap": {"block": BLOCK, "draws": draws, "seed": seed, "rng": "numpy.random.default_rng"},
    }

    # leave-one-vintage-out
    lovo = []
    for v in sorted(sc["vintage"].unique()):
        rest = sc[sc["vintage"] != v]
        lovo.append({"vintage_left_out": v, "n_rows_dropped": int((sc["vintage"] == v).sum()),
                     "primary_bp": primary_of(rest)})
    lovo = pd.DataFrame(lovo)
    res["leave_one_vintage_out"] = lovo.to_dict("records")
    # leave out industry with most scored rows
    if len(sc):
        top_ind = sc["industry"].value_counts().idxmax()
        res["leave_out_top_industry"] = {"industry": top_ind, "n_rows": int((sc["industry"] == top_ind).sum()),
                                         "primary_bp": primary_of(sc[sc["industry"] != top_ind])}
    # issuer-clustered mean
    res["issuer_clustered_mean_bp"] = float(sc.groupby("cik")["d"].mean().mean()) if len(sc) else None
    # concentration: share of the row-level sum of d from the top 1% |d|
    if len(sc):
        k = max(1, int(np.ceil(0.01 * len(sc))))
        top = sc.reindex(sc["d"].abs().sort_values(ascending=False).index[:k])
        tot = sc["d"].sum()
        res["top1pct_abs_d"] = {"k_rows": k, "sum_top_bp": float(top["d"].sum()), "sum_all_bp": float(tot),
                                "share": float(top["d"].sum() / tot) if tot != 0 else None}
    # input-side screen
    small = sc["R_qm3"].astype(float) < 1e7
    res["excluding_R_qm3_lt_10m"] = {"n_rows_dropped": int(small.sum()), "primary_bp": primary_of(sc[~small])}
    # residual variance share of S x G after B's regressors (descriptive, OLS on all scored rows)
    if len(sc) > 10:
        X = design(sc, "B", sorted(sc["industry"].unique())).to_numpy()
        A = np.column_stack([np.ones(len(X)), X])
        sg = (sc["S"].astype(float) * sc["G"].astype(float)).to_numpy()
        coef, *_ = np.linalg.lstsq(A, sg, rcond=None)
        resid = sg - A @ coef
        res["SxG_residual_variance_share"] = float(resid.var() / sg.var()) if sg.var() > 0 else None

    # protocol v2: decision interval, one-period share, drop top 1% |d|
    if len(sc):
        qv = sc.groupby("quarter")["vintage"].agg(lambda x: x.value_counts().idxmax())
        vt = vintage_t_interval(quarterly["d"], qv)
        res["vintage_year_interval"] = vt
        boot = res["primary_ci95"]
        if "ci95" in vt and (vt["ci95"][1] - vt["ci95"][0]) > (boot[1] - boot[0]):
            res["decision_ci95"], res["decision_interval_source"] = vt["ci95"], "vintage-year t"
        else:
            res["decision_ci95"], res["decision_interval_source"] = boot, "block bootstrap"
        pos = [max(g["mean_bp"], 0) * len(g["quarters"]) for g in vt["groups"]]
        res["max_group_share_of_positive"] = float(max(pos) / sum(pos)) if sum(pos) > 0 else None
        k = max(1, int(np.ceil(0.01 * len(sc))))
        keep = sc.drop(sc["d"].abs().sort_values(ascending=False).index[:k])
        res["drop_top1pct_abs_d_primary_bp"] = primary_of(keep)

    # missing-label rates over every predicted (model-eligible, forecast-period) row
    allr = sf.copy()
    allr["missing_label"] = (allr["label_status"] != "scored").astype(float)
    allr["G_tercile"] = pd.qcut(allr["G"].astype(float).rank(method="first"), 3, labels=["low", "mid", "high"])

    def rates(by):
        g = allr.groupby(by, observed=True)
        t = g["missing_label"].agg(["size", "mean"]).rename(columns={"size": "n_rows", "mean": "missing_rate"})
        st = pd.crosstab(allr[by], allr["label_status"])
        return t.join(st)
    miss = {k: rates(k) for k in ("industry", "quarter", "G_tercile")}
    res["missing_label_rate_overall"] = float(allr["missing_label"].mean()) if len(allr) else None
    res["label_status_counts"] = allr["label_status"].value_counts().to_dict()
    mt = miss["G_tercile"]["missing_rate"]
    res["missing_gap_G_terciles_pp"] = float(100 * abs(mt.get("high", 0) - mt.get("low", 0))) if len(mt) else 0.0
    if len(sc):
        res["verdict_rule"], res["verdict_checks"] = decide(res)
    return res, quarterly, lovo, miss, sc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pred", required=True)
    ap.add_argument("--labels", required=True)
    ap.add_argument("--frame", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--log", default=None, help="forecast_log.csv; with --E selects primary quarters")
    ap.add_argument("--E", default=None, help="frozen E; complete quarters must end on/before E-180")
    ap.add_argument("--all-quarters", action="store_true", help="diagnostic: score every predicted quarter")
    ap.add_argument("--draws", type=int, default=BOOT_DRAWS)
    ap.add_argument("--seed", type=int, default=BOOT_SEED)
    a = ap.parse_args()
    dt = {"cik": str, "adsh": str, "industry": str}
    pred = pd.read_csv(a.pred, dtype=dt)
    labels = pd.read_csv(a.labels, dtype={"cik": str, "adsh": str, "adsh_next": str})
    frame = pd.read_csv(a.frame, dtype=dt)
    pq = None
    if a.log and a.E and not a.all_quarters:
        lg = pd.read_csv(a.log)
        tmax = pd.Timestamp(a.E) - pd.Timedelta(days=180)
        lg = lg[lg["status"] == "fitted"].copy()
        lg["q_end"] = pd.PeriodIndex(lg["quarter"], freq="Q").end_time.normalize()
        lg["complete"] = lg["q_end"] <= tmax
        lg["primary"] = lg["complete"] & lg["identified"].astype(str).str.lower().eq("true")
        pq = list(lg.loc[lg["primary"], "quarter"])
        print("primary quarters:", pq)
    res, quarterly, lovo, miss, sc = score(pred, labels, frame, a.draws, a.seed, pq)
    res["primary_quarter_rule"] = "complete calendar quarter <= E-180 and refit with >=500 training rows from >=2 vintages" if pq is not None else "all predicted quarters (diagnostic)"
    os.makedirs(a.outdir, exist_ok=True)
    with open(os.path.join(a.outdir, "results.json"), "w") as fh:
        json.dump(res, fh, indent=2, default=str)
    quarterly.to_csv(os.path.join(a.outdir, "quarterly.csv"))
    lovo.to_csv(os.path.join(a.outdir, "lovo.csv"), index=False)
    for k, t in miss.items():
        t.to_csv(os.path.join(a.outdir, f"missing_by_{k}.csv"))
    sc.to_csv(os.path.join(a.outdir, "scored_rows.csv"), index=False)
    print(f"score: {res['n_scored_rows']} scored rows, {res['n_quarters']} quarters -> {a.outdir}/results.json")


if __name__ == "__main__":
    main()
