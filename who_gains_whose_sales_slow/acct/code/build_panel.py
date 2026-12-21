#!/usr/bin/env python3
"""Accounting panel for the 807 candidate issuers: FSDS (via the reused accounting.py functions) + repaired filings.

Outputs: acct/panel.csv (one row per cik x fiscal quarter, original 10-Q / 10-K), data/panel_full.pkl (with helper
columns for origins.py), data/panel_counts.json.
"""
import json, os, sys
sys.path.insert(0, "/home/user/wgs/acct/code_reused"); sys.path.insert(0, "/home/user/wgs/acct/code")
import numpy as np
import pandas as pd
import accounting as A
import index_lib, assemble_repairs

ROOT = "/home/user/wgs"
RAW = "/mnt/project-files/wage-gap-earnings/raw/fsds"
DATA = f"{ROOT}/acct/data"
CACHE_ROOT = f"{DATA}/fsds_cache_root"


def main():
    archives = A.archive_list(RAW)
    subs, meta = A.load_subs(RAW, archives)                    # sealed-date guard inside
    idx = index_lib.load_all()
    ifiled = idx.groupby("adsh")["filed"].min()
    subs["filed_fsds"] = subs["filed"]
    subs["filed"] = subs["adsh"].map(ifiled).fillna(subs["filed"])   # EDGAR index date is the public time
    subs["filed_in_index"] = subs["adsh"].isin(ifiled.index)
    cands = set(pd.read_csv(f"{ROOT}/customer/candidates.csv")["cik"].astype(int))
    orig, n_dup = A.select_originals(subs)
    oc = orig[orig["cik"].isin(cands)].copy()
    num = A.load_num(RAW, archives, oc, CACHE_ROOT)
    fl = A.collapse_facts(num)
    # repairs
    rep = assemble_repairs.main(subs)
    rsub = pd.read_pickle(f"{DATA}/repair_sub.pkl")
    rfl = pd.read_pickle(f"{DATA}/repair_fl.pkl")
    rsub = rsub[~rsub["adsh"].isin(oc["adsh"])]                     # never duplicate an FSDS accession
    rsub["filed_fsds"] = pd.NaT
    rsub["filed_in_index"] = True
    oc_all = pd.concat([oc, rsub], ignore_index=True)
    fl_all = pd.concat([fl, rfl[rfl["adsh"].isin(rsub["adsh"])]], ignore_index=True)
    fl_all["value"] = pd.to_numeric(fl_all["value"], errors="coerce").astype(float)
    fl_all["qtrs"] = fl_all["qtrs"].astype(int)
    for c in ["conflict", "identical_dup"]:
        fl_all[c] = fl_all[c].astype(bool)
    facts = A.build_facts(oc_all, fl_all)
    facts["source"] = np.where(facts["archive"] == "repair", "repair", "fsds")
    facts = facts.sort_values(["cik", "period", "filed", "accepted", "adsh"], kind="mergesort")
    facts["n_orig_same_period"] = facts.groupby(["cik", "period"])["adsh"].transform("size")
    facts["kept_for_period"] = ~facts.duplicated(["cik", "period"], keep="first")
    anchors = pd.concat([subs[subs["form"].isin(A.ANCHOR_FORMS) & subs["cik"].isin(cands)],
                         rsub[rsub["form"].isin(A.ANCHOR_FORMS)]]).drop_duplicates("adsh")
    panel = facts[facts["kept_for_period"]].copy()
    panel = A.assign_positions(panel, anchors)
    panel = panel.rename(columns={"O_q3_conflict": "O9m_conflict"})
    ytd = fl_all[(fl_all["qtrs"] == 3) & fl_all["tag"].isin(A.R_TAGS)][["adsh", "tag", "value", "conflict"]]
    panel = panel.reset_index(drop=True)
    Q = A.build_quarters(panel, ytd)
    Q = Q.reset_index(drop=True)
    # true period ends: FSDS `period` is rounded to month-end; use EDGAR "Period of Report" (index page) where fetched
    Q["period_fsds"] = Q["period_dt"]
    ptf = f"{DATA}/period_true.csv"
    pmap = {}
    if os.path.exists(ptf):
        pt = pd.read_csv(ptf, dtype={"adsh": str})
        pt["pt"] = pd.to_datetime(pt["period_true"], errors="coerce")
        pmap = dict(zip(pt["adsh"], pt["pt"]))
    Q["period_true"] = Q["adsh"].map(pmap)
    rmap = dict(zip(rsub["adsh"], rsub["period_true"]))
    isrep = Q["source"] == "repair"
    Q.loc[isrep, "period_true"] = Q.loc[isrep, "adsh"].map(rmap)
    # the index-page period comes from the filer-supplied SGML header and is occasionally wrong: a value more than
    # 16 days from the FSDS (dei-derived, month-end rounded) period is rejected and the FSDS period is kept
    conflict = Q["period_true"].notna() & ((Q["period_true"] - Q["period_fsds"]).abs().dt.days > 16) & ~isrep
    Q["period_true_source"] = np.where(isrep, "xbrl_dei", np.where(Q["period_true"].notna(), "edgar_index_page", "fsds_month_end_assumed"))
    Q.loc[conflict, "period_true_source"] = "fsds_kept_index_page_conflict"
    Q.loc[conflict, "period_true"] = pd.NaT
    Q["period_true"] = Q["period_true"].fillna(Q["period_fsds"])
    Q["period_shift_days"] = (Q["period_true"] - Q["period_fsds"]).dt.days
    # quarter length: period minus the previous fiscal quarter's period end (same issuer), window 80-100 else NA
    pv = A.match_rel(Q, Q, -1, (-100, -80), "pv")
    Q["qlen"] = (Q["period_true"] - Q["period_true"].reindex(pv["pv_idx"].fillna(-1).astype(int).values).values).dt.days
    Q.loc[pv["pv_idx"].isna(), "qlen"] = np.nan
    pr = A.match_rel(Q, Q, -1, (-150, -60), "pr")
    Q["qlen_raw"] = (Q["period_true"] - Q["period_true"].reindex(pr["pr_idx"].fillna(-1).astype(int).values).values).dt.days
    Q.loc[pr["pr_idx"].isna(), "qlen_raw"] = np.nan
    Q["pv_n"] = pv["pv_n"]
    Q["period_dt"] = Q["period_true"]          # all downstream linking uses true period ends
    Q["R"] = Q["R_q"]
    Q["O"] = Q["O_q"]
    # flags
    Q["flag_noncomparable"] = (Q["R_status"] != "ok") | (Q["O_status"] != "ok")
    Q["flag_dup_conflict"] = Q["R_status"].isin(["conflict", "q3_ytd_conflict"]) | \
        Q["O_status"].isin(["conflict", "q3_ytd_conflict"])
    Q["flag_q4_derived"] = Q["form"] == "10-K"
    Q["flag_filed_mismatch"] = Q["filed_fsds"].notna() & (Q["filed_fsds"] != Q["filed"])
    Q["flag_dup_period_dropped"] = Q["n_orig_same_period"] > 1
    Q["flag_sic_from_neighbor"] = Q["source"] == "repair"
    Q.to_pickle(f"{DATA}/panel_full.pkl")
    Q["period"] = Q["period_dt"].dt.strftime("%Y-%m-%d")
    Q["period_fsds_str"] = Q["period_fsds"].dt.strftime("%Y-%m-%d")
    out = Q[["cik", "name", "sic", "countryba", "adsh", "form", "fp", "fy", "period", "period_fsds_str", "period_true_source", "filed", "filed_fsds", "pos", "R", "O",
             "rev_tag", "R_status", "O_status", "qlen", "source", "flag_noncomparable", "flag_dup_conflict",
             "flag_q4_derived", "pos_conflict", "pos_source", "flag_filed_mismatch", "flag_sic_from_neighbor",
             "flag_dup_period_dropped", "qlen_raw", "adsh_q3"]].copy()
    for c in ["filed", "filed_fsds"]:
        out[c] = pd.to_datetime(out[c]).dt.strftime("%Y-%m-%d")
    out = out.rename(columns={"period_fsds_str": "period_fsds", "pos_conflict": "flag_pos_conflict"})
    out.to_csv(f"{ROOT}/acct/panel.csv", index=False)
    cnt = dict(fsds_originals_all_issuers=len(orig), candidate_originals_fsds=len(oc), repaired_parsed=len(rsub),
               panel_rows_all_originals=len(oc_all), panel_rows_kept=len(Q), duplicated_cik_period_dropped=int((~facts["kept_for_period"]).sum()),
               issuers=int(Q["cik"].nunique()))
    json.dump(cnt, open(f"{DATA}/panel_counts.json", "w"), indent=1)
    print(cnt)


if __name__ == "__main__":
    main()
