#!/usr/bin/env python3
"""GAP_REPORT.md from data/gap_*.csv, repaired_filings.csv, origins/labels (counts only)."""
import json, sys
import numpy as np
import pandas as pd

ROOT = "/home/user/wgs"
DATA = f"{ROOT}/acct/data"


def main():
    g = pd.read_csv(f"{DATA}/gap_by_quarter.csv", index_col=0)
    daily = pd.read_csv(f"{DATA}/gap_2016_daily.csv", index_col=0)
    summ = json.load(open(f"{DATA}/gap_summary.json"))
    rep = pd.read_csv(f"{ROOT}/acct/repaired_filings.csv")
    rep["q"] = pd.PeriodIndex(pd.to_datetime(rep["filed_index"]), freq="Q").astype(str).str.lower()
    par = rep[rep["status"] == "parsed"]
    unr = rep[rep["status"] != "parsed"]
    g["cand_repaired"] = par.groupby("q").size().reindex(g.index).fillna(0).astype(int)
    g["cand_unresolved"] = unr.groupby("q").size().reindex(g.index).fillna(0).astype(int)
    O = pd.read_csv(f"{ROOT}/acct/origins.csv", dtype={"adsh": str})
    Lb = pd.read_csv(f"{ROOT}/acct/labels.csv", dtype={"adsh": str})
    P = pd.read_csv(f"{ROOT}/acct/panel.csv", dtype={"adsh": str})
    cnt = json.load(open(f"{DATA}/origin_counts.json"))
    rs = set(par["adsh"])
    used_in = O[O[["adsh", "adsh_qm1", "adsh_qm2", "adsh_qm4", "adsh_qm5"]].isin(rs).any(axis=1)]
    used_lab = Lb[Lb["q2_adsh"].isin(rs)]
    post = unr[unr["filed_index"] >= "2011-07-01"]
    pre = unr[unr["filed_index"] < "2011-07-01"]
    md = ["# Gap report: EDGAR full-index vs FSDS, and repair from original XBRL", "",
          "Method (code/gap.py, code/repair.py, code/assemble_repairs.py): every original `10-Q` and `10-K` row of the EDGAR full-index form.idx "
          "files 2010Q1..2018Q4 (36 files, hashes in data/index_sources.csv) is compared by accession number with the union of all FSDS sub.txt "
          "rows 2010q1..2018q4 (any form). Amendments (10-Q/A, 10-K/A) and transition forms are not counted. A filing is "
          "'missing' if its accession is in no FSDS archive. Quarter = calendar quarter of the index filing date.", "",
          f"All issuers: {summ['index_orig_total']:,} original 10-Q/10-K in the index, {summ['missing_total']:,} absent from FSDS "
          f"({100 * summ['missing_total'] / summ['index_orig_total']:.1f}%). FSDS originals not in the index: {summ['fsds_orig_not_in_index']}. "
          f"FSDS originals whose `filed` differs from the index date: {summ['fsds_orig_filed_date_differs_from_index']} of {summ['fsds_orig_total']:,} "
          "(see REUSE_AUDIT.md).", "",
          "Observations: the share missing falls from 83-95% in 2010-2011Q2 to 3-19% after 2011Q3, consistent with the XBRL phase-in "
          "(FSDS contains only filings with XBRL financial data). Quarters with a higher share missing than their neighbours: 2012Q3 (19.0%), "
          "2016Q3 (13.0%, the gap below) and each first quarter from 2015 (11-13%). For non-candidate issuers the cause of missing filings was not "
          "investigated; for the candidate issuers every missing filing was looked up (below).", "",
          "Low-coverage spans (business days with at least 5 index originals of which under 25% are in FSDS; at least 3 such days within 2 business days of each other; "
          "data/gap_spans.csv): " + "; ".join(f"{r.start}..{r.end} ({r.low_days} days, {r.in_fsds} of {r.index_orig} in FSDS)" for r in pd.read_csv(f"{DATA}/gap_spans.csv").itertuples()) +
          ". Before 2011-07-21 these are the XBRL phase-in; after it the only spans are 2011-09-26..2011-09-28 (3 days) and 2016-08-29..2016-09-27.", "",
          "## Per archive quarter (all issuers; then the 807 candidate issuers)", "",
          "| quarter | index orig 10-Q/10-K | missing from FSDS | share missing | candidate index | candidate missing | repaired from XBRL | unresolved |",
          "|---|---|---|---|---|---|---|---|"]
    for q, r in g.iterrows():
        md.append(f"| {q} | {int(r.index_orig):,} | {int(r.missing_from_fsds):,} | {r.share_missing:.3f} | {int(r.cand_index_orig)} | "
                  f"{int(r.cand_missing)} | {int(r.cand_repaired)} | {int(r.cand_unresolved)} |")
    tot = g[["index_orig", "missing_from_fsds", "cand_index_orig", "cand_missing", "cand_repaired", "cand_unresolved"]].sum()
    md.append(f"| total | {int(tot.index_orig):,} | {int(tot.missing_from_fsds):,} | {tot.missing_from_fsds / tot.index_orig:.3f} | {int(tot.cand_index_orig):,} | "
              f"{int(tot.cand_missing):,} | {int(tot.cand_repaired)} | {int(tot.cand_unresolved):,} |")
    md += ["", "## The 2016 gap (2016-08-29 .. 2016-09-27)", "",
           f"* Index original 10-Q/10-K filed 2016-08-29..2016-09-27: {summ['window_2016_index']}; absent from FSDS: {summ['window_2016_missing']} "
           f"({100 * summ['window_2016_missing'] / summ['window_2016_index']:.1f}%). FSDS holds only {summ['window_2016_fsds_orig_rows']} original 10-Q/10-K filed in that window "
           "(all in the 2016q3 archive).",
           f"* Candidate issuers (807 ciks): {summ['window_2016_cand_index']} index filings in the window, {summ['window_2016_cand_missing']} absent from FSDS, "
           f"{int(par['filed_index'].between('2016-08-29', '2016-09-27').sum())} repaired from original XBRL, "
           f"{int(unr['filed_index'].between('2016-08-29', '2016-09-27').sum())} unresolved.",
           "* Boundaries: 2016-08-26 and 2016-09-28 have normal coverage (see daily table); every business day in 2016-08-29..2016-09-27 has 0-1 filings in FSDS.",
           "", "| filed | index orig | in FSDS | missing | candidate index | candidate missing |", "|---|---|---|---|---|---|"]
    for d, r in daily.iterrows():
        if "2016-08-24" <= d <= "2016-10-03":
            md.append(f"| {d} | {int(r.index_orig)} | {int(r.in_fsds)} | {int(r.missing)} | {int(r.cand_index)} | {int(r.cand_missing)} |")
    md += ["", "## Repair of candidate-issuer filings", "",
           f"* Missing candidate original 10-Q/10-K accessions (index but not FSDS; 2010Q1..2018Q4): {len(rep)}. Each was looked up in its EDGAR filing index page "
           "(https://www.sec.gov/Archives/edgar/data/<cik>/<accession>/<accession>-index.htm) and, where the page lists an XBRL instance (EX-101.INS), "
           "the original instance was downloaded (raw/edgar/xbrl/<accession>/) and parsed with the same tags and rules (code/xbrl_lib.py): "
           "OperatingIncomeLoss and the six revenue tags in priority order, USD, consolidated context only (no segment/scenario, entity = filer), "
           "durations of 1, 3 or 4 quarters ending on the period of report, identical duplicate values kept, conflicting duplicates -> conflict.",
           f"* Repaired (instance parsed): **{len(par)}**. Unresolved: **{len(unr)}** ({unr['status'].value_counts().to_dict()}).",
           f"* Unresolved filed before 2011-07-01 (the filing page lists no XBRL instance document in any of them): {len(pre)} filings, {pre['cik'].nunique()} issuers.",
           f"* Unresolved filed 2011-07-01 or later: {len(post)} filings, {post['cik'].nunique()} issuers (the filing page lists no XBRL instance document; the reason was not investigated). "
           "These are unresolved holes, logged in repaired_filings.csv (status no_xbrl_instance).",
           f"* Repaired filings by form: {par['form'].value_counts().to_dict()}; by quarter: {par.groupby('q').size().to_dict()}.",
           f"* Candidate issuers with at least one repaired filing: {par['cik'].nunique()}; with at least one unresolved filing 2011-07-01 or later: {post['cik'].nunique()}.",
           f"* Effect on the panel: panel rows from repairs = {int((P['source'] == 'repair').sum())} of {len(P):,}. Origins using a repaired filing as origin or input: {len(used_in)}; "
           f"eligible origins among them: {int((used_in['input_status'] == 'eligible').sum())}; labels whose q+2 filing is a repaired filing: {len(used_lab)} "
           f"(scored: {int((used_lab['label_status'] == 'scored').sum())}).",
           f"* Effect of unresolved holes: origin rows (T in 2012-04-01..2018-03-31) with a missing link next to an unresolved hole filed in the expected interval: "
           f"{cnt['hole_affected_origins_missing_link']}; labels with status missing because of an unresolved hole inside the label window: "
           f"{int((Lb['label_reason'] == 'unresolved_hole_in_window').sum())}.",
           "* The comparison also revealed filings that FSDS contains but with a different `filed` date (see REUSE_AUDIT.md), and that FSDS `period` is rounded to month-end.",
           "", "## Unresolved holes since 2011-07-01 (candidate issuers)", "",
           "| cik | name | form | filed | accession | status |", "|---|---|---|---|---|---|"]
    for r in post.sort_values(["cik", "filed_index"]).itertuples():
        md.append(f"| {r.cik} | {r.name_index} | {r.form} | {r.filed_index} | {r.adsh} | {r.status} |")
    open(f"{ROOT}/acct/GAP_REPORT.md", "w").write("\n".join(md) + "\n")
    print(len(par), len(unr), len(post), post["cik"].nunique())


if __name__ == "__main__":
    main()
