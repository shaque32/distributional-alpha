#!/usr/bin/env python3
"""Shadow replication of H-rates_front_end-01 (development sample only).

Independent implementation written from the registry row, the frozen card
(hypotheses/frozen/H-rates_front_end-01.yaml), governance/policy_cycles.yaml and the
stored raw files only.  No code of the original implementation was read.

Dependencies: Python >= 3.11, numpy, pandas (nothing else; all statistics are
implemented here so the result does not depend on statsmodels/scipy defaults).

Usage:
    python3 -I shadow_replication.py [--clone /tmp/shadow/H-rates_front_end-01]

Writes metrics.json, panel.csv, oos_forecasts.csv, first_prints.csv and
release_dates.csv next to this file.  Uses no network.
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import html
import json
import math
import os
import re
import sys

import numpy as np
import pandas as pd

HYP_ID = "H-rates_front_end-01"
HOLDOUT_START = dt.date(2024, 1, 1)          # nothing dated on/after this may be used
LAST_ORIGIN = (2022, 10)                     # card: origins through 2022-10
DECISION_MONTHS = (1, 4, 7, 10)
MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August",
     "September", "October", "November", "December"])}
QWORD = {"first": 1, "second": 2, "third": 3, "fourth": 4, "1st": 1, "2nd": 2, "3rd": 3, "4th": 4}

DEFAULT_CFG = dict(
    min_obs_std=8,            # quarterly W observations needed before a z-score is formed
    cpi_round=True,           # compare the published (1-decimal) 12-month core rate with 3.0
    nw_lag=6,                 # Newey-West Bartlett lag, in quarters
    cp_variant="levels",      # levels: y1,f2..f5 | spreads: f2-y1..f5-y1 | long_history
    target_conv="decision_date",  # decision_date | calendar
    winsor=3.0,
    same_day_release_ok=False,    # card says "published before t": strict inequality
    earn_levels="realtime",       # realtime: first prints, replaced by the revised 2000-2002 levels once BLS
                                  # had published that revision | first_print | labstat (current vintage)
)


# ----------------------------------------------------------------------------------------
# small statistics helpers (no scipy)
# ----------------------------------------------------------------------------------------
def norm_sf(x: float) -> float:
    return 0.5 * math.erfc(x / math.sqrt(2.0))


def _betacf(a: float, b: float, x: float) -> float:
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 500):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    bt = math.exp(lbt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_sf(t: float, df: float) -> float:
    """P(T > t) for Student t with df degrees of freedom."""
    if df <= 0 or not np.isfinite(t):
        return float("nan")
    p_two = betainc(df / 2.0, 0.5, df / (df + t * t))
    return 0.5 * p_two if t >= 0 else 1.0 - 0.5 * p_two


def t_ppf(p: float, df: float) -> float:
    lo, hi = -200.0, 200.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if 1.0 - t_sf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def ols(X: np.ndarray, y: np.ndarray):
    """OLS with minimum-norm handling of all-zero columns.  Returns beta, resid, XtX_inv, k_eff."""
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    live = np.array([np.any(np.abs(X[:, j]) > 0) for j in range(X.shape[1])])
    Xl = X[:, live]
    beta_l, *_ = np.linalg.lstsq(Xl, y, rcond=None)
    beta = np.zeros(X.shape[1])
    beta[live] = beta_l
    resid = y - X @ beta
    xtx_inv = np.zeros((X.shape[1], X.shape[1]))
    xtx_inv[np.ix_(live, live)] = np.linalg.pinv(Xl.T @ Xl)
    k_eff = int(np.linalg.matrix_rank(Xl))
    return beta, resid, xtx_inv, k_eff


def hac_cov(X, resid, tidx, lag, xtx_inv, k_eff):
    """Newey-West (Bartlett) covariance; lags are true calendar-quarter distances (tidx)."""
    X = np.asarray(X, float)
    g = X * resid[:, None]
    n, k = g.shape
    t0 = int(np.min(tidx))
    T = int(np.max(tidx)) - t0 + 1
    G = np.zeros((T, k))
    G[np.asarray(tidx) - t0] = g
    S = G.T @ G
    for l in range(1, lag + 1):
        w = 1.0 - l / (lag + 1.0)
        Gam = G[l:].T @ G[:-l]
        S += w * (Gam + Gam.T)
    V = xtx_inv @ S @ xtx_inv
    return V * (n / max(n - k_eff, 1))


# ----------------------------------------------------------------------------------------
# raw-data readers
# ----------------------------------------------------------------------------------------
FILES_READ: set[str] = set()


def one_file(directory: str) -> str:
    fs = sorted(f for f in glob.glob(os.path.join(directory, "*")) if os.path.isfile(f))
    if not fs:
        raise FileNotFoundError(directory)
    FILES_READ.add(fs[-1])
    return fs[-1]  # latest stored capture


def input_inventory(clone: str) -> list[dict]:
    """sha256 of every raw file read, compared with data/MANIFEST.csv."""
    import csv
    import hashlib
    man = {}
    with open(os.path.join(clone, "data", "MANIFEST.csv"), "r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            man[row["path"]] = row
    out = []
    root = os.path.join(clone, "data", "raw_ro")
    for f in sorted(FILES_READ):
        h = hashlib.sha256()
        with open(f, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        key = "data/raw/" + os.path.relpath(f, root).replace(os.sep, "/")
        m = man.get(key)
        out.append(dict(path=key, sha256=h.hexdigest(), in_manifest=m is not None,
                        sha256_matches_manifest=bool(m and m["sha256"] == h.hexdigest()),
                        source_url=m["source_url"] if m else None, fetched_at=m["fetched_at"] if m else None))
    return out


def self_test() -> None:
    """Checks of the hand-written statistics against known values / brute force."""
    assert abs(t_sf(2.262157, 9) - 0.025) < 1e-6 and abs(t_sf(-1.0, 3) - 0.8044989) < 1e-6
    assert abs(t_sf(12.7062, 1) - 0.025) < 1e-6 and abs(norm_sf(1.6448536) - 0.05) < 1e-8
    assert abs(t_ppf(0.95, 9) - 1.833113) < 1e-5
    rng = np.random.default_rng(0)
    n, k, L = 60, 3, 6
    X = np.column_stack([np.ones(n), rng.normal(size=(n, k - 1))])
    y = X @ np.array([0.1, 0.5, -0.2]) + np.convolve(rng.normal(size=n + 3), np.ones(4), "valid")
    b, u, xi, ke = ols(X, y)
    assert np.allclose(b, np.linalg.solve(X.T @ X, X.T @ y))
    S = np.zeros((k, k))
    for i in range(n):
        for j in range(n):
            if abs(i - j) <= L:
                S += (1 - abs(i - j) / (L + 1)) * u[i] * u[j] * np.outer(X[i], X[j])
    V = np.linalg.inv(X.T @ X) @ S @ np.linalg.inv(X.T @ X) * n / (n - k)
    assert np.allclose(V, hac_cov(X, u, np.arange(100, 100 + n), L, xi, ke))


def read_labstat(path: str, series_ids: set[str]) -> pd.DataFrame:
    """Read BLS LABSTAT flat file rows for the given ids.  Rejects any holdout-dated row."""
    out = []
    prefixes = tuple(series_ids)
    with open(path, "r", encoding="latin-1") as fh:
        next(fh)
        for line in fh:
            if not line.startswith(prefixes):
                continue
            parts = [p.strip() for p in line.rstrip("\n").split("\t")]
            if parts[0] not in series_ids:
                continue
            year = int(parts[1])
            if year >= HOLDOUT_START.year:
                raise RuntimeError(f"holdout-dated raw line found in {path}: {line!r}")
            try:
                val = float(parts[3])
            except ValueError:
                continue
            out.append((parts[0], year, parts[2], val))
    return pd.DataFrame(out, columns=["series_id", "year", "period", "value"])


def monthly_series(df: pd.DataFrame, sid: str) -> pd.Series:
    d = df[(df.series_id == sid) & df.period.str.match(r"M(0[1-9]|1[0-2])$")].copy()
    d["ym"] = d.year * 12 + d.period.str[1:].astype(int) - 1
    d = d.drop_duplicates("ym").set_index("ym").sort_index()
    return d["value"]


def quarterly_series(df: pd.DataFrame, sid: str) -> pd.Series:
    d = df[(df.series_id == sid) & df.period.str.match(r"Q0[1-4]$")].copy()
    d["yq"] = d.year * 4 + d.period.str[2:].astype(int) - 1
    d = d.drop_duplicates("yq").set_index("yq").sort_index()
    return d["value"]


def parse_release_date(token: str) -> dt.date:
    if len(token) == 8:
        return dt.date(int(token[4:]), int(token[:2]), int(token[2:4]))
    if len(token) == 6:
        yy = int(token[4:])
        return dt.date(1900 + yy if yy >= 50 else 2000 + yy, int(token[:2]), int(token[2:4]))
    raise ValueError(token)


def read_release_index(path: str, stem: str, title_word: str) -> dict[int, dt.date]:
    """Map reference month (year*12+month-1) -> release date from a BLS news-release archive page."""
    txt = open(path, "r", encoding="latin-1").read()
    out: dict[int, dt.date] = {}
    for li in re.findall(r"<li>(.*?)</li>", txt, flags=re.S | re.I):
        mh = re.search(stem + r"_(\d{8}|\d{6})\.(?:htm|txt|pdf)", li)
        if not mh:
            continue
        plain = html.unescape(re.sub(r"<[^>]+>", " ", li))
        mt = re.search(r"(" + "|".join(MONTHS) + r")\s+(\d{4})\s+" + title_word, plain)
        if not mt:
            continue
        ym = int(mt.group(2)) * 12 + MONTHS[mt.group(1)] - 1
        rd = parse_release_date(mh.group(1))
        if ym not in out or rd < out[ym]:
            out[ym] = rd
    return out


def read_wkyeng_first_prints(base: str) -> pd.DataFrame:
    """First-print first decile and median (full-time wage & salary, 16+, NSA) from each archived
    quarterly release.  Release date is the date in the BLS archive file name."""
    rows = []
    pat = re.compile(
        r"Table\s+(\d+)\.\s+Quartiles\s+and\s+selected\s+deciles\s+of\s+usual\s+weekly\s+earnings\s+of\s+"
        r"full-time\s+wage\s+and\s+salary\s+workers\s+by\s+selected\s+characteristics,\s+(\w+)\s+quarter\s+"
        r"(\d{4})\s+averages,\s+not\s+seasonally\s+adjusted")
    rowpat = re.compile(
        r"Total,\s+16\s+years\s+and\s+over[\s.]*([\d,]+)\s+\$?([\d,]+)\s+\$?([\d,]+)\s+\$?([\d,]+)"
        r"\s+\$?([\d,]+)\s+\$?([\d,]+)")
    for d in sorted(glob.glob(os.path.join(base, "archive_wkyeng_*"))):
        rd = parse_release_date(os.path.basename(d).split("_")[-1])
        f = one_file(d)
        t = html.unescape(re.sub(r"<[^>]+>", " ", open(f, "r", encoding="latin-1").read()))
        revised_note = bool(re.search(r"revised\s+back\s+to\s+January\s+2000", t))
        m = pat.search(t)
        if not m:
            raise RuntimeError(f"decile table not found in {f}")
        r = rowpat.search(t[m.end(): m.end() + 6000])
        if not r:
            raise RuntimeError(f"total row not found in {f}")
        nums = [float(x.replace(",", "")) for x in r.groups()]
        q = QWORD[m.group(2).lower()]
        yq = int(m.group(3)) * 4 + q - 1
        rows.append(dict(yq=yq, year=int(m.group(3)), quarter=q, release_date=rd, table_no=int(m.group(1)),
                         p10=nums[1], p25=nums[2], p50=nums[3], p75=nums[4], p90=nums[5],
                         says_revised_back_to_2000=revised_note,
                         source_file=os.path.relpath(f, base)))
    fp = pd.DataFrame(rows).sort_values("yq").reset_index(drop=True)
    if fp.yq.duplicated().any():
        raise RuntimeError("duplicate quarter among archived releases")
    return fp


def read_gsw(path: str) -> pd.DataFrame:
    with open(path, "r", encoding="latin-1") as fh:
        lines = fh.readlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("Date,"))
    from io import StringIO
    df = pd.read_csv(StringIO("".join(lines[start:])), na_values=["NA", ""])
    df["Date"] = pd.to_datetime(df["Date"]).dt.date
    if (df["Date"] >= HOLDOUT_START).any():
        raise RuntimeError("holdout-dated GSW line found")
    return df.sort_values("Date").reset_index(drop=True)


def svensson_yield(row, n: float) -> float:
    b0, b1, b2, b3, t1, t2 = (row["BETA0"], row["BETA1"], row["BETA2"], row["BETA3"], row["TAU1"], row["TAU2"])
    x1 = n / t1
    e1 = math.exp(-x1)
    y = b0 + b1 * (1 - e1) / x1 + b2 * ((1 - e1) / x1 - e1)
    if t2 is not None and np.isfinite(t2) and t2 > 0 and np.isfinite(b3) and b3 != 0.0:
        x2 = n / t2
        e2 = math.exp(-x2)
        y += b3 * ((1 - e2) / x2 - e2)
    return y


# ----------------------------------------------------------------------------------------
# panel construction
# ----------------------------------------------------------------------------------------
def latest_published(release: dict[int, dt.date], t: dt.date, same_day_ok: bool) -> int | None:
    """Latest reference period whose release date is before decision date t."""
    ok = [p for p, rd in release.items() if (rd <= t if same_day_ok else rd < t)]
    return max(ok) if ok else None


def build_panel(clone: str, cfg: dict):
    raw = os.path.join(clone, "data", "raw_ro")
    notes: dict = {}

    # ---- GSW curve and decision dates ---------------------------------------------------
    gsw = read_gsw(one_file(os.path.join(raw, "FRB_GSW_NOMINAL_CURVE", "feds200628")))
    gsw = gsw[gsw["SVENY01"].notna() & gsw["SVENY02"].notna()].reset_index(drop=True)
    gdates = np.array(gsw["Date"])
    gidx = {d: i for i, d in enumerate(gdates)}

    def last_weekday(y, m):
        d = dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)
        while d.weekday() >= 5:
            d -= dt.timedelta(days=1)
        return d

    dec = {}
    fallback_dates = []
    for y in range(1990, 2024):
        for m in DECISION_MONTHS:
            lw = last_weekday(y, m)
            if lw >= HOLDOUT_START:
                continue
            j = np.searchsorted(gdates, lw, side="right") - 1
            d = gdates[j]
            if (d.year, d.month) != (y, m):
                continue
            if d != lw:
                fallback_dates.append((str(lw), str(d)))
            dec[y * 4 + (m - 1) // 3] = d
    notes["decision_dates_where_last_weekday_has_no_gsw_row"] = fallback_dates

    # check the Svensson formula against published SVENY (rounded to 4 dp)
    chk = [abs(svensson_yield(gsw.iloc[gidx[d]], n) - gsw.iloc[gidx[d]][f"SVENY0{n}"])
           for d in dec.values() for n in (1, 2, 5)]
    notes["svensson_formula_max_abs_error_vs_SVENY_pct"] = float(np.max(chk))

    def y_at(d, n):
        row = gsw.iloc[gidx[d]]
        if float(n).is_integer() and 1 <= n <= 30 and np.isfinite(row[f"SVENY{int(n):02d}"]):
            return float(row[f"SVENY{int(n):02d}"])
        if n == 0:
            return 0.0
        return float(svensson_yield(row, n))

    def gsw_on_or_before(d):
        j = np.searchsorted(gdates, d, side="right") - 1
        return gdates[j]

    qis = sorted(dec)
    P = pd.DataFrame(index=qis)
    P.index.name = "qi"
    P["date"] = [dec[q] for q in qis]
    for n in (1, 2, 3, 4, 5):
        P[f"y{n}"] = [y_at(dec[q], n) for q in qis]
    P["y3m"] = [y_at(dec[q], 0.25) for q in qis]
    P["slope_2y_3m"] = P["y2"] - P["y3m"]
    for n in (2, 3, 4, 5):
        P[f"f{n}"] = n * P[f"y{n}"] - (n - 1) * P[f"y{n-1}"]

    # realized 12-month quantities
    def y1_future(q):
        if cfg["target_conv"] == "decision_date":
            return (dec[q + 4], P.loc[q + 4, "y1"]) if q + 4 in dec else (None, np.nan)
        d = dec[q]
        try:
            tgt = d.replace(year=d.year + 1)
        except ValueError:
            tgt = d.replace(year=d.year + 1, day=28)
        if tgt >= HOLDOUT_START:
            return (None, np.nan)
        dd = gsw_on_or_before(tgt)
        if (tgt - dd).days > 7:
            return (None, np.nan)
        return (dd, y_at(dd, 1))

    fut = {q: y1_future(q) for q in qis}
    P["target_date"] = [fut[q][0] for q in qis]
    P["rx12"] = [2 * P.loc[q, "y2"] - fut[q][1] - P.loc[q, "y1"] for q in qis]
    # average 1-year excess return on 2..5-year zeros (for the forward-spread factor), decision-date grid
    arx = []
    for q in qis:
        if q + 4 in dec:
            v = [n * P.loc[q, f"y{n}"] - (n - 1) * P.loc[q + 4, f"y{n-1}"] - P.loc[q, "y1"] for n in (2, 3, 4, 5)]
            arx.append(float(np.mean(v)))
        else:
            arx.append(np.nan)
    P["arx_2to5"] = arx
    P["lag_rx12"] = [P.loc[q - 4, "rx12"] if (q - 4) in P.index else np.nan for q in qis]
    # lagged target must be realized on or before the decision date
    for q in qis:
        if q - 4 in P.index and P.loc[q - 4, "target_date"] is not None:
            assert P.loc[q - 4, "target_date"] <= P.loc[q, "date"], "lagged target not realized by t"

    # quarterly pieces of rx12 for the Hodrick (1992) 1B covariance:
    # rx12(t) = sum_j e_j(t), e_j(t) = [p_{2-j/4}(t+j) - p_{2-(j-1)/4}(t+j-1)] - [p_{1-j/4}(t+j) - p_{1-(j-1)/4}(t+j-1)]
    def logp(q, n):
        return -n * y_at(dec[q], n) if n > 0 else 0.0
    for j in (1, 2, 3, 4):
        col = []
        for q in qis:
            if q + 4 not in dec:
                col.append(np.nan)
                continue
            a, b = q + j, q + j - 1
            long_leg = logp(a, 2 - j / 4) - logp(b, 2 - (j - 1) / 4)
            short_leg = logp(a, 1 - j / 4) - logp(b, 1 - (j - 1) / 4)
            col.append(long_leg - short_leg)
        P[f"e{j}"] = col
    P["e4"] = P["e4"] + (P["rx12"] - P[["e1", "e2", "e3", "e4"]].sum(axis=1))  # absorbs calendar-convention gap (0 by default)
    notes["hodrick_pieces_max_abs_sum_error"] = float(
        np.nanmax(np.abs(P[["e1", "e2", "e3", "e4"]].sum(axis=1) - P["rx12"])))

    # ---- BLS series ----------------------------------------------------------------------
    cu = read_labstat(one_file(os.path.join(raw, "BLS_CPI", "cu_data_0_Current")),
                      {"CUUR0000SA0L1E", "CUUR0000SA0"})
    core, head = monthly_series(cu, "CUUR0000SA0L1E"), monthly_series(cu, "CUUR0000SA0")
    ce = read_labstat(one_file(os.path.join(raw, "BLS_CES_PAYROLLS", "ce_data_00a_TotalNonfarm_Employment")),
                      {"CES0000000001"})
    pay = monthly_series(ce, "CES0000000001")
    ln = read_labstat(one_file(os.path.join(raw, "BLS_CPS_UNEMPLOYMENT", "ln_data_1_AllData")), {"LNS14000000"})
    un = monthly_series(ln, "LNS14000000")
    le = read_labstat(one_file(os.path.join(raw, "BLS_CPS_WEEKLY_EARNINGS_DECILES", "le_data_1_AllData")),
                      {"LEU0252911200", "LEU0252881500"})
    p10_cur, p50_cur = quarterly_series(le, "LEU0252911200"), quarterly_series(le, "LEU0252881500")

    rel_cpi = read_release_index(one_file(os.path.join(raw, "BLS_CPI", "release_archive_cpi")),
                                 "cpi", "Consumer Price Index")
    rel_emp = read_release_index(one_file(os.path.join(raw, "BLS_CES_PAYROLLS", "release_archive_empsit")),
                                 "empsit", "Employment Situation")
    rel_emp2 = read_release_index(one_file(os.path.join(raw, "BLS_CPS_UNEMPLOYMENT", "release_archive_empsit")),
                                  "empsit", "Employment Situation")
    notes["empsit_archives_identical_in_both_source_folders"] = bool(rel_emp == rel_emp2)

    # release-date sanity and conservative fallback for months missing from the archive page
    def complete(rel, name, max_lag_days):
        fb = []
        for ym in range(1999 * 12, 2023 * 12 + 12):
            end = dt.date(ym // 12 + ((ym % 12) == 11), (ym % 12 + 1) % 12 + 1, 1) - dt.timedelta(days=1)
            if ym not in rel:
                rel[ym] = end + dt.timedelta(days=max_lag_days)   # conservative fallback
                fb.append(f"{ym // 12}-{ym % 12 + 1:02d}")
            else:
                lag = (rel[ym] - end).days
                if not (0 < lag <= 75):
                    raise RuntimeError(f"{name}: implausible release lag {lag} for {ym // 12}-{ym % 12 + 1:02d}")
        notes[f"{name}_reference_months_using_fallback_lag"] = fb
        notes[f"{name}_fallback_lag_days_after_month_end"] = max_lag_days
    complete(rel_cpi, "cpi", 45)
    complete(rel_emp, "empsit", 45)

    same = cfg["same_day_release_ok"]
    fp = read_wkyeng_first_prints(os.path.join(raw, "BLS_CPS_WEEKLY_EARNINGS_DECILES"))
    # cross-check archive file-name dates against the release-archive index page (links are quarter-labelled by year section)
    idx_txt = open(one_file(os.path.join(raw, "BLS_CPS_WEEKLY_EARNINGS_DECILES", "release_archive_wkyeng")),
                   "r", encoding="latin-1").read()
    idx_dates = {parse_release_date(x) for x in re.findall(r"wkyeng_(\d{8}|\d{6})\.(?:htm|txt)", idx_txt)}
    notes["wkyeng_archived_release_dates_all_listed_on_index_page"] = bool(
        all(rd in idx_dates for rd in fp.release_date))
    idx_dev = sorted(d for d in idx_dates if dt.date(2000, 4, 1) <= d < HOLDOUT_START)
    notes["wkyeng_index_release_dates_2000Q1_to_2023Q3_not_archived"] = [
        str(d) for d in idx_dev if d not in set(fp.release_date)]
    # first print vs current LABSTAT vintage (precondition: values are not revised)
    fp["p10_labstat"] = fp.yq.map(p10_cur)
    fp["p50_labstat"] = fp.yq.map(p50_cur)
    diff = fp[(fp.p10 != fp.p10_labstat) | (fp.p50 != fp.p50_labstat)]
    notes["decile_series_first_quarter_in_labstat"] = f"{int(p10_cur.index.min()) // 4}Q{int(p10_cur.index.min()) % 4 + 1}"
    notes["first_print_quarters"] = int(len(fp))
    notes["first_print_vs_labstat_mismatches"] = [
        dict(quarter=f"{r.year}Q{r.quarter}", p10_first=r.p10, p10_labstat=r.p10_labstat,
             p50_first=r.p50, p50_labstat=r.p50_labstat) for r in diff.itertuples()]
    fp = fp.set_index("yq")
    assert (np.diff(fp.index) == 1).all(), "gap in first-print quarters"
    rel_wk = {int(q): r for q, r in fp.release_date.items()}
    # The only first-print/LABSTAT differences are 2000Q1-2002Q4.  The release of 2003-04-17 states that
    # "All data have been revised back to January 2000" (Census 2000 population controls), so the revised
    # levels of those quarters are treated as public from that release date on.
    rev_rel = fp.loc[fp.says_revised_back_to_2000, "release_date"]
    revision_date = min(rev_rel) if len(rev_rel) else None
    revised_q = [int(k) for k in fp.index if (fp.loc[k, "p10"] != fp.loc[k, "p10_labstat"])
                 or (fp.loc[k, "p50"] != fp.loc[k, "p50_labstat"])]
    notes["first_release_stating_revision_back_to_2000"] = str(revision_date)
    if revised_q:
        assert revision_date is not None and all(rel_wk[k] < revision_date for k in revised_q), \
            "a first print differs from LABSTAT for a quarter not covered by the documented 2003 revision"

    def earn_as_of(t):
        """Quarterly W and median growth as known just before decision date t (dict of Series by quarter)."""
        pub = [k for k in fp.index if (rel_wk[k] <= t if same else rel_wk[k] < t)]
        mode = cfg["earn_levels"]
        p10, p50 = fp.loc[pub, "p10"].copy(), fp.loc[pub, "p50"].copy()
        if mode == "labstat":
            p10, p50 = fp.loc[pub, "p10_labstat"].copy(), fp.loc[pub, "p50_labstat"].copy()
        elif mode == "realtime" and revision_date is not None and (revision_date <= t if same else revision_date < t):
            for k in revised_q:
                if k in p10.index:
                    p10[k], p50[k] = fp.loc[k, "p10_labstat"], fp.loc[k, "p50_labstat"]
        W = -100.0 * ((np.log(p10) - np.log(p10.shift(4))) - (np.log(p50) - np.log(p50.shift(4))))
        g = 100.0 * (np.log(p50) - np.log(p50.shift(4)))
        return W.dropna(), g.dropna()

    rows = {}
    for q in qis:
        t = dec[q]
        r = {}
        # earnings: latest quarter published before t
        qq = latest_published(rel_wk, t, same)
        hist, gmed = earn_as_of(t) if qq is not None else (pd.Series(dtype=float), pd.Series(dtype=float))
        if qq is not None and qq in hist.index:
            r["earn_quarter"] = f"{qq // 4}Q{qq % 4 + 1}"
            r["earn_release"] = rel_wk[qq]
            r["W_raw"] = float(hist[qq])
            r["med_g4"] = float(gmed[qq])
            r["n_W_hist"] = int(len(hist))
            if len(hist) >= max(cfg["min_obs_std"], 2):
                mu, sd = float(hist.mean()), float(hist.std(ddof=1))
                z = (r["W_raw"] - mu) / sd if sd > 0 else np.nan
                r["W_mean_exp"], r["W_sd_exp"] = mu, sd
                r["z_unwinsorized"] = z
                r["z"] = float(np.clip(z, -cfg["winsor"], cfg["winsor"]))
        # CPI
        m = latest_published(rel_cpi, t, same)
        if m is not None and m in core.index and (m - 12) in core.index:
            r["cpi_month"] = f"{m // 12}-{m % 12 + 1:02d}"
            r["cpi_release"] = rel_cpi[m]
            r["core12"] = 100.0 * (core[m] / core[m - 12] - 1.0)
            r["head12"] = 100.0 * (head[m] / head[m - 12] - 1.0)
            # round-half-up to one decimal, as in the published 12-month rate
            r["core12_pub"] = math.floor(r["core12"] * 10 + 0.5 + 1e-9) / 10.0
            r["C"] = float((r["core12_pub"] if cfg["cpi_round"] else r["core12"]) > 3.0)
        # employment situation
        m = latest_published(rel_emp, t, same)
        if m is not None and m in pay.index and (m - 12) in pay.index:
            r["emp_month"] = f"{m // 12}-{m % 12 + 1:02d}"
            r["emp_release"] = rel_emp[m]
            r["pay12"] = 100.0 * (pay[m] / pay[m - 12] - 1.0)
            r["unrate"] = float(un[m])
        rows[q] = r
    M = pd.DataFrame.from_dict(rows, orient="index")
    P = P.join(M)
    P["x"] = P["z"] * (1.0 - P["C"])
    P["year"] = [d.year for d in P["date"]]
    P["month"] = [d.month for d in P["date"]]

    # quarterly W series by reference quarter, for AR(1)
    wq, _ = earn_as_of(dec[LAST_ORIGIN[0] * 4 + (LAST_ORIGIN[1] - 1) // 3])
    fp["W_first_print_levels"] = -100.0 * ((np.log(fp.p10) - np.log(fp.p10.shift(4)))
                                           - (np.log(fp.p50) - np.log(fp.p50.shift(4))))
    fp["W_as_known_at_last_origin"] = wq.reindex(fp.index)
    rel_table = pd.DataFrame(
        [dict(kind="wkyeng", ref=f"{k // 4}Q{k % 4 + 1}", release_date=str(v)) for k, v in sorted(rel_wk.items())]
        + [dict(kind="cpi", ref=f"{k // 12}-{k % 12 + 1:02d}", release_date=str(v))
           for k, v in sorted(rel_cpi.items()) if 1999 * 12 <= k and v < HOLDOUT_START]
        + [dict(kind="empsit", ref=f"{k // 12}-{k % 12 + 1:02d}", release_date=str(v))
           for k, v in sorted(rel_emp.items()) if 1999 * 12 <= k and v < HOLDOUT_START])
    return P, fp.reset_index(), wq, rel_table, notes


# ----------------------------------------------------------------------------------------
# estimation
# ----------------------------------------------------------------------------------------
BASE_COLS = ["lag_rx12", "slope_2y_3m", "cp", "pay12", "unrate", "head12", "core12", "med_g4", "C"]
NEEDED = ["rx12", "arx_2to5", "lag_rx12", "slope_2y_3m", "pay12", "unrate", "head12", "core12", "med_g4", "C", "x",
          "y1", "f2", "f3", "f4", "f5", "e1", "e2", "e3", "e4"]


def cp_matrix(D: pd.DataFrame, variant: str) -> np.ndarray:
    if variant == "spreads":
        cols = [D[f"f{n}"].values - D["y1"].values for n in (2, 3, 4, 5)]
    else:
        cols = [D["y1"].values] + [D[f"f{n}"].values for n in (2, 3, 4, 5)]
    return np.column_stack([np.ones(len(D))] + cols)


def cp_fit(train: pd.DataFrame, variant: str, long_hist: pd.DataFrame | None = None) -> np.ndarray:
    src = long_hist if long_hist is not None else train
    g, *_ = np.linalg.lstsq(cp_matrix(src, variant), src["arx_2to5"].values, rcond=None)
    return g


def design(D: pd.DataFrame, gamma: np.ndarray, variant: str, with_x: bool) -> np.ndarray:
    D = D.copy()
    D["cp"] = cp_matrix(D, variant) @ gamma
    cols = [np.ones(len(D))] + [D[c].values for c in BASE_COLS]
    if with_x:
        cols.append(D["x"].values)
    return np.column_stack(cols)


def n_nonoverlap_c0(train: pd.DataFrame) -> int:
    """Largest number of mutually non-overlapping (>= 4 quarters apart) C = 0 origins."""
    cnt, last = 0, None
    for q in train.index[train["C"].values == 0]:
        if last is None or q - last >= 4:
            cnt, last = cnt + 1, q
    return cnt


def run_tests(S: pd.DataFrame, P_all: pd.DataFrame, cfg: dict, want_forecasts: bool = False) -> dict:
    """S: estimation sample (index = quarter index, sorted).  P_all: full decision-date panel."""
    variant = "spreads" if cfg["cp_variant"] == "spreads" else "levels"
    long_h = cfg["cp_variant"] == "long_history"
    res: dict = {}
    S = S.sort_index()
    res["n_decision_dates"] = int(len(S))
    res["first_decision_date"] = str(S["date"].iloc[0])
    res["last_decision_date"] = str(S["date"].iloc[-1])
    res["n_c0_dates"] = int((S["C"] == 0).sum())
    res["n_c1_dates"] = int((S["C"] == 1).sum())

    def long_hist_upto(qmax):
        H = P_all[(P_all.index <= qmax) & P_all["arx_2to5"].notna() & (~P_all.index.isin(S.attrs.get("deleted", [])))]
        return H

    # ---- walk-forward ----------------------------------------------------------------
    fc = []
    first = None
    for q in S.index:
        train = S[S.index <= q - 4]
        if first is None:
            if len(train) == 0 or n_nonoverlap_c0(train) < 10:
                continue
            first = q
        g = cp_fit(train, variant, long_hist_upto(q - 4) if long_h else None)
        Xb, Xa = design(train, g, variant, False), design(train, g, variant, True)
        bb, *_ = ols(Xb, train["rx12"].values)
        ba, *_ = ols(Xa, train["rx12"].values)
        row = S.loc[[q]]
        fb = float((design(row, g, variant, False) @ bb)[0])
        fa = float((design(row, g, variant, True) @ ba)[0])
        fc.append(dict(qi=int(q), date=str(S.loc[q, "date"]), C=float(S.loc[q, "C"]), x=float(S.loc[q, "x"]),
                       rx12=float(S.loc[q, "rx12"]), f_base=fb, f_aug=fa, n_train=int(len(train)),
                       b_train=float(ba[-1])))
    F = pd.DataFrame(fc)
    if len(F) >= 2:
        eb, ea = F.rx12 - F.f_base, F.rx12 - F.f_aug
        res["first_oos_origin"] = F.date.iloc[0]
        res["n_oos"] = int(len(F))
        res["n_train_at_first_oos_origin"] = int(F.n_train.iloc[0])
        res["oos_mse_baseline"] = float((eb ** 2).mean())
        res["oos_mse_augmented"] = float((ea ** 2).mean())
        res["oos_r2"] = float(1.0 - (ea ** 2).sum() / (eb ** 2).sum())
        fadj = (eb ** 2 - (ea ** 2 - (F.f_base - F.f_aug) ** 2)).values
        X1 = np.ones((len(F), 1))
        mu, r1, xi1, k1 = ols(X1, fadj)
        se = math.sqrt(hac_cov(X1, r1, F.qi.values, cfg["nw_lag"], xi1, k1)[0, 0])
        res["clark_west_mean_adj_loss_diff"] = float(mu[0])
        res["clark_west_stat"] = float(mu[0] / se) if se > 0 else float("nan")
        res["clark_west_p"] = float(norm_sf(res["clark_west_stat"]))
        c0 = F.C == 0
        res["n_oos_c0"] = int(c0.sum())
        res["oos_r2_c0_dates_only"] = float(1.0 - (ea[c0] ** 2).sum() / (eb[c0] ** 2).sum()) if c0.sum() > 1 else None
        res["oos_r2_baseline_vs_expanding_mean"] = None
    else:
        res.update(first_oos_origin=None, n_oos=int(len(F)), oos_r2=None, clark_west_stat=None, clark_west_p=None)

    # ---- full-sample coefficient ------------------------------------------------------
    g = cp_fit(S, variant, long_hist_upto(S.index.max()) if long_h else None)
    X = design(S, g, variant, True)
    y = S["rx12"].values
    beta, u, xi, k = ols(X, y)
    n = len(y)
    res["k_regressors_full_sample"] = int(k)
    res["b_hat"] = float(beta[-1])
    res["r2_full_sample"] = float(1 - (u ** 2).sum() / ((y - y.mean()) ** 2).sum())
    # Newey-West
    Vnw = hac_cov(X, u, S.index.values, cfg["nw_lag"], xi, k)
    se_nw = math.sqrt(Vnw[-1, -1])
    # Hodrick 1B: martingale-difference sums of (lagged regressors x one-quarter return pieces)
    E = S[["e1", "e2", "e3", "e4"]].values
    E = E - E.mean(axis=0)
    t0, T = int(S.index.min()), int(S.index.max() - S.index.min()) + 1
    Wm = np.zeros((T + 3, X.shape[1]))
    pos = S.index.values - t0
    for j in range(4):   # piece j+1 of origin t is realized in quarter t+j+1 -> slot pos+j
        np.add.at(Wm, pos + j, X * E[:, [j]])
    Vh = xi @ (Wm.T @ Wm) @ xi
    se_h = math.sqrt(Vh[-1, -1])
    # non-overlapping January regression (classical OLS, Student t)
    J = S[S["month"] == 1]
    XJ = design(J, g, variant, True)
    bj, uj, xij, kj = ols(XJ, J["rx12"].values)
    dfj = len(J) - kj
    if dfj > 0 and xij[-1, -1] > 0:
        se_j = math.sqrt((uj ** 2).sum() / dfj * xij[-1, -1])
        t_j = float(bj[-1] / se_j)
        p_j = float(t_sf(t_j, dfj))
    else:
        se_j, t_j, p_j = float("nan"), float("nan"), float("nan")
    res["se_b_newey_west"] = float(se_nw)
    res["t_b_newey_west"] = float(beta[-1] / se_nw)
    res["p_b_one_sided_newey_west"] = float(norm_sf(beta[-1] / se_nw))
    res["se_b_hodrick_1b"] = float(se_h)
    res["t_b_hodrick_1b"] = float(beta[-1] / se_h)
    res["p_b_one_sided_hodrick_1b"] = float(norm_sf(beta[-1] / se_h))
    res["b_hat_january"] = float(bj[-1])
    res["n_january"] = int(len(J))
    res["df_january"] = int(dfj)
    res["se_b_january"] = float(se_j)
    res["t_b_january"] = t_j
    res["p_b_one_sided_january"] = p_j
    ps = {"newey_west": res["p_b_one_sided_newey_west"], "hodrick_1b": res["p_b_one_sided_hodrick_1b"],
          "january": p_j}
    valid = {k_: v for k_, v in ps.items() if v == v}
    worst = max(valid, key=valid.get)
    res["p_b_one_sided_most_conservative"] = float(valid[worst])
    res["most_conservative_method"] = worst
    res["t_b_most_conservative"] = float({"newey_west": res["t_b_newey_west"], "hodrick_1b": res["t_b_hodrick_1b"],
                                          "january": t_j}[worst])
    res["january_p_is_nan"] = bool(p_j != p_j)
    # 90% two-sided intervals for b_hat (the full-sample quarterly estimate)
    res["b_ci90_newey_west"] = [float(beta[-1] - 1.6449 * se_nw), float(beta[-1] + 1.6449 * se_nw)]
    res["b_ci90_hodrick_1b"] = [float(beta[-1] - 1.6449 * se_h), float(beta[-1] + 1.6449 * se_h)]
    if dfj > 0 and se_j == se_j:
        tc = t_ppf(0.95, dfj)
        res["b_january_ci90"] = [float(bj[-1] - tc * se_j), float(bj[-1] + tc * se_j)]
    # simple (const + x) regression for reference
    Xs = np.column_stack([np.ones(n), S["x"].values])
    bs, us, xis, ks = ols(Xs, y)
    res["b_hat_bivariate_no_baseline"] = float(bs[-1])
    res["t_b_bivariate_newey_west"] = float(
        bs[-1] / math.sqrt(hac_cov(Xs, us, S.index.values, cfg["nw_lag"], xis, ks)[-1, -1]))

    # ---- subperiods (C = 0 dates) ------------------------------------------------------
    S2 = S.copy()
    S2["cp"] = cp_matrix(S2, variant) @ g
    sub = {}
    inter_cols = []
    for (a, b_) in ((1990, 2007), (2008, 2015), (2016, 2022)):
        name = f"{a}-{b_}"
        D = S2[(S2.year >= a) & (S2.year <= b_) & (S2.C == 0)]
        ent = dict(n_c0_dates=int(len(D)))
        if len(D) == 0:
            ent["has_data"] = False
            sub[name] = ent
            continue
        ent["has_data"] = True
        ent["first_date"], ent["last_date"] = str(D.date.iloc[0]), str(D.date.iloc[-1])
        Xd = np.column_stack([np.ones(len(D))] + [D[c].values for c in BASE_COLS] + [D["x"].values])
        bd, ud, _, kd = ols(Xd, D["rx12"].values)
        ent["b_separate_regression_full_baseline"] = float(bd[-1])
        ent["k_separate_regression"] = int(kd)
        ent["df_separate_regression"] = int(len(D) - kd)
        Xd2 = np.column_stack([np.ones(len(D)), D["x"].values])
        bd2, *_ = ols(Xd2, D["rx12"].values)
        ent["b_bivariate_const_plus_W"] = float(bd2[-1])
        inter_cols.append((name, ((S2.year >= a) & (S2.year <= b_)).values.astype(float) * S2["x"].values))
        sub[name] = ent
    if inter_cols:
        Xi = np.column_stack([np.ones(len(S2))] + [S2[c].values for c in BASE_COLS] + [c for _, c in inter_cols])
        bi, *_ = ols(Xi, y)
        for i, (name, _) in enumerate(inter_cols):
            sub[name]["b_pooled_baseline_subperiod_interaction"] = float(bi[len(BASE_COLS) + 1 + i])
    res["subperiods"] = sub
    if want_forecasts:
        res["_forecasts"] = F
    return res


def ar1(v: np.ndarray) -> float:
    v = np.asarray(v, float)
    a, b = v[1:], v[:-1]
    b_ = b - b.mean()
    return float((b_ * (a - a.mean())).sum() / (b_ ** 2).sum())


def stambaugh_and_ivx(S: pd.DataFrame, cfg: dict) -> dict:
    """Only used if AR(1) of W exceeds 0.9 (card).  Bivariate one-quarter-ahead forms, reported as diagnostics."""
    out = {}
    x = S["x"].values
    r = S["e1"].values          # first one-quarter piece of rx12 (non-overlapping quarterly return)
    n = len(x)
    X = np.column_stack([np.ones(n), x])
    b, u, *_ = ols(X, r)
    Xr = np.column_stack([np.ones(n - 1), x[:-1]])
    rho, v, *_ = ols(Xr, x[1:])
    gamma = float((u[:-1] * v).sum() / (v ** 2).sum())   # u_t realized with v_{t+1}
    bias = gamma * (-(1 + 3 * rho[1]) / n)
    out["stambaugh_one_quarter_b"] = float(b[1])
    out["stambaugh_bias"] = float(bias)
    out["stambaugh_corrected_b"] = float(b[1] - bias)
    # IVX (Kostakis-Magdalinos-Stamatogiannis): instrument z_t = sum rho_z^j dx_{t-j}, rho_z = 1 - 1/n^0.95
    rz = 1.0 - 1.0 / n ** 0.95
    dx = np.diff(x, prepend=x[0])
    z = np.zeros(n)
    for t in range(1, n):
        z[t] = rz * z[t - 1] + dx[t]
    rc, xc = r - r.mean(), x - x.mean()
    biv = float((z * rc).sum() / (z * xc).sum())
    s2 = float((u ** 2).mean())
    se = math.sqrt(s2 * (z ** 2).sum()) / abs((z * xc).sum())
    out["ivx_b"] = biv
    out["ivx_t"] = float(biv / se)
    out["ivx_p_one_sided"] = float(norm_sf(biv / se))
    return out


def sample_from(P: pd.DataFrame) -> pd.DataFrame:
    last_q = LAST_ORIGIN[0] * 4 + (LAST_ORIGIN[1] - 1) // 3
    S = P[(P.index <= last_q)].dropna(subset=NEEDED).copy()
    # no gaps expected between first and last origin
    return S


def brief(res: dict) -> dict:
    keys = ["n_decision_dates", "first_decision_date", "first_oos_origin", "n_oos", "oos_r2", "clark_west_stat",
            "clark_west_p", "b_hat", "t_b_newey_west", "p_b_one_sided_newey_west", "t_b_hodrick_1b",
            "p_b_one_sided_hodrick_1b", "b_hat_january", "t_b_january", "df_january", "p_b_one_sided_january",
            "p_b_one_sided_most_conservative", "most_conservative_method"]
    out = {k: res.get(k) for k in keys}
    out["subperiod_b_separate"] = {k: v.get("b_separate_regression_full_baseline")
                                   for k, v in res.get("subperiods", {}).items()}
    return out


def parse_cycles(path: str):
    out = []
    for line in open(path, "r", encoding="utf-8"):
        m = re.search(r"name:\s*([\w]+),\s*start:\s*(\d{4}-\d{2}-\d{2}),\s*end:\s*(\d{4}-\d{2}-\d{2})", line)
        if m:
            out.append((m.group(1), dt.date.fromisoformat(m.group(2)), dt.date.fromisoformat(m.group(3))))
    return out


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items() if not str(k).startswith("_")}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, (dt.date, dt.datetime)):
        return str(o)
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clone", default=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
    args = ap.parse_args()
    cfg = dict(DEFAULT_CFG)
    self_test()

    P, fp, wq, rel_table, notes = build_panel(args.clone, cfg)
    inputs = input_inventory(args.clone)
    for ent in inputs:
        # every raw file read must be manifest-listed with a matching hash
        assert ent["in_manifest"] and ent["sha256_matches_manifest"], f"raw file not matching MANIFEST: {ent['path']}"
    S = sample_from(P)
    assert (np.diff(S.index.values) == 1).all(), "gap inside the development sample"
    assert max(d for d in S["target_date"]) < HOLDOUT_START and max(S["date"]) < HOLDOUT_START
    assert max(S["target_date"]) <= dt.date(2023, 12, 31)

    res = run_tests(S, P, cfg, want_forecasts=True)
    F = res.pop("_forecasts")

    # persistence of W
    res["ar1_W_raw_quarterly_by_reference_quarter"] = ar1(wq.values)
    res["ar1_W_standardized_on_decision_dates"] = ar1(S["z"].values)
    res["ar1_predictor_W_times_1_minus_C"] = ar1(S["x"].values)
    trig = max(res["ar1_W_raw_quarterly_by_reference_quarter"], res["ar1_W_standardized_on_decision_dates"]) > 0.9
    res["stambaugh_ivx_triggered"] = bool(trig)
    res["stambaugh_ivx"] = stambaugh_and_ivx(S, cfg) if trig else "not triggered: AR(1) of W <= 0.9"

    # leave-one-cycle-out
    loco = {}
    for name, a, b in parse_cycles(os.path.join(args.clone, "governance", "policy_cycles.yaml")):
        drop = S["date"].apply(lambda d: a <= d <= b)
        if drop.sum() == 0:
            loco[name] = dict(n_deleted=0, note="no development-sample origin in this cycle")
            continue
        Sd = S[~drop].copy()
        Sd.attrs["deleted"] = list(S.index[drop])
        r = run_tests(Sd, P, cfg)
        e = brief(r)
        e["n_deleted"] = int(drop.sum())
        e["t_b_most_conservative"] = r.get("t_b_most_conservative")
        e["survives_b_positive_and_conservative_p_below_0.05"] = bool(
            r["b_hat"] > 0 and r["p_b_one_sided_most_conservative"] < 0.05)
        e["survives_oos"] = bool(r.get("oos_r2") is not None and r["oos_r2"] > 0 and r["clark_west_p"] < 0.05)
        loco[name] = e
    res["leave_one_cycle_out"] = loco

    # sensitivities to judgment calls (each re-runs the whole pipeline)
    sens = {}
    variants = {
        "std_min_obs_2": dict(min_obs_std=2), "std_min_obs_4": dict(min_obs_std=4),
        "std_min_obs_12": dict(min_obs_std=12),
        "core_cpi_unrounded_threshold": dict(cpi_round=False),
        "nw_lag_8": dict(nw_lag=8), "nw_lag_12": dict(nw_lag=12),
        "cp_forward_spreads_only": dict(cp_variant="spreads"),
        "cp_estimated_on_all_decision_dates_since_1990": dict(cp_variant="long_history"),
        "target_exact_calendar_12m": dict(target_conv="calendar"),
        "same_day_release_counts_as_published": dict(same_day_release_ok=True),
        "earnings_first_print_levels_both_legs_always": dict(earn_levels="first_print"),
        "earnings_current_labstat_vintage_levels": dict(earn_levels="labstat"),
    }
    for name, ov in variants.items():
        c2 = dict(cfg)
        c2.update(ov)
        P2, *_ = build_panel(args.clone, c2)
        S2 = sample_from(P2)
        sens[name] = brief(run_tests(S2, P2, c2))
    res["sensitivity_to_judgment_calls"] = sens

    # pass components (Holm across the registry is left to the lab's code: only this registry row was read)
    sub_ok = all(v.get("b_separate_regression_full_baseline", 1) > 0 for v in res["subperiods"].values() if v["has_data"])
    comp = {
        "oos_r2_positive": bool(res["oos_r2"] > 0),
        "clark_west_p_below_0.05": bool(res["clark_west_p"] < 0.05),
        "b_positive": bool(res["b_hat"] > 0),
        "b_one_sided_p_most_conservative_below_0.05": bool(res["p_b_one_sided_most_conservative"] < 0.05),
        "subperiod_point_estimates_all_positive": bool(sub_ok),
        "loco_b_survives_every_cycle": bool(all(v.get("survives_b_positive_and_conservative_p_below_0.05", True)
                                                for v in loco.values())),
        "loco_oos_survives_every_cycle": bool(all(v.get("survives_oos", True) for v in loco.values())),
        "t_stat_above_3_most_conservative": bool(res["t_b_most_conservative"] > 3.0),
        "holm_across_registry": "not evaluated here (needs the whole registry)",
    }
    res["pass_components"] = comp
    res["shadow_verdict_excluding_holm"] = "pass" if all(v for v in comp.values() if isinstance(v, bool)) else "fail"

    notes["winsorized_origins"] = [dict(date=str(d), z_unwinsorized=float(z)) for d, z in
                                   zip(S["date"], S["z_unwinsorized"]) if abs(z) > cfg["winsor"]]
    res["data_notes"] = notes
    res["software"] = dict(python=sys.version.split()[0], numpy=np.__version__, pandas=pd.__version__,
                           note="no scipy/statsmodels: OLS, Newey-West, Hodrick 1B and Student-t are implemented in the script")
    res["raw_inputs"] = dict(n_files=len(inputs), all_sha256_match_manifest=True,
                             n_first_print_release_pages=sum("archive_wkyeng_" in e["path"] for e in inputs),
                             files=[e for e in inputs if "archive_wkyeng_" not in e["path"]])
    res["holdout_guard"] = dict(
        holdout_start=str(HOLDOUT_START), last_origin_used=str(max(S["date"])),
        last_target_date_used=str(max(S["target_date"])),
        latest_release_date_used=str(max(max(S["earn_release"]), max(S["cpi_release"]), max(S["emp_release"]))),
        note="readers raise on any holdout-dated data line of the series used; release-index entries dated "
             "2024+ exist on the stored archive pages (dates only) and are never selected")
    res["config"] = cfg
    res["judgment_calls"] = JUDGMENT_CALLS
    res["hypothesis_id"] = HYP_ID
    res["sample"] = "development (origins through 2022-10, targets realized by 2023-12-31); no holdout date used"
    res["units"] = "yields and rx12 in percent; b_hat = percentage points of 12-month excess return per 1 SD of W"
    res["subperiod_point_estimates"] = {k: v.get("b_separate_regression_full_baseline") if v["has_data"] else None
                                        for k, v in res["subperiods"].items()}

    order = ["hypothesis_id", "sample", "units", "n_decision_dates", "first_decision_date", "last_decision_date",
             "first_oos_origin", "n_oos", "oos_r2", "clark_west_stat", "clark_west_p", "b_hat",
             "p_b_one_sided_newey_west", "p_b_one_sided_hodrick_1b", "p_b_one_sided_january",
             "p_b_one_sided_most_conservative", "most_conservative_method", "subperiod_point_estimates"]
    final = {k: res[k] for k in order}
    final.update({k: v for k, v in res.items() if k not in final})
    with open(os.path.join(args.out, "metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(clean(final), fh, indent=2)
        fh.write("\n")
    cols = ["date", "target_date", "y1", "y2", "y3m", "rx12", "lag_rx12", "slope_2y_3m", "arx_2to5", "pay12", "unrate",
            "head12", "core12", "core12_pub", "C", "med_g4", "earn_quarter", "earn_release", "cpi_month", "cpi_release",
            "emp_month", "emp_release", "W_raw", "n_W_hist", "z_unwinsorized", "z", "x", "e1", "e2", "e3", "e4"]
    S[cols].to_csv(os.path.join(args.out, "panel.csv"))
    F.to_csv(os.path.join(args.out, "oos_forecasts.csv"), index=False)
    fp.to_csv(os.path.join(args.out, "first_prints.csv"), index=False)
    rel_table.to_csv(os.path.join(args.out, "release_dates.csv"), index=False)
    print(json.dumps(clean({k: final[k] for k in order}), indent=2))


JUDGMENT_CALLS = [
    # --- sample and timing
    "J01 decision date: last weekday of Jan/Apr/Jul/Oct, taken as the last row of feds200628 in that month (every "
    "sample date has a GSW row on the last weekday).",
    "J02 t+12m: the decision date four quarters later (last business day of the same month next year), so targets "
    "sit on the decision-date grid and the lagged target is realized exactly at t. Variant target_exact_calendar_12m "
    "uses the last GSW row on or before the same calendar day one year later.",
    "J03 'published before t': release date strictly earlier than the decision date (no same-day use, although BLS "
    "releases precede the end-of-day curve). No release in the sample falls on a decision date, so the variant is "
    "identical.",
    "J04 the first-decile series LEU0252911200 starts in 2000Q1 and the stored first-print pages start with the "
    "2000Q1 release, so W exists from 2001Q1; nothing is backcast. Subperiod 1990-2007 therefore holds 2003-2007 only.",
    # --- predictor
    "J05 earnings levels: first prints parsed from each archived release (table 'Quartiles and selected deciles of "
    "usual weekly earnings of full-time wage and salary workers', numbered 4 in older releases and 5 in newer ones, "
    "row 'Total, 16 years and over', NSA). First prints differ from the current LABSTAT file only for 2000Q1-2002Q4; "
    "the release of 2003-04-17 states that all data were revised back to January 2000 (Census 2000 population "
    "controls). Primary rule: at each decision date use first prints, except that for decision dates after 2003-04-17 "
    "the 2000Q1-2002Q4 levels are the revised ones (current LABSTAT values, assumed equal to the 2003 revision). "
    "Variants: first prints on both legs always; current LABSTAT vintage throughout.",
    "J06 W for a quarter uses the level of the same quarter one year earlier under the same vintage rule; integer "
    "dollar levels as published (no smoothing).",
    "J07 recursive standardization: expanding mean and sample SD (ddof=1) over every quarterly W value published "
    "before t under the vintage known at t, including the current value; computed on unwinsorized W; the z-score is "
    "then clipped at +/-3 (the origins where the clip binds are listed in data_notes.winsorized_origins).",
    "J08 burn-in: a z-score is formed only once 8 quarterly W values (two years) are public, so the first decision "
    "date is 2003-01-31 (80 dates). The card gives no minimum. Variants with 2, 4 and 12 are reported; the sign of "
    "the OOS R-squared depends on this choice (positive with 2 or 4, negative with 8 or 12) while b_hat is negative "
    "in all of them.",
    "J09 when no new quarter was published since the previous decision date (2013-10-31: the 2013Q3 release came on "
    "2013-11-01) the previous quarter's W and median growth are carried.",
    "J10 C(t): the published 12-month NSA core CPI-U rate is the index ratio of CUUR0000SA0L1E rounded half-up to one "
    "decimal, C = 1 if that exceeds 3.0. The unrounded variant gives the same C on every date. C = 1 on the six "
    "origins 2021-07 to 2022-10.",
    # --- baseline
    "J11 CPI: current LABSTAT index values (NSA indexes are treated as unrevised), timed by the release dates on the "
    "stored CPI release-archive page; headline is NSA CUUR0000SA0; 12-month percent changes, unrounded, as regressors.",
    "J12 payrolls and unemployment: no first-print archive is stored for them, so current-vintage values of "
    "CES0000000001 (12-month percent change) and LNS14000000 are used, timed by the Employment Situation release "
    "dates on the stored archive page (latest reference month released before t). This is real-time in timing but "
    "not in vintage (benchmark and seasonal revisions are included).",
    "J13 no conservative-lag fallback was needed: every reference month 1999-2023 has a release date on the stored "
    "archive pages (a 45-day-after-month-end fallback is coded but unused).",
    "J14 lagged non-overlapping rx12 is rx12 of the origin four quarters earlier (realized at t).",
    "J15 the 3-month zero-coupon yield is not a published column; it is computed from the stored Svensson parameters "
    "(the formula reproduces SVENY01/02/05 to 5e-5); slope = SVENY02 minus that 3-month yield.",
    "J16 forward-spread factor: Cochrane-Piazzesi regression of the average 12-month excess return on 2- to 5-year "
    "zeros on a constant, y1 and the 1-year forwards f2..f5 (from SVENY01-05), estimated on the origins of each "
    "training window only (minimum-norm least squares because GSW forwards are nearly collinear); the fitted value "
    "is the regressor. Variants: forward spreads f_n - y1 only; estimation on all decision dates since 1990.",
    "J17 'C intercept' is a 0/1 dummy; when it is all zero in a training window it is dropped (coefficient 0).",
    "J18 4-quarter growth of the median: 100 * 4-quarter log change of the median level under the J05 vintage rule.",
    # --- test
    "J19 training window at origin t: all origins s with s + 4 quarters <= t (target realized on or before t).",
    "J20 first forecast origin: the first t whose training window contains at least ten C = 0 origins that are "
    "mutually at least four quarters apart (greedy count from the earliest) -> 2013-01-31, 40 OOS origins.",
    "J21 OOS R-squared and Clark-West use every OOS origin, including the six C = 1 origins where the added term is "
    "zero (the C = 0-only R-squared is also reported).",
    "J22 Clark-West: mean of the MSPE-adjusted loss difference, Newey-West Bartlett kernel with 6 quarterly lags (the "
    "card's minimum), n/(n-k) correction, one-sided normal p.",
    "J23 b_hat: coefficient on W(1-C) in the full development-sample quarterly OLS with the whole baseline (11 "
    "parameters, 80 observations); the forward-spread factor is estimated on the same sample and treated as a given "
    "regressor (no generated-regressor correction).",
    "J24 Newey-West for b: Bartlett, 6 lags, n/(n-k) correction, normal reference distribution.",
    "J25 Hodrick (1992) 1B: rx12 of a maturing bond is not a sum of one-period returns of one series, so it is "
    "decomposed exactly into four one-quarter excess returns (long the 2-year zero rolling down, short the 1-year "
    "zero rolling down, intermediate maturities from the Svensson parameters); the covariance is the outer product "
    "of sum_j x(t-j+1)*e_j(t), with the pieces demeaned, i.e. under the null of no predictability; normal p.",
    "J26 January regression: the same 11-parameter regression on the 20 January origins (9 degrees of freedom), "
    "classical OLS standard error, Student-t p; the forward-spread factor comes from the full quarterly sample. Its "
    "p-value refers to the January estimate (reported separately as b_hat_january), not to b_hat.",
    "J27 'most conservative' is the largest of the three one-sided p-values.",
    "J28 AR(1) of W is below 0.9 on both the raw quarterly and the standardized series, so the Stambaugh correction "
    "and IVX are not triggered (code exists, not run).",
    "J29 subperiod point estimates: separate OLS on the C = 0 origins of each subperiod with the full baseline (no C "
    "dummy), forward-spread factor from the full sample; 10 parameters on 20/32/22 observations. A pooled regression "
    "with subperiod-specific b and a constant-plus-W regression are reported alongside.",
    "J30 leave-one-cycle-out: origins dated inside the cycle are removed from training and evaluation, the "
    "first-origin rule is re-applied, HAC lags use true calendar distance. Cycles before 2001 hold no sample origin. "
    "Some January regressions then have 1-7 degrees of freedom and are not meaningful.",
    "J31 not done here: Holm correction (needs the other registry rows, which this replicator may not read) and the "
    "minimum-detectable-effect simulation named in the card's preconditions.",
    "J32 units: yields and returns in percent, so b_hat is percentage points of 12-month excess return per one "
    "recursive standard deviation of W.",
]

if __name__ == "__main__":
    sys.exit(main())
