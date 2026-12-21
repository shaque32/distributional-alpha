"""Dated as-of joins of the wage measures (G, W = ln P50, D = ln(P50/P10)) to events.

Rule (frozen): an event uses the LATEST annual May vintage whose release datetime (release_date 10:00 ET) is
STRICTLY earlier than the event's usable time (wage inputs locked just before the announcement). Four-digit NAICS
industry groups only (code dddd with a nonzero fourth digit, stored as dddd00); 3-digit series (e.g. 452000) and
OES aggregates are never matched. The event is wage-eligible only if that vintage's row has a recommended G.
"""
from __future__ import annotations

import bisect
import datetime as dt
import math
import re

from .cal import NY

FOUR_DIGIT = re.compile(r"^\d{3}[1-9]$")


def norm_industry(code: str) -> str | None:
    """'6231' or '623100' -> '623100'; anything that is not a true 4-digit group -> None."""
    c = str(code).strip()
    if re.fullmatch(r"\d{6}", c):
        if not c.endswith("00"):
            return None
        c = c[:4]
    if not FOUR_DIGIT.match(c):
        return None
    return c + "00"


class WageIndex:
    def __init__(self, wage_rows):
        self.release = {}          # vintage -> aware datetime of release
        self.rows = {}             # (vintage, industry) -> row
        for r in wage_rows:
            v = r["vintage"]
            hh, mm = (int(x) for x in r["release_time_et"].split(":"))
            rel = dt.datetime.combine(dt.date.fromisoformat(r["release_date"]), dt.time(hh, mm), NY)
            if v in self.release and self.release[v] != rel:
                raise ValueError(f"inconsistent release time for {v}")
            self.release[v] = rel
            self.rows[(v, r["industry"])] = r
        self.order = sorted(self.release, key=self.release.get)
        self.times = [self.release[v] for v in self.order]

    def locked_vintage(self, usable: dt.datetime) -> str | None:
        if usable.tzinfo is None:
            raise ValueError("usable time must be timezone-aware")
        i = bisect.bisect_left(self.times, usable) - 1   # latest release strictly before usable
        return self.order[i] if i >= 0 else None

    def join(self, industry: str, usable: dt.datetime) -> dict:
        ind = norm_industry(industry)
        if ind is None:
            return {"status": "not_four_digit_industry"}
        v = self.locked_vintage(usable)
        if v is None:
            return {"status": "no_prior_release"}
        r = self.rows.get((v, ind))
        if r is None:
            return {"status": "industry_not_in_vintage", "vintage": v}
        out = {"vintage": v, "industry": ind, "release_et": self.release[v].isoformat(),
               "W": float(r["W"]), "D": float(r["D"])}
        g = r.get("G", "")
        if str(r.get("eligible", "")).lower() != "true" or g in ("", None) or math.isnan(float(g)):
            out["status"] = "no_recommended_G"
            return out
        out["G"] = float(g)
        out["status"] = "ok"
        return out
