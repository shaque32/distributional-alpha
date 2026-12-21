#!/usr/bin/env python3
"""Count evaluation-frame rows whose q+2 filing reports revenue under an ASC 606 tag while q-2 does not.
Uses panel.csv rev_tag / period only (no revenue value of q+2, no labels file).
Usage: python3 -I check_asc606.py /home/user/wgs /home/user/wgs/review/referee/out"""
import sys, json
import pandas as pd
ROOT, OUT = sys.argv[1], sys.argv[2]
F = pd.read_csv(f"{OUT}/referee_frame_inputs.csv", dtype={"adsh": str, "adsh_qm2": str}, parse_dates=["T", "period"])
P = pd.read_csv(f"{ROOT}/acct/panel.csv", dtype={"adsh": str}, usecols=["cik", "adsh", "period", "rev_tag"], parse_dates=["period"])
Fe = F[F["T"] >= "2014-01-01"]
m = Fe[["cik", "adsh", "period", "T", "Tq", "category", "adsh_qm2"]].merge(P.rename(columns={"period": "p2", "adsh": "adsh2", "rev_tag": "tag2"}), on="cik")
d = (m.p2 - m.period).dt.days
m = m[(d >= 170) & (d <= 195)]
m = m[~m.duplicated(["cik", "adsh"], keep=False)]
m["tagm2"] = m.adsh_qm2.map(P.set_index("adsh").rev_tag)
is606 = lambda s: s.fillna("").str.startswith("RevenueFromContractWithCustomer")
res = {"eval_rows": len(Fe), "eval_rows_with_unique_q2_row_in_panel": len(m),
       "q2_tag_asc606_and_qm2_not": int((is606(m.tag2) & ~is606(m.tagm2)).sum()),
       "q2_tag_differs_from_qm2_tag": int((m.tag2 != m.tagm2).sum()),
       "q2_period_2018_or_later": int((m.p2 >= "2018-01-01").sum()),
       "q2_period_2018_or_later_by_Tq": m[m.p2 >= "2018-01-01"].groupby("Tq").size().to_dict(),
       "tag_differs_by_Tq": m[m.tag2 != m.tagm2].groupby("Tq").size().to_dict()}
json.dump(res, open(f"{OUT}/asc606_checks.json", "w"), indent=1)
print(res)
