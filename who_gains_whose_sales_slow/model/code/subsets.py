"""Score-only subsets, PROTOCOL 8.7 (f)(g). Usage: python3 subsets.py"""
import json, os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S
O = "/home/user/wgs/model/out"
r = pd.read_csv(f"{O}/score/rows.csv", dtype={"adsh": str})
f = pd.read_csv(f"{O}/frame.csv", dtype={"adsh": str})[["cik", "adsh", "a_adsh", "flag_b_descriptive_single_category"]]
a = pd.read_csv("/home/user/wgs/customer/assignments_final.csv", dtype={"adsh": str})[["adsh", "changed"]]
r = r.merge(f, on=["cik", "adsh"], how="left").merge(a.rename(columns={"adsh": "a_adsh"}), on="a_adsh", how="left")
r = r[r["scored"] == True].copy()
r["aB"] = (r["B_hat"] - r["Y"]).abs(); r["aC"] = (r["C_hat"] - r["Y"]).abs(); r["aR"] = (r["ref_hat"] - r["Y"]).abs()
out = {}
for name, sub in [("f_pass2_changed_excluded", r[r["changed"] != True]),
                  ("g_descriptive_flag_excluded", r[r["flag_b_descriptive_single_category"] != True])]:
    out[name] = {"rows": int(len(sub)), "issuers": int(sub["cik"].nunique()), "primary": S.weighted(sub, "d"),
                 "MAE_B": S.weighted(sub, "aB"), "MAE_C": S.weighted(sub, "aC"), "MAE_ref": S.weighted(sub, "aR")}
json.dump(out, open(f"{O}/diagnostics/subsets.json", "w"), indent=2); print(json.dumps(out, indent=2))
