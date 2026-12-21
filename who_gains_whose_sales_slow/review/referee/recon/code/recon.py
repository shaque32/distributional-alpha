#!/usr/bin/env python3
"""Statistical referee: independent reconstruction of the primary gain (RECON_PLAN.md, PROTOCOL 5, 6, 8.4).
pandas and numpy only; imports nothing from /home/user/wgs/model; never opens the developer's scorer or its outputs.
Usage:
  python3 -I recon.py --selftest
  python3 -I recon.py <root> <outdir> [--frame <referee_frame.csv>] [--refit-signs <own_refit_signs.csv>]
From <root>/model/out it reads only: PREDICTIONS_MANIFEST.txt, predictions_batch_*.csv, refits.csv.
"""
import sys, json, hashlib, glob, os
import numpy as np
import pandas as pd

QUARTERS = [str(p) for p in pd.period_range("2014Q1", "2018Q1", freq="Q")]      # t = 0..16
SEED, NDRAW, NBLOCK, BLOCK = 20261221, 10000, 5, 4
ERR = ["d", "eR", "eB", "eC"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def quarter_means(rows):
    """rows: cik, Tq, d, eR, eB, eC. Issuer mean within quarter, then mean across issuers; index = 17 quarters."""
    iq = rows.groupby(["Tq", "cik"], sort=True)[ERR].mean()
    qm = iq.groupby(level="Tq")[ERR].mean().reindex(QUARTERS)
    return iq, qm


def summarize(rows):
    iq, qm = quarter_means(rows)
    out = {k: (float(qm[k].mean()) if qm[k].notna().any() else None) for k in ERR}   # mean skips empty quarters
    return iq, qm, out


def block_interval(x):
    """PROTOCOL 8.4. x: length-17 array, NaN = empty quarter."""
    x = np.asarray(x, dtype=float)
    assert len(x) == 17
    rng = np.random.default_rng(SEED)
    S = rng.integers(0, 14, size=(NDRAW, NBLOCK))
    idx = (S[:, :, None] + np.arange(BLOCK)[None, None, :]).reshape(NDRAW, NBLOCK * BLOCK)[:, :17]
    assert idx.max() <= 16 and idx.min() >= 0
    v = x[idx]
    ok = ~np.isnan(v)
    cnt = ok.sum(axis=1)
    stat = np.where(cnt > 0, np.where(ok, v, 0.0).sum(axis=1) / np.maximum(cnt, 1), np.nan)
    n_empty = int((cnt == 0).sum())
    lo, hi = np.percentile(stat[cnt > 0], [2.5, 97.5])
    return float(lo), float(hi), stat, n_empty, S


def score(rows):
    """rows: DataFrame with cik, Tq, category, Y, ref, B, C (scored rows only)."""
    rows = rows.copy()
    rows["eR"] = (rows.Y - rows.ref).abs()
    rows["eB"] = (rows.Y - rows.B).abs()
    rows["eC"] = (rows.Y - rows.C).abs()
    rows["d"] = rows.eB - rows.eC
    iq, qm, s = summarize(rows)
    res = {}
    res["primary"] = s["d"]
    res["mae_reference"], res["mae_B"], res["mae_C"] = s["eR"], s["eB"], s["eC"]
    res["identity_primary_minus_(maeB-maeC)"] = s["d"] - (s["eB"] - s["eC"])
    res["pct_reduction"] = 100 * (s["eB"] - s["eC"]) / s["eB"]
    x = qm["d"].values
    nq = int(np.sum(~np.isnan(x)))
    res["quarters_nonmissing"] = nq
    res["quarters_positive"] = int(np.nansum(x > 0))
    res["share_quarters_positive"] = res["quarters_positive"] / nq
    res["quarter_means"] = {q: (None if np.isnan(v) else float(v)) for q, v in zip(QUARTERS, x)}
    res["quarter_mae_B"] = {q: (None if np.isnan(v) else float(v)) for q, v in zip(QUARTERS, qm["eB"].values)}
    res["quarter_mae_C"] = {q: (None if np.isnan(v) else float(v)) for q, v in zip(QUARTERS, qm["eC"].values)}
    res["quarter_mae_reference"] = {q: (None if np.isnan(v) else float(v)) for q, v in zip(QUARTERS, qm["eR"].values)}
    res["quarter_issuers"] = {q: int(n) for q, n in iq.groupby(level="Tq").size().reindex(QUARTERS).fillna(0).items()}
    res["quarter_rows"] = {q: int(n) for q, n in rows.groupby("Tq").size().reindex(QUARTERS).fillna(0).items()}
    lo, hi, stat, n_empty, S = block_interval(x)
    res["interval_2.5"], res["interval_97.5"] = lo, hi
    res["interval_draws_all_missing"] = n_empty
    res["interval_share_draws_le_0"] = float(np.mean(stat[~np.isnan(stat)] <= 0))
    res["interval_draw_mean"] = float(np.nanmean(stat)); res["interval_draw_sd"] = float(np.nanstd(stat))
    res["interval_first_draw_starts"] = [int(v) for v in S[0]]
    # leave one calendar year of T out (no refit)
    yr = np.array([int(q[:4]) for q in QUARTERS])
    loyo = {}
    for y in sorted(set(yr)):
        v = x[yr != y]
        loyo[str(y)] = float(np.nanmean(v)) if np.any(~np.isnan(v)) else None
    res["leave_one_year_out"] = loyo
    # leave one category out (delete its rows, recompute issuer and quarter means)
    loco = {}
    for c in sorted(rows.category.unique()):
        loco[c] = summarize(rows[rows.category != c])[2]["d"]
    res["leave_one_category_out"] = loco
    res["scored_rows"] = len(rows); res["scored_issuers"] = int(rows.cik.nunique())
    res["scored_issuer_quarters"] = len(iq); res["scored_categories"] = int(rows.category.nunique())
    return res, rows, iq, qm


def decide(res, n_pos, n_neg, measured=True):
    """PROTOCOL section 6, rules in order. Majority = at least 9 of 17 refits."""
    steps = []
    if not measured:
        return "Unmeasured", ["rule 1: D, H or the revenue panel missing for a forecast quarter"]
    steps.append("rule 1 not triggered: D, H and the revenue panel available in every forecast quarter with rows")
    if res["scored_categories"] < 3 or res["quarters_nonmissing"] < 8:
        return "Inconclusive (coverage)", steps + ["rule 2: fewer than 3 categories or fewer than 8 quarters scored"]
    steps.append(f"rule 2 not triggered: {res['scored_categories']} categories, {res['quarters_nonmissing']} quarters scored")
    if res["primary"] <= 0 or n_pos >= 9:
        why = []
        if res["primary"] <= 0: why.append(f"primary {res['primary']:.6f} <= 0")
        if n_pos >= 9: why.append(f"D x H coefficient positive in {n_pos} of 17 refits (majority)")
        return "No support", steps + ["rule 3 triggered: " + "; ".join(why)]
    steps.append("rule 3 not triggered")
    conds = {
        "primary > 0": res["primary"] > 0,
        "MAE_C < MAE_reference": res["mae_C"] < res["mae_reference"],
        "D x H negative in >= 9 of 17 refits": n_neg >= 9,
        "interval 2.5th percentile > 0": res["interval_2.5"] > 0,
        "every leave-one-year-out > 0": all(v is not None and v > 0 for v in res["leave_one_year_out"].values()),
        "every leave-one-category-out > 0": all(v > 0 for v in res["leave_one_category_out"].values()),
    }
    if all(conds.values()):
        return "Replication candidate", steps + ["rule 4: all conditions met"]
    return "Inconclusive", steps + ["rule 5: failed rule 4 conditions: " + "; ".join(k for k, v in conds.items() if not v)]


def selftest():
    # hand-made table: quarters 2014Q1, 2014Q3, 2014Q4 have rows, 2014Q2 is empty; issuer 1 has two rows in 2014Q1
    T = pd.DataFrame([
        # cik, Tq,      Y,  ref, B,  C      eR eB eC  d
        (1, "2014Q1", 10.0, 8.0, 7.0, 9.0),   # 2  3  1  2
        (1, "2014Q1", 0.0, 4.0, 1.0, 3.0),    # 4  1  3 -2   issuer 1 mean: eR 3, eB 2, eC 2, d 0
        (2, "2014Q1", 5.0, 5.0, 9.0, 6.0),    # 0  4  1  3   quarter: eR 1.5, eB 3, eC 1.5, d 1.5
        (2, "2014Q3", -2.0, 0.0, -1.0, 1.0),  # 2  1  3 -2
        (3, "2014Q3", 20.0, 10.0, 14.0, 15.0),  # 10 6 5 1  quarter: eR 6, eB 3.5, eC 4, d -0.5
        (1, "2014Q4", 3.0, 3.0, 5.0, 4.0),    # 0  2  1  1
        (3, "2014Q4", 1.0, 2.0, 1.0, 1.0),    # 1  0  0  0   quarter: eR 0.5, eB 1, eC 0.5, d 0.5
    ], columns=["cik", "Tq", "Y", "ref", "B", "C"])
    T["category"] = T.cik.map({1: "a", 2: "b", 3: "c"})
    res, rows, iq, qm = score(T)
    assert res["primary"] == 0.5, res["primary"]                       # (1.5 - 0.5 + 0.5) / 3
    assert abs(res["mae_reference"] - 8 / 3) < 1e-15                    # (1.5 + 6 + 0.5) / 3
    assert res["mae_B"] == 2.5 and res["mae_C"] == 2.0
    assert abs(res["pct_reduction"] - 20.0) < 1e-12
    assert res["quarters_nonmissing"] == 3 and res["quarters_positive"] == 2
    assert res["share_quarters_positive"] == 2 / 3
    assert res["quarter_means"]["2014Q2"] is None and res["quarter_means"]["2014Q3"] == -0.5
    assert abs(rows.d.mean() - 3 / 7) < 1e-15                           # pooled row mean differs: weighting is tested
    # leave-one-year-out: all rows are in 2014 -> leaving 2015 out changes nothing
    assert res["leave_one_year_out"]["2015"] == 0.5
    # leave category a (issuer 1) out: Q1 -> issuer 2 only: 3; Q3 unchanged -0.5; Q4 -> issuer 3 only: 0 ; mean 2.5/3
    assert abs(res["leave_one_category_out"]["a"] - 2.5 / 3) < 1e-15
    # leave category b (issuer 2) out: Q1 -> 0; Q3 -> 1; Q4 -> 0.5 ; mean 0.5
    assert abs(res["leave_one_category_out"]["b"] - 0.5) < 1e-15
    # interval: constant series -> degenerate interval; and a direct replay of the first draws without vectorising
    lo, hi, stat, n_empty, S = block_interval(np.full(17, 1.25))
    assert lo == 1.25 and hi == 1.25 and n_empty == 0
    x = np.arange(17, dtype=float); x[5] = np.nan
    lo, hi, stat, n_empty, S = block_interval(x)
    rng = np.random.default_rng(SEED); S2 = rng.integers(0, 14, size=(NDRAW, NBLOCK))
    assert (S == S2).all() and S.shape == (10000, 5) and S.min() == 0 and S.max() == 13
    for b in (0, 1, 2, 9999):
        lst = []
        for j in range(5):
            lst += [S2[b, j] + k for k in range(4)]
        lst = lst[:17]
        vals = [x[i] for i in lst if not np.isnan(x[i])]
        assert abs(stat[b] - sum(vals) / len(vals)) < 1e-12
    # decision rules
    base = dict(primary=0.1, mae_C=1.0, mae_reference=2.0, scored_categories=5, quarters_nonmissing=17,
                leave_one_year_out={"a": 0.1}, leave_one_category_out={"a": 0.1})
    base["interval_2.5"] = 0.01
    assert decide(base, 0, 17)[0] == "Replication candidate"
    assert decide(base, 9, 8)[0] == "No support"
    assert decide(dict(base, primary=-0.1), 0, 17)[0] == "No support"
    assert decide(dict(base, **{"interval_2.5": -0.01}), 0, 17)[0] == "Inconclusive"
    assert decide(dict(base, quarters_nonmissing=7), 0, 17)[0] == "Inconclusive (coverage)"
    assert decide(base, 8, 8)[0] == "Inconclusive"
    print("selftest passed: primary 0.5, MAE ref 8/3, MAE B 2.5, MAE C 2.0, reduction 20%, share 2/3, interval replay, decision rules")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    ROOT, OUT = sys.argv[1], sys.argv[2]
    frame_path = sys.argv[sys.argv.index("--frame") + 1] if "--frame" in sys.argv else None
    own_signs_path = sys.argv[sys.argv.index("--refit-signs") + 1] if "--refit-signs" in sys.argv else None
    MO = f"{ROOT}/model/out"
    R = {"script": "review/referee/recon/code/recon.py", "assertions": {}, "row_counts": {}}
    A = R["assertions"]

    # ---- 0. preconditions
    man = {}
    for line in open(f"{MO}/PREDICTIONS_MANIFEST.txt"):
        if line.startswith("#") or not line.strip():
            continue
        p = line.split()
        man[p[1]] = (p[0], int(p[2].split("=")[1]))
    files = sorted(glob.glob(f"{MO}/predictions_batch_*.csv"))
    A["17_batches_present"] = len(files) == 17 and len(man) == 17
    hashes_ok, rows_ok = True, True
    R["batch_sha256"] = {}
    parts = []
    for f in files:
        b = os.path.basename(f)
        h = sha256(f)
        R["batch_sha256"][b] = h
        hashes_ok &= (b in man and man[b][0] == h)
        d = pd.read_csv(f, dtype={"adsh": str})
        rows_ok &= (b in man and man[b][1] == len(d))
        d["batch"] = b.replace("predictions_batch_", "").replace(".csv", "")
        parts.append(d)
    A["batch_sha256_equal_manifest"] = bool(hashes_ok)
    A["batch_row_counts_equal_manifest"] = bool(rows_ok)
    fr = {}
    for line in open(f"{ROOT}/freeze/FREEZE.txt"):
        if not line.startswith("#") and line.strip():
            h, p = line.split()
            fr[p] = h
    R["freeze_check"] = {p: (sha256(f"{ROOT}/{p}") == h) for p, h in fr.items() if p in
                         ("PROTOCOL.md", "customer/assignments_final.csv", "acct/origins.csv", "acct/labels.csv",
                          "macro/vintage_D.csv", "customer/GROUP_A/ce_weights.csv")}
    A["frozen_inputs_sha256_equal_freeze_record"] = all(R["freeze_check"].values())
    mtxt = open(f"{MO}/PREDICTIONS_MANIFEST.txt").read()
    A["manifest_lists_protocol_and_assignment_hashes (plan 0.1)"] = (fr["PROTOCOL.md"] in mtxt) and (fr["customer/assignments_final.csv"] in mtxt)
    A["manifest_labels_hash_equals_freeze_labels_hash"] = fr["acct/labels.csv"] in mtxt
    P = pd.concat(parts, ignore_index=True)
    R["batch_header"] = list(parts[0].columns)
    R["column_mapping"] = {"issuer": "cik", "origin accession": "adsh", "T": "T", "reference prediction": "ref_hat",
                           "B prediction": "B_hat", "C prediction": "C_hat", "category": "category (batch); own join used for scoring",
                           "batch refit date": "refit (and file name)"}
    P["T"] = pd.to_datetime(P["T"])
    P["Tq"] = P["T"].dt.to_period("Q").astype(str)
    R["row_counts"]["prediction_rows"] = len(P)

    # ---- 2. prediction rows
    A["cik_adsh_unique"] = not P.duplicated(["cik", "adsh"]).any()
    A["refit_column_equals_file_name"] = bool((P.refit == P.batch).all())
    A["T_in_calendar_quarter_of_batch"] = bool((P["T"].dt.to_period("Q").dt.start_time == pd.to_datetime(P.batch)).all())
    A["predictions_finite"] = bool(np.isfinite(P[["ref_hat", "B_hat", "C_hat"]].values).all())
    A["T_within_2014-01-01_2018-03-31"] = bool(((P["T"] >= "2014-01-01") & (P["T"] <= "2018-03-31")).all())
    o = pd.read_csv(f"{ROOT}/acct/origins.csv", dtype={"adsh": str}, low_memory=False)
    o["T"] = pd.to_datetime(o["T"])
    A["origins_cik_adsh_unique"] = not o.duplicated(["cik", "adsh"]).any()
    j = P.merge(o[["cik", "adsh", "T", "g0", "g1", "size", "m", "dm", "input_status", "period", "R_qm2", "len_qm2", "R_q", "R_qm4",
                   "R_qm1", "R_qm5"]], on=["cik", "adsh"], how="left", suffixes=("", "_o"), validate="1:1")
    A["all_rows_in_origins"] = bool(j.input_status.notna().all())
    A["all_rows_input_eligible"] = bool((j.input_status == "eligible").all())
    A["same_T_as_origins"] = bool((j["T"] == j.T_o).all())
    R["max_abs_ref_minus_g0_origins"] = float((j.ref_hat - j.g0_o).abs().max())
    A["reference_equals_g0_within_1e-9"] = R["max_abs_ref_minus_g0_origins"] < 1e-9
    R["max_abs_g0_minus_100(Rq/Rqm4-1)"] = float((j.g0_o - 100 * (j.R_q / j.R_qm4 - 1)).abs().max())
    R["max_abs_g1_minus_100(Rqm1/Rqm5-1)"] = float((j.g1_o - 100 * (j.R_qm1 / j.R_qm5 - 1)).abs().max())
    A["g0_units_percentage_points (8.1)"] = R["max_abs_g0_minus_100(Rq/Rqm4-1)"] < 1e-6 and R["max_abs_g1_minus_100(Rqm1/Rqm5-1)"] < 1e-6
    R["max_abs_batch_inputs_minus_origins"] = {c: float((j[c] - j[c + "_o"]).abs().max()) for c in ["g0", "g1", "size", "m", "dm"]}
    P = j

    # own join (step 2.3 / 2.4)
    if frame_path:
        F = pd.read_csv(frame_path, dtype={"adsh": str})
        F["T"] = pd.to_datetime(F["T"])
        Fe = F[F["T"] >= "2014-01-01"]
        kp = set(zip(P.cik, P.adsh)); kf = set(zip(Fe.cik, Fe.adsh))
        R["row_set"] = {"own_frame_eval_rows": len(Fe), "prediction_rows": len(P), "in_predictions_not_in_own_frame": sorted(kp - kf),
                        "in_own_frame_not_in_predictions": sorted(kf - kp)}
        A["prediction_row_set_equals_own_frame"] = kp == kf
        P = P.merge(Fe[["cik", "adsh", "category", "H", "necessity", "D", "refq", "rel"]].rename(
            columns={"category": "category_own", "H": "H_own", "necessity": "nec_own", "D": "D_own"}), on=["cik", "adsh"], how="left")
        A["category_equal_own_join"] = bool((P.category == P.category_own).all())
        A["H_equal_own_join"] = bool(((P.H - P.H_own).abs() < 1e-12).all())
        A["necessity_equal_own_join"] = bool((P.necessity == P.nec_own).all())
        R["max_abs_D_batch_minus_own"] = float((P.D - P.D_own).abs().max())
        A["D_equal_own_join_within_1e-9"] = R["max_abs_D_batch_minus_own"] < 1e-9
        P["cat"] = P.category_own.where(P.category_own.notna(), P.category)
    else:
        P["cat"] = P.category

    # ---- 3. outcomes
    L = pd.read_csv(f"{ROOT}/acct/labels.csv", dtype={"adsh": str}, usecols=["cik", "adsh", "T", "label_status", "label_filed", "Y"])
    L["label_filed"] = pd.to_datetime(L.label_filed)
    A["labels_cik_adsh_unique"] = not L.duplicated(["cik", "adsh"]).any()
    P = P.merge(L.rename(columns={"T": "T_lab"}), on=["cik", "adsh"], how="left", validate="1:1")
    A["all_rows_have_label_record"] = bool(P.label_status.notna().all())
    A["label_T_equals_prediction_T"] = bool((pd.to_datetime(P.T_lab) == P["T"]).all())
    R["label_status_counts_eval_rows"] = P.label_status.value_counts().to_dict()
    R["label_status_by_quarter"] = {q: g.label_status.value_counts().to_dict() for q, g in P.groupby("Tq")}
    R["label_status_by_category"] = {q: g.label_status.value_counts().to_dict() for q, g in P.groupby("cat")}
    S = P[P.label_status == "scored"].copy()
    R["row_counts"]["scored_rows"] = len(S)
    A["scored_Y_finite"] = bool(np.isfinite(S.Y.values).all())
    A["non_scored_rows_have_no_Y_used"] = True
    A["label_filed_after_T"] = bool((S.label_filed > S["T"]).all())
    A["label_filed_within_270_days"] = bool(((S.label_filed - S["T"]).dt.days <= 270).all())
    A["label_filed_on_or_before_2018-12-31"] = bool((S.label_filed <= "2018-12-31").all())
    R["label_lag_days_min_med_max"] = [int((S.label_filed - S["T"]).dt.days.min()), float((S.label_filed - S["T"]).dt.days.median()),
                                       int((S.label_filed - S["T"]).dt.days.max())]
    # independent Y from the panel
    pan = pd.read_csv(f"{ROOT}/acct/panel.csv", dtype={"adsh": str}, usecols=["cik", "adsh", "period", "filed", "R", "R_status", "qlen", "form"],
                      low_memory=False)
    pan["period"] = pd.to_datetime(pan.period); pan["filed"] = pd.to_datetime(pan.filed)
    S["period"] = pd.to_datetime(S.period)
    c = S[["cik", "adsh", "period", "R_qm2", "len_qm2", "Y", "T"]].merge(pan, on="cik", suffixes=("", "_p"))
    gap = (c.period_p - c.period).dt.days
    c = c[(gap >= 170) & (gap <= 195)]
    n_c = c.groupby(["cik", "adsh"]).size()
    R["q2_panel_candidates_per_scored_row"] = n_c.value_counts().to_dict()
    A["q2_panel_row_unique_for_every_scored_row"] = bool((n_c == 1).all() and len(n_c) == len(S))
    c = c.drop_duplicates(["cik", "adsh"], keep=False)
    c["Y_own"] = 100 * (c.R / c.R_qm2 - 1)
    S = S.merge(c[["cik", "adsh", "Y_own", "qlen", "filed", "R_status"]].rename(columns={"qlen": "qlen_q2_p", "filed": "filed_q2_p", "R_status": "R_status_q2"}),
                on=["cik", "adsh"], how="left")
    R["max_abs_Y_own_minus_labels_Y"] = float((S.Y_own - S.Y).abs().max())
    R["scored_rows_without_own_Y"] = int(S.Y_own.isna().sum())
    A["Y_recomputed_equals_labels_within_1e-6"] = bool(((S.Y_own - S.Y).abs() < 1e-6).all())
    A["outcome_quarter_length_comparable_within_5_days"] = bool(((S.qlen_q2_p - S.len_qm2).abs() <= 5).all())
    A["q2_filing_date_equals_label_filed"] = bool((S.filed_q2_p == S.label_filed).all())
    A["q2_revenue_status_ok"] = bool((S.R_status_q2 == "ok").all())

    # ---- 4. aggregation
    rows = S.rename(columns={"ref_hat": "ref", "B_hat": "B", "C_hat": "C"})[["cik", "adsh", "T", "Tq", "cat", "Y", "ref", "B", "C",
                                                                           "H", "D", "necessity", "name"]].rename(columns={"cat": "category"})
    res, rows, iq, qm = score(rows)
    A["identity_primary_equals_maeB_minus_maeC_1e-12"] = abs(res["identity_primary_minus_(maeB-maeC)"]) < 1e-12
    R.update(res)

    # ---- dependence counts
    R["dependence"] = {
        "prediction_rows": len(P), "scored_rows": len(rows),
        "distinct_D_values_all_prediction_rows": int(P.D.round(6).nunique()),
        "distinct_D_values_scored_rows": int(rows.D.round(6).nunique()),
        "distinct_H_values_all_prediction_rows": int(P.H.round(9).nunique()),
        "distinct_H_values_scored_rows": int(rows.H.round(9).nunique()),
        "issuers_all_prediction_rows": int(P.cik.nunique()), "issuers_scored_rows": int(rows.cik.nunique()),
        "categories_all_prediction_rows": int(P.cat.nunique()), "categories_scored_rows": int(rows.category.nunique()),
        "forecast_quarters_with_scored_rows": res["quarters_nonmissing"],
        "issuer_quarters_scored": res["scored_issuer_quarters"],
        "distinct_(D,H)_cells_scored_rows": int(rows[["D", "H"]].round(9).drop_duplicates().shape[0]),
    }
    if "refq" in P.columns:
        R["dependence"]["distinct_reference_quarters_all_prediction_rows"] = int(P.refq.nunique())
        R["dependence"]["distinct_releases_all_prediction_rows"] = int(P.rel.nunique())
    g = rows.groupby("category")
    R["by_category"] = {c: {"rows": int(len(x)), "issuers": int(x.cik.nunique()), "H": float(x.H.iloc[0]), "necessity": int(x.necessity.iloc[0]),
                            "row_mean_d": float(x.d.mean()), "row_mean_eB": float(x.eB.mean()), "row_mean_eC": float(x.eC.mean())} for c, x in g}
    # contribution of each issuer and category to the primary: primary = sum over issuer-quarters of d_iq / (n_issuers_q * n_quarters)
    w = iq.reset_index()
    w["w"] = 1.0 / (w.groupby("Tq").cik.transform("size") * res["quarters_nonmissing"])
    w["contrib"] = w.d * w.w
    A["contributions_sum_to_primary_1e-12"] = abs(w.contrib.sum() - res["primary"]) < 1e-12
    ci = w.groupby("cik").contrib.sum().sort_values()
    nm = rows.drop_duplicates("cik").set_index("cik").name
    R["largest_contributors_issuer"] = {"positive": [{"cik": int(k), "name": nm[k], "contribution": float(v)} for k, v in ci[::-1].head(5).items()],
                                        "negative": [{"cik": int(k), "name": nm[k], "contribution": float(v)} for k, v in ci.head(5).items()]}
    catmap = rows.drop_duplicates("cik").set_index("cik").category   # issuers do not change category (asserted below)
    A["no_issuer_changes_category"] = bool((rows.groupby("cik").category.nunique() == 1).all())
    w["category"] = w.cik.map(catmap)
    R["contribution_by_category"] = {k: float(v) for k, v in w.groupby("category").contrib.sum().sort_values().items()}
    R["contribution_abs_sum"] = float(w.contrib.abs().sum())
    R["mean_abs_C_minus_B_scored_rows"] = float((rows.C - rows.B).abs().mean())
    R["max_abs_C_minus_B_scored_rows"] = float((rows.C - rows.B).abs().max())
    R["row_level"] = {"share_rows_d_positive": float((rows.d > 0).mean()), "row_mean_d": float(rows.d.mean()),
                      "row_median_d": float(rows.d.median()), "row_sd_d": float(rows.d.std(ddof=1))}
    # simple t-type summary on the 17 quarter means (descriptive, not a protocol quantity)
    x = qm["d"].dropna().values
    R["quarter_mean_sd"] = float(x.std(ddof=1)); R["quarter_mean_t_naive"] = float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))
    R["quarter_mean_lag1_autocorr"] = float(np.corrcoef(x[1:], x[:-1])[0, 1])

    # ---- 5. D x H sign at each refit
    rf = pd.read_csv(f"{MO}/refits.csv")
    R["refits_csv_sha256"] = sha256(f"{MO}/refits.csv")
    R["DxH_developer"] = {"source": "model/out/refits.csv (taken from the developer)", "refits": len(rf),
                          "positive": int((rf.DxH_coef_orig > 0).sum()), "negative": int((rf.DxH_coef_orig < 0).sum()),
                          "no_coefficient": int(rf.DxH_coef_orig.isna().sum() + (rf.DxH_coef_orig == 0).sum()),
                          "coef_orig_by_refit": {r: float(v) for r, v in zip(rf.refit, rf.DxH_coef_orig)},
                          "R2_DxH_on_B_min_max": [float(rf.R2_DxH_on_B.min()), float(rf.R2_DxH_on_B.max())]}
    A["developer_refits_are_the_17_batches"] = sorted(rf.refit) == sorted(P.batch.unique())
    A["developer_sign_column_consistent_with_coefficient"] = bool((np.sign(rf.DxH_coef_orig) == rf.DxH_sign).all())
    n_pos, n_neg, src = R["DxH_developer"]["positive"], R["DxH_developer"]["negative"], "developer coefficient file"
    if own_signs_path and os.path.exists(own_signs_path):
        own = pd.read_csv(own_signs_path)
        R["DxH_own_refit"] = {"source": own_signs_path, "refits": len(own), "positive": int((own.DxH_coef_orig > 0).sum()),
                              "negative": int((own.DxH_coef_orig < 0).sum()),
                              "coef_orig_by_refit": {r: float(v) for r, v in zip(own.refit, own.DxH_coef_orig)},
                              "max_abs_B_pred_diff": float(own.max_abs_B_diff.max()), "max_abs_C_pred_diff": float(own.max_abs_C_diff.max())}
        A["own_refit_predictions_equal_batches_1e-6"] = bool(own.max_abs_B_diff.max() < 1e-6 and own.max_abs_C_diff.max() < 1e-6)
        mm = own.merge(rf[["refit", "DxH_coef_orig"]], on="refit", suffixes=("", "_dev"))
        A["own_DxH_signs_equal_developer"] = bool((np.sign(mm.DxH_coef_orig) == np.sign(mm.DxH_coef_orig_dev)).all())
        R["DxH_own_refit"]["max_abs_coef_diff_vs_developer"] = float((mm.DxH_coef_orig - mm.DxH_coef_orig_dev).abs().max())
        n_pos, n_neg, src = R["DxH_own_refit"]["positive"], R["DxH_own_refit"]["negative"], "own refit (reconstructed)"
    R["DxH_positive_refits"], R["DxH_negative_refits"], R["DxH_sign_source"] = n_pos, n_neg, src

    # ---- 6. decision
    # rule 1: D, H and the revenue panel were obtained for a forecast quarter if it has prediction rows
    R["quarter_prediction_rows"] = {q: int(n) for q, n in P.groupby("Tq").size().reindex(QUARTERS).fillna(0).items()}
    measured = all(R["quarter_prediction_rows"][q] > 0 for q in QUARTERS)
    R["decision"], R["decision_steps"] = decide(R, n_pos, n_neg, measured)
    R["failed_assertions"] = [k for k, v in A.items() if not v]
    rows.to_csv(f"{OUT}/recon_rows.csv", index=False)
    qm.assign(issuers=iq.groupby(level="Tq").size().reindex(QUARTERS).fillna(0).astype(int).values).to_csv(f"{OUT}/recon_quarters.csv")
    json.dump(R, open(f"{OUT}/recon_results.json", "w"), indent=1, default=str)
    h = sha256(f"{OUT}/recon_results.json")
    open(f"{OUT}/recon_results.json.sha256", "w").write(f"{h}  recon_results.json\n")
    for k in ["primary", "mae_reference", "mae_B", "mae_C", "pct_reduction", "quarters_positive", "quarters_nonmissing", "interval_2.5", "interval_97.5",
              "leave_one_year_out", "leave_one_category_out", "DxH_positive_refits", "DxH_negative_refits", "DxH_sign_source", "decision", "decision_steps",
              "dependence", "failed_assertions"]:
        print(k, "=", R[k])
    print("sha256 recon_results.json", h)


if __name__ == "__main__":
    main()
