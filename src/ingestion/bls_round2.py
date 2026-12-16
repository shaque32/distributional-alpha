"""Round 2 BLS sources (spec v4 Wave R2): CES industry hours and earnings, CPI aggregates and the unemployment rate
with longer histories. Same LABSTAT flat-file ingestor as Round 1, separate catalog ids (sources.yaml)."""
from __future__ import annotations

from src.ingestion.bls_labstat import LabstatIngestor


def ces_industry(**kw):
    return LabstatIngestor("BLS_CES_INDUSTRY_R2", **kw)


def cpi(**kw):
    return LabstatIngestor("BLS_CPI_R2", **kw)


def unemployment(**kw):
    return LabstatIngestor("BLS_CPS_UNEMPLOYMENT_R2", **kw)
