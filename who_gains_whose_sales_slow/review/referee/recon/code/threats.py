#!/usr/bin/env python3
"""Referee reconstruction: supplementary descriptive numbers behind the 'biggest threat' paragraph of RECON.md.
Not protocol quantities; computed after the comparison with the developer. Own code, own rows.
Usage: python3 -I threats.py <recon outdir>
"""
import sys, json
import numpy as np
import pandas as pd

OUT = sys.argv[1]
R = json.load(open(f"{OUT}/recon_results.json"))
qm = pd.read_csv(f"{OUT}/recon_quarters.csv", index_col=0)
rows = pd.read_csv(f"{OUT}/recon_rows.csv", dtype={"adsh": str})
fr = pd.read_csv(f"{OUT}/referee_frame.csv", dtype={"adsh": str})
x = qm.d.values
T = {}
T["quarters_B_beats_reference"] = int((qm.eB < qm.eR).sum()); T["quarters_C_beats_reference"] = int((qm.eC < qm.eR).sum())
T["mae_B_minus_reference"] = float(qm.eB.mean() - qm.eR.mean())
T["mae_B_over_reference_pct"] = float(100 * (qm.eB.mean() / qm.eR.mean() - 1))
T["quarter_contribution_to_primary"] = {q: float(v / len(x)) for q, v in zip(qm.index, x)}
worst = qm.d.idxmin(); best = qm.d.idxmax()
T["most_negative_quarter"] = worst; T["primary_without_most_negative_quarter"] = float(qm.d.drop(worst).mean())
T["most_positive_quarter"] = best; T["primary_without_most_positive_quarter"] = float(qm.d.drop(best).mean())
T["quarter_mean_median"] = float(np.median(x))
# exact sign-flip distribution on the 17 quarter means (treats quarters as independent; descriptive)
n = len(x)
signs = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1) * 2 - 1
m = (signs * x).mean(axis=1)
T["signflip_two_sided_p"] = float(np.mean(np.abs(m) >= abs(x.mean()) - 1e-15))
T["quarter_mean_sd"] = float(x.std(ddof=1)); T["standard_error_naive"] = float(x.std(ddof=1) / np.sqrt(n))
T["primary_as_share_of_mae_B_pct"] = float(100 * x.mean() / qm.eB.mean())
# how far the two fitted models sit from the naive forecast, by quarter (prediction side)
rows["Tq"] = rows.Tq.astype(str)
g = rows.groupby("Tq")
T["mean_abs_B_minus_reference_by_quarter"] = {q: float((v.B - v.ref).abs().mean()) for q, v in g}
T["mean_abs_C_minus_B_by_quarter"] = {q: float((v.C - v.B).abs().mean()) for q, v in g}
T["mean_signed_B_error_by_quarter (prediction minus actual)"] = {q: float((v.B - v.Y).mean()) for q, v in g}
T["mean_signed_reference_error_by_quarter"] = {q: float((v.ref - v.Y).mean()) for q, v in g}
# dependence of the regressor
fe = fr[pd.to_datetime(fr["T"]) >= "2014-01-01"]
T["eval_distinct_releases"] = int(fe.rel.nunique()); T["eval_distinct_reference_quarters"] = int(fe.refq.nunique())
T["eval_distinct_D"] = int(fe.D.round(6).nunique()); T["eval_distinct_H"] = int(fe.H.nunique())
iq = fe.drop_duplicates(["cik", "Tq"])
T["eval_issuer_quarter_share_by_category"] = (iq.category.value_counts() / len(iq)).round(4).to_dict()
T["eval_rows_share_two_largest_categories"] = float(fe.category.isin(["Food away from home", "Apparel and services"]).mean())
T["H_by_category"] = fe.groupby("category").H.first().sort_values().to_dict()
T["issuers_by_category_eval"] = fe.groupby("category").cik.nunique().to_dict()
tot = ((fe.D - fe.D.mean()) ** 2).sum(); within = ((fe.D - fe.groupby("Tq").D.transform("mean")) ** 2).sum()
T["D_between_quarter_share_of_variance"] = float(1 - within / tot)
own = pd.read_csv(f"{OUT}/own_refit_signs.csv")
T["train_distinct_D_by_refit"] = dict(zip(own.refit, own.train_distinct_D.astype(int)))
T["R2_DxH_on_B_min_max_own"] = [float(own.R2_DxH_on_B.min()), float(own.R2_DxH_on_B.max())]
T["unscored_share_of_prediction_rows"] = float(1 - R["row_counts"]["scored_rows"] / R["row_counts"]["prediction_rows"])
json.dump(T, open(f"{OUT}/threats.json", "w"), indent=1)
print(json.dumps(T, indent=1))
