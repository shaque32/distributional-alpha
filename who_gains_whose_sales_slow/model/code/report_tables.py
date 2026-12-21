"""Print the markdown tables used in REPORT.md from the output files (no labels read)."""
import json
import pandas as pd
c = pd.read_csv("/home/user/wgs/model/out/join_counts.csv")
print("| step | rows | issuers | categories | removed |\n|---|---|---|---|---|")
for _, r in c.iterrows():
    cat = "" if pd.isna(r["categories"]) else int(r["categories"])
    print(f"| {r['step']} | {r['rows']} | {r['issuers']} | {cat} | {r['removed']} |")
print()
f = pd.read_csv("/home/user/wgs/model/out/refits.csv")
s = pd.read_csv("/home/user/wgs/model/out_synth/refits.csv").set_index("refit")
print("| refit | n_train | issuers | categories | n_pred | D x H sign | D x H coef (orig units) | D x H coef (std) | R2 D x H on B cols | synthetic (beta=-40) coef |")
print("|---|---|---|---|---|---|---|---|---|---|")
for _, r in f.iterrows():
    print(f"| {r['refit']} | {r['n_train']} | {r['train_issuers']} | {r['train_categories']} | {r['n_pred']} | "
          f"{'+' if r['DxH_sign'] > 0 else '-'} | {r['DxH_coef_orig']:.2f} | {r['DxH_coef_std']:.3f} | "
          f"{r['R2_DxH_on_B']:.3f} | {s.at[r['refit'], 'DxH_coef_orig']:.1f} |")
print()
m = json.load(open("/home/user/wgs/model/out/join_meta.json"))
print("frame rows by category:", m["rows_by_category"])
for k in ["flag_newer_unlisted_10k_rows", "flag_b_descriptive_single_category_rows", "flag_alcohol_undisclosed_rows",
          "g0_g1_units_in_origins_csv"]:
    print(k, m[k])
for d in ["out_synth", "out_synth_null"]:
    r = json.load(open(f"/home/user/wgs/model/{d}/score/results.json"))
    print(d, {k: r[k] for k in ["decision", "primary", "MAE_ref", "MAE_B", "MAE_C", "dxh_negative_refits",
                                "share_quarters_positive"]}, "interval", r["bootstrap"]["p2_5"], r["bootstrap"]["p97_5"])
