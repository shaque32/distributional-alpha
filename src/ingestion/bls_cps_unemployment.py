"""BLS CPS unemployment rate, seasonally adjusted (catalog BLS_CPS_UNEMPLOYMENT). Monthly; release calendar from the
"empsit" archive. Seasonally adjusted CPS rates are revised when seasonal factors are re-estimated; the store holds
the current vintage with reconstructed availability (recorded per row)."""
from __future__ import annotations

from src.ingestion.bls_labstat import LabstatIngestor

CATALOG_ID = "BLS_CPS_UNEMPLOYMENT"


class BlsCpsUnemploymentIngestor(LabstatIngestor):
    pass


def ingestor(**kw) -> BlsCpsUnemploymentIngestor:
    return BlsCpsUnemploymentIngestor(CATALOG_ID, **kw)
