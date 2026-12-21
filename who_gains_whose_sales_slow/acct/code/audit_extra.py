#!/usr/bin/env python3
"""Extra audit numbers for REUSE_AUDIT.md (no network): filed-date comparison with accepted times, duplicates,
custom-tag rows, fiscal-position cross-check, reproduction of the earlier study's quarters for FSDS rows."""
import glob, json, sys
sys.path.insert(0, "/home/user/wgs/acct/code_reused"); sys.path.insert(0, "/home/user/wgs/acct/code")
import numpy as np
import pandas as pd
import accounting as A
import index_lib

ROOT = "/home/user/wgs"
RAW = "/mnt/project-files/wage-gap-earnings/raw/fsds"
DATA = f"{ROOT}/acct/data"
res = {}
subs, meta = A.load_subs(RAW, A.archive_list(RAW))
idx = index_lib.load_all()
ifiled = idx[idx.form.isin(["10-Q", "10-K"])].groupby("adsh")["filed"].min()
so = subs[subs.form.isin(["10-Q", "10-K"])].drop_duplicates("adsh").copy()
so["fi"] = so["adsh"].map(ifiled)
m = so[so.fi.notna()].copy()
m["acc"] = pd.to_datetime(m["accepted"], errors="coerce")
m["acc_date"] = m["acc"].dt.normalize()
m["acc_after_1730"] = (m["acc"].dt.hour * 60 + m["acc"].dt.minute) > 17 * 60 + 30
diff = m[m.filed != m.fi]
res["fsds_orig_in_index"] = len(m)
res["filed_differs"] = len(diff)
res["filed_differs_by_days"] = (diff.filed - diff.fi).dt.days.value_counts().sort_index().to_dict()
res["differs_accepted_after_1730"] = int(diff.acc_after_1730.sum())
res["differs_fsds_equals_accepted_next_bday"] = int(((diff.filed - diff.acc_date).dt.days.between(1, 3)).sum())
res["differs_index_equals_accepted_date"] = int((diff.fi == diff.acc_date).sum())
aft = m[m.acc_after_1730]
res["accepted_after_1730_total"] = len(aft)
res["accepted_after_1730_and_filed_equals_index"] = int((aft.filed == aft.fi).sum())
res["accepted_after_1730_and_index_equals_accepted_date"] = int((aft.fi == aft.acc_date).sum())
big = diff[(diff.filed - diff.fi).dt.days.abs() > 3][["cik", "adsh", "form", "filed", "fi", "accepted"]]
res["filed_differs_gt3days"] = [dict(adsh=r.adsh, fsds=str(r.filed.date()), index=str(r.fi.date()), accepted=r.accepted) for r in big.itertuples()]
res["fsds_filed_earlier_than_index"] = int((diff.filed < diff.fi).sum())
# duplicates
orig, ndup = A.select_originals(subs)
res["adsh_in_two_archives"] = ndup
res["originals_unique"] = len(orig)
# custom-version rows in cache
fr = pd.concat([pd.read_csv(f, dtype=str, na_filter=False) for f in glob.glob(f"{DATA}/fsds_cache_root/_cache/num_*.csv.gz")])
cust = fr[~fr.version.str.startswith("us-gaap")]
res["num_rows_kept"] = len(fr)
res["num_rows_custom_version"] = len(cust)
res["custom_rows"] = cust[["adsh", "tag", "qtrs", "value"]].to_dict("records")
# fiscal position cross-check with true period ends
Q = pd.read_pickle(f"{DATA}/panel_full.pkl")
k = Q[Q.form == "10-K"][["cik", "period_dt", "filed"]].rename(columns={"period_dt": "a_per", "filed": "a_filed"})
q = Q[Q.form == "10-Q"][["cik", "adsh", "period_dt", "filed", "pos", "fp", "pos_source"]]
mm = q.merge(k, on="cik")
mm = mm[(mm.a_per < mm.period_dt) & (mm.a_filed <= mm.filed)].sort_values("a_per").drop_duplicates("adsh", keep="last")
mm["alt"] = np.round((mm.period_dt - mm.a_per).dt.days / 91.3125).astype(int)
mm["alt_pos"] = mm["alt"].where(mm["alt"].isin([1, 2, 3]))
ok = mm[mm.alt_pos.notna() & mm.pos.notna()]
res["pos_crosscheck_10Q_with_prior_10K"] = len(mm)
res["pos_crosscheck_alt_defined"] = len(ok)
res["pos_crosscheck_disagree"] = int((ok.alt_pos != ok.pos).sum())
res["pos_crosscheck_disagree_rows"] = ok[ok.alt_pos != ok.pos][["adsh", "period_dt", "a_per", "pos", "alt_pos", "fp", "pos_source"]].astype(str).head(12).to_dict("records")
res["pos_source_counts"] = Q.pos_source.value_counts().to_dict()
res["pos_conflict_rows"] = int(Q.pos_conflict.sum())
fpm = Q[Q.fp.isin(["Q1", "Q2", "Q3", "FY"])]
res["fp_vs_pos_disagree_rows"] = int(((fpm.fp.map(A.FP_POS) != fpm.pos) & fpm.pos.notna()).sum())
res["rows_pos_nan"] = int(Q.pos.isna().sum())
# true-period vs rounded
res["period_true_source"] = Q.period_true_source.value_counts().to_dict()
sh = Q.loc[Q.period_true_source == "edgar_index_page", "period_shift_days"]
res["period_true_minus_fsds_days_value_counts"] = sh.value_counts().sort_index().to_dict()
json.dump(res, open(f"{DATA}/audit_extra.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str)[:6000])

# ---- part 2: position disagreements by source; index-page vs panel filed dates; period shifts
res2 = {}
dis = ok[ok.alt_pos != ok.pos]
res2["pos_disagree_by_pos_source"] = dis.pos_source.value_counts().to_dict()
res2["pos_disagree_by_alt_minus_pos_lengths_days_median"] = float((dis.period_dt - dis.a_per).dt.days.median())
res2["pos_disagree_all_have_first_quarter_longer_than_100d"] = bool(((dis.period_dt - dis.a_per).dt.days > 100).mean() > 0.9)
pt = pd.read_csv(f"{DATA}/period_true.csv", dtype={"adsh": str})
pp = pt.merge(Q[["adsh", "filed"]], on="adsh")
pp["fd"] = pd.to_datetime(pp["filing_date"], errors="coerce")
res2["index_pages_fetched"] = len(pt)
res2["index_page_filing_date_differs_from_panel_filed"] = int((pp.fd != pp.filed).sum())
res2["period_true_source_counts"] = Q.period_true_source.value_counts().to_dict()
res2["period_conflict_rows_kept_fsds"] = Q.loc[Q.period_true_source == "fsds_kept_index_page_conflict", "adsh"].tolist()
res2["period_shift_value_counts"] = Q.loc[Q.period_true_source == "edgar_index_page", "period_shift_days"].value_counts().sort_index().to_dict()
res2["rows_period_true_differs_from_rounded"] = int((Q.period_shift_days != 0).sum())
json.dump(res2, open(f"{DATA}/audit_extra2.json", "w"), indent=1, default=str)
print(json.dumps(res2, indent=1, default=str))
