"""Build the industry wage-dispersion panel from original BLS OES/OEWS national industry files.

Inputs: the oesm{yy}in4.zip archives downloaded from https://www.bls.gov/oes/special-requests/.
Outputs: one row per (vintage, NAICS) for the all-occupations row (OCC_CODE 00-0000):
P10, P50 (hourly), W = ln P50, D = ln(P50/P10), release timestamp, regime, and G where defined.
No interpolation, no mean substitution, no occupational averaging.
"""
import glob, os, sys, zipfile, io
import numpy as np, pandas as pd

# First public release of each May vintage (BLS news release PDFs, all 10:00 a.m. Eastern).
RELEASE = {
    2012: "2013-03-29", 2013: "2014-04-01", 2014: "2015-03-25", 2015: "2016-03-30",
    2016: "2017-03-31", 2017: "2018-03-30", 2018: "2019-03-29", 2019: "2020-03-31",
    2020: "2021-03-31", 2021: "2022-03-31", 2022: "2023-04-25",
}
RELEASE_TIME_ET = "10:00"
BOUNDARY = pd.Timestamp("2024-01-01")  # nothing released on/after this date may be used

# Comparability regimes (frozen). Breaks: NAICS 2017 mapping (May 2017),
# MB3 estimation (May 2021), NAICS 2022 plus MB3 wage-processing update (May 2022).
REGIMES = {
    "strict":  [[2012, 2013, 2014, 2015, 2016], [2017, 2018, 2019, 2020], [2021], [2022]],
    "lenient": [list(range(2012, 2023))],
}

def read_vintage(zip_path, vintage):
    rows = []
    with zipfile.ZipFile(zip_path) as z:
        names = [n for n in z.namelist() if "nat4d" in n and "owner" not in n]
        for n in names:
            df = pd.read_excel(io.BytesIO(z.read(n)), dtype=str)
            df.columns = [c.strip().upper() for c in df.columns]
            sub = df[df["OCC_CODE"].str.strip() == "00-0000"].copy()
            sub["SRC_FILE"] = os.path.basename(n)
            rows.append(sub)
    out = pd.concat(rows, ignore_index=True)
    out["VINTAGE"] = vintage
    return out

def build_panel(zip_dir):
    frames = []
    for v in sorted(RELEASE):
        p = os.path.join(zip_dir, f"oesm{v % 100:02d}in4.zip")
        if not os.path.exists(p):
            raise FileNotFoundError(p)
        frames.append(read_vintage(p, v))
    d = pd.concat(frames, ignore_index=True)
    return finalize(d)

def finalize(d):
    d = d.copy()
    d["P10"] = pd.to_numeric(d["H_PCT10"], errors="coerce")   # '*' '#' suppressed/top-coded -> NaN
    d["P50"] = pd.to_numeric(d["H_MEDIAN"], errors="coerce")
    d["W"] = np.log(d["P50"])
    d["D"] = np.log(d["P50"] / d["P10"])
    d["AVAILABLE_ET"] = pd.to_datetime(d["VINTAGE"].map(RELEASE) + " " + RELEASE_TIME_ET)
    assert (d["AVAILABLE_ET"] < BOUNDARY).all(), "vintage released on/after boundary"
    return d[["VINTAGE", "NAICS", "NAICS_TITLE", "TOT_EMP", "P10", "P50", "W", "D", "AVAILABLE_ET", "SRC_FILE"]]

def add_gap(panel, regime="strict"):
    """G = D_t - mean(D_{t-1}, D_{t-2}, D_{t-3}); all four in one comparability regime, same NAICS code."""
    piv = panel.pivot_table(index="NAICS", columns="VINTAGE", values="D")
    out = []
    for reg in REGIMES[regime]:
        for i, v in enumerate(reg):
            if i < 3:
                continue
            cols = [v, reg[i - 1], reg[i - 2], reg[i - 3]]
            sub = piv.reindex(columns=cols).dropna()
            g = sub[v] - sub[cols[1:]].mean(axis=1)
            out.append(pd.DataFrame({"NAICS": g.index, "VINTAGE": v, "G": g.values}))
    g = pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=["NAICS", "VINTAGE", "G"])
    return panel.merge(g, on=["NAICS", "VINTAGE"], how="left")

def eligible_vintage(panel, naics, as_of_et):
    """Latest vintage for this NAICS whose release timestamp is strictly before as_of. Stale until next release."""
    as_of = pd.Timestamp(as_of_et)
    if as_of >= BOUNDARY:
        raise PermissionError("as-of date inside sealed period")
    s = panel[(panel["NAICS"] == naics) & (panel["AVAILABLE_ET"] < as_of)]
    if s.empty:
        return None
    return s.sort_values("AVAILABLE_ET").iloc[-1]

if __name__ == "__main__":
    zip_dir = sys.argv[1]
    out = sys.argv[2]
    p = add_gap(build_panel(zip_dir), "strict").rename(columns={"G": "G_STRICT"})
    pl = add_gap(p.drop(columns=["G_STRICT"]), "lenient")[["NAICS", "VINTAGE", "G"]].rename(columns={"G": "G_LENIENT"})
    p = p.merge(pl, on=["NAICS", "VINTAGE"], how="left")
    p.to_csv(out, index=False)
    print(f"wrote {len(p)} rows to {out}")
