#!/usr/bin/env python3
"""Gap analysis: EDGAR full-index original 10-Q/10-K accessions vs FSDS sub.txt adsh (2010Q1..2018Q4).
Writes acct/data/gap_by_quarter.csv, gap_2016_daily.csv, missing_candidates.csv, gap_summary.json."""
import json, os, sys
sys.path.insert(0, "/home/user/wgs/acct/code_reused"); sys.path.insert(0, "/home/user/wgs/acct/code")
import pandas as pd
import accounting as A
import index_lib

ROOT = "/home/user/wgs"
RAW = "/mnt/project-files/wage-gap-earnings/raw/fsds"
DATA = f"{ROOT}/acct/data"


def main():
    archives = A.archive_list(RAW)
    subs, meta = A.load_subs(RAW, archives)
    idx = index_lib.load_all()
    cands = pd.read_csv(f"{ROOT}/customer/candidates.csv")
    cset = set(cands["cik"].astype(int))
    fs_adsh = set(subs["adsh"])
    io = idx[idx["form"].isin(["10-Q", "10-K"])].copy()
    io["in_fsds"] = io["adsh"].isin(fs_adsh)
    io["cand"] = io["cik"].astype("int64").isin(cset)
    io["quarter"] = io["filed"].dt.year.astype(str) + "q" + io["filed"].dt.quarter.astype(str)
    g = io.groupby("quarter").agg(index_orig=("adsh", "size"), missing_from_fsds=("in_fsds", lambda s: int((~s).sum())))
    g["share_missing"] = (g["missing_from_fsds"] / g["index_orig"]).round(4)
    c = io[io["cand"]].groupby("quarter").agg(cand_index_orig=("adsh", "size"),
                                              cand_missing=("in_fsds", lambda s: int((~s).sum())))
    g = g.join(c)
    # FSDS-side checks
    so = subs[subs["form"].isin(["10-Q", "10-K"])].drop_duplicates("adsh")
    m = so.merge(io.drop_duplicates("adsh")[["adsh", "filed", "form", "cik"]], on="adsh", how="left", suffixes=("", "_idx"))
    notin = int(m["filed_idx"].isna().sum())
    datediff = int((m["filed_idx"].notna() & (m["filed"] != m["filed_idx"])).sum())
    formdiff = int((m["filed_idx"].notna() & (m["form"] != m["form_idx"])).sum())
    cikdiff = int((m["filed_idx"].notna() & (m["cik"] != m["cik_idx"].astype("float"))).sum())
    g.to_csv(f"{DATA}/gap_by_quarter.csv")
    # 2016 daily
    d16 = io[(io["filed"] >= "2016-08-15") & (io["filed"] <= "2016-10-15")]
    daily = d16.groupby("filed").agg(index_orig=("adsh", "size"), in_fsds=("in_fsds", "sum"))
    daily["missing"] = daily["index_orig"] - daily["in_fsds"]
    daily["cand_index"] = d16[d16["cand"]].groupby("filed").size().reindex(daily.index).fillna(0).astype(int)
    daily["cand_missing"] = d16[d16["cand"] & ~d16["in_fsds"]].groupby("filed").size().reindex(daily.index).fillna(0).astype(int)
    daily.to_csv(f"{DATA}/gap_2016_daily.csv")
    w = io[(io["filed"] >= "2016-08-29") & (io["filed"] <= "2016-09-27")]
    # FSDS archive membership of subs filed in the window (any archive)
    fw = subs[(subs["filed"] >= "2016-08-29") & (subs["filed"] <= "2016-09-27") & subs["form"].isin(["10-Q", "10-K"])]
    # low-coverage spans: business days with >= 5 index originals of which < 25% are in FSDS, >= 3 such days within 2 bdays of each other
    dd = io.drop_duplicates("adsh").groupby("filed").agg(n=("adsh", "size"), k=("in_fsds", "sum"))
    bd = pd.bdate_range("2010-01-04", "2018-12-31")
    dd = dd.reindex(bd).fillna(0)
    lowd = list(dd[(dd["n"] >= 5) & ((dd["k"] / dd["n"].where(dd["n"] > 0)) < 0.25)].index)
    posn = {x: i for i, x in enumerate(bd)}
    spans, cur = [], []
    for x in lowd:
        if cur and posn[x] - posn[cur[-1]] <= 2:
            cur.append(x)
        else:
            if len(cur) >= 3:
                spans.append(cur)
            cur = [x]
    if len(cur) >= 3:
        spans.append(cur)
    sp = pd.DataFrame([dict(start=str(c[0].date()), end=str(c[-1].date()), low_days=len(c),
                            index_orig=int(dd.loc[c[0]:c[-1], "n"].sum()), in_fsds=int(dd.loc[c[0]:c[-1], "k"].sum())) for c in spans])
    sp.to_csv(f"{DATA}/gap_spans.csv", index=False)
    mc = io[~io["in_fsds"] & io["cand"]].copy()
    mc.to_csv(f"{DATA}/missing_candidates.csv", index=False)
    summ = dict(
        index_orig_total=len(io), missing_total=int((~io["in_fsds"]).sum()),
        candidate_index_orig=int(io["cand"].sum()), candidate_missing=int(len(mc)),
        window_2016_index=int(len(w)), window_2016_missing=int((~w["in_fsds"]).sum()),
        window_2016_cand_index=int(w["cand"].sum()), window_2016_cand_missing=int((w["cand"] & ~w["in_fsds"]).sum()),
        window_2016_fsds_orig_rows=int(len(fw)),
        fsds_orig_not_in_index=notin, fsds_orig_filed_date_differs_from_index=datediff,
        fsds_orig_form_differs=formdiff, fsds_orig_cik_differs=cikdiff, fsds_orig_total=len(m),
    )
    json.dump(summ, open(f"{DATA}/gap_summary.json", "w"), indent=1)
    print(json.dumps(summ, indent=1))
    pd.set_option("display.width", 200)
    print(g.to_string())
    print(daily.loc["2016-08-24":"2016-10-03"].to_string())


if __name__ == "__main__":
    main()
