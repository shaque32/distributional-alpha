"""Director's input-side and descriptive diagnostics (referee notes 7, 9, 11, 12, 14). Run after score.py.
Usage: python3 -I code/director_diag.py  (from /home/user/wge); writes out/model/director_diag.json"""
import json
import numpy as np
import pandas as pd

f = pd.read_csv("out/model/model_frame.csv", dtype={"cik": str, "industry": str})
f = f[f["model_eligible"].astype(str).str.lower() == "true"]
p = pd.read_csv("out/model/predictions.csv", dtype={"cik": str, "industry": str})
pr = p[p.model == "C"]
sc = pd.read_csv("out/model/scored_rows.csv", dtype={"cik": str, "industry": str})
w = pd.read_csv("wage/wage_dev_cells.csv", dtype={"industry": str})
out = {}
# G by vintage (predicted rows and all cells)
out["G_by_vintage_cells"] = w.groupby("vintage")["G"].agg(["count", "mean", "std"]).round(6).to_dict("index")
out["G_by_vintage_scored_rows"] = sc.groupby("vintage")["G"].agg(["count", "mean", "std"]).round(6).to_dict("index")
# adjacent-vintage correlation of G within industry
wp = w.pivot(index="industry", columns="vintage", values="G")
vs = sorted(wp.columns)
out["G_adjacent_vintage_corr"] = {f"{a}-{b}": round(float(wp[[a, b]].dropna().corr().iloc[0, 1]), 4)
                                  for a, b in zip(vs[:-1], vs[1:])}
# effective number of industry-vintage cells among scored rows
n = sc.groupby(["industry", "vintage"]).size()
out["scored_industry_vintage_cells"] = int(len(n))
out["effective_cells"] = round(float(n.sum() ** 2 / (n ** 2).sum()), 1)
out["scored_industries"] = int(sc["industry"].nunique())
out["scored_wage_releases"] = sorted(sc["vintage"].unique().tolist())
out["top_industries_scored"] = sc["industry"].value_counts().head(5).to_dict()
# derived Q4 share (calendar quarter rows with pos 4 inputs)
out["share_pos4_rows_scored"] = round(float((sc["pos"] == 4).mean()), 4)
# issuers lost at the NAICS2017 switch: issuers predicted in 2018Q1 not eligible in 2018Q2
q1 = set(pr[pr.quarter == "2018Q1"].cik); q2 = set(pr[pr.quarter == "2018Q2"].cik)
out["issuers_2018Q1_not_in_2018Q2"] = len(q1 - q2)
out["issuers_2017Q2_not_in_2017Q3_for_reference"] = len(set(pr[pr.quarter == "2017Q2"].cik) - set(pr[pr.quarter == "2017Q3"].cik))
# median absolute errors
out["median_abs_err_bp"] = {m: round(float(sc[f"e_{m}"].median()), 2) for m in ("P", "B", "C", "C0")}
out["row_mean_within_quarter_primary_bp"] = round(float(sc.groupby("quarter")["d"].mean().mean()), 4)
out["issuer_quarter_duplicates"] = int(sc.duplicated(["quarter", "cik"]).sum())
out["share_quarters_positive"] = f"{int((sc.groupby('quarter').apply(lambda x: x.groupby('cik')['d'].mean().mean()) > 0).sum())} of {sc['quarter'].nunique()}"
q = pd.read_csv("out/model/quarterly.csv", index_col=0)
out["primary_without_2016Q1_2016Q2_bp"] = round(float(q.drop(["2016Q1", "2016Q2"])["d"].mean()), 4)
out["C0_minus_B_primary_bp"] = round(float((q["e_B"] - q["e_C0"]).mean()), 4)
# industries below 30-row floor at last refit
out["predicted_rows"] = int(len(pr)); out["model_eligible_rows_in_window"] = int(len(f))
json.dump(out, open("out/model/director_diag.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
