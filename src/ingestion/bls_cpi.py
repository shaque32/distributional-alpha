"""BLS CPI-U (catalog BLS_CPI): NSA all items, core, energy and the C2 item groups (food at home, household energy,
motor fuel, rent of primary residence, all items less food, shelter and energy). Monthly; release calendar from the
"cpi" news-release archive. CPI NSA indexes are not routinely revised; snapshot vintages record any change we see.
Series are resolved at run time from cu.series / cu.item / cu.area (see sources.yaml), never hard-coded."""
from __future__ import annotations

from src.ingestion.bls_labstat import LabstatIngestor

CATALOG_ID = "BLS_CPI"


class BlsCpiIngestor(LabstatIngestor):
    pass


def ingestor(**kw) -> BlsCpiIngestor:
    return BlsCpiIngestor(CATALOG_ID, **kw)
