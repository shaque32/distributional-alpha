#!/usr/bin/env python3
"""Referee pre-score audit: D vintage dating, assignment dating, selection and dependence descriptives.
INPUT SIDE ONLY (+ label_status / label_filed for timing of the refit guard). No outcome value is read.
Usage: python3 -I check_join.py /home/user/wgs /home/user/wgs/review/referee/out [assignments csv ...]
Default assignments = union of customer/GROUP_A/assignments.csv and customer/GROUP_B/assignments.csv (first pass).
"""
import sys, json
import numpy as np
import pandas as pd

ROOT, OUT = sys.argv[1], sys.argv[2]
afiles = sys.argv[3:] or [f"{ROOT}/customer/GROUP_A/assignments.csv", f"{ROOT}/customer/GROUP_B/assignments.csv"]
res = {"assignment_files": afiles}
o = pd.read_csv(f"{ROOT}/acct/origins.csv", dtype={"adsh": str})
for c in ["T", "filed", "period"]:
    o[c] = pd.to_datetime(o[c])
o["Tq"] = o["T"].dt.to_period("Q").astype(str)
e = o[o.input_status == "eligible"].copy()

# ---------- D vintage
V = pd.read_csv(f"{ROOT}/macro/vintage_D.csv")
V["release_date"] = pd.to_datetime(V.release_date)
V["pub"] = pd.to_datetime(V.values_public_from, errors="coerce")
V.loc[V.release_date == "2017-02-02", "pub"] = pd.Timestamp("2017-02-08")     # PROTOCOL 7.1 override
V = V.sort_values("release_date").reset_index(drop=True)
res["vintage_rows"] = len(V); res["vintage_usable"] = int(V.usable.astype(str).str.lower().eq("true").sum())
V["usable_b"] = V.usable.astype(str).str.lower().eq("true")

def map_D(df):
    """strict rule: latest release with release_date <= date(T); ineligible if unusable or pub > date(T)."""
    idx = np.searchsorted(V.release_date.values, df["T"].values, side="right") - 1
    r = V.iloc[idx].reset_index(drop=True)
    out = df.reset_index(drop=True).copy()
    out["rel"] = r.release_date.values; out["rel_pub"] = r["pub"].values; out["rel_usable"] = r.usable_b.values
    out["D"] = r.D.values; out["refq"] = r.latest_reference_quarter.values; out["print_status"] = r.print_status.values
    out["D_ok"] = out.rel_usable & (out.rel_pub <= out["T"])
    # naive rule: latest usable release with pub <= T (would silently substitute an earlier release)
    Vu = V[V.usable_b].sort_values("pub")
    idx2 = np.searchsorted(Vu["pub"].values, df["T"].values, side="right") - 1
    out["rel_naive"] = Vu.iloc[idx2].release_date.values
    return out

e = map_D(e)
res["eligible"] = len(e)
res["D_not_eligible"] = int((~e.D_ok).sum())
res["D_not_eligible_by_release"] = {str(k.date()): int(v) for k, v in e[~e.D_ok].groupby("rel").size().items()}
res["naive_rule_substitutions"] = int((e.rel_naive != e.rel)[~e.D_ok].sum())
res["release_age_days_at_T_min_med_max"] = [int((e["T"] - e.rel).dt.days.min()), float((e["T"] - e.rel).dt.days.median()), int((e["T"] - e.rel).dt.days.max())]
res["T_on_release_date"] = int((e["T"] == e.rel).sum())
ev = e[(e["T"] >= "2014-01-01") & e.D_ok]
res["eval_eligible_D_ok"] = len(ev)
res["eval_distinct_releases"] = int(ev.rel.nunique())
res["eval_distinct_D_values"] = int(ev.D.round(6).nunique())
res["eval_distinct_reference_quarters"] = int(ev.refq.nunique())
perq = ev.groupby("Tq").agg(n=("D", "size"), n_releases=("rel", "nunique"), n_D=("D", lambda s: s.round(6).nunique()),
                            n_refq=("refq", "nunique"), D_mean=("D", "mean"), D_min=("D", "min"), D_max=("D", "max"))
perq.to_csv(f"{OUT}/D_by_eval_quarter_all_eligible.csv")
qm = perq.D_mean.values
res["eval_quarter_meanD_sign_changes"] = int((np.sign(qm[1:]) != np.sign(qm[:-1])).sum())
res["eval_quarter_meanD_negative_quarters"] = int((qm < 0).sum())
res["eval_quarter_meanD_lag1_autocorr"] = float(np.corrcoef(qm[1:], qm[:-1])[0, 1])
res["eval_quarter_meanD_lag4_autocorr"] = float(np.corrcoef(qm[4:], qm[:-4])[0, 1])
tot = ((ev.D - ev.D.mean()) ** 2).sum(); within = ((ev.D - ev.groupby("Tq").D.transform("mean")) ** 2).sum()
res["eval_D_between_quarter_share_of_variance"] = float(1 - within / tot)

# ---------- assignments
A = pd.concat([pd.read_csv(f, dtype={"adsh": str}).assign(src=f.split("/")[-2]) for f in afiles], ignore_index=True)
A["filed"] = pd.to_datetime(A.filed)
res["assignment_rows"] = len(A); res["assignment_decisions"] = A.decision.value_counts().to_dict()
res["assignment_dup_adsh"] = int(A.adsh.duplicated().sum())
res["assignment_issuers_in_both_groups"] = int(len(set(A[A.src == "GROUP_A"].cik) & set(A[A.src == "GROUP_B"].cik)))
C10 = pd.read_csv(f"{ROOT}/customer/candidate_10k_filings.csv", dtype={"adsh": str}); C10["filed"] = pd.to_datetime(C10.filed)
res["listed_10k"] = len(C10)
res["assignment_adsh_not_in_listed_10k"] = int((~A.adsh.isin(C10.adsh)).sum())
lst = C10.merge(A[["adsh", "decision", "category", "flags", "reason_code", "filed"]], on="adsh", how="left", suffixes=("", "_a"))
res["assignment_filed_differs_from_listed"] = int((lst.filed_a.notna() & (lst.filed_a != lst.filed)).sum())
proceed = set(A.cik)
und = lst[lst.cik.isin(proceed) & lst.decision.isna()]
res["listed_10k_of_assigned_issuers_never_decided"] = len(und)
res["issuers_with_undecided_listed_10k"] = int(und.cik.nunique())
# listed filing dates vs panel (EDGAR index) dates
P = pd.read_csv(f"{ROOT}/acct/panel.csv", dtype={"adsh": str}, usecols=["adsh", "cik", "form", "filed", "filed_fsds", "period"])
P["filed"] = pd.to_datetime(P.filed)
j = C10.merge(P[["adsh", "filed"]], on="adsh", how="left", suffixes=("", "_panel"))
res["listed_10k_in_panel"] = int(j.filed_panel.notna().sum())
res["listed_10k_filed_later_than_index_date"] = int((j.filed > j.filed_panel).sum())
res["listed_10k_filed_earlier_than_index_date"] = int((j.filed < j.filed_panel).sum())
# 10-Ks in the EDGAR index but absent from the listing (FSDS holes) for issuers with any accepted row
rep = pd.read_csv(f"{ROOT}/acct/repaired_filings.csv", dtype=str)
res["repaired_filings_columns"] = list(rep.columns)
fcol = "filed_index" if "filed_index" in rep.columns else "filed"
acol = [c for c in rep.columns if c.lower() in ("adsh", "accession")][0]
rk = rep[(rep.form == "10-K")].copy(); rk["cik"] = rk.cik.astype("int64"); rk["filed"] = pd.to_datetime(rk[fcol])
acc_iss = set(A[A.decision == "accept"].cik)
rk2 = rk[rk.cik.isin(acc_iss) & (rk.filed >= "2011-01-01") & ~rk[acol].isin(C10.adsh)]
res["index_10k_not_listed_for_accepted_issuers_since_2011"] = len(rk2)
rk2[["cik", "form", "filed", acol, "status"]].to_csv(f"{OUT}/unlisted_10k_accepted_issuers.csv", index=False)

W = pd.read_csv(f"{ROOT}/customer/GROUP_A/ce_weights.csv")
Hmap = dict(zip(W.category, W.H)); Nmap = dict(zip(W.category, W.necessity))

def assign(df, use_listed=True):
    """latest 10-K filed <= date(T) decides. use_listed: over all listed 10-Ks of the issuer (undecided -> excluded);
    else only over rows present in the assignment files."""
    base = lst if use_listed else A.assign(filed_a=A.filed)
    base = base.sort_values("filed")
    d = df.sort_values("T")
    m = pd.merge_asof(d, base[["cik", "adsh", "filed", "decision", "category", "flags"]].rename(
        columns={"adsh": "k_adsh", "filed": "k_filed"}), left_on="T", right_on="k_filed", by="cik", direction="backward")
    m["k_age"] = (m["T"] - m.k_filed).dt.days
    m["a_status"] = np.select([m.k_filed.isna(), m.decision.isna(), m.decision != "accept", m.k_age > 400],
                              ["no_10k_listed_before_T", "latest_10k_undecided_or_screen_reject", "latest_10k_rejected", "stale_gt_400d"], "accepted")
    return m

ea = assign(e)
res["assign_status_eligible"] = ea.a_status.value_counts().to_dict()
ea2 = assign(e, use_listed=False)
res["assign_status_eligible_if_join_uses_assignment_rows_only"] = ea2.a_status.value_counts().to_dict()
res["rows_accepted_only_when_undecided_10k_ignored"] = int(((ea2.sort_values(["cik", "adsh"]).a_status.values == "accepted") &
                                                          (ea.sort_values(["cik", "adsh"]).a_status.values != "accepted")).sum())
acc = ea[(ea.a_status == "accepted")].copy()
acc["H"] = acc.category.map(Hmap); acc["nec"] = acc.category.map(Nmap)
res["accepted_eligible"] = len(acc); res["accepted_issuers"] = int(acc.cik.nunique()); res["accepted_categories"] = int(acc.category.nunique())
res["accepted_missing_H"] = int(acc.H.isna().sum())
res["accepted_and_D_ok"] = int(acc.D_ok.sum())
res["accepted_D_not_eligible_by_release"] = {str(k.date()): int(v) for k, v in acc[~acc.D_ok].groupby("rel").size().items()}
res["accepted_k_age_max"] = int(acc.k_age.max()); res["accepted_k_age_gt_380"] = int((acc.k_age > 380).sum())
res["accepted_k_age_le_1 (origin is the 10-K itself)"] = int((acc.k_age <= 1).sum())
res["issuers_changing_category"] = int((acc.groupby("cik").category.nunique() > 1).sum())
F = acc[acc.D_ok].copy()
F.to_csv(f"{OUT}/referee_frame_inputs.csv", index=False)
cat = F.groupby("category").agg(rows=("adsh", "size"), issuers=("cik", "nunique"), H=("H", "first"), nec=("nec", "first"))
cat["row_share"] = cat.rows / cat.rows.sum()
cat.sort_values("rows", ascending=False).to_csv(f"{OUT}/frame_by_category.csv")
res["frame_rows"] = len(F); res["frame_issuers"] = int(F.cik.nunique())
Fe = F[F["T"] >= "2014-01-01"]; Ft = F[F["T"] < "2014-01-01"]
res["frame_eval_rows"] = len(Fe); res["frame_eval_issuers"] = int(Fe.cik.nunique()); res["frame_initial_training_rows"] = len(Ft)
iq = Fe.drop_duplicates(["cik", "Tq"])
res["eval_issuer_quarters"] = len(iq)
res["eval_issuer_quarter_share_by_category"] = (iq.category.value_counts() / len(iq)).round(4).to_dict()
res["eval_distinct_H_values"] = int(iq.H.nunique())
res["eval_H_issuer_quarter_mean_sd"] = [float(iq.H.mean()), float(iq.H.std())]
res["eval_necessity_share_issuer_quarters"] = float(iq.nec.mean())
byq = Fe.groupby("Tq").agg(rows=("adsh", "size"), issuers=("cik", "nunique"), categories=("category", "nunique"),
                           H_distinct=("H", "nunique"), releases=("rel", "nunique"), D_distinct=("D", lambda s: s.round(6).nunique()),
                           D_mean=("D", "mean"), D_min=("D", "min"), D_max=("D", "max"))
byq.to_csv(f"{OUT}/frame_by_eval_quarter.csv")
res["frame_eval_quarters_nonempty"] = int(len(byq))
res["frame_eval_distinct_releases"] = int(Fe.rel.nunique()); res["frame_eval_distinct_D"] = int(Fe.D.round(6).nunique())
res["frame_eval_distinct_refq"] = int(Fe.refq.nunique())
# leverage of the D x H term (inputs only): share of sum of squares of (D - Dbar)(H - Hbar) by category and by year
z = (Fe.D - Fe.D.mean()) * (Fe.H - Fe.H.mean()); ss = z ** 2
res["DxH_ss_share_by_category"] = (ss.groupby(Fe.category).sum() / ss.sum()).round(4).sort_values(ascending=False).to_dict()
res["DxH_ss_share_by_year"] = (ss.groupby(Fe["T"].dt.year).sum() / ss.sum()).round(4).to_dict()
res["DxH_ss_share_by_refq_top5"] = (ss.groupby(Fe.refq).sum() / ss.sum()).round(4).sort_values(ascending=False).head(5).to_dict()

# ---------- selection: what removes origins of issuers that hold an accepted assignment at T
allo = map_D(o)
aa = assign(allo)
x = aa[aa.a_status == "accepted"]
res["accepted_at_T_all_origin_rows"] = len(x)
res["accepted_at_T_input_status"] = x.input_status.value_counts().to_dict()
x.assign(elig=(x.input_status == "eligible")).groupby("category").agg(origins=("adsh", "size"), eligible=("elig", "sum"),
    O_unavailable=("input_reasons", lambda s: s.fillna("").str.contains("O_q_unavailable").sum()),
    issuers=("cik", "nunique")).to_csv(f"{OUT}/accepted_origin_loss_by_category.csv")
res["accepted_issuers_all_origin_rows"] = int(x.cik.nunique())
res["accepted_issuers_with_zero_eligible"] = int((x.assign(elig=(x.input_status == "eligible")).groupby("cik").elig.sum() == 0).sum())

# ---------- refit guard and training availability (label_status / label_filed only)
lab = pd.read_csv(f"{ROOT}/acct/labels.csv", usecols=["cik", "adsh", "label_status", "label_filed"], dtype={"adsh": str})
lab["label_filed"] = pd.to_datetime(lab.label_filed)
F = F.merge(lab, on=["cik", "adsh"], how="left")
res["frame_label_status"] = F.label_status.value_counts().to_dict()
Fe = F[F["T"] >= "2014-01-01"]
(Fe.assign(n=1).pivot_table(index="category", columns="label_status", values="n", aggfunc="sum", fill_value=0)).to_csv(f"{OUT}/frame_eval_label_status_by_category.csv")
rows = []
for r in pd.period_range("2014Q1", "2018Q1", freq="Q"):
    rd = r.start_time
    tr = F[(F["T"] < rd) & (F.label_status == "scored") & (F.label_filed < rd)]
    pr = F[F.Tq == str(r)]
    unseen = pr[~pr.category.isin(tr.category.unique())]
    few = pr[pr.category.map(tr.category.value_counts()).fillna(0) < 8]
    rows.append(dict(refit=str(rd.date()), train_rows=len(tr), train_issuers=tr.cik.nunique(), train_categories=tr.category.nunique(),
                     train_distinct_releases=tr.rel.nunique(), train_distinct_D=tr.D.round(6).nunique(), train_max_T=str(tr["T"].max().date()),
                     train_max_label_filed=str(tr.label_filed.max().date()), pred_rows=len(pr), pred_issuers=pr.cik.nunique(),
                     pred_rows_category_unseen_in_training=len(unseen), pred_rows_category_lt8_training_rows=len(few),
                     scored_before_refit_T_but_label_not_yet_public=int(((F["T"] < rd) & (F.label_status == "scored") & (F.label_filed >= rd)).sum())))
pd.DataFrame(rows).to_csv(f"{OUT}/refit_training_availability.csv", index=False)
json.dump(res, open(f"{OUT}/join_checks.json", "w"), indent=1, default=str)
for k, v in res.items():
    print(k, "=", v)
