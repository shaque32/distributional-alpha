"""Synthetic fixtures only. No test touches the sealed file or the real data."""
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # .../code

from nowcast.asof import VintageStore, mts_frame  # noqa: E402


def make_world(seed=0, x_drives=True, first_year=1985, last_year=2018, vint_start=1996, noise=0.3, kx=3.0):
    """Synthetic MTS, vintages and true Y.

    Y(y) = 1 + 0.3*G_std... plus kx*X_std when x_drives, else pure AR noise.
    Vintage for data year v is released (as-of) on v+2-06-30 and holds years <= v with
    small revision noise. One paper vintage (admitted=False) with an offset is added early.
    Returns dict(meta, raw, mts, truth, store).
    """
    rng = np.random.default_rng(seed)
    years = list(range(first_year - 1, last_year + 1))
    G = dict(zip(years, rng.normal(3, 2, len(years))))
    Xv = dict(zip(years, rng.normal(0, 4, len(years))))
    W, O = {years[0]: 1000.0}, {years[0]: 500.0}
    for y in years[1:]:
        W[y] = W[y - 1] * np.exp(G[y] / 100)
        O[y] = O[y - 1] * np.exp((G[y] + Xv[y]) / 100)
    mts_rows = []
    for y in years:
        for mo in (6, 9):
            mts_rows.append(
                dict(year=y, month=mo, withheld_gross_musd=W[y] / 2, other_gross_musd=O[y] / 2,
                     release_date=f"{y}-{mo + 1:02d}-20", release_date_status="inferred")
            )
    mts = mts_frame(pd.DataFrame(mts_rows))
    # truth: depends on X of the same year when x_drives
    truth = {}
    prev = 2.0
    for y in range(first_year - 10, last_year + 1):
        gx = Xv.get(y, rng.normal(0, 4))
        gg = G.get(y, rng.normal(3, 2))
        base = 0.4 * prev + 0.1 * (gg - 3) + (kx / 4.0) * gx * (1 if x_drives else 0)
        truth[y] = base + rng.normal(0, noise)
        prev = truth[y]
    meta_rows, raw_rows = [], []
    for v in range(vint_start, last_year + 1):
        vid = f"V{v}"
        asof = date(v + 2, 6, 30)
        meta_rows.append(dict(vintage_id=vid, known_public_date=asof.isoformat(), note_date="",
                              internal_save_date="", tier_a="yes", earlier_release_evidence_years="",
                              admitted_primary="yes"))
        for y in range(first_year - 10, v + 1):
            excl = 10.0 + rng.normal(0, 0.1)
            yy = truth[y] + rng.normal(0, 0.05)
            raw_rows.append(dict(vintage_id=vid, year=y, top1_incl_cg=excl + yy, top1_excl_cg=excl))
    meta_rows.append(dict(vintage_id="PAPER1", known_public_date="1995-01-31", note_date="",
                          internal_save_date="", tier_a="no", earlier_release_evidence_years="",
                          admitted_primary="no"))
    for y in range(first_year - 10, 1993):
        raw_rows.append(dict(vintage_id="PAPER1", year=y, top1_incl_cg=10.0 + truth[y] + 5.0, top1_excl_cg=10.0))
    meta_raw = pd.DataFrame(meta_rows)
    from nowcast.asof import load_vintage_meta
    tmp = Path(__file__).parent / "_tmp_meta.csv"
    meta_raw.to_csv(tmp, index=False)
    try:
        meta = load_vintage_meta(tmp)
    finally:
        tmp.unlink()
    raw = pd.DataFrame(raw_rows)
    store = VintageStore(meta, raw)
    return dict(meta=meta, raw=raw, mts=mts, truth=truth, store=store, G=G, X=Xv)


@pytest.fixture
def world():
    return make_world(seed=1, x_drives=True)


@pytest.fixture
def world_null():
    return make_world(seed=2, x_drives=False)
