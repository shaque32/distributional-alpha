#!/usr/bin/env python3
"""Referee pre-score audit: selection details and the 10-origin spot check. Input side only.
Usage: python3 -I check_selection.py /home/user/wgs /home/user/wgs/review/referee/out
Needs out/referee_frame_inputs.csv from check_join.py."""
import sys, json
import numpy as np
import pandas as pd
ROOT, OUT = sys.argv[1], sys.argv[2]
res = {}
F = pd.read_csv(f"{OUT}/referee_frame_inputs.csv", dtype={"adsh": str, "k_adsh": str}, parse_dates=["T", "k_filed", "period", "filed"])
C10 = pd.read_csv(f"{ROOT}/customer/candidate_10k_filings.csv", dtype={"adsh": str}, parse_dates=["filed"])
cand = pd.read_csv(f"{ROOT}/customer/candidates.csv")
# --- 10-Ks in the EDGAR index but not in the 10-K listing: do they sit between the deciding 10-K and T?
u = pd.read_csv(f"{OUT}/unlisted_10k_accepted_issuers.csv", parse_dates=["filed"])
res["unlisted_10k_status"] = u.status.value_counts().to_dict()
res["unlisted_10k_by_year"] = u.filed.dt.year.value_counts().sort_index().to_dict()
m = F[["cik", "adsh", "T", "k_filed", "category"]].merge(u[["cik", "filed"]].rename(columns={"filed": "u_filed"}), on="cik")
hit = m[(m.u_filed > m.k_filed) & (m.u_filed <= m["T"])]
res["frame_rows_with_newer_unlisted_10k_public_at_T"] = int(hit[["cik", "adsh"]].drop_duplicates().shape[0])
res["frame_rows_with_newer_unlisted_10k_eval"] = int(hit[hit["T"] >= "2014-01-01"][["cik", "adsh"]].drop_duplicates().shape[0])
hit.to_csv(f"{OUT}/frame_rows_newer_unlisted_10k.csv", index=False)
# --- origins on day 1 of q+2
v = pd.read_csv(f"{OUT}/T_after_actual_q1_end.csv", dtype={"adsh": str})
res["T_after_actual_q1_end_in_frame"] = int(v.adsh.isin(F.adsh).sum())
# --- screening: which 10-K was read at the screen stage
for g in ["GROUP_A", "GROUP_B"]:
    s = pd.read_csv(f"{ROOT}/customer/{g}/screen.csv", dtype={"adsh": str}, parse_dates=["filed"])
    first_in = C10[C10.filed >= "2012-04-01"].sort_values("filed").groupby("cik").head(1).set_index("cik")
    first_any = C10.sort_values("filed").groupby("cik").head(1).set_index("cik")
    last_pre = C10[C10.filed < "2012-04-01"].sort_values("filed").groupby("cik").tail(1).set_index("cik")
    s["rank"] = [int((C10[C10.cik == c].sort_values("filed").adsh.values == a).argmax()) + 1 if a in set(C10[C10.cik == c].adsh) else -1 for c, a in zip(s.cik, s.adsh)]
    s["n10k"] = s.cik.map(C10.groupby("cik").size())
    res[f"{g}_screened"] = len(s)
    res[f"{g}_screen_decisions"] = s.decision.value_counts().to_dict()
    res[f"{g}_screen_filed_year"] = s.filed.dt.year.value_counts().sort_index().to_dict()
    res[f"{g}_screen_filing_is_first_listed"] = int((s.adsh == s.cik.map(first_any.adsh)).sum())
    res[f"{g}_screen_filing_is_last_before_2012-04-01"] = int((s.adsh == s.cik.map(last_pre.adsh)).sum())
    res[f"{g}_screen_filing_is_first_on_or_after_2012-04-01"] = int((s.adsh == s.cik.map(first_in.adsh)).sum())
    res[f"{g}_screen_filing_not_listed"] = int((s["rank"] == -1).sum())
    rej = s[s.decision != "proceed"]
    earlier = rej.cik.map(lambda c: 0) 
    n_earlier = [int((C10[(C10.cik == c)].filed < f).sum()) for c, f in zip(rej.cik, rej.filed)]
    res[f"{g}_rejected_issuers_with_listed_10k_before_screen_filing"] = int((np.array(n_earlier) > 0).sum())
    res[f"{g}_rejected_screen_filing_after_2012-04-01"] = int((rej.filed >= "2012-04-01").sum())
    res[f"{g}_rejected_issuers_with_later_10ks_unread"] = int(((rej.n10k - rej["rank"]) > 0).sum())
    res[f"{g}_later_10ks_unread_total"] = int((rej.n10k - rej["rank"]).clip(lower=0).sum())
# --- accepted rows: flags
A = pd.concat([pd.read_csv(f"{ROOT}/customer/{g}/assignments.csv", dtype={"adsh": str}).assign(src=g) for g in ["GROUP_A", "GROUP_B"]])
acc = A[A.decision == "accept"]
fl = acc["flags"].fillna("").str.split(";").explode().str.strip()
res["accepted_flag_counts"] = fl[fl != ""].value_counts().to_dict()
res["accepted_bound_min"] = float(acc.bound.min()); res["accepted_bound_lt_0.75"] = int((acc.bound < 0.75).sum())
res["accepted_bound_eq_1"] = int((acc.bound >= 0.999).sum())
Fk = F.merge(A[["adsh", "flags", "bound", "src"]].rename(columns={"adsh": "k_adsh", "flags": "k_flags"}), on="k_adsh", how="left")
res["frame_rows_descriptive_single_category"] = int(Fk.k_flags.fillna("").str.contains("b_descriptive").sum())
res["frame_rows_alcohol_undisclosed"] = int(Fk.k_flags.fillna("").str.contains("alcohol_undisclosed").sum())
res["frame_rows_us_share_unverified_or_proxy"] = int(Fk.k_flags.fillna("").str.contains("us_share_unverified|proxy|a_us_listing").sum())
res["frame_rows_by_group"] = Fk.src.value_counts().to_dict()
res["rejected_filing_reasons"] = A[A.decision == "reject"].reason_code.value_counts().to_dict()
# --- candidate SIC list
cand["sic2"] = (cand.sic_first // 100).astype("Int64")
res["candidates"] = len(cand); res["candidates_sic_changed"] = int((cand.sic_first != cand.sic_last).sum())
res["candidate_sic_min_max"] = [float(cand.sic_first.min()), float(cand.sic_first.max())]
res["candidate_sic_values"] = sorted(int(x) for x in cand.sic_first.dropna().unique())
res["candidate_by_sic2"] = {int(k): int(v) for k, v in cand.sic2.value_counts().sort_index().items()}
acc_iss = set(F.cik)
res["frame_issuers_by_sic"] = {int(k): int(v) for k, v in cand[cand.cik.isin(acc_iss)].sic_first.value_counts().sort_index().items()}
# --- exits (calendar file; observations only)
fc = pd.read_csv(f"{ROOT}/acct/fiscal_calendars.csv")
res["fiscal_calendar_columns"] = list(fc.columns)
json.dump(res, open(f"{OUT}/selection_checks.json", "w"), indent=1, default=str)
for k, v in res.items():
    print(k, "=", v)
