"""Mechanical merge of customer assignments (PROTOCOL sec. 8.2). Usage: python3 -I code/make_assignments_final.py"""
import pandas as pd
R = "/home/user/wgs/customer/"
p = pd.read_csv(R + "PASS2/pass2_decisions.csv", dtype={"adsh": str})
p["director_override"] = ""
fl = p["name"].str.contains("FLANIGAN", case=False, na=False)
p.loc[fl, ["decision", "reason_code"]] = ["reject", "bar_sales_are_alcohol_bound_below_0.70"]
p.loc[fl, "director_override"] = ("PROTOCOL sec. 2: alcohol sold in restaurants is Alcoholic beverages; filing splits "
                                  "restaurant food 64.2%, bar 19.6%, package liquor 16.2% -> bound about 0.62")
dbs = p["cik"] == 1042642
p.loc[dbs, ["decision", "reason_code"]] = ["reject", "consolidated_subsidiary_of_frame_issuer"]
p.loc[dbs, "director_override"] = "DISH DBS is a wholly owned subsidiary of DISH Network (cik 1001082), also in frame"
p.to_csv(R + "assignments_final.csv", index=False)
print(len(p), p.decision.value_counts().to_dict(), int(fl.sum()), int(dbs.sum()))
print(p[p.decision == "accept"].groupby("category").cik.nunique().to_string())
