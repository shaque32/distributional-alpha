"""C2 mapping from CE expenditure items to CPI groups (frozen card H-fiscal_inflation-02).

The confirmatory run reads hypotheses/frozen/H-fiscal_inflation-02.mapping.yaml and refuses to run without it (the
card freezes the mapping before any target data load; each alternative mapping is a counted trial). Exploratory
configs may carry their mapping inline under `mapping:`. Structure (validated here):

  mapping_version: <text>
  quintiles: {low: Q1, high: Q5}                 # CE quintile codes used by the CE ingestor
  total_item: TOTAL                              # CE item whose mean is the share denominator
  groups:                                        # k in the frozen list (residual is implicit)
    <group>: {ce_items: [<CE item>, ...], cpi: <store CPI series id>}
  residual: {cpi: <store CPI series id>}         # share = 1 - sum of group shares
  unweighted_gap: {components: [<CPI ids>], minus: <CPI id>}   # C2 baseline (times K)
  energy_baseline: <CPI id>                      # 12-month energy CPI change (C2 baseline)
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import yaml

REQUIRED = ("quintiles", "total_item", "groups", "residual", "unweighted_gap", "energy_baseline")


class MappingError(ValueError):
    pass


def validate(m: dict) -> dict:
    missing = [k for k in REQUIRED if k not in m]
    if missing:
        raise MappingError(f"mapping is missing {missing}")
    if set(m["quintiles"]) != {"low", "high"}:
        raise MappingError("quintiles must have exactly low and high")
    if not m["groups"]:
        raise MappingError("mapping has no groups")
    for g, spec in m["groups"].items():
        if g == "residual":
            raise MappingError("'residual' is implicit and may not be a group")
        if not spec.get("ce_items") or not spec.get("cpi"):
            raise MappingError(f"group {g} needs ce_items and cpi")
    if not m["residual"].get("cpi"):
        raise MappingError("residual needs cpi")
    if not m["unweighted_gap"].get("components") or not m["unweighted_gap"].get("minus"):
        raise MappingError("unweighted_gap needs components and minus")
    return m


def load(path: Path) -> tuple[dict, str]:
    """Return (mapping, sha256 of the file)."""
    b = Path(path).read_bytes()
    m = yaml.safe_load(b)
    if isinstance(m, dict) and "mapping" in m and "groups" not in m:
        m = m["mapping"]
    return validate(m), hashlib.sha256(b).hexdigest()


def cpi_series(m: dict) -> list[str]:
    s = {spec["cpi"] for spec in m["groups"].values()} | {m["residual"]["cpi"], m["unweighted_gap"]["minus"],
                                                         m["energy_baseline"]}
    s |= set(m["unweighted_gap"]["components"])
    return sorted(s)
