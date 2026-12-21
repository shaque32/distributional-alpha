#!/usr/bin/env python3
"""Referee spot check: 10 random eligible origins (numpy default_rng(20261221).choice over eligible rows sorted by
cik, adsh) re-linked independently from acct/panel.csv. Input columns only; q+1/q+2 rows are touched for period end
and filing date only (calendar), never for values.
Usage: python3 -I spot_check.py /home/user/wgs /home/user/wgs/review/referee/out"""
import sys
import numpy as np
import pandas as pd
ROOT, OUT = sys.argv[1], sys.argv[2]
o = pd.read_csv(f"{ROOT}/acct/origins.csv", dtype={"adsh": str})
P = pd.read_csv(f"{ROOT}/acct/panel.csv", dtype={"adsh": str}, parse_dates=["period", "filed"])
e = o[o.input_status == "eligible"].sort_values(["cik", "adsh"]).reset_index(drop=True)
pick = np.sort(np.random.default_rng(20261221).choice(len(e), size=10, replace=False))
WIN = {"qm1": (-100, -80), "qm2": (-195, -170), "qm4": (-380, -350), "qm5": (-475, -440)}
rows = []
for i in pick:
    r = e.iloc[i]
    pc = P[P.cik == r.cik]
    me = pc[pc.adsh == r.adsh]
    assert len(me) == 1
    me = me.iloc[0]
    T = me.filed + pd.Timedelta(days=1)
    chk = {"cik": r.cik, "adsh": r.adsh, "form": me.form, "period": me.period.date(), "filed": me.filed.date(), "T": T.date(),
           "T_ok": str(T.date()) == r["T"], "T_in_window": pd.Timestamp("2012-04-01") <= T <= pd.Timestamp("2018-03-31"),
           "origin_is_original_form": me.form in ("10-Q", "10-K")}
    ok_link, ok_pub, vals = True, True, {}
    for lag, (lo, hi) in WIN.items():
        d = (pc.period - me.period).dt.days
        c = pc[(d >= lo) & (d <= hi)]
        ok_link &= (len(c) == 1) and (c.iloc[0].adsh == r[f"adsh_{lag}"]) and (str(c.iloc[0].period.date()) == r[f"period_{lag}"])
        ok_pub &= (len(c) == 1) and (c.iloc[0].filed <= T) and (c.iloc[0].filed < me.filed)
        vals[lag] = c.iloc[0] if len(c) == 1 else None
    chk["links_unique_and_match"] = bool(ok_link); chk["all_inputs_filed_before_T"] = bool(ok_pub)
    chk["latest_input_filed"] = max(v.filed for v in vals.values()).date()
    g0 = 100 * (me.R / vals["qm4"].R - 1); g1 = 100 * (vals["qm1"].R / vals["qm5"].R - 1)
    dm = me.O / me.R - vals["qm4"].O / vals["qm4"].R
    chk["g0_pct_recomputed"] = round(g0, 4); chk["g0_file"] = round(r.g0, 4)
    chk["features_match"] = bool(np.isclose(g0, r.g0) and np.isclose(g1, r.g1) and np.isclose(dm, r.dm) and np.isclose(np.log(me.R), r["size"]) and np.isclose(me.O / me.R, r.m))
    chk["len_q,len_qm4"] = f"{int(me.qlen)},{int(vals['qm4'].qlen)}"
    chk["len_qm1,len_qm5"] = f"{int(vals['qm1'].qlen)},{int(vals['qm5'].qlen)}"
    d = (pc.period - me.period).dt.days
    q1 = pc[(d >= 80) & (d <= 100)]; q2 = pc[(d >= 170) & (d <= 195)]
    chk["q1_period_actual"] = q1.iloc[0].period.date() if len(q1) == 1 else None
    chk["q1_end_predicted"] = r.q1_end_predicted
    chk["T_le_actual_q1_end"] = bool(T <= q1.iloc[0].period) if len(q1) == 1 else None
    chk["q1_filed_after_T"] = bool(q1.iloc[0].filed > T) if len(q1) == 1 else None
    chk["q2_filed_after_T"] = bool(q2.iloc[0].filed > T) if len(q2) == 1 else None
    chk["q2_filed_minus_T_days"] = int((q2.iloc[0].filed - T).days) if len(q2) == 1 else None
    chk["revtag_q,qm4"] = f"{me.rev_tag},{vals['qm4'].rev_tag}"
    rows.append(chk)
df = pd.DataFrame(rows)
df.to_csv(f"{OUT}/spot_check_10_origins.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(df.T.to_string())
