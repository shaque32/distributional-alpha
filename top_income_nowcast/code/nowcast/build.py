"""Feature rows, training sets, first-release identification and the coverage table.

No outcome values are written by this module.
"""
from __future__ import annotations

import math
from datetime import date

import numpy as np
import pandas as pd

from .asof import (
    ROOT,
    SEAL,
    MTS_SEAL_YEAR,
    VintageStore,
    load_mts,
    load_store,
    mts_asof,
    origin_date,
)

CAND_FIRST, CAND_LAST = 1985, 2018
MIN_TRAIN = 5


# ---------------------------------------------------------------- MTS features
def _wo(m: pd.DataFrame, year: int):
    """(W, O) for June+Sept of `year`; NaN unless both months are present and positive."""
    r = m[m["year"] == year]
    out = []
    for col in ("W", "O"):
        vals = {int(mo): v for mo, v in zip(r["month"], r[col])}
        a, b = vals.get(6, np.nan), vals.get(9, np.nan)
        if not (np.isfinite(a) and np.isfinite(b) and a > 0 and b > 0):
            out.append(np.nan)
        else:
            out.append(float(a) + float(b))
    return out[0], out[1]


def mts_features(mts: pd.DataFrame, t: int):
    """(G(t), X(t)) using only MTS rows public by the origin t. NaN if missing."""
    m = mts_asof(mts, t)
    w1, o1 = _wo(m, t)
    w0, o0 = _wo(m, t - 1)
    if not (np.isfinite(w1) and np.isfinite(w0)):
        return np.nan, np.nan
    g = 100.0 * math.log(w1 / w0)
    if not (np.isfinite(o1) and np.isfinite(o0)):
        return g, np.nan
    x = 100.0 * math.log(o1 / o0) - g
    return g, x


# ------------------------------------------------------------------- L and Y
def lagged_value(store: VintageStore, s: int, include_paper: bool = False):
    """L(s): Y of the latest year <= s-1 in the latest-asof vintage usable at s.
    Returns (L, L_year, L_vintage); (nan, None, None) if none."""
    ids = store.usable_ids(s, include_paper=include_paper)
    if not ids:
        return np.nan, None, None
    v = ids[0]
    ser = store.series(v, s)
    ser = ser[ser.index <= s - 1]
    if len(ser) == 0:
        return np.nan, None, v
    y = int(ser.index.max())
    return float(ser.loc[y]), y, v


def public_outcome(store: VintageStore, s: int, t: int):
    """Y(s) from the latest admitted vintage with asof <= Dec 31 of t that contains s.
    Returns (Y, vintage) or (nan, None)."""
    for v in store.usable_ids(t, include_paper=False):
        ser = store.series(v, t)
        if s in ser.index:
            return float(ser.loc[s]), v
    return np.nan, None


def feature_row(store, mts, s: int, include_paper: bool = False) -> dict:
    L, Ly, Lv = lagged_value(store, s, include_paper)
    G, X = mts_features(mts, s)
    return dict(year=s, L=L, L_year=Ly, L_vintage=Lv, G=G, X=X)


def row_complete(r: dict) -> bool:
    return all(np.isfinite(r[k]) for k in ("L", "G", "X"))


def training_rows(store, mts, t: int, include_paper: bool = False) -> list[dict]:
    """Complete feature rows s < t with a public outcome at t. Outcome always from admitted vintages."""
    rows = []
    for s in range(1980, t):
        fr = feature_row(store, mts, s, include_paper)
        if not row_complete(fr):
            continue
        y, v = public_outcome(store, s, t)
        if not np.isfinite(y):
            continue
        fr = dict(fr)
        fr["y"] = y
        fr["y_vintage"] = v
        rows.append(fr)
    return rows


# ------------------------------------------------------------ first release
def first_release(store: VintageStore, index: pd.DataFrame, t: int) -> dict:
    """rel(t): earliest admitted vintage (by asof; tie by note_date) with both series for t."""
    vids = index.loc[index["year"] == t, "vintage_id"].tolist()
    vids = [v for v in vids if store.is_admitted(v)]
    if not vids:
        return dict(rel_vintage=None, rel_date=None, tier="none", tier_a_vintage=False, evidence=False)
    vids.sort(key=lambda v: (store.asof(v), store.info(v)["note"] or date.max))
    v = vids[0]
    m = store.info(v)
    tier_a_v = bool(m["tier_a"])
    rel_date = (m["note"] if m["note"] is not None else m["asof"]) if tier_a_v else m["asof"]
    evidence = t in m["earlier"]
    tier = "A" if (tier_a_v and not evidence) else "unverified"
    return dict(rel_vintage=v, rel_date=rel_date, tier=tier, tier_a_vintage=tier_a_v, evidence=evidence)


# ---------------------------------------------------------------- coverage
def coverage(store: VintageStore, mts: pd.DataFrame, years=range(CAND_FIRST, CAND_LAST + 1)) -> pd.DataFrame:
    index = store.release_index()
    rels = {t: first_release(store, index, t) for t in years}
    batch_n = pd.Series([r["rel_vintage"] for r in rels.values() if r["rel_vintage"]]).value_counts().to_dict()
    out = []
    for t in years:
        od = origin_date(t)
        g, x = mts_features(mts, t)
        f1 = feature_row(store, mts, t, include_paper=False)
        f2 = feature_row(store, mts, t, include_paper=True)
        n1 = len(training_rows(store, mts, t, include_paper=False))
        n2 = len(training_rows(store, mts, t, include_paper=True))
        r = rels[t]
        rd = r["rel_date"]
        window_ok = rd is not None and od < rd < SEAL
        row = dict(
            year=t,
            origin_date=od.isoformat(),
            mts_G_ok=bool(np.isfinite(g)),
            mts_X_ok=bool(np.isfinite(x)),
            L_ok=bool(np.isfinite(f1["L"])),
            L_year=f1["L_year"],
            L_lag=(t - f1["L_year"]) if f1["L_year"] is not None else None,
            L_vintage=f1["L_vintage"],
            L_ok_s2=bool(np.isfinite(f2["L"])),
            L_year_s2=f2["L_year"],
            L_lag_s2=(t - f2["L_year"]) if f2["L_year"] is not None else None,
            L_vintage_s2=f2["L_vintage"],
            n_train=n1,
            n_train_s2=n2,
            rel_vintage=r["rel_vintage"],
            rel_date=rd.isoformat() if rd else None,
            rel_date_basis=(
                ("note_date" if (r["tier_a_vintage"] and store.info(r["rel_vintage"])["note"] is not None) else "asof")
                if rd else None
            ),
            tier=r["tier"],
            earlier_release_evidence=r["evidence"],
            batch=r["rel_vintage"],
            batch_n_years=batch_n.get(r["rel_vintage"], 0) if r["rel_vintage"] else 0,
            batch_flag=bool(r["rel_vintage"] and batch_n.get(r["rel_vintage"], 0) > 1),
        )
        feat1 = bool(np.isfinite(g) and np.isfinite(x) and np.isfinite(f1["L"]))
        feat2 = bool(np.isfinite(g) and np.isfinite(x) and np.isfinite(f2["L"]))

        def reasons(feat, n, need_tier_a, lcol_ok):
            rs = []
            if not np.isfinite(g):
                rs.append("G missing (MTS)")
            if not np.isfinite(x):
                rs.append("X missing (MTS)")
            if not lcol_ok:
                rs.append("L missing")
            if n < MIN_TRAIN:
                rs.append(f"n_train {n} < {MIN_TRAIN}")
            if rd is None:
                rs.append("no first-release vintage")
            elif not window_ok:
                rs.append("rel date not in (origin, seal)")
            if need_tier_a and r["tier"] != "A":
                rs.append("not tier A" + (" (earlier-release evidence)" if r["evidence"] else ""))
            return rs

        rs1 = reasons(feat1, n1, False, row["L_ok"])
        rsp = reasons(feat1, n1, True, row["L_ok"])
        rs2 = reasons(feat2, n2, True, row["L_ok_s2"])
        row["elig_S1"] = not rs1
        row["elig_primary"] = not rsp
        row["elig_S2"] = not rs2
        row["reason_S1"] = "; ".join(rs1)
        row["reason_primary"] = "; ".join(rsp)
        row["reason_S2"] = "; ".join(rs2)
        out.append(row)
    return pd.DataFrame(out)


def main():
    store = load_store()
    mts = load_mts()
    cov = coverage(store, mts)
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    cov.to_csv(out / "coverage.csv", index=False, lineterminator="\n")
    print(
        "coverage rows:", len(cov),
        "| eligible primary/S1/S2:",
        int(cov.elig_primary.sum()), int(cov.elig_S1.sum()), int(cov.elig_S2.sum()),
    )


if __name__ == "__main__":
    main()
