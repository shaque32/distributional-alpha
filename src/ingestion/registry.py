"""One ingestor per cleared source. Keys are catalog series_ids."""
from __future__ import annotations

from src.ingestion import bls_round2, round2_misc
from src.ingestion import (bls_ce_quintiles, bls_ces_payrolls, bls_cpi, bls_cps_earnings, bls_cps_unemployment,
                           frb_gsw, frb_h15)

INGESTORS = {
    "FRB_GSW_NOMINAL_CURVE": frb_gsw.ingestor,
    "FRB_H15": frb_h15.ingestor,
    "BLS_CPI": bls_cpi.ingestor,
    "BLS_CPS_WEEKLY_EARNINGS_DECILES": bls_cps_earnings.ingestor,
    "BLS_CES_PAYROLLS": bls_ces_payrolls.ingestor,
    "BLS_CPS_UNEMPLOYMENT": bls_cps_unemployment.ingestor,
    "BLS_CE_QUINTILE_SHARES": bls_ce_quintiles.ingestor,
    "BLS_CES_INDUSTRY_R2": bls_round2.ces_industry,
    "BLS_CPI_R2": bls_round2.cpi,
    "BLS_CPS_UNEMPLOYMENT_R2": bls_round2.unemployment,
    "CENSUS_HVS_RENTAL_VACANCY": round2_misc.hvs_ingestor,
}


def get(source: str, **kw):
    if source not in INGESTORS:
        raise KeyError(f"no ingestor for {source}; known: {sorted(INGESTORS)}")
    return INGESTORS[source](**kw)


def rebuild_store(sources, root=None, store_file=None) -> dict:
    """Rebuild the store rows of `sources` from stored raw files only (no network). Returns {source: n_rows}."""
    from src.ingestion import common as C
    kw = {"root": root or C.ROOT}
    out = {}
    for s in sources:
        out[s] = int(len(get(s, **kw).rebuild(store_file)))
    return out
