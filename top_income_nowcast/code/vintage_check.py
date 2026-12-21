"""Vintage-consistency check: for each June (September) statement, FYTD(Jun) - FYTD(May) [FYTD(Sep) - FYTD(Aug)] using the ORIGINAL May (Aug)
statement should equal the This-Month gross in the June (Sept) statement. Non-zero differences mean earlier months were restated inside the
June/Sept statement (e.g., quarterly FICA/income-tax reallocations) -- documented, not corrected. Run: python3 -I code/vintage_check.py"""
import json
ROOT="/home/user/distributional-alpha/top_income_nowcast"
cur={ (r["year"],r["month"]):r for r in json.load(open(f"{ROOT}/data/_extract_raw.json")) }
pri={ (r["year"],r["month"]):r for r in json.load(open(f"{ROOT}/data/_extract_prior_month.json")) }
toi=lambda s: int(s.replace(",","")) if s else None
res={}
print("ym  W_month  W_dFYTD  diffW | O_month O_dFYTD diffO")
for (y,m),r in sorted(cur.items()):
    if y<1998: continue
    pm=m-1
    p=pri.get((y,pm - 0 if m==9 else pm))  # June->May(5), Sept->Aug(8)
    p=pri.get((y,5 if m==6 else 8))
    if not p or "error" in p: continue
    W=r["withheld_musd"]; O=r["other_musd"]
    Wf=toi(r["withheld_fytd_raw"]); Of=toi(r["other_fytd_raw"]); Wp=toi(p["withheld_fytd_raw"]); Op=toi(p["other_fytd_raw"])
    dW=Wf-Wp; dO=Of-Op
    res[f"{y}-{m:02d}"]={"W_month":W,"W_fytd_diff":dW,"W_gap":W-dW,"O_month":O,"O_fytd_diff":dO,"O_gap":O-dO,"prior_file":p["file"]}
    print(f"{y}-{m:02d} {W:8d} {dW:8d} {W-dW:6d} | {O:8d} {dO:8d} {O-dO:6d}")
json.dump(res,open(f"{ROOT}/data/_vintage_check.json","w"),indent=1)
