"""BLS CES total nonfarm payrolls, seasonally adjusted (catalog BLS_CES_PAYROLLS). Monthly; release calendar from the
"empsit" archive. CES estimates are revised (two monthly revisions and annual benchmarks); without native vintages
(ALFRED is not cleared) the store holds the current vintage with reconstructed availability, so the payroll baseline
term carries revision information that was not available at the decision date. This is recorded per row
(vintage_mode, available_at_rule) and reported by src.run as a limitation of the baseline, not of the predictor."""
from __future__ import annotations

from src.ingestion.bls_labstat import LabstatIngestor

CATALOG_ID = "BLS_CES_PAYROLLS"


class BlsCesPayrollsIngestor(LabstatIngestor):
    pass


def ingestor(**kw) -> BlsCesPayrollsIngestor:
    return BlsCesPayrollsIngestor(CATALOG_ID, **kw)
