"""Pure functions for exposure construction (no I/O). Known-answer tests: tests/round4/test_exposure.py.

Ecological rule: every industry number built here is an industry characteristic (an employment-weighted average of
occupation scores over the occupations an industry employs). It is never a worker, firm or household signal.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd


# ---------------------------------------------------------------- SOC 2010 -> 2018
def crosswalk_weights(xw: pd.DataFrame) -> pd.DataFrame:
    """Registered split rule. Input columns soc2010, soc2018 (one row per official crosswalk pair, duplicates
    dropped). The BLS crosswalk carries no weights, so each 2010 code splits equally over its k distinct 2018
    targets: w = 1/k. Weights sum to 1 within each 2010 code."""
    x = xw[["soc2010", "soc2018"]].drop_duplicates().copy()
    k = x.groupby("soc2010")["soc2018"].transform("nunique")
    x["w"] = 1.0 / k
    x["k_targets"] = k
    x["n_sources"] = x.groupby("soc2018")["soc2010"].transform("nunique")
    x["relation"] = np.select([(x.k_targets == 1) & (x.n_sources == 1), (x.k_targets > 1) & (x.n_sources == 1),
                               (x.k_targets == 1) & (x.n_sources > 1)], ["1:1", "split", "merge"], "split+merge")
    return x.reset_index(drop=True)


def score_2018(scores2010: pd.Series, weights: pd.DataFrame) -> pd.DataFrame:
    """2018 score = sum_j w_j s_j / sum_j w_j over scored 2010 sources j of the 2018 code (w from crosswalk_weights).
    A split gives each target the source score; a merge averages the sources with their split weights."""
    x = weights.merge(scores2010.rename("s").rename_axis("soc2010").reset_index(), on="soc2010", how="inner")
    x["ws"] = x["w"] * x["s"]
    g = x.groupby("soc2018").agg(ws=("ws", "sum"), w=("w", "sum"), n_scored_sources=("soc2010", "nunique"))
    g["score"] = g["ws"] / g["w"]
    return g[["score", "n_scored_sources"]].reset_index()


def oews_code_map(oews_codes, soc2018_codes) -> pd.DataFrame:
    """Map OEWS May 2022 detailed occupation codes to SOC 2018 detailed codes.
    exact: the OEWS code is a SOC 2018 code in the crosswalk.
    oews_aggregate: the OEWS code is absent from the crosswalk's 2018 column (an OEWS-specific combination); it maps
    to the crosswalk 2018 codes that share its first six characters (same SOC broad group) and are NOT themselves
    published as OEWS detailed codes, i.e. the codes the OEWS aggregate absorbed. Each absorbed code has weight
    1/n (equal split)."""
    oews = sorted(set(oews_codes))
    soc = sorted(set(soc2018_codes))
    oset, sset = set(oews), set(soc)
    rows = []
    for c in oews:
        if c in sset:
            rows.append((c, c, 1.0, "exact"))
            continue
        kids = [s for s in soc if s[:6] == c[:6] and s not in oset]
        for s in kids:
            rows.append((c, s, 1.0 / len(kids), "oews_aggregate"))
        if not kids:
            rows.append((c, None, np.nan, "no_crosswalk_code"))
    return pd.DataFrame(rows, columns=["oews_occ", "soc2018", "w", "map_type"])


def occ_values(code_map: pd.DataFrame, val2018: pd.Series) -> pd.Series:
    """Value per OEWS code = weighted mean over mapped SOC 2018 codes that have a value (weights renormalised)."""
    m = code_map.dropna(subset=["soc2018"]).merge(val2018.rename("v").rename_axis("soc2018").reset_index(),
                                                  on="soc2018", how="inner")
    m["wv"] = m["w"] * m["v"]
    g = m.groupby("oews_occ").agg(wv=("wv", "sum"), w=("w", "sum"))
    return (g["wv"] / g["w"]).rename("v")


# ---------------------------------------------------------------- aggregation
def to_num(s: pd.Series) -> pd.Series:
    """OEWS numeric field: '**', '*', '#' and blanks become NaN."""
    return pd.to_numeric(s.astype(str).str.replace(",", ""), errors="coerce")


def weighted_mean_by(df: pd.DataFrame, key: str, val: str, w: str) -> pd.DataFrame:
    """Employment-weighted mean of `val` within `key`, over rows with both val and w present.
    Returns key, mean, w_matched."""
    d = df.dropna(subset=[val, w])
    d = d.assign(_wv=d[val] * d[w])
    g = d.groupby(key).agg(_wv=("_wv", "sum"), w_matched=(w, "sum"))
    g["mean"] = g["_wv"] / g["w_matched"]
    return g[["mean", "w_matched"]].reset_index()


def variance_kept(df: pd.DataFrame, key: str, val: str, w: str) -> dict:
    """Between-unit share of the employment-weighted occupation-level variance of `val`:
    total = sum_io e_io (s_o - sbar)^2 / sum e; between = sum_i E_i (sbar_i - sbar)^2 / sum E."""
    d = df.dropna(subset=[val, w])
    d = d[d[w] > 0]
    W = d[w].sum()
    sbar = (d[w] * d[val]).sum() / W
    total = (d[w] * (d[val] - sbar) ** 2).sum() / W
    g = d.assign(_wv=d[w] * d[val]).groupby(key).agg(_wv=("_wv", "sum"), E=(w, "sum"))
    g["m"] = g["_wv"] / g["E"]
    between = (g["E"] * (g["m"] - sbar) ** 2).sum() / W
    return {"total_variance": float(total), "between_variance": float(between),
            "within_variance": float(total - between), "variance_kept": float(between / total),
            "n_units": int(len(g)), "employment": float(W)}


def weighted_quantile_bins(x: pd.Series, w: pd.Series, n: int = 10) -> pd.Series:
    """Assign bins 1..n so that each bin holds about 1/n of total weight, ordering by x (ties by x keep together
    only if they straddle no cut). Bin of an item = ceil(n * (cumulative weight up to its midpoint) / W)."""
    o = np.argsort(x.to_numpy(), kind="mergesort")
    xs, ws = x.to_numpy()[o], w.to_numpy()[o]
    cw = np.cumsum(ws) - ws / 2.0
    b = np.minimum(n, np.floor(n * cw / ws.sum()).astype(int) + 1)
    out = np.empty(len(x), dtype=int)
    out[o] = b
    return pd.Series(out, index=x.index)


def wcorr(x, y, w=None) -> float:
    x, y = np.asarray(x, float), np.asarray(y, float)
    w = np.ones_like(x) if w is None else np.asarray(w, float)
    ok = np.isfinite(x) & np.isfinite(y) & np.isfinite(w)
    x, y, w = x[ok], y[ok], w[ok]
    mx, my = np.average(x, weights=w), np.average(y, weights=w)
    cov = np.average((x - mx) * (y - my), weights=w)
    return float(cov / np.sqrt(np.average((x - mx) ** 2, weights=w) * np.average((y - my) ** 2, weights=w)))


def wzscore(x: pd.Series, w: pd.Series) -> pd.Series:
    ok = x.notna() & w.notna()
    m = np.average(x[ok], weights=w[ok])
    sd = np.sqrt(np.average((x[ok] - m) ** 2, weights=w[ok]))
    return (x - m) / sd


# ---------------------------------------------------------------- NAICS
SECTOR_OF = {"31": "31-33", "32": "31-33", "33": "31-33", "44": "44-45", "45": "44-45", "48": "48-49", "49": "48-49"}


def sector_of(naics6: str) -> str:
    return SECTOR_OF.get(naics6[:2], naics6[:2])


def oews_to_qwi(naics6: str, title: str) -> tuple[str, list[str]]:
    """Map an OEWS May 2022 industry code (6 characters) to QWI industry code(s).
    'dddd00' -> NAICS 4-digit dddd; 'ddd000' -> NAICS 3-digit ddd (OEWS publishes the 3-digit unit in its 4-digit
    file); 'ddd0A#' -> the 4-digit codes listed in the OEWS title '(dddd, dddd, and dddd only)'; '9991..9993' OES
    government designations (ownership-based, not NAICS) -> unmatched."""
    if naics6.startswith("999"):
        return "oes_government_designation", []
    if re.fullmatch(r"\d{3}0A\d", naics6):
        codes = re.findall(r"\b(\d{4})\b", title.split("(")[-1])
        return "oews_aggregate_to_4digit_set", codes
    if re.fullmatch(r"\d{3}000", naics6):
        return "oews_3digit_to_3digit", [naics6[:3]]
    if re.fullmatch(r"\d{4}00", naics6):
        return "4digit", [naics6[:4]]
    return "unrecognised", []
