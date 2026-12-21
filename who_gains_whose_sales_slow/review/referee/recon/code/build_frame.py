#!/usr/bin/env python3
"""Referee reconstruction, step 2.3: rebuild the expected sample (input side only, no outcome value read).
Rules: PROTOCOL sections 1, 2, 7.1, 7.2, 8.2, 8.3. Own code; imports nothing from /home/user/wgs/model.
Usage: python3 -I build_frame.py <root> <outdir>
Writes <outdir>/referee_frame.csv (one row per sample origin, with D, the four controls, H, necessity, category).
"""
import sys, json
import numpy as np
import pandas as pd

ROOT, OUT = sys.argv[1], sys.argv[2]
res = {}
o = pd.read_csv(f"{ROOT}/acct/origins.csv", dtype={"adsh": str}, low_memory=False)
o["T"] = pd.to_datetime(o["T"])
res["origins_rows"] = len(o)
e = o[(o.input_status == "eligible") & (o["T"] >= "2012-04-01") & (o["T"] <= "2018-03-31")].copy()
res["eligible_in_window"] = len(e)

# ---- D: the release with the latest release_date <= date(T), usable or not (8.3); public dates per 7.1
V = pd.read_csv(f"{ROOT}/macro/vintage_D.csv")
V["release_date"] = pd.to_datetime(V.release_date)
V["pub"] = pd.to_datetime(V.values_public_from, errors="coerce")
V.loc[V.release_date == pd.Timestamp("2017-02-02"), "pub"] = pd.Timestamp("2017-02-08")
V.loc[V.release_date == pd.Timestamp("2012-12-05"), "pub"] = pd.Timestamp("2012-12-17")
V["usable_b"] = V.usable.astype(str).str.lower().eq("true")
V = V.sort_values("release_date").reset_index(drop=True)
assert V.release_date.is_unique
CTRL = ["ln_output_per_hour", "ln_employee_hours", "ln_real_hourly_comp", "ln_deflator"]
# D recomputed from p and w as printed (PROTOCOL 1) and compared with the stored D
Dre = 100 * (np.log1p(V.p) - np.log1p(V.w))
res["vintage_D_recompute_max_abs_diff"] = float(np.nanmax(np.abs(Dre - V.D)))
for c, pc in zip(CTRL, ["pct_output_per_hour", "pct_employee_hours", "pct_real_hourly_comp", "pct_deflator"]):
    res[f"vintage_{c}_recompute_max_abs_diff"] = float(np.nanmax(np.abs(100 * np.log1p(V[pc] / 100) - V[c])))
e = e.sort_values(["T", "cik", "adsh"]).reset_index(drop=True)
idx = np.searchsorted(V.release_date.values, e["T"].values, side="right") - 1
assert (idx >= 0).all()
r = V.iloc[idx].reset_index(drop=True)
e["rel"] = r.release_date.values
e["rel_pub"] = r["pub"].values
e["rel_usable"] = r.usable_b.values
e["refq"] = r.latest_reference_quarter.values
e["D"] = r.D.values
for c in CTRL:
    e[c] = r[c].values
e["D_ok"] = e.rel_usable & (e.rel_pub <= e["T"]) & e[["D"] + CTRL].notna().all(axis=1)
res["D_not_ok"] = int((~e.D_ok).sum())
res["D_not_ok_by_release"] = {str(k.date()): int(v) for k, v in e[~e.D_ok].groupby("rel").size().items()}

# ---- assignment: latest LISTED 10-K filed on or before date(T) decides (7.2); stale if older than 400 days
A = pd.read_csv(f"{ROOT}/customer/assignments_final.csv", dtype={"adsh": str})
A["filed"] = pd.to_datetime(A.filed)
assert A.adsh.is_unique
C10 = pd.read_csv(f"{ROOT}/customer/candidate_10k_filings.csv", dtype={"adsh": str})
C10["filed"] = pd.to_datetime(C10.filed)
res["assignment_rows"] = len(A)
res["assignment_adsh_not_listed"] = int((~A.adsh.isin(C10.adsh)).sum())
lst = C10[["cik", "adsh", "filed"]].merge(A[["adsh", "decision", "category", "flags", "changed"]], on="adsh", how="left")
res["listed_same_cik_same_day_duplicates"] = int(lst.duplicated(["cik", "filed"]).sum())
lst = lst.sort_values(["filed", "adsh"]).rename(columns={"adsh": "k_adsh", "filed": "k_filed"})
m = pd.merge_asof(e.sort_values("T"), lst, left_on="T", right_on="k_filed", by="cik", direction="backward")
m["k_age"] = (m["T"] - m.k_filed).dt.days
m["a_status"] = np.select(
    [m.k_filed.isna(), m.decision.isna(), m.k_age > 400, m.decision != "accept"],
    ["no_listed_10k_on_or_before_T", "latest_10k_not_in_assignments", "stale_over_400d", "rejected"], "accepted")
res["assign_status_all_eligible"] = m.a_status.value_counts().to_dict()
res["assign_status_D_ok"] = m[m.D_ok].a_status.value_counts().to_dict()

W = pd.read_csv(f"{ROOT}/customer/GROUP_A/ce_weights.csv")
res["ce_weights_columns"] = list(W.columns)
m["H"] = m.category.map(dict(zip(W.category, W.H)))
m["necessity"] = m.category.map(dict(zip(W.category, W.necessity)))
F = m[m.D_ok & (m.a_status == "accepted")].copy()
res["accepted_missing_H"] = int(F.H.isna().sum())
F = F[F.H.notna()]
F["Tq"] = F["T"].dt.to_period("Q").astype(str)
keep = ["cik", "name", "adsh", "T", "Tq", "fp", "category", "H", "necessity", "D"] + CTRL + \
       ["g0", "g1", "size", "m", "dm", "rel", "refq", "k_adsh", "k_filed", "k_age", "flags", "changed"]
F = F.sort_values(["T", "cik", "adsh"])[keep]
F.to_csv(f"{OUT}/referee_frame.csv", index=False)
res["frame_rows"] = len(F); res["frame_issuers"] = int(F.cik.nunique()); res["frame_categories"] = int(F.category.nunique())
res["frame_eval_rows"] = int((F["T"] >= "2014-01-01").sum())
res["frame_initial_training_rows"] = int((F["T"] < "2014-01-01").sum())
res["frame_finite_inputs"] = bool(np.isfinite(F[["g0", "g1", "size", "m", "dm", "H", "D"] + CTRL].values).all())
res["frame_fp_values"] = F.fp.value_counts().to_dict()
json.dump(res, open(f"{OUT}/build_frame.json", "w"), indent=1, default=str)
for k, v in res.items():
    print(k, "=", v)
