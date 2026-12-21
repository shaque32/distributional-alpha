"""SIC (1987, as used by SEC) -> one four-digit NAICS OES wage industry, per NAICS version.

Rule (applied identically to every SIC code):
  * all 2002 NAICS destinations of the SIC from the Census 1987 SIC->2002 NAICS concordance
    (auxiliary rows dropped), chained through every Census 2002->2007, 2007->2012, 2012->2017 destination;
  * accept for NAICS version V only if all destinations share ONE four-digit group and that group exists
    as a four-digit OES wage industry (code NNNN00) in a development vintage coded in V;
  * reject: SIC 6000-6799 (finance, insurance, real estate), 9000-9999 (government, nonclassifiable),
    6794 (patent owners and lessors / franchising), and SEC codes absent from the 1987 concordance.
Usage: python3 -I industry_map.py <census_raw_dir> <wage_by_vintage_dir> <outdir>
"""
import csv, os, sys, re
import pandas as pd

DEV_VINTAGES = [f"M{y}" for y in range(2011, 2018)]  # M2018+ sealed: never opened

def six(x):
    s = re.sub(r"\D", "", str(x))
    return s if len(s) == 6 else None

def load_pairs(path, skip):
    x = pd.read_excel(path, header=None, dtype=str)
    pairs = []
    for _, r in x.iloc[skip:].iterrows():
        a, b = six(r[0]), six(r[2])
        if a and b:
            pairs.append((a, b))
    return pairs

def main(raw, wdir, out):
    os.makedirs(out, exist_ok=True)
    sic = pd.read_excel(os.path.join(raw, "1987_SIC_to_2002_NAICS.xls"), header=None, dtype=str).iloc[1:]
    sic_dest, sic_title, aux = {}, {}, {}
    for _, r in sic.iterrows():
        code = str(r[0]).strip()
        title = str(r[1]).strip()
        if not re.fullmatch(r"\d{3,4}", code):
            continue
        code = code.zfill(4)
        if "aux" in title.lower() and "auxiliar" in title.lower():
            aux.setdefault(code, 0); aux[code] += 1
            continue
        n = six(r[2])
        if not n:
            continue
        sic_title.setdefault(code, re.sub(r"\s*\(.*$", "", title))
        sic_dest.setdefault(code, set()).add(n)
    chains = {}
    for f, key in [("2002_to_2007_NAICS.xls", "07"), ("2007_to_2012_NAICS.xls", "12"), ("2012_to_2017_NAICS.xlsx", "17")]:
        m = {}
        for a, b in load_pairs(os.path.join(raw, f), 3):
            m.setdefault(a, set()).add(b)
        chains[key] = m
    def fwd(codes, key):
        res = set()
        for c in codes:
            res |= chains[key].get(c, {c})  # unchanged codes absent from a table keep their code
        return res
    # wage industries by version, from development vintages only
    wage = {}
    for v in DEV_VINTAGES:
        with open(os.path.join(wdir, f"wage_{v}.csv")) as fh:
            for row in csv.DictReader(fh):
                wage.setdefault(row["naics_version"], set()).add(row["industry"])
    rows, chain_rows = [], []
    for code in sorted(sic_dest):
        d02 = sic_dest[code]; d07 = fwd(d02, "07"); d12 = fwd(d07, "12"); d17 = fwd(d12, "17")
        chain_rows.append([code, sic_title[code], "|".join(sorted(d02)), "|".join(sorted(d07)), "|".join(sorted(d12)), "|".join(sorted(d17))])
        for ver, dset in [("NAICS2007", d07), ("NAICS2012", d12), ("NAICS2017", d17)]:
            g4 = sorted({d[:4] for d in dset})
            ic = int(code)
            if 6000 <= ic <= 6799:
                st, why, w = "rejected", "financial (SIC 6000-6799)", ""
            elif ic >= 9000:
                st, why, w = "rejected", "government or nonclassifiable (SIC 9xxx)", ""
            elif ic == 6794:
                st, why, w = "rejected", "franchising/patent lessor", ""
            elif len(g4) > 1:
                st, why, w = "rejected", f"ambiguous: {len(g4)} four-digit groups ({' '.join(g4)})", ""
            elif g4[0] + "00" not in wage.get(ver, set()):
                st, why, w = "rejected", f"group {g4[0]} not a four-digit wage industry in {ver}", ""
            else:
                st, why, w = "accepted", "single four-digit group", g4[0] + "00"
            rows.append([code, sic_title[code], ver, w, st, why, "|".join(sorted(dset))])
    with open(os.path.join(out, "sic_naics_chain.csv"), "w", newline="") as fh:
        cw = csv.writer(fh); cw.writerow(["sic", "sic_title", "naics2002", "naics2007", "naics2012", "naics2017"]); cw.writerows(chain_rows)
    with open(os.path.join(out, "sic_to_wage.csv"), "w", newline="") as fh:
        cw = csv.writer(fh); cw.writerow(["sic", "sic_title", "naics_version", "wage_industry", "status", "reason", "destinations"]); cw.writerows(rows)
    df = pd.DataFrame(rows, columns=["sic", "t", "ver", "w", "status", "reason", "d"])
    df["reason_class"] = df.reason.str.split(":").str[0].str.replace(r"group \d+ not.*", "group not a four-digit wage industry", regex=True)
    df.groupby(["ver", "status", "reason_class"]).size().rename("n").reset_index().to_csv(os.path.join(out, "counts.csv"), index=False)
    print(df.groupby(["ver", "status"]).size())

if __name__ == "__main__":
    main(*sys.argv[1:4])
