"""Loaders and the as-of guard (PROTOCOL.md sections 1-3).

BLINDING: the sealed outcome file is read only inside VintageStore. Values are
never printed or logged. Forecast-side code gets series only through
VintageStore.series(vintage_id, origin_year), which refuses any vintage whose
as-of date is after the origin (December 31 of the origin year) and any vintage
or origin on or after the seal date. The scorer (score.py) alone may call
VintageStore.scorer_series.
"""
from __future__ import annotations

import hashlib
import math
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]  # top_income_nowcast/
SEAL = date(2019, 3, 29)
MTS_SEAL_YEAR = 2019

SEALED_FILE = ROOT / "sealed" / "topshares_vintages.csv"
VINTAGE_DATES = ROOT / "data" / "vintage_dates.csv"
MTS_FILE = ROOT / "data" / "mts_receipts.csv"


class SealError(Exception):
    """Access to material on or after the seal date."""


class AsofError(Exception):
    """Access to material that was not public at the origin."""


def origin_date(year: int) -> date:
    return date(int(year), 12, 31)


def _to_date(x):
    if x is None:
        return None
    if isinstance(x, float) and math.isnan(x):
        return None
    if isinstance(x, pd.Timestamp):
        return x.date()
    if isinstance(x, date):
        return x
    s = str(x).strip()
    if s == "" or s.lower() == "nan":
        return None
    return date.fromisoformat(s)


def _parse_years(x) -> frozenset:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return frozenset()
    s = str(x).strip()
    if not s:
        return frozenset()
    return frozenset(int(p) for p in s.replace(",", ";").split(";") if p.strip())


def load_vintage_meta(path=VINTAGE_DATES) -> pd.DataFrame:
    """One row per vintage with asof = max(known_public_date, note_date if present)."""
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    rows = []
    for r in raw.to_dict("records"):
        known = _to_date(r["known_public_date"])
        note = _to_date(r.get("note_date"))
        if known is None:
            raise ValueError(f"vintage {r['vintage_id']} has no known_public_date")
        asof = max(known, note) if note is not None else known
        rows.append(
            dict(
                vintage_id=r["vintage_id"],
                known=known,
                note=note,
                save=_to_date(r.get("internal_save_date")),
                tier_a=str(r["tier_a"]).strip().lower() == "yes",
                earlier=_parse_years(r.get("earlier_release_evidence_years")),
                admitted=str(r["admitted_primary"]).strip().lower() == "yes",
                asof=asof,
            )
        )
    return pd.DataFrame(rows)


def load_mts(path=MTS_FILE) -> pd.DataFrame:
    """MTS rows, unresolved release status excluded. Refuses years >= 2019."""
    raw = pd.read_csv(path)
    raw = raw[raw["release_date_status"].astype(str).str.strip().str.lower() != "unresolved"]
    return mts_frame(raw)


def mts_frame(raw: pd.DataFrame) -> pd.DataFrame:
    """Normalise an MTS frame (also used for synthetic fixtures)."""
    if (raw["year"] >= MTS_SEAL_YEAR).any():
        raise SealError("MTS rows for year >= 2019 are sealed")
    out = pd.DataFrame(
        dict(
            year=raw["year"].astype(int).values,
            month=raw["month"].astype(int).values,
            W=pd.to_numeric(raw["withheld_gross_musd"], errors="coerce").values,
            O=pd.to_numeric(raw["other_gross_musd"], errors="coerce").values,
            release_date=[
                _to_date(x) for x in (raw["release_date"] if "release_date" in raw else [None] * len(raw))
            ],
        )
    )
    return out.reset_index(drop=True)


def mts_asof(mts: pd.DataFrame, origin_year: int) -> pd.DataFrame:
    """MTS rows usable at the origin: year <= origin_year, public by Dec 31 of their year."""
    if origin_year >= MTS_SEAL_YEAR:
        raise SealError("origin year >= 2019 is sealed")
    if (mts["year"] >= MTS_SEAL_YEAR).any():
        raise SealError("MTS rows for year >= 2019 are sealed")
    m = mts[mts["year"] <= origin_year]
    ok = [(d is None) or (d <= date(int(y), 12, 31)) for d, y in zip(m["release_date"], m["year"])]
    return m[np.array(ok, dtype=bool)]


class VintageStore:
    """Holds vintage outcome series privately. Access only through guarded methods."""

    def __init__(self, meta: pd.DataFrame, raw: pd.DataFrame):
        self.meta = meta.reset_index(drop=True)
        self._m = {r["vintage_id"]: r for r in self.meta.to_dict("records")}
        unknown = set(raw["vintage_id"]) - set(self._m)
        if unknown:
            raise ValueError("sealed file holds vintages absent from vintage_dates.csv")
        self._y: dict[str, pd.Series] = {}
        for vid, g in raw.groupby("vintage_id", sort=False):
            if self._m[vid]["asof"] >= SEAL:
                continue  # never held in memory; any access is refused
            inc = pd.to_numeric(g["top1_incl_cg"], errors="coerce")
            exc = pd.to_numeric(g["top1_excl_cg"], errors="coerce")
            ok = inc.notna() & exc.notna()
            s = pd.Series((inc - exc)[ok].values, index=g["year"][ok].astype(int).values).sort_index()
            if s.index.duplicated().any():
                raise ValueError(f"duplicate years in vintage {vid}")
            self._y[vid] = s

    # ---- metadata (no values) ----
    def vintage_ids(self):
        return list(self._m)

    def info(self, vid):
        return self._m[vid]

    def asof(self, vid) -> date:
        return self._m[vid]["asof"]

    def is_admitted(self, vid) -> bool:
        return bool(self._m[vid]["admitted"])

    # ---- guard ----
    def _guard(self, vid: str, origin_year: int):
        if vid not in self._m:
            raise KeyError(vid)
        a = self._m[vid]["asof"]
        if a >= SEAL:
            raise SealError(f"vintage {vid}: as-of {a} is on or after the seal date")
        od = origin_date(origin_year)
        if od >= SEAL:
            raise SealError(f"origin {od} is on or after the seal date")
        if a > od:
            raise AsofError(f"vintage {vid}: as-of {a} is after origin {od}")

    def _maxyear(self, vid) -> int:
        s = self._y.get(vid)
        return int(s.index.max()) if s is not None and len(s) else -1

    def usable_ids(self, origin_year: int, include_paper: bool = False):
        """Vintage ids with asof <= origin, ordered latest asof first (tie: latest max year)."""
        od = origin_date(origin_year)
        if od >= SEAL:
            raise SealError(f"origin {od} is on or after the seal date")
        ids = [
            v
            for v, m in self._m.items()
            if m["asof"] <= od and m["asof"] < SEAL and (include_paper or m["admitted"])
        ]
        ids.sort(key=lambda v: (self._m[v]["asof"], self._maxyear(v)), reverse=True)
        return ids

    def series(self, vid: str, origin_year: int) -> pd.Series:
        """Y (incl - excl) by year, only years with both series. Guarded by the origin."""
        self._guard(vid, origin_year)
        return self._y.get(vid, pd.Series(dtype=float)).copy()

    # ---- structure-only index (no values leave) ----
    def release_index(self) -> pd.DataFrame:
        """(vintage_id, year) pairs where both series exist, for vintages before the seal.
        Contains no outcome values. Used for first-release identification only."""
        rows = [(v, int(y)) for v, s in self._y.items() for y in s.index]
        return pd.DataFrame(rows, columns=["vintage_id", "year"])

    # ---- scorer only ----
    def scorer_series(self, vid: str) -> pd.Series:
        """Unguarded by origin (seal still enforced). Callable only from score.py."""
        caller = Path(sys._getframe(1).f_code.co_filename).name
        if caller != "score.py":
            raise PermissionError("scorer_series is reserved for score.py")
        if vid not in self._m:
            raise KeyError(vid)
        if self._m[vid]["asof"] >= SEAL:
            raise SealError(f"vintage {vid} is sealed")
        return self._y.get(vid, pd.Series(dtype=float)).copy()

    def truncated(self, origin_year: int) -> "VintageStore":
        """Copy holding only vintages with asof <= origin (deletion test)."""
        od = origin_date(origin_year)
        keep = [v for v, m in self._m.items() if m["asof"] <= od]
        meta = self.meta[self.meta["vintage_id"].isin(keep)]
        rows = []
        for v in keep:
            s = self._y.get(v)
            if s is None:
                continue
            rows.append(
                pd.DataFrame(
                    dict(vintage_id=v, year=s.index.values, top1_incl_cg=s.values, top1_excl_cg=0.0)
                )
            )
        raw = pd.concat(rows) if rows else pd.DataFrame(columns=["vintage_id", "year", "top1_incl_cg", "top1_excl_cg"])
        return VintageStore(meta, raw)


def load_store(sealed=SEALED_FILE, meta_path=VINTAGE_DATES) -> VintageStore:
    meta = load_vintage_meta(meta_path)
    raw = pd.read_csv(sealed, usecols=["vintage_id", "year", "top1_incl_cg", "top1_excl_cg"])
    return VintageStore(meta, raw)


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
