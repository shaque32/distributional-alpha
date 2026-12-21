"""Guarded joins: origins x D vintage x customer assignment x CE weights -> model/out/frame.csv.

Input side only. labels.csv is never opened here.

Usage:
  python3 join.py [--assignments PATH [PATH ...]] [--origins ...] [--vintage ...] [--ce ...] [--out DIR]
Default assignments: customer/assignments_final.csv if it exists, else the union of GROUP_A and GROUP_B
assignments.csv.
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402


# --------------------------------------------------------------------------------------------- loaders

def load_origins(path):
    o = pd.read_csv(path, dtype={"cik": "int64", "adsh": str, "fp": str, "q1_adsh_if_public": str})
    return o


def load_vintage(path, overrides=None):
    v = pd.read_csv(path, dtype={"release_date": str, "values_public_from": str})
    overrides = C.VINTAGE_PUBLIC_OVERRIDES if overrides is None else overrides
    v["public_from_raw"] = v["values_public_from"]
    for rel, pub in overrides.items():
        m = v["release_date"] == rel
        if m.any():
            v.loc[m, "values_public_from"] = pub
    v["release_date"] = pd.to_datetime(v["release_date"])
    v["values_public_from"] = pd.to_datetime(v["values_public_from"], errors="coerce")
    v["usable"] = v["usable"].astype(str).str.lower() == "true"
    v = v.sort_values("release_date").reset_index(drop=True)
    assert v["release_date"].is_unique, "duplicate release dates in vintage file"
    for c, src in C.CONTROL_SRC.items():
        v[c] = v[src]
    return v


def load_assignments(paths):
    frames = []
    for p in paths:
        a = pd.read_csv(p, dtype=str, keep_default_na=False, na_values=[""])
        a["assign_source"] = os.path.relpath(p, C.ROOT)
        frames.append(a)
    a = pd.concat(frames, ignore_index=True)
    need = {"cik", "adsh", "filed", "category", "decision"}
    missing = need - set(a.columns)
    if missing:
        raise ValueError(f"assignment file lacks columns {missing}")
    if "flags" not in a.columns:
        a["flags"] = ""
    if "period" not in a.columns:
        a["period"] = ""
    a["flags"] = a["flags"].fillna("")
    a["cik"] = a["cik"].astype("int64")
    a["filed"] = pd.to_datetime(a["filed"])
    a["period"] = pd.to_datetime(a["period"], errors="coerce")
    a["decision"] = a["decision"].str.strip().str.lower()
    dup = a.duplicated(["cik", "adsh"], keep=False)
    if dup.any():
        # identical duplicates across files are harmless; conflicting ones are an error
        d = a[dup].groupby(["cik", "adsh"])[["decision", "category"]].nunique()
        if (d > 1).any().any():
            raise ValueError("conflicting duplicate assignment rows for the same accession")
        a = a.drop_duplicates(["cik", "adsh"], keep="first")
    return a.reset_index(drop=True)


def load_ce(path):
    ce = pd.read_csv(path)
    assert ce["category"].is_unique
    assert set(ce["necessity"].unique()) <= {0, 1}
    return ce[["category", "H", "necessity"]]


# --------------------------------------------------------------------------------------------- guards

def attach_D(dates, vintage):
    """For each calendar date t (Series of Timestamps), take the latest release with release_date <= t.
    No substitution: if that release is unusable or its values are not yet public on t, the row gets a reason.
    Returns a DataFrame aligned with `dates` with D, controls, release info and 'd_reason' ('' if ok)."""
    rel = vintage["release_date"].values.astype("datetime64[ns]")
    t = pd.to_datetime(dates).values.astype("datetime64[ns]")
    idx = np.searchsorted(rel, t, side="right") - 1
    out = pd.DataFrame(index=dates.index)
    out["d_release_date"] = pd.NaT
    out["d_public_from"] = pd.NaT
    out["d_ref_quarter"] = None
    for c in ["D"] + C.CONTROLS:
        out[c] = np.nan
    reason = np.array([""] * len(dates), dtype=object)
    has = idx >= 0
    reason[~has] = "d_no_release_before_T"
    vi = vintage.iloc[np.where(has, idx, 0)].reset_index(drop=True)
    vi.index = dates.index
    out.loc[has, "d_release_date"] = vi.loc[has, "release_date"]
    out.loc[has, "d_public_from"] = vi.loc[has, "values_public_from"]
    out.loc[has, "d_ref_quarter"] = vi.loc[has, "latest_reference_quarter"]
    tt = pd.Series(pd.to_datetime(dates).values, index=dates.index)
    unusable = has & ~vi["usable"].values
    reason[unusable & (reason == "")] = "d_release_unusable"
    notpub = has & ~unusable & ~(vi["values_public_from"] <= tt).values
    reason[notpub & (reason == "")] = "d_release_not_yet_public"
    ok = reason == ""
    for c in ["D"] + C.CONTROLS:
        out.loc[ok, c] = vi.loc[ok, c].astype(float)
    vals_bad = ok & ~np.isfinite(out[["D"] + C.CONTROLS].astype(float).values).all(axis=1)
    reason[vals_bad] = "d_values_missing"
    out["d_reason"] = reason
    ok = reason == ""
    # guard assertions: release dated on or before T, values public on or before T
    assert (out.loc[ok, "d_release_date"] <= tt[ok]).all()
    assert (out.loc[ok, "d_public_from"] <= tt[ok]).all()
    return out


def attach_assignment(ciks, dates, assign, stale_days=C.STALE_DAYS):
    """At calendar date t, the issuer's latest listed 10-K filed on or before t decides (PROTOCOL 7.2).
    accept -> its category; reject -> excluded; older than stale_days at t -> excluded (stale).
    Several listed 10-Ks on the same latest filing date: they must agree, else excluded (conflict)."""
    res = pd.DataFrame(index=ciks.index)
    cols = ["a_adsh", "a_filed", "a_period", "a_decision", "category", "a_flags", "assign_source"]
    for c in cols:
        res[c] = None
    res["a_age_days"] = np.nan
    reason = pd.Series("", index=ciks.index, dtype=object)
    by_cik = {k: g.sort_values(["filed", "period", "adsh"]).reset_index(drop=True)
              for k, g in assign.groupby("cik")}
    tt = pd.to_datetime(dates)
    for i in ciks.index:
        g = by_cik.get(int(ciks[i]))
        if g is None:
            reason[i] = "issuer_not_in_assignments"
            continue
        t = tt[i]
        elig = g[g["filed"] <= t]
        if elig.empty:
            reason[i] = "no_listed_10k_on_or_before_T"
            continue
        last = elig["filed"].max()
        same = elig[elig["filed"] == last]
        if same["decision"].nunique() > 1 or (same.loc[same["decision"] == "accept", "category"].nunique() > 1):
            reason[i] = "assignment_conflict_same_day"
            row = same.iloc[-1]
        else:
            row = same.iloc[-1]
        res.at[i, "a_adsh"] = row["adsh"]
        res.at[i, "a_filed"] = row["filed"]
        res.at[i, "a_period"] = row["period"]
        res.at[i, "a_decision"] = row["decision"]
        res.at[i, "category"] = row["category"]
        res.at[i, "a_flags"] = row["flags"]
        res.at[i, "assign_source"] = row["assign_source"]
        age = (t - row["filed"]).days
        res.at[i, "a_age_days"] = age
        if reason[i]:
            continue
        if age > stale_days:
            reason[i] = "assignment_stale_over_400d"
        elif row["decision"] != "accept":
            reason[i] = "assignment_reject" if row["decision"] == "reject" else "assignment_decision_" + str(row["decision"])
        elif not isinstance(row["category"], str) or not row["category"]:
            reason[i] = "assignment_accept_without_category"
    res["a_reason"] = reason
    ok = reason == ""
    a_f = pd.to_datetime(res.loc[ok, "a_filed"])
    assert (a_f <= tt[ok]).all(), "assignment 10-K filed after T"
    assert (res.loc[ok, "a_age_days"] <= stale_days).all()
    return res


def newer_unlisted_10k(ciks, dates, a_filed, cand10k, assign):
    """Flag (not a filter): a candidate 10-K of the issuer filed after the assignment 10-K and on or before T
    that is absent from the assignment list (PROTOCOL 2 'until its next 10-K' vs 7.2 'latest listed')."""
    listed = set(assign["adsh"])
    c = cand10k[~cand10k["adsh"].isin(listed)]
    by = {k: g["filed"].values.astype("datetime64[ns]") for k, g in c.groupby("cik")}
    out = np.zeros(len(ciks), dtype=bool)
    tt = pd.to_datetime(dates).values.astype("datetime64[ns]")
    af = pd.to_datetime(a_filed).values.astype("datetime64[ns]")
    for j, (k, t, f) in enumerate(zip(ciks.values, tt, af)):
        arr = by.get(int(k))
        if arr is not None and not np.isnat(f):
            out[j] = bool(((arr > f) & (arr <= t)).any())
    return out


def check_origin_inputs(e):
    """Every accounting input is dated <= T: T = filed + 1 day; lag filings filed on or before q's filing."""
    T = pd.to_datetime(e["T"])
    filed = pd.to_datetime(e["filed"])
    assert ((T - filed).dt.days == 1).all(), "T must be filed + 1 calendar day"
    for lag in ["qm1", "qm2", "qm4", "qm5"]:
        f = pd.to_datetime(e[f"filed_{lag}"])
        assert f.notna().all(), f"missing filed_{lag} on an eligible origin"
        assert (f < T).all(), f"filed_{lag} not before T"
    assert ((T >= C.WINDOW_START) & (T <= C.WINDOW_END)).all(), "T outside the eligible window"
    q1 = e["q1_adsh_if_public"]
    assert (q1.isna() | (q1.astype(str).str.len() == 0)).all(), "q+1 already public at T"


def growth_in_pp(df):
    """PROTOCOL 7.4 requires g0, g1 in percentage points (same units as Y). 7.4 states origins.csv stores
    fractions; the stored values are checked against the revenue columns and converted only if they are
    fractions. Returns (g0_pp, g1_pp, units_found)."""
    pp0 = 100.0 * (df["R_q"].astype(float) / df["R_qm4"].astype(float) - 1)
    pp1 = 100.0 * (df["R_qm1"].astype(float) / df["R_qm5"].astype(float) - 1)
    g0, g1 = df["g0"].astype(float), df["g1"].astype(float)
    tol = 1e-9
    if np.allclose(g0, pp0, rtol=0, atol=tol) and np.allclose(g1, pp1, rtol=0, atol=tol):
        return g0, g1, "percentage_points"
    if np.allclose(100 * g0, pp0, rtol=0, atol=tol) and np.allclose(100 * g1, pp1, rtol=0, atol=tol):
        return 100 * g0, 100 * g1, "fractions"
    raise ValueError("g0/g1 match neither 100[R(q)/R(q-4)-1] nor its fraction")


# --------------------------------------------------------------------------------------------- main

def build_frame(origins, vintage, assign, ce, cand10k=None):
    counts = []
    excl = []

    def log(step, df):
        counts.append({"step": step, "rows": len(df), "issuers": int(df["cik"].nunique()),
                       "categories": int(df["category"].nunique()) if "category" in df else None})

    def drop(df, mask, reason_series, step):
        bad = df.loc[mask, ["cik", "adsh", "T"]].copy()
        bad["reason"] = reason_series[mask].values if hasattr(reason_series, "values") else reason_series
        bad["step"] = step
        excl.append(bad)
        return df.loc[~mask].copy()

    df = origins.copy()
    log("origins.csv rows (T in 2012-04-01..2018-03-31)", df)
    st = df["input_status"].astype(str)
    df = drop(df, st != "eligible", "input_status:" + st, "input_status == eligible")
    log("input_status == eligible", df)
    check_origin_inputs(df)
    df["Tdate"] = pd.to_datetime(df["T"]).dt.normalize()
    inwin = (df["Tdate"] >= C.WINDOW_START) & (df["Tdate"] <= C.WINDOW_END)
    df = drop(df, ~inwin, pd.Series("T_outside_window", index=df.index), "T window")
    log("T in 2012-04-01..2018-03-31", df)

    # D vintage
    dv = attach_D(df["Tdate"], vintage)
    df = pd.concat([df, dv], axis=1)
    for r in ["d_no_release_before_T", "d_release_unusable", "d_release_not_yet_public", "d_values_missing"]:
        m = df["d_reason"] == r
        df = drop(df, m, df["d_reason"], "D vintage")
        log(f"D vintage: drop {r}", df)

    # assignment
    asg = attach_assignment(df["cik"], df["Tdate"], assign)
    df = pd.concat([df, asg], axis=1)
    for r in ["issuer_not_in_assignments", "no_listed_10k_on_or_before_T", "assignment_conflict_same_day",
              "assignment_stale_over_400d", "assignment_reject"]:
        m = df["a_reason"] == r
        df = drop(df, m, df["a_reason"], "assignment")
        log(f"assignment: drop {r}", df)
    m = df["a_reason"] != ""
    df = drop(df, m, df["a_reason"], "assignment")
    log("assignment: drop other assignment reasons", df)

    # CE weights
    df = df.merge(ce, on="category", how="left", validate="many_to_one")
    m = df["H"].isna() | df["necessity"].isna()
    df = drop(df, m, pd.Series("category_not_in_dictionary", index=df.index), "CE weights")
    log("category in CE dictionary (H, necessity)", df)

    # features
    df["g0"], df["g1"], units = growth_in_pp(df)
    fin = np.isfinite(df[C.CONT].astype(float).values).all(axis=1)
    df = drop(df, ~fin, pd.Series("feature_not_finite", index=df.index), "features")
    log("finite g0, g1, size, m, dm", df)
    bad_fp = ~df["fp"].isin(C.FQ)
    df = drop(df, bad_fp, pd.Series("fiscal_quarter_unknown", index=df.index), "features")
    log("fiscal quarter known", df)

    df["flag_b_descriptive_single_category"] = df["a_flags"].fillna("").str.contains("b_descriptive_single_category")
    df["flag_alcohol_undisclosed"] = df["a_flags"].fillna("").str.contains("alcohol_undisclosed")
    if cand10k is not None:
        df["newer_unlisted_10k"] = newer_unlisted_10k(df["cik"], df["Tdate"], df["a_filed"], cand10k, assign)
    else:
        df["newer_unlisted_10k"] = False

    # final guard: every input dated <= T
    T = df["Tdate"]
    assert (pd.to_datetime(df["filed"]) < pd.to_datetime(df["T"])).all()
    assert (df["d_release_date"] <= T).all() and (df["d_public_from"] <= T).all()
    assert (pd.to_datetime(df["a_filed"]) <= T).all()
    assert (df["a_age_days"] <= C.STALE_DAYS).all()

    keep = ["cik", "name", "adsh", "form", "fp", "fy", "period", "filed", "T", "sic", "source",
            "g0", "g1", "size", "m", "dm",
            "d_release_date", "d_public_from", "d_ref_quarter", "D"] + C.CONTROLS + [
            "a_adsh", "a_filed", "a_period", "a_age_days", "category", "H", "necessity",
            "flag_b_descriptive_single_category", "flag_alcohol_undisclosed", "newer_unlisted_10k",
            "a_flags", "assign_source"]
    frame = df[keep].sort_values(["T", "cik", "adsh"]).reset_index(drop=True)
    for c in ["d_release_date", "d_public_from", "a_filed", "a_period"]:
        frame[c] = pd.to_datetime(frame[c]).dt.strftime("%Y-%m-%d")
    assert not frame.duplicated(["cik", "adsh"]).any()
    exclusions = pd.concat(excl, ignore_index=True) if excl else pd.DataFrame()
    counts = pd.DataFrame(counts)
    counts["removed"] = (counts["rows"].shift(1) - counts["rows"]).fillna(0).astype(int)
    return frame, counts, exclusions


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--origins", default=C.DEFAULT_ORIGINS)
    ap.add_argument("--vintage", default=C.DEFAULT_VINTAGE)
    ap.add_argument("--ce", default=C.DEFAULT_CE)
    ap.add_argument("--assignments", nargs="+", default=None,
                    help="assignment CSV(s); default assignments_final.csv if present, else GROUP_A+GROUP_B union")
    ap.add_argument("--cand10k", default=C.DEFAULT_CAND_10K)
    ap.add_argument("--out", default=os.path.join(C.MODEL, "out"))
    a = ap.parse_args(argv)
    if a.assignments is None:
        a.assignments = [C.DEFAULT_ASSIGN_FINAL] if os.path.exists(C.DEFAULT_ASSIGN_FINAL) else C.DEFAULT_ASSIGN_UNION
    os.makedirs(a.out, exist_ok=True)

    origins = load_origins(a.origins)
    vintage = load_vintage(a.vintage)
    assign = load_assignments(a.assignments)
    ce = load_ce(a.ce)
    cand = None
    if a.cand10k and os.path.exists(a.cand10k):
        cand = pd.read_csv(a.cand10k, dtype={"adsh": str})
        cand["cik"] = cand["cik"].astype("int64")
        cand["filed"] = pd.to_datetime(cand["filed"])

    frame, counts, excl = build_frame(origins, vintage, assign, ce, cand)
    _, _, units = growth_in_pp(origins[origins["input_status"] == "eligible"])
    frame.to_csv(os.path.join(a.out, "frame.csv"), index=False)
    counts.to_csv(os.path.join(a.out, "join_counts.csv"), index=False)
    excl.to_csv(os.path.join(a.out, "join_exclusions.csv"), index=False)
    meta = {
        "inputs": {p: C.sha256_file(p) for p in [a.origins, a.vintage, a.ce] + list(a.assignments)
                   + ([a.cand10k] if cand is not None else [])},
        "vintage_public_overrides": C.VINTAGE_PUBLIC_OVERRIDES,
        "g0_g1_units_in_origins_csv": units,
        "frame_rows": len(frame), "frame_issuers": int(frame["cik"].nunique()),
        "frame_categories": sorted(frame["category"].unique().tolist()),
        "rows_by_category": frame["category"].value_counts().to_dict(),
        "flag_newer_unlisted_10k_rows": int(frame["newer_unlisted_10k"].sum()),
        "flag_b_descriptive_single_category_rows": int(frame["flag_b_descriptive_single_category"].sum()),
        "flag_alcohol_undisclosed_rows": int(frame["flag_alcohol_undisclosed"].sum()),
        "frame_sha256": C.sha256_file(os.path.join(a.out, "frame.csv")),
    }
    with open(os.path.join(a.out, "join_meta.json"), "w") as f:
        json.dump(meta, f, indent=1, default=str)
    print(counts.to_string(index=False))
    print(json.dumps({k: meta[k] for k in ["frame_rows", "frame_issuers", "flag_newer_unlisted_10k_rows"]}))


if __name__ == "__main__":
    main()
