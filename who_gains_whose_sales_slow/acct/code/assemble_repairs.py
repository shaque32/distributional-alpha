#!/usr/bin/env python3
"""Turn data/repair_raw.jsonl into (a) acct/repaired_filings.csv (one row per missing candidate accession, with
status and the extracted values), (b) data/repair_sub.pkl and data/repair_fl.pkl in the formats that
code_reused/accounting.py consumes (sub-like rows; collapsed facts)."""
import json, sys
import numpy as np
import pandas as pd
sys.path.insert(0, "/home/user/wgs/acct/code_reused")
import accounting as A

ROOT = "/home/user/wgs"
DATA = f"{ROOT}/acct/data"
RAW = "/mnt/project-files/wage-gap-earnings/raw/fsds"


def fye_from(s):
    if not s:
        return ""
    t = s.replace("-", "")
    return t[:4] if len(t) >= 4 and t[:4].isdigit() else ""


def round_month_end(d):
    """FSDS convention: period rounded to the nearest month-end."""
    d = pd.Timestamp(d)
    return (d + pd.offsets.MonthEnd(0)) if d.day >= 16 else (d - pd.offsets.MonthBegin(1) - pd.Timedelta(days=1)
                                                               if d.day != 1 else d - pd.Timedelta(days=1))


def main(subs=None):
    recs = {}
    for l in open(f"{DATA}/repair_raw.jsonl"):
        r = json.loads(l)
        recs[(r["cik"], r["adsh"])] = r          # last record wins (retries)
    recs = list(recs.values())
    if subs is None:
        subs, _ = A.load_subs(RAW, A.archive_list(RAW))
    ciks = {r["cik"] for r in recs}
    nb = subs[subs["cik"].isin(ciks)][["cik", "filed", "sic", "countryba", "fye", "name"]].sort_values("filed")
    rows, flrows, outrows = [], [], []
    for r in recs:
        base = dict(cik=r["cik"], adsh=r["adsh"], form=r["form"], filed_index=r["filed"], name_index=r["name"],
                    status=r["status"], instance=r.get("instance"), instance_sha256=r.get("instance_sha256"),
                    period=r.get("period"), doc_type_dei=(r.get("dei") or {}).get("DocumentType"),
                    n_other_entity_facts=r.get("n_other_entity"), n_dim_skipped=r.get("n_dim_skipped"))
        if r["status"] != "parsed":
            outrows.append(base)
            continue
        dei = r["dei"]
        f = pd.DataFrame(r["facts"])
        fl = f.assign(adsh=r["adsh"]) if len(f) else pd.DataFrame(columns=["tag", "qtrs", "n_rows", "n_distinct", "value",
                                                                          "conflict", "identical_dup", "custom", "adsh"])
        flrows.append(fl[["adsh", "tag", "qtrs", "n_rows", "n_distinct", "value", "conflict", "identical_dup"]])
        # neighbour attributes (sic, country, fye) from the issuer's nearest FSDS filing by date
        cand = nb[nb["cik"] == r["cik"]]
        if len(cand):
            j = (cand["filed"] - pd.Timestamp(r["filed"])).abs().values.argmin()
            n = cand.iloc[j]
            sic, cty, fye_n = n["sic"], n["countryba"], n["fye"]
        else:
            sic = cty = fye_n = ""
        fye = fye_from(dei.get("CurrentFiscalYearEndDate")) or fye_n
        rows.append(dict(adsh=r["adsh"], cik=r["cik"], name=r["name"], sic=sic, countryba=cty, fye=fye, form=r["form"],
                         period=round_month_end(r["period"]).strftime("%Y%m%d"), period_true=pd.Timestamp(r["period"]), fy=dei.get("DocumentFiscalYearFocus", ""),
                         fp=dei.get("DocumentFiscalPeriodFocus", ""), filed=pd.Timestamp(r["filed"]), accepted="",
                         prevrpt="", nciks="1", archive="repair"))
        base.update(fp=dei.get("DocumentFiscalPeriodFocus"), fy=dei.get("DocumentFiscalYearFocus"),
                    fye_dei=dei.get("CurrentFiscalYearEndDate"), sic_neighbor=sic, countryba_neighbor=cty)
        tg = {(x["tag"], x["qtrs"]): x for x in r["facts"]}
        for q in (1, 3, 4):
            rt = next((t for t in A.R_TAGS if (t, q) in tg), None)
            base[f"R_tag_q{q}"] = rt
            base[f"R_q{q}"] = tg[(rt, q)]["value"] if rt else np.nan
            base[f"R_q{q}_conflict"] = tg[(rt, q)]["conflict"] if rt else False
            o = tg.get((A.O_TAG, q))
            base[f"O_q{q}"] = o["value"] if o else np.nan
            base[f"O_q{q}_conflict"] = o["conflict"] if o else False
        outrows.append(base)
    out = pd.DataFrame(outrows)
    out.to_csv(f"{ROOT}/acct/repaired_filings.csv", index=False)
    sub = pd.DataFrame(rows)
    sub["period_dt"] = pd.to_datetime(sub["period"], format="%Y%m%d")
    sub["cik"] = sub["cik"].astype("int64")
    fl = pd.concat(flrows, ignore_index=True) if flrows else pd.DataFrame()
    sub.to_pickle(f"{DATA}/repair_sub.pkl")
    fl.to_pickle(f"{DATA}/repair_fl.pkl")
    print(out["status"].value_counts().to_string())
    return out


if __name__ == "__main__":
    main()
