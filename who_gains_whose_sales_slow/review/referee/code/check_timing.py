#!/usr/bin/env python3
"""Referee pre-score audit, timing checks. INPUT COLUMNS ONLY.
Reads acct/origins.csv, acct/panel.csv, and from acct/labels.csv ONLY the columns
cik, adsh, T, label_status, label_filed (never Y, R_q2 or any other outcome value).
Usage: python3 -I check_timing.py /home/user/wgs /home/user/wgs/review/referee/out
"""
import sys, json
import numpy as np
import pandas as pd

ROOT, OUT = sys.argv[1], sys.argv[2]
res = {}
o = pd.read_csv(f"{ROOT}/acct/origins.csv", dtype={"adsh": str})
P = pd.read_csv(f"{ROOT}/acct/panel.csv", dtype={"adsh": str})
for c in ["period", "filed"]:
    P[c] = pd.to_datetime(P[c])
dcols = [c for c in o.columns if c.startswith(("period", "filed")) or c in ("T", "q1_end_predicted")]
for c in dcols:
    o[c] = pd.to_datetime(o[c])
e = o[o.input_status == "eligible"].copy()
res["origin_rows"] = len(o); res["eligible"] = len(e); res["eligible_issuers"] = int(e.cik.nunique())

# 1. units of g0, g1 (PROTOCOL 7.4 says fractions)
g0_frac = e.R_q / e.R_qm4 - 1
g1_frac = e.R_qm1 / e.R_qm5 - 1
res["g0_matches_fraction"] = int(np.isclose(e.g0, g0_frac, rtol=1e-6, atol=1e-9).sum())
res["g0_matches_percent"] = int(np.isclose(e.g0, 100 * g0_frac, rtol=1e-6, atol=1e-7).sum())
res["g1_matches_fraction"] = int(np.isclose(e.g1, g1_frac, rtol=1e-6, atol=1e-9).sum())
res["g1_matches_percent"] = int(np.isclose(e.g1, 100 * g1_frac, rtol=1e-6, atol=1e-7).sum())
res["g0_abs_median"] = float(e.g0.abs().median())
res["size_matches_lnR"] = int(np.isclose(e["size"], np.log(e.R_q)).sum())
res["m_matches"] = int(np.isclose(e.m, e.O_q / e.R_q).sum())
res["dm_matches"] = int(np.isclose(e.dm, e.O_q / e.R_q - e.O_qm4 / e.R_qm4).sum())

# 2. T definition and window
res["T_eq_filed_plus_1"] = int((e["T"] == e.filed + pd.Timedelta(days=1)).sum())
res["T_min"], res["T_max"] = str(e["T"].min().date()), str(e["T"].max().date())
# 3. public-before-T for every input (all eligible rows)
for lag in ["qm1", "qm2", "qm4", "qm5"]:
    res[f"{lag}_filed_gt_T"] = int((e[f"filed_{lag}"] > e["T"]).sum())
    res[f"{lag}_filed_missing"] = int(e[f"filed_{lag}"].isna().sum())
    res[f"{lag}_filed_ge_origin_filed"] = int((e[f"filed_{lag}"] >= e.filed).sum())
# 4. windows
WIN = {"qm1": (-100, -80), "qm2": (-195, -170), "qm4": (-380, -350), "qm5": (-475, -440)}
for lag, (lo, hi) in WIN.items():
    d = (e[f"period_{lag}"] - e.period).dt.days
    res[f"{lag}_window_violations"] = int(((d < lo) | (d > hi)).sum())
# 5. size screens
res["R_q_nonpos"] = int((e.R_q <= 0).sum()); res["R_qm1_nonpos"] = int((e.R_qm1 <= 0).sum())
for lag in ["qm2", "qm4", "qm5"]:
    res[f"R_{lag}_lt_10m"] = int((e[f"R_{lag}"] < 1e7).sum())
# 6. lengths
res["len_q_outside_84_98"] = int(((e.len_q < 84) | (e.len_q > 98)).sum())
res["len_q_eq_98_or_97"] = int((e.len_q >= 96).sum())
res["g0_len_mismatch_gt5"] = int(((e.len_q - e.len_qm4).abs() > 5).sum())
res["g1_len_mismatch_gt5"] = int(((e.len_qm1 - e.len_qm5).abs() > 5).sum())
# 7. timing rule: period < T <= predicted q+1 end; compare with ACTUAL calendar of q+1 (period end only; no values)
res["T_le_period"] = int((e["T"] <= e.period).sum())
res["T_gt_q1_end_predicted"] = int((e["T"] > e.q1_end_predicted).sum())
res["q1_public_at_T"] = int(e.q1_adsh_if_public.notna().sum())
Pk = P[["cik", "period"]].rename(columns={"period": "p2"})
m = e[["cik", "adsh", "period", "T", "q1_end_predicted"]].merge(Pk, on="cik")
dd = (m.p2 - m.period).dt.days
m1 = m[(dd >= 80) & (dd <= 100)].drop_duplicates(["cik", "adsh"])
res["eligible_with_actual_q1_period_in_panel"] = len(m1)
res["T_after_actual_q1_end"] = int((m1["T"] > m1.p2).sum())
res["T_after_actual_q1_end_days_max"] = int((m1["T"] - m1.p2).dt.days.max())
diff = (m1.q1_end_predicted - m1.p2).dt.days
res["predicted_minus_actual_q1_end_days"] = {str(k): int(v) for k, v in diff.value_counts().sort_index().items()}
viol = m1[m1["T"] > m1.p2].assign(days_into_q2=lambda x: (x["T"] - x.p2).dt.days)
viol.to_csv(f"{OUT}/T_after_actual_q1_end.csv", index=False)
res["no_qm3_default_91_used"] = int(e.period_qm3.isna().sum())
# 8. origins per issuer per calendar quarter of T (two origins in one quarter)
e["Tq"] = e["T"].dt.to_period("Q").astype(str)
n = e.groupby(["cik", "Tq"]).size()
res["issuer_quarters"] = int(len(n)); res["issuer_quarters_with_2plus_origins"] = int((n > 1).sum())
# 9. panel linkage of every eligible origin (adsh exists, same period/filed/R/O)
Pi = P.set_index("adsh")
bad = 0
for lag, col in [("", "adsh"), ("_qm1", "adsh_qm1"), ("_qm2", "adsh_qm2"), ("_qm4", "adsh_qm4"), ("_qm5", "adsh_qm5")]:
    a = e[col]
    res[f"adsh{lag}_in_panel"] = int(a.isin(Pi.index).sum())
    j = Pi.reindex(a.values)
    per = e["period" + lag] if lag else e["period"]
    fil = e["filed" + lag] if lag else e["filed"]
    R = e["R" + lag] if lag else e["R_q"]
    res[f"adsh{lag}_period_match"] = int((j.period.values == per.values).sum())
    res[f"adsh{lag}_filed_match"] = int((j.filed.values == fil.values).sum())
    res[f"adsh{lag}_R_match"] = int(np.isclose(j.R.values, R.values).sum())
    res[f"adsh{lag}_same_cik"] = int((j.cik.values == e.cik.values).sum())
# amendments: forms in panel
res["panel_forms"] = P.form.value_counts().to_dict()
res["eligible_tag_q_ne_qm4"] = int((Pi.reindex(e.adsh.values).rev_tag.values != Pi.reindex(e.adsh_qm4.values).rev_tag.values).sum())

# 10. label timing (label_status / label_filed only)
lab = pd.read_csv(f"{ROOT}/acct/labels.csv", usecols=["cik", "adsh", "T", "label_status", "label_filed"], dtype={"adsh": str})
lab["T"] = pd.to_datetime(lab["T"]); lab["label_filed"] = pd.to_datetime(lab["label_filed"])
L = e[["cik", "adsh", "T", "Tq"]].merge(lab, on=["cik", "adsh"], suffixes=("", "_lab"), how="left")
res["labels_joined"] = int(L.label_status.notna().sum())
res["label_T_mismatch"] = int((L["T"] != L["T_lab"]).sum())
sc = L[L.label_status == "scored"]
res["scored"] = len(sc)
res["scored_label_filed_missing"] = int(sc.label_filed.isna().sum())
res["nonscored_with_label_filed"] = int(L[L.label_status != "scored"].label_filed.notna().sum())
res["label_filed_le_T"] = int((sc.label_filed <= sc["T"]).sum())
gap = (sc.label_filed - sc["T"]).dt.days
res["label_gap_days_min_med_max"] = [int(gap.min()), float(gap.median()), int(gap.max())]
res["label_gap_gt_270"] = int((gap > 270).sum())
res["label_filed_after_2018_12_31"] = int((sc.label_filed > pd.Timestamp("2018-12-31")).sum())
res["label_filed_max"] = str(sc.label_filed.max().date())
res["max_T_plus_270"] = str((e["T"].max() + pd.Timedelta(days=270)).date())
res["label_status_by_Tq_eligible"] = {q: g.label_status.value_counts().to_dict() for q, g in L.groupby("Tq")}
json.dump(res, open(f"{OUT}/timing_checks.json", "w"), indent=1, default=str)
for k, v in res.items():
    if k != "label_status_by_Tq_eligible":
        print(k, "=", v)
