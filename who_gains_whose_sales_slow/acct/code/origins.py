#!/usr/bin/env python3
"""Build acct/origins.csv (input side) and acct/labels.csv (outcome side, separate file) from data/panel_full.pkl.
Counts only are printed; no statistic of Y is computed anywhere."""
import json, sys
sys.path.insert(0, "/home/user/wgs/acct/code")
import numpy as np
import pandas as pd
import origins_lib as L
import index_lib

ROOT = "/home/user/wgs"
DATA = f"{ROOT}/acct/data"
PERIODIC = ["10-Q", "10-K", "10-QT", "10-KT", "10-Q/A", "10-K/A", "10-QT/A", "10-KT/A"]


def main():
    P = pd.read_pickle(f"{DATA}/panel_full.pkl")
    P = P.reset_index(drop=True)
    idx = index_lib.load_all()
    cands = set(P["cik"].unique())
    ix = idx[idx["cik"].astype("int64").isin(cands)]
    later = ix[ix["form"].isin(PERIODIC)][["cik", "filed"]].assign(cik=lambda d: d["cik"].astype("int64"))
    rep = pd.read_csv(f"{ROOT}/acct/repaired_filings.csv")
    holes = rep[rep["status"] != "parsed"][["cik", "filed_index", "form", "status"]].rename(columns={"filed_index": "filed"})
    holes["filed"] = pd.to_datetime(holes["filed"])
    o, R = L.build_origins(P)
    lab = L.build_labels(o, P, later, holes)
    # a missing q+2 filing next to a transition report (10-KT/10-QT) is a fiscal-calendar change, not a missing filing
    tr = ix[ix["form"].isin(["10-KT", "10-QT"])][["cik", "filed"]].assign(cik=lambda d: d["cik"].astype("int64"))
    th = tr.merge(o[["cik", "T"]].reset_index(), on="cik")
    th = th[(th["filed"] > th["T"]) & (th["filed"] <= th["T"] + pd.Timedelta(days=L.LABEL_DAYS))]
    hit = lab.index.isin(th["index"]) & (lab["label_status"] == "missing")
    lab.loc[hit, "label_reason"] = "transition_form_in_window"
    lab.loc[hit, "label_status"] = "noncomparable"
    # hole diagnostics on the input side: a missing link where an unresolved hole filing of that issuer was filed
    # between (expected period end + 15 days) and (expected period end + 130 days)
    aff = pd.Series("", index=o.index)
    for lag in ["qm1", "qm4", "qm5", "qm2"]:
        miss = o["input_reasons"].str.contains(f"missing_{lag}")
        lo, hi = L.WIN[lag]
        h = holes.merge(o.loc[miss, ["cik", "period_dt"]].reset_index(), on="cik")
        d_lo = h["period_dt"] + pd.to_timedelta(lo + 15, unit="D")
        d_hi = h["period_dt"] + pd.to_timedelta(hi + 130, unit="D")
        hit = h[(h["filed"] >= d_lo) & (h["filed"] <= d_hi)]["index"].unique()
        aff.loc[hit] = aff.loc[hit] + lag + ";"
    o["hole_affected_lags"] = aff
    # ---- write origins.csv (input side only)
    def d(c):
        return pd.to_datetime(o[c]).dt.strftime("%Y-%m-%d")
    cols = ["cik", "name", "adsh", "form", "fp", "fy", "pos", "sic", "countryba", "source", "R", "O", "qlen", "period_dt", "filed", "T"]
    out = o[cols].copy()
    out = out.rename(columns={"period_dt": "period", "R": "R_q", "O": "O_q", "qlen": "len_q"})
    for lag in ["qm1", "qm2", "qm4", "qm5"]:
        out[f"adsh_{lag}"] = o[f"adsh_{lag}"]
        out[f"period_{lag}"] = o[f"period_dt_{lag}"]
        out[f"filed_{lag}"] = o[f"filed_{lag}"]
        out[f"R_{lag}"] = o[f"R_{lag}"]
        out[f"O_{lag}"] = o[f"O_{lag}"]
        out[f"len_{lag}"] = o[f"qlen_{lag}"]
    out["period_qm3"] = o["period_dt_qm3"]
    out["q1_end_predicted"] = o["q1_end_predicted"]
    out["q1_adsh_if_public"] = o["q1_adsh"].where(o["q1_filed"] <= o["T"])
    for c in ["g0", "g1", "size", "m", "dm"]:
        out[c] = o[c]
    out["input_status"] = o["input_status"]
    out["input_reasons"] = o["input_reasons"]
    out["hole_affected_lags"] = o["hole_affected_lags"]
    for c in ["period", "filed", "T", "period_qm1", "period_qm2", "period_qm4", "period_qm5", "filed_qm1", "filed_qm2",
              "filed_qm4", "filed_qm5", "period_qm3", "q1_end_predicted"]:
        out[c] = pd.to_datetime(out[c]).dt.strftime("%Y-%m-%d")
    # features are written only for eligible rows
    ok = out["input_status"] == "eligible"
    for c in ["g0", "g1", "size", "m", "dm"]:
        out[c] = out[c].where(ok)
    out.to_csv(f"{ROOT}/acct/origins.csv", index=False)
    # ---- labels.csv (outcome side)
    lo = lab[["cik", "adsh", "T", "label_status", "label_reason", "label_filed", "q2_adsh", "q2_period", "q2_filed",
              "q2_R_status", "R_q2", "O_q2", "qlen_q2", "R_qm2", "qlen_qm2", "adsh_qm2", "Y", "n_later_periodic",
              "n_cand_q2"]].copy()
    lo["input_eligible"] = ok.values
    for c in ["T", "label_filed", "q2_period", "q2_filed"]:
        lo[c] = pd.to_datetime(lo[c]).dt.strftime("%Y-%m-%d")
    lo.to_csv(f"{ROOT}/acct/labels.csv", index=False)
    # ---- counts (no outcome statistics)
    cnt = {}
    cnt["origin_rows_T_in_window"] = int(len(o))
    cnt["issuers_with_origin_rows"] = int(o["cik"].nunique())
    remaining = pd.Series(True, index=o.index)
    steps = []
    for r in L.REASONS:
        first = (o["input_status"] == r)
        steps.append((r, int(first.sum()), int((R[r]).sum())))
    cnt["first_failing_reason"] = {r: n for r, n, _ in steps if n}
    cnt["any_reason_count"] = {r: a for r, _, a in steps if a}
    cnt["eligible"] = int(ok.sum())
    cnt["eligible_issuers"] = int(o.loc[ok, "cik"].nunique())
    cnt["label_status_all_origins"] = lab["label_status"].value_counts().to_dict()
    cnt["label_status_eligible"] = lab.loc[ok.values, "label_status"].value_counts().to_dict()
    cnt["label_reason_eligible"] = lab.loc[ok.values].groupby(["label_status", "label_reason"]).size().rename("n").reset_index().to_dict("records")
    cnt["hole_affected_origins_missing_link"] = int((o["hole_affected_lags"] != "").sum())
    json.dump(cnt, open(f"{DATA}/origin_counts.json", "w"), indent=1, default=int)
    print(json.dumps({k: v for k, v in cnt.items() if k != "label_reason_eligible"}, indent=1, default=int))


if __name__ == "__main__":
    main()
