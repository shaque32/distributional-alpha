#!/usr/bin/env python3
"""Accounting panel for "Can wage gaps predict next quarter's earnings?" (PROTOCOL.md sections 0 and 2).

Usage (from /home/user/wge):  python3 -I code/accounting.py raw/fsds out/acct

Outputs in out/acct: E.json, facts.csv, quarters.csv, inputs.csv, labels.csv, counts.csv, RESULT.md,
examples.md (scaffold; EDGAR verification appended separately).

Only FSDS archives 2010q1..2018q4 are read. No forecast performance is computed here.
"""
import io
import json
import os
import re
import sys
import zipfile
from multiprocessing import Pool

import numpy as np
import pandas as pd

O_TAG = "OperatingIncomeLoss"
R_TAGS = [
    "Revenues",
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "SalesRevenueNet",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "SalesRevenueGoodsNet",
    "SalesRevenueServicesNet",
]
TAGS = [O_TAG] + R_TAGS
ORIGIN = pd.Timestamp("2012-03-27")
SEAL = pd.Timestamp("2019-03-29")
LAG_START = pd.Timestamp("2011-01-01")
FIRST_ARCHIVE, LAST_ARCHIVE = "2010q1", "2018q4"
ORIG_FORMS = ("10-Q", "10-K")
PERIODIC_FORMS = ("10-Q", "10-K", "10-QT", "10-KT")   # evidence that an issuer is still filing
ANCHOR_FORMS = ("10-K", "10-KT")                      # fiscal-year-end anchors for fiscal position
FP_POS = {"Q1": 1, "Q2": 2, "Q3": 3, "FY": 4, "Q4": 4}
OFF_POS = {3: 1, 6: 2, 9: 3, 0: 4}
SUB_COLS = ["adsh", "cik", "name", "sic", "countryba", "fye", "form", "period", "fy", "fp", "filed",
            "accepted", "prevrpt", "nciks"]
NUM_COLS = ["adsh", "tag", "version", "ddate", "qtrs", "uom", "segments", "coreg", "value"]

# windows in days (signed: target period minus own period)
WIN_QM4 = (-380, -350)
WIN_QM3 = (-290, -255)
WIN_NEXT = (80, 100)
WIN_Q3_FOR_Q4 = (-100, -80)
LABEL_DAYS = 180
LOW_COVERAGE_SHARE = 0.10
GAP_MIN_RUN = 5   # a coverage gap = >= 5 consecutive low-coverage business days

INPUT_PRECEDENCE = [
    "before_origin_window", "after_origin_window", "fiscal_position_unresolved", "country_missing", "foreign",
    "sic_missing", "sic_rejected_all", "O_unavailable", "R_unavailable", "nonpositive_R",
    "missing_qm4", "qm4_not_public", "qm4_noncomparable", "nonpositive_R_qm4",
    "missing_qm3", "qm3_not_public", "qm3_noncomparable", "nonpositive_R_qm3",
    "next_already_public",
]


# ----------------------------------------------------------------------------------------------- archives
def archive_list(raw):
    names = sorted(f[:-4] for f in os.listdir(raw) if re.fullmatch(r"\d{4}q[1-4]\.zip", f))
    bad = [n for n in names if n > LAST_ARCHIVE or n < FIRST_ARCHIVE]
    if bad:
        raise SystemExit(f"refusing: archives outside {FIRST_ARCHIVE}..{LAST_ARCHIVE} present: {bad}")
    return names


def _text(zf, member):
    return io.TextIOWrapper(zf.open(member), encoding="utf-8", errors="replace", newline="")


def load_subs(raw, archives):
    frames, meta = [], {}
    for a in archives:
        with zipfile.ZipFile(os.path.join(raw, a + ".zip")) as zf:
            meta[a] = {i.filename: "%04d-%02d-%02d" % i.date_time[:3] for i in zf.infolist()}
            s = pd.read_csv(_text(zf, "sub.txt"), sep="\t", usecols=SUB_COLS, dtype=str, na_filter=False,
                            quoting=3)
        s["archive"] = a
        frames.append(s)
    subs = pd.concat(frames, ignore_index=True)
    subs["cik"] = subs["cik"].astype(np.int64)
    subs["filed"] = pd.to_datetime(subs["filed"], format="%Y%m%d")
    subs["period_dt"] = pd.to_datetime(subs["period"], format="%Y%m%d", errors="coerce")
    if (subs["filed"] >= SEAL).any():
        raise SystemExit("refusing: a filing dated on/after the seal date is present")
    return subs, meta


def freeze_E(subs, archives, meta, out):
    """E = max filed in 2018q4 sub.txt; per-archive coverage and business-day gaps."""
    from pandas.tseries.holiday import USFederalHolidayCalendar
    last = subs[subs["archive"] == LAST_ARCHIVE]
    E = last["filed"].max()
    hol = USFederalHolidayCalendar().holidays("2009-12-01", "2019-01-31")
    per = {}
    for a in archives:
        f = subs.loc[subs["archive"] == a, "filed"]
        y, q = int(a[:4]), int(a[5])
        start = pd.Timestamp(y, 3 * q - 2, 1)
        end = start + pd.offsets.QuarterEnd(0)
        bdays = pd.bdate_range(start, end)
        bdays = bdays[~bdays.isin(hol)]
        days = set(f.dt.normalize().unique())
        gaps = [d for d in bdays if d not in days]
        daily = f.dt.normalize().value_counts().reindex(bdays, fill_value=0)
        thr = max(1.0, LOW_COVERAGE_SHARE * float(daily.median()))
        low = [d for d, n in daily.items() if n < thr]
        pos_ = {d: i for i, d in enumerate(bdays)}
        runs, cur = [], []
        for d in low:
            if cur and pos_[d] != pos_[cur[-1]] + 1:
                runs.append(cur)
                cur = []
            cur.append(d)
        if cur:
            runs.append(cur)
        spans = [r for r in runs if len(r) >= GAP_MIN_RUN]
        per[a] = {
            "rows": int(len(f)), "min_filed": str(f.min().date()), "max_filed": str(f.max().date()),
            "outside_calendar_quarter": int(((f < start) | (f > end)).sum()),
            "business_days": int(len(bdays)), "business_days_zero_filings": len(gaps),
            "zero_filing_business_days": [str(d.date()) for d in gaps],
            "median_daily_filings": float(daily.median()),
            "low_coverage_business_days": [str(d.date()) for d in low],
            "coverage_gap_spans": [[str(r[0].date()), str(r[-1].date()), len(r)] for r in spans],
            "coverage_gap_days": [str(d.date()) for r in spans for d in r],
            "member_dates": meta[a],
        }
    res = {
        "E": str(E.date()),
        "rule": "E = max(filed) in sub.txt of 2018q4 (all forms); frozen before labels are built",
        "E_minus_180": str((E - pd.Timedelta(days=LABEL_DAYS)).date()),
        "earliest_origin": str(ORIGIN.date()),
        "business_day_definition": "Mon-Fri excluding US federal holidays (pandas USFederalHolidayCalendar)",
        "gap_summary": {a: per[a]["business_days_zero_filings"] for a in archives},
        "low_coverage_definition": f"business day with fewer filings than max(1, {LOW_COVERAGE_SHARE} x the "
                                   "archive's median business-day count)",
        "low_coverage_summary": {a: len(per[a]["low_coverage_business_days"]) for a in archives},
        "coverage_gap_definition": f">= {GAP_MIN_RUN} consecutive low-coverage business days",
        "coverage_gap_spans": {a: per[a]["coverage_gap_spans"] for a in archives if per[a]["coverage_gap_spans"]},
        "archives": per,
    }
    with open(os.path.join(out, "E.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    return E, res


def select_originals(subs):
    """Original 10-Q/10-K only (exact form); first archive wins if an adsh appears twice."""
    s = subs[subs["form"].isin(ORIG_FORMS)].copy()
    s = s.sort_values(["archive", "adsh"], kind="mergesort")
    dup = s.duplicated("adsh", keep=False)
    n_dup = int(s.loc[dup, "adsh"].nunique())
    s = s.drop_duplicates("adsh", keep="first")
    return s.reset_index(drop=True), n_dup


# ----------------------------------------------------------------------------------------------- num
def _read_num(args):
    path, periods = args
    keep = []
    n_rows = 0
    with zipfile.ZipFile(path) as zf:
        it = pd.read_csv(_text(zf, "num.txt"), sep="\t", usecols=NUM_COLS, dtype=str, na_filter=False,
                         quoting=3, chunksize=1_000_000)
        for ch in it:
            n_rows += len(ch)
            ch = ch[ch["tag"].isin(TAGS) & (ch["uom"] == "USD") & (ch["coreg"] == "") & (ch["segments"] == "")]
            ch = ch[ch["qtrs"].isin(["1", "3", "4"])]
            per = ch["adsh"].map(periods)
            ch = ch[per.notna().values & (ch["ddate"].values == per.values)]
            keep.append(ch[["adsh", "tag", "version", "ddate", "qtrs", "value"]])
    return os.path.basename(path), n_rows, pd.concat(keep, ignore_index=True)


def load_num(raw, archives, orig, out):
    cache = os.path.join(out, "_cache")
    os.makedirs(cache, exist_ok=True)
    jobs, got = [], []
    for a in archives:
        cp = os.path.join(cache, f"num_{a}.csv.gz")
        if os.path.exists(cp):
            got.append(pd.read_csv(cp, dtype=str, na_filter=False))
            continue
        o = orig[orig["archive"] == a]
        jobs.append((os.path.join(raw, a + ".zip"), dict(zip(o["adsh"], o["period"]))))
    if jobs:
        with Pool(4) as p:
            for name, n, df in p.imap_unordered(_read_num, jobs):
                df.to_csv(os.path.join(cache, f"num_{name[:-4]}.csv.gz"), index=False)
                print(f"  num {name}: {n} rows scanned, {len(df)} kept", flush=True)
                got.append(df)
    num = pd.concat(got, ignore_index=True)
    num["qtrs"] = num["qtrs"].astype(int)
    num["value"] = pd.to_numeric(num["value"].replace("", np.nan))
    return num


def collapse_facts(num):
    """One value per (adsh, tag, qtrs); distinct non-null values -> conflict (value NaN)."""
    g = num.groupby(["adsh", "tag", "qtrs"], sort=False)["value"]
    res = g.agg(n_rows="size", n_distinct="nunique", value="first").reset_index()
    res["conflict"] = res["n_distinct"] > 1
    res["identical_dup"] = (res["n_rows"] > 1) & ~res["conflict"]
    res.loc[res["conflict"], "value"] = np.nan
    # note: 'first' in a groupby agg skips NaN
    return res


def pick_revenue(facts_long, qtrs):
    """First tag in priority order with any row at this qtrs; conflict on the chosen tag -> R noncomparable."""
    f = facts_long[(facts_long["qtrs"] == qtrs) & facts_long["tag"].isin(R_TAGS)].copy()
    f["prio"] = f["tag"].map({t: i for i, t in enumerate(R_TAGS)})
    f = f.sort_values(["adsh", "prio"]).drop_duplicates("adsh")
    return f.set_index("adsh")[["tag", "value", "conflict"]]


def build_facts(orig, fl):
    """facts.csv: one row per original submission."""
    f = orig.copy()
    ofl = fl[fl["tag"] == O_TAG]
    for q, nm in [(1, "q1"), (3, "q3"), (4, "q4")]:
        o = ofl[ofl["qtrs"] == q].set_index("adsh")
        f[f"O_{nm}"] = f["adsh"].map(o["value"])
        f[f"O_{nm}_conflict"] = f["adsh"].map(o["conflict"]).fillna(False).astype(bool)
        r = pick_revenue(fl, q)
        f[f"R_{nm}"] = f["adsh"].map(r["value"])
        f[f"R_{nm}_tag"] = f["adsh"].map(r["tag"])
        f[f"R_{nm}_conflict"] = f["adsh"].map(r["conflict"]).fillna(False).astype(bool)
    isk = f["form"] == "10-K"
    f["qtrs_used"] = np.where(isk, 4, 1)
    f["O"] = np.where(isk, f["O_q4"], f["O_q1"])
    f["O_conflict"] = np.where(isk, f["O_q4_conflict"], f["O_q1_conflict"])
    f["R"] = np.where(isk, f["R_q4"], f["R_q1"])
    f["rev_tag"] = np.where(isk, f["R_q4_tag"], f["R_q1_tag"])
    f["R_conflict"] = np.where(isk, f["R_q4_conflict"], f["R_q1_conflict"])
    f["O9m"] = np.where(isk, np.nan, f["O_q3"])
    f["R9m"] = np.where(isk, np.nan, f["R_q3"])
    f["rev_tag9m"] = np.where(isk, None, f["R_q3_tag"])
    f["O_annual"] = np.where(isk, f["O_q4"], np.nan)
    f["R_annual"] = np.where(isk, f["R_q4"], np.nan)
    idd = fl[fl["identical_dup"]].groupby("adsh").size()
    f["n_identical_dup_keys"] = f["adsh"].map(idd).fillna(0).astype(int)
    cnf = fl[fl["conflict"]].groupby("adsh").size()
    f["n_conflict_keys"] = f["adsh"].map(cnf).fillna(0).astype(int)
    return f


# ----------------------------------------------------------------------------------------------- fiscal position
def _months(ts):
    return ts.dt.year * 12 + ts.dt.month


def assign_positions(panel, anchors):
    """Fiscal position (1..4) for each original filing.

    Rule (one rule for all rows):
      10-K -> 4.
      10-Q -> month offset (mod 12) from the issuer's latest prior fiscal-year-end anchor (10-K/10-KT with period
              before q and filed on/before q's filed date); if no anchor, from the filing's own fye; offsets
              3/6/9 give 1/2/3. If that is unavailable or not a 10-Q position, fall back to fp (Q1..Q3).
              Otherwise unresolved (pos NaN).
    fp is recorded and disagreements flagged (pos_conflict).
    panel needs: cik, adsh, form, period_dt, filed, fp, fye. anchors needs: cik, period_dt, filed.
    """
    p = panel.copy()
    p["pos_fp"] = p["fp"].map(FP_POS)
    a = anchors[["cik", "period_dt", "filed"]].rename(columns={"period_dt": "a_period", "filed": "a_filed"})
    m = p[["adsh", "cik", "period_dt", "filed"]].merge(a, on="cik")
    m = m[(m["a_period"] < m["period_dt"]) & (m["a_filed"] <= m["filed"])]
    m = m.sort_values("a_period").drop_duplicates("adsh", keep="last").set_index("adsh")
    p["anchor_period"] = p["adsh"].map(m["a_period"])
    off_a = (_months(p["period_dt"]) - _months(p["anchor_period"])) % 12
    fye_m = pd.to_numeric(p["fye"].str[:2], errors="coerce")
    off_f = (p["period_dt"].dt.month - fye_m) % 12
    p["pos_anchor"] = off_a.map(OFF_POS)
    p["pos_fye"] = off_f.map(OFF_POS)
    spacing = p["pos_anchor"].where(p["anchor_period"].notna(), p["pos_fye"])
    src_sp = np.where(p["anchor_period"].notna(), "anchor_10K", "own_fye")
    isk = p["form"] == "10-K"
    ok_sp = spacing.isin([1, 2, 3])
    ok_fp = p["pos_fp"].isin([1, 2, 3])
    p["pos"] = np.where(isk, 4, np.where(ok_sp, spacing, np.where(ok_fp, p["pos_fp"], np.nan)))
    p["pos_source"] = np.where(isk, "form_10K", np.where(ok_sp, src_sp, np.where(ok_fp, "fp_fallback",
                                                                                     "unresolved")))
    p["pos_conflict"] = (p["pos_fp"].notna() & p["pos"].notna() & (p["pos_fp"] != p["pos"])) | \
                        (isk & spacing.notna() & (spacing != 4))
    return p


# ----------------------------------------------------------------------------------------------- matching
def match_rel(left, right, shift, win, suffix):
    """For each left row (index) find the unique right row of the same cik with pos == left.pos + shift (cyclic
    1..4) and period difference (right - left, days) within win. Never 'next available row'.
    Returns DataFrame indexed like left with <suffix>_idx (right index or NaN) and <suffix>_n (candidate count)."""
    L = left[["cik", "pos", "period_dt"]].dropna(subset=["pos"]).copy()
    L["tpos"] = ((L["pos"].astype(int) - 1 + shift) % 4) + 1
    L["lidx"] = L.index
    R = right[["cik", "pos", "period_dt"]].dropna(subset=["pos"]).copy()
    R["ridx"] = R.index
    R["pos"] = R["pos"].astype(int)
    m = L.merge(R, left_on=["cik", "tpos"], right_on=["cik", "pos"], suffixes=("", "_r"))
    d = (m["period_dt_r"] - m["period_dt"]).dt.days
    m = m[(d >= win[0]) & (d <= win[1])]
    n = m.groupby("lidx").size()
    first = m.drop_duplicates("lidx").set_index("lidx")["ridx"]
    res = pd.DataFrame(index=left.index)
    res[f"{suffix}_n"] = pd.Series(n).reindex(left.index).fillna(0).astype(int)
    res[f"{suffix}_idx"] = first.reindex(left.index).where(res[f"{suffix}_n"] == 1)
    return res


# ----------------------------------------------------------------------------------------------- quarters
def build_quarters(panel, ytd):
    """Standalone quarterly O and R per issuer x fiscal quarter.

    panel: one row per (cik, period) original filing with cik, adsh, form, pos, period_dt, filed, O, O_conflict,
           R, rev_tag, R_conflict, O9m (10-Q qtrs=3 O).
    ytd: long frame (adsh, tag, value, conflict) of qtrs=3 revenue values of 10-Qs (any R tag).
    """
    q = panel.copy()
    q["adsh_q3"] = None
    q["O_q"] = np.nan
    q["R_q"] = np.nan
    q["O_status"] = "ok"
    q["R_status"] = "ok"
    isq = q["form"] == "10-Q"
    # 10-Q: own qtrs=1 values
    q.loc[isq, "O_q"] = q.loc[isq, "O"]
    q.loc[isq, "R_q"] = q.loc[isq, "R"]
    q.loc[isq & q["O_conflict"].astype(bool), "O_status"] = "conflict"
    q.loc[isq & ~q["O_conflict"].astype(bool) & q["O"].isna(), "O_status"] = "missing_qtrs1"
    q.loc[isq & q["R_conflict"].astype(bool), "R_status"] = "conflict"
    q.loc[isq & ~q["R_conflict"].astype(bool) & q["R"].isna(), "R_status"] = "missing_qtrs1"
    # 10-K: Q4 = annual - own original Q3 10-Q nine-month YTD (same tag), Q3 filed on/before 10-K filed
    isk = q["form"] == "10-K"
    k = q[isk]
    q3c = q[(q["form"] == "10-Q") & (q["pos"] == 3)]
    mm = match_rel(k, q3c, -1, WIN_Q3_FOR_Q4, "q3")
    q3i = mm["q3_idx"]
    has = q3i.notna()
    q3_filed = pd.Series(pd.NaT, index=k.index, dtype="datetime64[ns]")
    q3_filed[has] = q.loc[q3i[has].astype(int), "filed"].values
    public = has & (q3_filed <= k["filed"])
    q3_adsh = pd.Series(None, index=k.index, dtype=object)
    q3_adsh[has] = q.loc[q3i[has].astype(int), "adsh"].values
    q.loc[k.index, "adsh_q3"] = q3_adsh.where(public)
    o9 = pd.Series(np.nan, index=k.index)
    o9[has] = q.loc[q3i[has].astype(int), "O9m"].values
    o9c = pd.Series(False, index=k.index)
    o9c[has] = q.loc[q3i[has].astype(int), "O9m_conflict"].astype(bool).values
    yt = ytd.set_index(["adsh", "tag"])
    key = list(zip(q3_adsh.fillna(""), k["rev_tag"].fillna("")))
    r9 = pd.Series(yt["value"].reindex(key).values, index=k.index, dtype=float)
    r9c = pd.Series(yt["conflict"].reindex(key).fillna(False).astype(bool).values, index=k.index)
    q.loc[k.index, "O9m_used"] = o9
    q.loc[k.index, "R9m_used"] = r9
    base_reason = np.where(mm["q3_n"] > 1, "q3_ambiguous", np.where(~has, "no_original_q3_10q",
                           np.where(~public, "q3_filed_after_10k", "")))
    o_reason = np.where(base_reason != "", base_reason,
                        np.where(k["O_conflict"].astype(bool), "conflict",
                                 np.where(k["O"].isna(), "annual_missing",
                                          np.where(o9c, "q3_ytd_conflict",
                                                   np.where(o9.isna(), "q3_ytd_missing", "ok")))))
    r_reason = np.where(base_reason != "", base_reason,
                        np.where(k["R_conflict"].astype(bool), "conflict",
                                 np.where(k["R"].isna(), "annual_missing",
                                          np.where(r9c, "q3_ytd_conflict",
                                                   np.where(r9.isna(), "q3_ytd_same_tag_missing", "ok")))))
    q.loc[k.index, "O_status"] = o_reason
    q.loc[k.index, "R_status"] = r_reason
    q.loc[k.index, "O_q"] = np.where(o_reason == "ok", k["O"].astype(float) - o9, np.nan).astype(float)
    q.loc[k.index, "R_q"] = np.where(r_reason == "ok", k["R"].astype(float) - r9, np.nan).astype(float)
    return q


# ----------------------------------------------------------------------------------------------- inputs / labels
def build_inputs(quarters, sic_ok, E, start=LAG_START):
    """quarters: output of build_quarters (+ sic, countryba). sic_ok: set of SIC codes accepted in >=1 version."""
    Q = quarters
    inp = Q[Q["filed"] >= start].copy()
    inp["T"] = inp["filed"] + pd.Timedelta(days=1)
    reasons = {c: pd.Series(False, index=inp.index) for c in INPUT_PRECEDENCE}
    reasons["before_origin_window"] = inp["T"] < ORIGIN
    reasons["after_origin_window"] = inp["T"] > E - pd.Timedelta(days=LABEL_DAYS)
    reasons["fiscal_position_unresolved"] = inp["pos"].isna()
    reasons["country_missing"] = inp["countryba"].fillna("") == ""
    reasons["foreign"] = (inp["countryba"].fillna("") != "") & (inp["countryba"] != "US")
    reasons["sic_missing"] = inp["sic"].fillna("") == ""
    reasons["sic_rejected_all"] = (inp["sic"].fillna("") != "") & ~inp["sic"].isin(sic_ok)
    reasons["O_unavailable"] = inp["O_q"].isna()
    reasons["R_unavailable"] = inp["R_q"].isna()
    reasons["nonpositive_R"] = inp["R_q"].notna() & (inp["R_q"] <= 0)
    inp["O"] = inp["O_q"]
    inp["R"] = inp["R_q"]
    for lag, shift, win in [("qm4", 0, WIN_QM4), ("qm3", 1, WIN_QM3)]:
        mm = match_rel(inp, Q, shift, win, lag)
        idx = mm[f"{lag}_idx"]
        has = idx.notna()
        src = Q.reindex(idx.fillna(-1).astype(int).values)
        src.index = inp.index
        lag_filed = src["filed"].where(has)
        public = has & (lag_filed <= inp["T"])
        reasons[f"missing_{lag}"] = ~has
        reasons[f"{lag}_not_public"] = has & ~public
        reasons[f"{lag}_noncomparable"] = public & (src["O_q"].isna() | src["R_q"].isna())
        reasons[f"nonpositive_R_{lag}"] = public & src["R_q"].notna() & (src["R_q"] <= 0)
        inp[f"O_{lag}"] = src["O_q"].where(public)
        inp[f"R_{lag}"] = src["R_q"].where(public)
        inp[f"adsh_{lag}"] = src["adsh"].where(public)
        inp[f"period_{lag}"] = src["period_dt"].where(public)
        inp[f"filed_{lag}"] = lag_filed.where(public)
    # q+1 already public at T: uses only filings filed on/before T (information available at T)
    mm = match_rel(inp, Q, 1, WIN_NEXT, "nx")
    idx = mm["nx_idx"]
    has = idx.notna()
    nf = pd.Series(pd.NaT, index=inp.index, dtype="datetime64[ns]")
    nf[has] = Q.loc[idx[has].astype(int), "filed"].values
    reasons["next_already_public"] = has & (nf <= inp["T"])
    r4 = inp["R_qm4"]
    inp["S"] = (inp["O"] - inp["O_qm4"]) / r4.where(r4 > 0)
    inp["margin"] = inp["O"] / inp["R"].where(inp["R"] > 0)
    inp["growth"] = inp["R"] / r4.where(r4 > 0) - 1
    inp["size"] = np.log(inp["R"].where(inp["R"] > 0))
    R = pd.DataFrame(reasons)[INPUT_PRECEDENCE]
    inp["input_status"] = R.idxmax(axis=1).where(R.any(axis=1), "eligible")
    inp["input_reasons"] = R.apply(lambda r: ";".join(c for c, v in r.items() if v), axis=1)
    return inp


def build_labels(inp, Q, periodic, E, low_days=None):
    """labels.csv rows keyed 1:1 to inputs (cik, adsh, period).
    periodic: frame (cik, filed) of all periodic filings (10-Q, 10-K, 10-QT, 10-KT incl. originals) through E."""
    lab = inp[["cik", "adsh", "period", "pos", "T", "O_qm3", "R_qm3", "adsh_qm3"]].copy()
    mm = match_rel(inp, Q, 1, WIN_NEXT, "nx")
    idx = mm["nx_idx"]
    has = idx.notna()
    src = Q.reindex(idx.fillna(-1).astype(int).values)
    src.index = inp.index
    lab["next_pos"] = ((inp["pos"].fillna(0).astype(int)) % 4 + 1).where(inp["pos"].notna())
    lab["next_n_candidates"] = mm["nx_n"]
    lab["adsh_next"] = src["adsh"].where(has)
    lab["next_form"] = src["form"].where(has)
    lab["next_period"] = src["period_dt"].where(has)
    lab["next_filed"] = src["filed"].where(has)
    lab["O_next"] = src["O_q"].where(has)
    lab["next_O_status"] = src["O_status"].where(has)
    lab["next_adsh_q3"] = src["adsh_q3"].where(has)
    deadline = lab["T"] + pd.Timedelta(days=LABEL_DAYS)
    # later periodic filings after T through E
    pf = periodic[["cik", "filed"]].merge(lab[["cik", "T"]].reset_index(), on="cik")
    later = pf[(pf["filed"] > pf["T"]) & (pf["filed"] <= E)].groupby("index").size()
    lab["n_later_periodic"] = later.reindex(lab.index).fillna(0).astype(int)
    st = np.select(
        [has & (lab["next_filed"] <= lab["T"]),
         has & ((lab["next_filed"] > deadline) | (lab["next_filed"] > E)),
         has & lab["O_next"].isna(),
         has,
         ~has & (lab["n_later_periodic"] > 0)],
        ["already_public", "late", "noncomparable", "scored", "missing"], default="exited")
    lab["label_status"] = st
    lab["window_censored"] = deadline > E
    ld = pd.DatetimeIndex(sorted(low_days if low_days is not None else []))
    end = deadline.where(deadline <= E, E)
    n_low = ld.searchsorted(end.values, side="right") - ld.searchsorted(lab["T"].values, side="right")
    lab["gap_days_in_window"] = n_low
    okY = (lab["label_status"] == "scored") & lab["O_qm3"].notna() & (lab["R_qm3"] > 0)
    lab["Y"] = np.where(okY, (lab["O_next"] - lab["O_qm3"]) / lab["R_qm3"].where(lab["R_qm3"] > 0), np.nan)
    lab["Y_available"] = okY
    return lab


# ----------------------------------------------------------------------------------------------- main
def fmt_dates(df, cols):
    for c in cols:
        if c in df:
            df[c] = pd.to_datetime(df[c]).dt.strftime("%Y-%m-%d")
    return df


def main(raw, out):
    os.makedirs(out, exist_ok=True)
    archives = archive_list(raw)
    print("archives:", archives[0], "..", archives[-1], len(archives))
    subs, meta = load_subs(raw, archives)
    E, Ejs = freeze_E(subs, archives, meta, out)          # frozen first
    print("E =", E.date())
    orig, n_dup_adsh = select_originals(subs)
    num = load_num(raw, archives, orig, out)
    fl = collapse_facts(num)
    facts = build_facts(orig, fl)
    facts["dup_adsh_across_archives"] = facts["adsh"].isin(
        subs[subs["form"].isin(ORIG_FORMS)].loc[lambda s: s.duplicated("adsh", keep=False), "adsh"])
    # duplicates of (cik, period) among originals: keep earliest filed/accepted
    facts = facts.sort_values(["cik", "period", "filed", "accepted", "adsh"], kind="mergesort")
    facts["n_orig_same_period"] = facts.groupby(["cik", "period"])["adsh"].transform("size")
    facts["kept_for_period"] = ~facts.duplicated(["cik", "period"], keep="first")
    out_cols = ["cik", "name", "adsh", "form", "fp", "fy", "fye", "period", "filed", "accepted", "sic", "countryba",
                "archive", "prevrpt", "qtrs_used", "O", "O_conflict", "R", "rev_tag", "R_conflict", "O9m",
                "O_q3_conflict", "R9m", "rev_tag9m", "R_q3_conflict", "O_annual", "R_annual",
                "n_identical_dup_keys", "n_conflict_keys", "dup_adsh_across_archives", "n_orig_same_period",
                "kept_for_period"]
    fo = facts[out_cols].copy()
    fo["filed"] = fo["filed"].dt.strftime("%Y-%m-%d")
    fo["period"] = pd.to_datetime(fo["period"], format="%Y%m%d").dt.strftime("%Y-%m-%d")
    fo.to_csv(os.path.join(out, "facts.csv"), index=False)
    print("facts rows", len(fo))

    anchors = subs[subs["form"].isin(ANCHOR_FORMS)].drop_duplicates("adsh")
    panel = facts[facts["kept_for_period"]].copy()
    panel = assign_positions(panel, anchors)
    panel = panel.rename(columns={"O_q3_conflict": "O9m_conflict"})
    ytd = fl[(fl["qtrs"] == 3) & fl["tag"].isin(R_TAGS)][["adsh", "tag", "value", "conflict"]]
    panel = panel.reset_index(drop=True)
    Q = build_quarters(panel, ytd)
    qcols = ["cik", "pos", "period", "form", "adsh", "adsh_q3", "filed", "fp", "fy", "pos_fp", "pos_anchor",
             "pos_fye", "pos_source", "pos_conflict", "anchor_period", "O_q", "R_q", "rev_tag", "O_status",
             "R_status", "O", "R", "O9m_used", "R9m_used", "n_orig_same_period", "sic", "countryba"]
    qo = Q[qcols].rename(columns={"O_q": "O_standalone", "R_q": "R_standalone", "O": "O_filing_value",
                                  "R": "R_filing_value"}).copy()
    fmt_dates(qo, ["period", "filed", "anchor_period"])
    qo.to_csv(os.path.join(out, "quarters.csv"), index=False)
    print("quarters rows", len(qo))

    sm = pd.read_csv(os.path.join(os.path.abspath(raw), "..", "..", "industry", "sic_to_wage.csv"), dtype=str)
    sic_ok = set(sm.loc[sm["status"] == "accepted", "sic"])
    inp = build_inputs(Q, sic_ok, E)
    icols = ["cik", "adsh", "period", "pos", "form", "filed", "T", "sic", "countryba", "O", "R", "rev_tag",
             "O_qm4", "R_qm4", "adsh_qm4", "period_qm4", "filed_qm4", "O_qm3", "R_qm3", "adsh_qm3", "period_qm3",
             "filed_qm3", "S", "margin", "growth", "size", "pos_source", "pos_conflict", "input_status",
             "input_reasons"]
    io_ = fmt_dates(inp[icols].copy(), ["period", "filed", "T", "period_qm4", "filed_qm4", "period_qm3",
                                          "filed_qm3"])
    io_.to_csv(os.path.join(out, "inputs.csv"), index=False)
    print("inputs rows", len(io_))

    periodic = subs[subs["form"].isin(PERIODIC_FORMS)].drop_duplicates("adsh")[["cik", "filed"]]
    low_days = [pd.Timestamp(d) for a in Ejs["archives"].values() for d in a["coverage_gap_days"]
                if pd.Timestamp(d) >= LAG_START]
    lab = build_labels(inp, Q, periodic, E, low_days)
    lcols = ["cik", "adsh", "period", "pos", "T", "next_pos", "next_n_candidates", "adsh_next", "next_form",
             "next_period", "next_filed", "next_adsh_q3", "O_next", "next_O_status", "O_qm3", "R_qm3", "Y",
             "Y_available", "label_status", "window_censored", "gap_days_in_window", "n_later_periodic"]
    lo = fmt_dates(lab[lcols].copy(), ["period", "T", "next_period", "next_filed"])
    lo.to_csv(os.path.join(out, "labels.csv"), index=False)
    print("labels rows", len(lo))

    write_counts(out, subs, orig, n_dup_adsh, facts, Q, inp, lab, E, Ejs)


def write_counts(out, subs, orig, n_dup_adsh, facts, Q, inp, lab, E, Ejs):
    rows = []

    def add(section, key, val):
        rows.append({"section": section, "key": key, "value": val})

    add("sub", "submissions_all_forms", len(subs))
    add("sub", "original_10Q_10K_unique_adsh", len(orig))
    add("sub", "adsh_in_two_archives", n_dup_adsh)
    add("sub", "amendments_10Q/A_10K/A", int(subs["form"].isin(["10-Q/A", "10-K/A"]).sum()))
    add("sub", "transition_10QT_10KT", int(subs["form"].isin(["10-QT", "10-KT"]).sum()))
    add("facts", "orig_filings_sharing_cik_period_dropped", int((~facts["kept_for_period"]).sum()))
    add("facts", "filings_with_conflict_keys", int((facts["n_conflict_keys"] > 0).sum()))
    add("panel", "issuer_quarters", len(Q))
    add("panel", "issuers", int(Q["cik"].nunique()))
    for k, v in Q["pos_source"].value_counts().items():
        add("panel_pos_source", k, int(v))
    add("panel", "pos_conflict_rows", int(Q["pos_conflict"].sum()))
    for k, v in Q["O_status"].value_counts().items():
        add("panel_O_status", k, int(v))
    for k, v in Q["R_status"].value_counts().items():
        add("panel_R_status", k, int(v))
    for k, v in Q["rev_tag"].fillna("none").value_counts().items():
        add("panel_rev_tag", k, int(v))
    nx = match_rel(Q, Q, 1, WIN_NEXT, "nx")
    add("panel", "consecutive_pairs_q_to_q+1", int(nx["nx_idx"].notna().sum()))
    add("inputs", "rows", len(inp))
    for k, v in inp["input_status"].value_counts().items():
        add("input_status", k, int(v))
    el = inp["input_status"] == "eligible"
    add("inputs", "eligible_issuers", int(inp.loc[el, "cik"].nunique()))
    for k, v in lab["label_status"].value_counts().items():
        add("label_status_all_rows", k, int(v))
    le = lab[el.values]
    for k, v in le["label_status"].value_counts().items():
        add("label_status_eligible", k, int(v))
    add("label_status_eligible", "Y_available", int(le["Y_available"].sum()))
    g = le["gap_days_in_window"] > 0
    add("label_gap", "eligible_rows_label_window_overlaps_coverage_gap", int(g.sum()))
    for k, v in le.loc[g, "label_status"].value_counts().items():
        add("label_gap_status_eligible", k, int(v))
    for k, v in le.loc[~g, "label_status"].value_counts().items():
        add("label_nogap_status_eligible", k, int(v))
    # diagnostic: lag missing although an amendment exists for that period (original absent from FSDS)
    am = subs[subs["form"].isin(["10-K/A", "10-Q/A"])][["cik", "period_dt"]].drop_duplicates()
    for lag, win in [("qm4", WIN_QM4), ("qm3", WIN_QM3)]:
        mi = inp[inp["input_reasons"].str.contains(f"missing_{lag}")][["cik", "period_dt"]].reset_index()
        mm = mi.merge(am, on="cik", suffixes=("", "_a"))
        d = (mm["period_dt_a"] - mm["period_dt"]).dt.days
        add("diagnostic", f"missing_{lag}_rows", len(mi))
        add("diagnostic", f"missing_{lag}_rows_with_amendment_filed_for_that_period",
            int(mm.loc[(d >= win[0]) & (d <= win[1]), "index"].nunique()))
    # reconciliation with prior 67,417 filings / 5,041 issuers
    win = (inp["filed"] >= "2012-01-01") & (inp["filed"] <= "2018-12-31")
    dom = inp["countryba"] == "US"
    sicn = pd.to_numeric(inp["sic"], errors="coerce")
    nonfin = sicn.notna() & ~sicn.between(6000, 6799)
    S_ok = inp["S"].notna()
    variants = {
        "A_filed2012-2018_US_SICnot6000-6799_S": win & dom & nonfin & S_ok,
        "B_A_plus_SIC_accepted_by_mapping": win & dom & nonfin & S_ok &
                                            ~inp["input_reasons"].str.contains("sic_"),
        "D_A_and_T_in_[origin,E-180]": win & dom & nonfin & S_ok & (inp["T"] >= ORIGIN) &
                                       (inp["T"] <= E - pd.Timedelta(days=LABEL_DAYS)),
        "E_eligible": el,
    }
    for k, m in variants.items():
        add("reconcile", k + "_filings", int(m.sum()))
        add("reconcile", k + "_issuers", int(inp.loc[m, "cik"].nunique()))
    c = pd.DataFrame(rows)
    c.to_csv(os.path.join(out, "counts.csv"), index=False)
    md = ["# Accounting panel: counts (generated by code/accounting.py)", "",
          f"E = {Ejs['E']} (max filed in 2018q4 sub.txt); E-180 = {Ejs['E_minus_180']}; "
          f"earliest origin {Ejs['earliest_origin']}.", "",
          "| section | key | value |", "|---|---|---|"]
    md += [f"| {r.section} | {r.key} | {r.value} |" for r in c.itertuples()]
    md += ["", "Business days with zero filings per archive (Mon-Fri, excl. US federal holidays):", "",
           ", ".join(f"{a}: {n}" for a, n in Ejs["gap_summary"].items()), "",
           "Low-coverage business days since 2011 (" + Ejs["low_coverage_definition"] + "):", "",
           ", ".join(d for a in Ejs["archives"].values() for d in a["low_coverage_business_days"] if d >= "2011"),
           "", "Coverage gaps (" + Ejs["coverage_gap_definition"] + "): " + json.dumps(Ejs["coverage_gap_spans"])]
    with open(os.path.join(out, "RESULT.md"), "w") as fh:
        fh.write("\n".join(md) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -I code/accounting.py raw/fsds out/acct")
    main(sys.argv[1], sys.argv[2])
