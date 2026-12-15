"""BLS Consumer Expenditure Survey, annual tables by quintile of income before taxes (catalog BLS_CE_QUINTILE_SHARES).

Mean annual expenditure (dollars) of the lowest and highest income quintiles for the total and for the items that the
C2 mapping needs, from the CE LABSTAT database (prefix cx); shares are computed downstream (src/features/prices.py) as
item / total within quintile and year. Release dates come from the "cesan" archive (annual release); midyear and other
releases are skipped (release_skip_regex). Split unit: household (consumer unit) income quintile."""
from __future__ import annotations

import re

from src.ingestion.bls_labstat import LabstatIngestor

CATALOG_ID = "BLS_CE_QUINTILE_SHARES"


def _unanchor(rx: str) -> str:
    return re.sub(r"\$$", "", re.sub(r"^(\(\?i\))?\^", r"\1", rx))


class BlsCeQuintileIngestor(LabstatIngestor):
    def specs(self) -> dict[str, list[dict]]:
        q = self.s["quintile_series"]
        out = {}
        for item, irx in q["items"].items():
            for qn, qrx in q["quintiles"].items():
                out[f"CE_{item}_{qn}"] = [
                    {"fields": {"item_text": irx, "demographics_text": q["demographics"],
                                "characteristics_text": qrx, "process_text": q["process"]}},
                    {"fields": {"series_title": _unanchor(irx)},
                     "title_all": [_unanchor(qrx), q["demographics"]]},
                ]
        return out


def ingestor(**kw) -> BlsCeQuintileIngestor:
    return BlsCeQuintileIngestor(CATALOG_ID, **kw)
