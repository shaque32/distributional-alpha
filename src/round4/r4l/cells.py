"""Cell construction exactly as card R4-L (design_version 1) defines it, for any base quarter Q1 of year b with end
quarter Q1 of year b + 2 (8 quarters; same quarter of year at base and end).

  cell     = QWI industry code (concordance to the OEWS exposure unit) x state; private ownership, all firms, NSA
  Y        = [ln Emp(A03) - ln(Emp(A05) + Emp(A06))]_end - [same]_base
  P        = [ln Emp(A05) - ln Emp(A06)]_end - [same]_base                       (placebo contrast)
  filter   = base Emp(A03) >= 30 and base Emp(A05)+Emp(A06) >= 100, all three base cells with status flag 1;
             base quarter only; cells with end-quarter suppression (missing or non-positive Emp) dropped and counted
  weights  = base Emp(A03) winsorised at the 99th percentile (within the window), then rescaled so that no exposure
             unit holds more than 5 percent of total weight
  baseline = state FE, sector (NAICS 2-digit of the exposure unit) FE, RTI, log median wage, log base Emp(A03),
             log base Emp(A05+A06)
  exposure = lm_aioe_naics4 standardised to OEWS-employment-weighted mean 0, SD 1 over the 244 private units
"""
from __future__ import annotations

import gzip
from pathlib import Path

import numpy as np
import pandas as pd

from src.round4.common import root

GOV = {"999100", "999200", "999300"}
EMP_A03_MIN, EMP_PRIME_MIN, UNIT_CAP, WINSOR_Q = 30.0, 100.0, 0.05, 0.99


def exposure_units(rt: Path | None = None) -> pd.DataFrame:
    """One row per private OEWS exposure unit (244) with standardised exposure and unit-level controls."""
    rt = root(rt)
    e = pd.read_csv(rt / "round4/exposure/industry_exposure_naics4.csv", dtype={"NAICS": str, "sector": str})
    c = pd.read_csv(rt / "round4/exposure/concordance_oews2022_naics4_to_qwi.csv", dtype=str)
    matched = set(c.loc[c.qwi_industry.notna(), "oews_naics"])
    e = e[~e.NAICS.isin(GOV) & e.NAICS.isin(matched)].copy()
    w = e.emp_total.to_numpy(float)
    x = e.exposure.to_numpy(float)
    mu = np.average(x, weights=w)
    sd = np.sqrt(np.average((x - mu) ** 2, weights=w))
    e["x_std"] = (x - mu) / sd
    e["log_wage"] = np.log(e.median_wage_annual.astype(float))
    e["naics3"] = e.NAICS.str[:3]
    return e.rename(columns={"NAICS": "unit"})[["unit", "NAICS_TITLE", "sector", "naics3", "emp_total", "exposure",
                                                "x_std", "rti", "log_wage"]].reset_index(drop=True)


def concordance(rt: Path | None = None) -> pd.DataFrame:
    rt = root(rt)
    c = pd.read_csv(rt / "round4/exposure/concordance_oews2022_naics4_to_qwi.csv", dtype=str)
    c = c[c.qwi_industry.notna()][["oews_naics", "qwi_industry", "qwi_ind_level"]]
    return c.rename(columns={"oews_naics": "unit", "qwi_industry": "industry", "qwi_ind_level": "ind_level"})


def load_extracts(rt: Path | None = None, release: str = "R2026Q4", states=None) -> pd.DataFrame:
    """Read the stream-filtered extracts (years 2005..2019 only; written by src.round4.qwi.ingest)."""
    rt = root(rt)
    d = rt / "data" / "raw" / f"qwi_{release}"
    frames = []
    for p in sorted(d.glob("*_n[34]_2005_2019.csv.gz")):
        if states is not None and p.name.split("_")[0] not in states:
            continue
        with gzip.open(p, "rt") as f:
            df = pd.read_csv(f, dtype={"geography": str, "ind_level": str, "industry": str, "agegrp": str})
        frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    if (df.year > 2019).any() or (df.year < 2005).any():
        raise RuntimeError("extract holds a year outside 2005..2019")
    return df.rename(columns={"geography": "state"})


def wide_quarter(q: pd.DataFrame, year: int, quarter: int = 1) -> pd.DataFrame:
    s = q[(q.year == year) & (q.quarter == quarter)]
    emp = s.pivot_table(index=["state", "ind_level", "industry"], columns="agegrp", values="Emp", aggfunc="first")
    flg = s.pivot_table(index=["state", "ind_level", "industry"], columns="agegrp", values="sEmp", aggfunc="first")
    out = pd.DataFrame(index=emp.index.union(flg.index))
    for a in ("A03", "A05", "A06"):
        out[f"e{a}"] = emp[a] if a in emp else np.nan
        out[f"f{a}"] = flg[a] if a in flg else np.nan
    return out


def cap_unit_weights(w: np.ndarray, unit: np.ndarray, cap: float = UNIT_CAP, max_iter: int = 1000) -> np.ndarray:
    """Rescale so no unit's share of total weight exceeds cap: capped units are set to exactly cap, the rest scaled
    up proportionally (water-filling; iterate until no unit exceeds)."""
    w = np.asarray(w, float).copy()
    codes, inv = np.unique(unit, return_inverse=True)
    if len(codes) * cap < 1:
        raise ValueError("cap infeasible: fewer than 1/cap units")
    capped = np.zeros(len(codes), bool)
    for _ in range(max_iter):
        tot = w.sum()
        sh = np.bincount(inv, weights=w, minlength=len(codes)) / tot
        over = (sh > cap + 1e-12) & ~capped
        if not over.any():
            return w / w.sum()
        capped |= over
        sh_c = np.bincount(inv, weights=w, minlength=len(codes))
        free = ~capped[inv]
        free_mass = w[free].sum()
        target_free = 1 - cap * capped.sum()
        w = np.where(capped[inv], cap * w / sh_c[inv], w * target_free / free_mass)
    raise RuntimeError("weight capping did not converge")


def build_window(q: pd.DataFrame, base_year: int, units: pd.DataFrame, conc: pd.DataFrame,
                 states_exclude=(), unit_cap: float = UNIT_CAP) -> tuple[pd.DataFrame, dict]:
    """Cells for base (base_year Q1) -> end (base_year+2 Q1). Returns (cells, counts). Cells that pass the base
    filter but lack end values carry end_ok False (dropped from Y statistics, counted)."""
    b = wide_quarter(q, base_year).reset_index()
    e = wide_quarter(q, base_year + 2).reset_index()
    b = b.merge(conc, on=["industry", "ind_level"], how="inner").merge(units, on="unit", how="inner")
    b = b[~b.state.isin(states_exclude)]
    n_all = len(b)
    prime = b.eA05 + b.eA06
    ok = ((b.eA03 >= EMP_A03_MIN) & (prime >= EMP_PRIME_MIN) & (b.fA03 == 1) & (b.fA05 == 1) & (b.fA06 == 1))
    b = b[ok.fillna(False)].copy()
    e = e.set_index(["state", "ind_level", "industry"])
    e = e.reindex(pd.MultiIndex.from_frame(b[["state", "ind_level", "industry"]]))
    for a in ("A03", "A05", "A06"):
        b[f"end_e{a}"] = e[f"e{a}"].to_numpy()
    b["end_ok"] = (b[["end_eA03", "end_eA05", "end_eA06"]] > 0).all(axis=1).to_numpy()
    b["log_a03"] = np.log(b.eA03)
    b["log_prime"] = np.log(b.eA05 + b.eA06)
    with np.errstate(divide="ignore", invalid="ignore"):
        b["Y"] = (np.log(b.end_eA03) - np.log(b.end_eA05 + b.end_eA06)) - (b.log_a03 - b.log_prime)
        b["P"] = (np.log(b.end_eA05) - np.log(b.end_eA06)) - (np.log(b.eA05) - np.log(b.eA06))
    b.loc[~b.end_ok, ["Y", "P"]] = np.nan
    b["D"] = b.Y - b.P
    w0 = b.eA03.to_numpy(float)
    w0 = np.minimum(w0, np.quantile(w0, WINSOR_Q))
    b["w"] = cap_unit_weights(w0, b.unit.to_numpy(), unit_cap)
    b["base_year"] = base_year
    b = b.reset_index(drop=True)
    counts = {"base_year": base_year, "cells_matched": int(n_all), "cells_pass_base_filter": int(len(b)),
              "cells_end_dropped": int((~b.end_ok).sum()), "states": int(b.state.nunique()),
              "units": int(b.unit.nunique())}
    return b, counts


def design_matrix(cells: pd.DataFrame, with_exposure: bool) -> tuple[np.ndarray, list[str]]:
    """Core baseline (state FE, sector FE, RTI, log wage, log base A03, log base A05+A06) [+ exposure first col]."""
    st = pd.get_dummies(cells.state, prefix="st", dtype=float)
    sec = pd.get_dummies(cells.sector, prefix="sec", dtype=float).iloc[:, 1:]       # drop one: state FE span const
    cont = cells[["rti", "log_wage", "log_a03", "log_prime"]].astype(float)
    parts = ([cells[["x_std"]].astype(float)] if with_exposure else []) + [st, sec, cont]
    X = pd.concat(parts, axis=1)
    return X.to_numpy(float), list(X.columns)
