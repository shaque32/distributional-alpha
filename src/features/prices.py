"""Price features, point in time (through src.asof.as_of at decision_ts).

- cpi_g12, core_g12, energy_g12: 12-month percent change of NSA CPI-U all items, all items less food and energy, and
  energy, in the latest published month.
- core_g12_published: core_g12 as BLS publishes it, one decimal, from the same two index levels in decimal arithmetic
  (src.regimes.core_cpi.published_pct_change; director decisions 7 and 9). The C and K rule reads it.
- q_CE (frozen card C2): q(t) = sum_k (w_k,Q1 - w_k,Q5) pi_k(t) over the mapped groups plus the residual, where w are
  expenditure shares of the lowest and highest income quintiles from the latest CE annual table published before t
  (share = item mean expenditure / total mean expenditure, same quintile and year; residual share = 1 - mapped shares)
  and pi_k the latest published 12-month change of the mapped CPI series. The mapping (groups, CE items, CPI series)
  comes from the frozen mapping file (src/features/ce_mapping.py).
- gap: equal-weight mean of the 12-month changes of the mapping's unweighted-gap components minus core (C2 baseline,
  entered times K).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.features.labor import pct_change_12m
from src.features.pit import PointInTime
from src.regimes.core_cpi import published_pct_change

CPI_ALL, CPI_CORE, CPI_ENERGY = "CPI_U_NSA_ALL", "CPI_U_NSA_CORE", "CPI_U_NSA_ENERGY"


def cpi_at(pit: PointInTime, ts: pd.Timestamp) -> dict:
    out = {}
    out["cpi_g12"], out["cpi_month"] = pct_change_12m(pit.series(CPI_ALL, ts))
    core = pit.series(CPI_CORE, ts)
    out["core_g12"], out["core_month"] = pct_change_12m(core)
    out["core_g12_published"] = published_g12(core, out["core_month"])
    out["energy_g12"], _ = pct_change_12m(pit.series(CPI_ENERGY, ts)) if pit.has(CPI_ENERGY) else (np.nan, None)
    return out


def published_g12(s: pd.Series, month: pd.Timestamp | None) -> float:
    """12-month change at `month` (the month pct_change_12m used) as BLS publishes it: one decimal, half up, in decimal
    arithmetic from the two published index levels. NaN where pct_change_12m gave no month."""
    if month is None:
        return np.nan
    return published_pct_change(s.loc[month], s.loc[month - pd.DateOffset(months=12)])


def ce_series_id(item: str, quintile: str) -> str:
    return f"CE_{item}_{quintile}"


def ce_shares_at(pit: PointInTime, ts: pd.Timestamp, mapping: dict) -> dict:
    """Shares of each mapped group and the residual for both quintiles from the latest CE year observable at ts."""
    lo, hi = mapping["quintiles"]["low"], mapping["quintiles"]["high"]
    total = mapping["total_item"]
    items = sorted({i for g in mapping["groups"].values() for i in g["ce_items"]} | {total})
    frames = {}
    for q in (lo, hi):
        for it in items:
            frames[(it, q)] = pit.series(ce_series_id(it, q), ts)
    df = pd.DataFrame(frames)
    df = df.dropna()
    if df.empty:
        return {"ce_year": pd.NaT}
    year = df.index.max()
    row = df.loc[year]
    out = {"ce_year": year}
    rules = set()
    for q in (lo, hi):
        tot = float(row[(total, q)])
        mapped = 0.0
        for g, spec in mapping["groups"].items():
            s = sum(float(row[(it, q)]) for it in spec["ce_items"]) / tot
            out[f"share_{g}_{q}"] = s
            mapped += s
        out[f"share_residual_{q}"] = 1.0 - mapped
        for it in items:
            rules.update(pit.rules(ce_series_id(it, q), ts, [year]))
    out["ce_rules"] = ",".join(sorted(r for r in rules if r))
    out["ce_documented"] = bool(rules) and rules <= {"release_calendar", "archived_first_print"}
    return out


def q_ce_at(pit: PointInTime, ts: pd.Timestamp, mapping: dict) -> dict:
    lo, hi = mapping["quintiles"]["low"], mapping["quintiles"]["high"]
    sh = ce_shares_at(pit, ts, mapping)
    out = {"q_CE": np.nan, "ce_year": sh.get("ce_year"), "ce_rules": sh.get("ce_rules"),
           "ce_documented": bool(sh.get("ce_documented", False))}
    if pd.isna(sh.get("ce_year")):
        return out
    total = 0.0
    groups = dict(mapping["groups"])
    groups["residual"] = {"cpi": mapping["residual"]["cpi"]}
    for g, spec in groups.items():
        pi, _ = pct_change_12m(pit.series(spec["cpi"], ts))
        dw = sh[f"share_{g}_{lo}"] - sh[f"share_{g}_{hi}"]
        out[f"dw_{g}"] = dw
        out[f"pi_{g}"] = pi
        total += dw * pi
    out["q_CE"] = float(total) if np.isfinite(total) else np.nan
    return out


def gap_at(pit: PointInTime, ts: pd.Timestamp, mapping: dict) -> float:
    g = mapping["unweighted_gap"]
    comps = [pct_change_12m(pit.series(s, ts))[0] for s in g["components"]]
    core = pct_change_12m(pit.series(g["minus"], ts))[0]
    return float(np.mean(comps) - core) if np.all(np.isfinite(comps + [core])) else np.nan
