"""Attach wage inputs to the accounting panel and build the model frame (PROTOCOL.md sections 0-2).

CLI:
  python3 code/features.py --inputs INPUTS.csv --map industry/sic_to_wage.csv \
      --wage wage/wage_dev_cells.csv --releases wage/release_timestamps.csv \
      --E YYYY-MM-DD|PATH_TO_FILE_CONTAINING_DATE --out OUT/model_frame.csv

  --inputs    accounting inputs.csv (cik, adsh, period, pos, filed, T, sic, countryba, O, R, O_qm4, R_qm4,
              O_qm3, R_qm3, S, margin, growth, size, input_status)
  --map       SIC -> wage-industry mapping (sic, naics_version, wage_industry, status, ...)
  --wage      OES development cells (industry, vintage, naics_version, release_date, W, D, G, eligible, ...)
  --releases  vintage release timestamps (vintage, release_date, naics_version, ...)
  --E         frozen latest continuously covered filing date (or a file holding it)
  --out       output model frame CSV (all input rows, with model_eligible flag and reason)

Rules: vintage at T = latest development vintage (M2011..M2017) with release_date <= T (release 10:00 ET,
T is end of day, so a same-day release is usable). The mapping row for (sic, vintage NAICS version) must be
'accepted'; the wage cell (industry, vintage) must exist with eligible G. T restricted to
[2012-03-27, E - 180 days]. Protocol v2: R(q-4) and R(q-3) >= $10m (input-side screen; --no-screen gives the
diagnostic frame). Sealed dates (>= 2019-03-29) and vintages (>= M2018) raise SealedError BEFORE
any wage file is opened.
"""
import argparse
import os

import numpy as np
import pandas as pd

from common import (DEV_VINTAGES, EARLIEST_T, LABEL_WINDOW_DAYS, SealedError, check_dates,
                    check_vintage, norm_sic)


def parse_E(E):
    if isinstance(E, pd.Timestamp):
        e = E
    elif isinstance(E, str) and os.path.isfile(E):
        e = pd.Timestamp(open(E).read().strip())
    else:
        e = pd.Timestamp(E)
    check_dates([e], "E")
    return e


def load_releases(path):
    r = pd.read_csv(path, dtype=str)
    r = r[r["vintage"].isin(DEV_VINTAGES)].copy()   # M2008-M2010 are not usable inputs; M2018+ never listed
    for v in r["vintage"]:
        check_vintage(v)
    r["release_date"] = pd.to_datetime(r["release_date"])
    check_dates(r["release_date"], "release_timestamps")
    return r.sort_values("release_date").reset_index(drop=True)


def load_wage_cells(path, vintages):
    """Read wage cells for the requested vintages. Every requested vintage is checked BEFORE opening the file."""
    vintages = list(vintages)
    for v in vintages:
        check_vintage(v)
    w = pd.read_csv(path, dtype={"industry": str, "naics4": str})
    for v in w["vintage"].unique():
        check_vintage(v)            # a file containing a sealed vintage is refused outright
    check_dates(w["release_date"], "wage cells")
    w = w[w["vintage"].isin(vintages)].copy()
    if w.duplicated(["industry", "vintage"]).any():
        raise ValueError("duplicate (industry, vintage) wage cells")
    w["eligible"] = w["eligible"].astype(str).str.lower().eq("true")
    return w


def vintage_at(T, releases):
    """Latest release with release_date <= T (dates). Returns (vintage, naics_version, release_date) or Nones."""
    rd = releases["release_date"].values
    idx = np.searchsorted(rd, np.asarray(pd.to_datetime(T), dtype="datetime64[ns]"), side="right") - 1
    out_v = np.where(idx >= 0, releases["vintage"].values[np.clip(idx, 0, None)], None)
    out_n = np.where(idx >= 0, releases["naics_version"].values[np.clip(idx, 0, None)], None)
    out_d = np.where(idx >= 0, rd[np.clip(idx, 0, None)], np.datetime64("NaT", "ns"))
    return out_v, out_n, pd.to_datetime(out_d)


REV_SCREEN = 1e7


def build_frame(inputs, map_path, wage_path, releases_path, E, screen=True):
    E = parse_E(E)
    df = inputs.copy()
    for c in ("period", "filed", "T"):
        df[c] = pd.to_datetime(df[c])
        check_dates(df[c], f"inputs.{c}")           # sealed-date refusal before any wage file is read
    releases = load_releases(releases_path)
    wage = load_wage_cells(wage_path, releases["vintage"])
    mp = pd.read_csv(map_path, dtype=str)
    mp["sic"] = mp["sic"].map(norm_sic)
    if mp.duplicated(["sic", "naics_version"]).any():
        raise ValueError("duplicate (sic, naics_version) mapping rows")

    df["sic4"] = df["sic"].map(norm_sic)
    v, nv, rdate = vintage_at(df["T"], releases)
    df["vintage"], df["naics_version"], df["wage_release_date"] = v, nv, rdate
    df = df.merge(mp[["sic", "naics_version", "wage_industry", "status", "reason"]]
                  .rename(columns={"sic": "sic4", "wage_industry": "industry", "status": "map_status",
                                   "reason": "map_reason"}),
                  on=["sic4", "naics_version"], how="left")
    df.loc[df["map_status"] != "accepted", "industry"] = np.nan
    df = df.merge(wage[["industry", "vintage", "W", "D", "G", "eligible"]].rename(columns={"eligible": "G_eligible"}),
                  on=["industry", "vintage"], how="left")

    t_max = E - pd.Timedelta(days=LABEL_WINDOW_DAYS)
    reason = pd.Series("", index=df.index, dtype=object)

    def flag(mask, why):
        sel = mask & reason.eq("")
        reason[sel] = why

    flag(df["input_status"].astype(str) != "eligible", "input:" + df["input_status"].astype(str))
    flag(df["countryba"].astype(str).str.upper() != "US", "not_domestic")
    flag(df["T"] < EARLIEST_T, "T_before_2012-03-27")
    flag(df["T"] > t_max, "T_after_E_minus_180")
    flag(df["vintage"].isna(), "no_wage_vintage")
    flag(df["map_status"].isna(), "sic_not_in_mapping")
    flag(df["map_status"] != "accepted", "mapping_rejected")
    flag(df["W"].isna(), "no_wage_cell")
    flag(~df["G_eligible"].fillna(False).astype(bool) | df["G"].isna(), "G_not_eligible")
    for c in ("S", "margin", "growth", "size", "pos"):
        flag(df[c].isna(), f"missing_{c}")
    # protocol v2 (referee item 2): input-side revenue screen, both prior-year revenues public before T
    if screen:
        flag((df["R_qm4"].astype(float) < REV_SCREEN) | (df["R_qm3"].astype(float) < REV_SCREEN),
             "revenue_screen_lt_10m")
    df["model_eligible"] = reason.eq("")
    df["model_reason"] = reason.where(~df["model_eligible"], "eligible")
    df["feature_source"] = np.where(
        df["industry"].notna(),
        "OES:" + df["vintage"].astype(str) + ":" + df["industry"].astype(str) + "|map:" + df["sic4"].astype(str)
        + ":" + df["naics_version"].astype(str) + "|release:" + df["wage_release_date"].dt.strftime("%Y-%m-%d"),
        "")
    df["E"] = E.strftime("%Y-%m-%d")
    return df


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inputs", required=True)
    ap.add_argument("--map", required=True)
    ap.add_argument("--wage", required=True)
    ap.add_argument("--releases", required=True)
    ap.add_argument("--E", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-screen", action="store_true", help="diagnostic only: drop the $10m revenue screen")
    a = ap.parse_args()
    E = parse_E(a.E)                      # refuse a sealed E before reading anything
    inputs = pd.read_csv(a.inputs, dtype={"cik": str, "adsh": str, "sic": str})
    frame = build_frame(inputs, a.map, a.wage, a.releases, E, screen=not a.no_screen)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    frame.to_csv(a.out, index=False)
    print(f"features: {len(frame)} rows, {int(frame['model_eligible'].sum())} model-eligible -> {a.out}")
    print(frame["model_reason"].value_counts().to_string())


if __name__ == "__main__":
    main()
