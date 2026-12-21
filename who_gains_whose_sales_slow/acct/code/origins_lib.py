"""Pure functions for the origin / label build (PROTOCOL.md section 3 of this study). No file access.

panel columns used: cik, adsh, form, period_dt, filed, pos, R, O, R_status, O_status, qlen, qlen_raw.
All dates are pandas Timestamps (date precision). T = filed + 1 calendar day (end of that day, ET).
"""
import numpy as np
import pandas as pd

# windows in days: period end of the target row minus period end of q (protocol section 3)
WIN = {"qm1": (-100, -80), "qm2": (-195, -170), "qm4": (-380, -350), "qm5": (-475, -440),
       "q1": (80, 100), "q2": (170, 195)}
SHIFT = {"qm1": -1, "qm2": -2, "qm4": 0, "qm5": -1, "q1": 1, "q2": 2}   # fiscal-position shift (cyclic), diagnostic
QM3_WIN_FROM_QM4 = (80, 100)       # q-3 = the quarter following q-4
T_LO, T_HI = pd.Timestamp("2012-04-01"), pd.Timestamp("2018-03-31")
MIN_REV = 10_000_000.0
LEN_OK = (84, 98)
LEN_TOL = 5
DEFAULT_Q = 91
LABEL_DAYS = 270
E_DATE = pd.Timestamp("2018-12-31")

REASONS = [
    "pos_unresolved", "R_q_unavailable", "nonpositive_R_q", "O_q_unavailable", "irregular_length_q",
    "length_unknown_q",
    "missing_qm1", "ambiguous_qm1", "qm1_not_public", "qm1_noncomparable", "nonpositive_R_qm1",
    "missing_qm4", "ambiguous_qm4", "qm4_not_public", "qm4_noncomparable", "R_qm4_below_10m",
    "missing_qm5", "ambiguous_qm5", "qm5_not_public", "qm5_noncomparable", "R_qm5_below_10m",
    "missing_qm2", "ambiguous_qm2", "qm2_not_public", "qm2_noncomparable", "R_qm2_below_10m",
    "position_mismatch",
    "length_unknown_g0", "weeks_mismatch_g0", "length_unknown_g1", "weeks_mismatch_g1",
    "q1_already_public", "timing_T_after_q1_end",
]


def link(left, right, win):
    """For each left row find rows of `right` with the same cik whose period end minus the left period end (days)
    is within win (inclusive). Never 'next available': a unique candidate is linked, none -> NaN, 2+ -> n>1 and NaN.
    Returns DataFrame indexed like `left`: idx (position label in right, NaN if none/ambiguous), n."""
    L = left[["cik", "period_dt"]].copy()
    L["lidx"] = left.index
    Rr = right[["cik", "period_dt"]].copy()
    Rr["ridx"] = right.index
    m = L.merge(Rr, on="cik", suffixes=("", "_r"))
    d = (m["period_dt_r"] - m["period_dt"]).dt.days
    m = m[(d >= win[0]) & (d <= win[1])]
    n = m.groupby("lidx").size()
    first = m.drop_duplicates("lidx").set_index("lidx")["ridx"]
    out = pd.DataFrame(index=left.index)
    out["n"] = n.reindex(left.index).fillna(0).astype(int)
    out["idx"] = first.reindex(left.index).where(out["n"] == 1)
    return out


def pos_expected(pos, shift):
    return ((pos - 1 + shift) % 4) + 1


def public_before_T(link_filed, T):
    """Public-before-T guard: the input filing's EDGAR filing date must be on or before the calendar date of T
    (T = end of the origin's filing date + 1 day)."""
    return link_filed.notna() & (link_filed <= T)


def predicted_q1_end(period_q, period_qm4, period_qm3):
    """End of q+1 from the known calendar: period(q) + [period(q-3) - period(q-4)] if q-3 known, else +91."""
    step = (period_qm3 - period_qm4).dt.days
    step = step.where(period_qm3.notna() & period_qm4.notna(), DEFAULT_Q)
    return period_q + pd.to_timedelta(step, unit="D")


def timing_ok(T, period_q, period_qm4, period_qm3):
    """T inside q+1 and strictly before q+2 begins <=> period(q) < T <= predicted end of q+1."""
    end = predicted_q1_end(period_q, period_qm4, period_qm3)
    return (T > period_q) & (T <= end), end


def weeks_comparable(len_a, len_b):
    """Returns (known, ok): |len_a - len_b| <= 5 days."""
    known = len_a.notna() & len_b.notna()
    ok = known & ((len_a - len_b).abs() <= LEN_TOL)
    return known, ok


def build_origins(P, t_lo=T_LO, t_hi=T_HI):
    """P: panel (index unique). Returns origins frame (one row per panel row with T in [t_lo, t_hi]) with linked
    inputs, computed g0/g1/size/m/dm, reasons and input_status (first failing reason in REASONS order)."""
    P = P.copy()
    P["T"] = P["filed"] + pd.Timedelta(days=1)
    o = P[(P["T"] >= t_lo) & (P["T"] <= t_hi)].copy()
    reasons = {r: pd.Series(False, index=o.index) for r in REASONS}
    reasons["pos_unresolved"] = o["pos"].isna()
    reasons["R_q_unavailable"] = o["R"].isna()
    reasons["nonpositive_R_q"] = o["R"].notna() & (o["R"] <= 0)
    reasons["O_q_unavailable"] = o["O"].isna()
    lenq = o["qlen"]
    raw = o["qlen_raw"]
    reasons["irregular_length_q"] = (lenq.notna() & ((lenq < LEN_OK[0]) | (lenq > LEN_OK[1]))) | \
                                    (lenq.isna() & raw.notna() & ((raw < LEN_OK[0]) | (raw > LEN_OK[1])))
    reasons["length_unknown_q"] = lenq.isna() & ~reasons["irregular_length_q"]
    lens = {}
    for lag in ["qm1", "qm4", "qm5", "qm2"]:
        lk = link(o, P, WIN[lag])
        idx = lk["idx"]
        has = idx.notna()
        src = P.reindex(idx.fillna(-1).astype(int).values)
        src.index = o.index
        filed = src["filed"].where(has)
        pub = public_before_T(filed, o["T"])
        reasons[f"missing_{lag}"] = (lk["n"] == 0)
        reasons[f"ambiguous_{lag}"] = (lk["n"] > 1)
        reasons[f"{lag}_not_public"] = has & ~pub
        need_O = lag == "qm4"
        bad = src["R"].isna() | (src["O"].isna() if need_O else False)
        reasons[f"{lag}_noncomparable"] = pub & bad
        if lag != "qm1":
            reasons[f"R_{lag}_below_10m"] = pub & src["R"].notna() & (src["R"] < MIN_REV)
        else:
            reasons["nonpositive_R_qm1"] = pub & src["R"].notna() & (src["R"] <= 0)
        for c in ["adsh", "period_dt", "filed", "R", "O", "qlen", "pos"]:
            o[f"{c}_{lag}"] = src[c].where(has)
        # values are exposed only if the input was public by T
        for c in ["R", "O"]:
            o[f"{c}_{lag}"] = o[f"{c}_{lag}"].where(pub)
        o[f"public_{lag}"] = pub
        o[f"n_cand_{lag}"] = lk["n"]
        reasons["position_mismatch"] |= has & src["pos"].notna() & o["pos"].notna() & \
            (src["pos"] != pos_expected(o["pos"], SHIFT[lag]))
    # g0 / g1 comparability of quarter lengths
    k0, ok0 = weeks_comparable(o["qlen"], o["qlen_qm4"])
    k1, ok1 = weeks_comparable(o["qlen_qm1"], o["qlen_qm5"])
    reasons["length_unknown_g0"] = ~k0
    reasons["weeks_mismatch_g0"] = k0 & ~ok0
    reasons["length_unknown_g1"] = ~k1
    reasons["weeks_mismatch_g1"] = k1 & ~ok1
    # q-3 (quarter after q-4) and q+1 public status, timing rule
    m3 = link(o.assign(period_dt=o["period_dt_qm4"]), P, QM3_WIN_FROM_QM4)
    i3 = m3["idx"]
    o["period_dt_qm3"] = P["period_dt"].reindex(i3.fillna(-1).astype(int).values).set_axis(o.index).where(i3.notna())
    ok_t, end1 = timing_ok(o["T"], o["period_dt"], o["period_dt_qm4"], o["period_dt_qm3"])
    o["q1_end_predicted"] = end1
    reasons["timing_T_after_q1_end"] = ~ok_t
    n1 = link(o, P, WIN["q1"])
    f1 = P["filed"].reindex(n1["idx"].fillna(-1).astype(int).values).set_axis(o.index).where(n1["idx"].notna())
    o["q1_filed"] = f1
    o["q1_adsh"] = P["adsh"].reindex(n1["idx"].fillna(-1).astype(int).values).set_axis(o.index).where(n1["idx"].notna())
    reasons["q1_already_public"] = f1.notna() & (f1 <= o["T"])
    # features (only from inputs public by T)
    o["g0"] = 100 * (o["R"] / o["R_qm4"].where(o["R_qm4"] > 0) - 1)
    o["g1"] = 100 * (o["R_qm1"] / o["R_qm5"].where(o["R_qm5"] > 0) - 1)
    o["size"] = np.log(o["R"].where(o["R"] > 0))
    o["m"] = o["O"] / o["R"].where(o["R"] > 0)
    o["dm"] = o["m"] - o["O_qm4"] / o["R_qm4"].where(o["R_qm4"] > 0)
    R = pd.DataFrame(reasons)[REASONS]
    o["input_status"] = R.idxmax(axis=1).where(R.any(axis=1), "eligible")
    o["input_reasons"] = R.apply(lambda r: ";".join(c for c, v in r.items() if v), axis=1)
    return o, R


def build_labels(o, P, later_periodic, holes=None, e_date=E_DATE):
    """Outcome side. o: origins (from build_origins). P: panel. later_periodic: DataFrame(cik, filed) of every
    periodic filing (10-Q/10-K/10-QT/10-KT, originals and amendments) in the EDGAR index through e_date.
    Returns labels frame keyed by (cik, adsh)."""
    lab = o[["cik", "adsh", "T", "period_dt", "R_qm2", "qlen_qm2", "adsh_qm2"]].copy()
    lk = link(o, P, WIN["q2"])
    idx = lk["idx"]
    has = idx.notna()
    src = P.reindex(idx.fillna(-1).astype(int).values)
    src.index = o.index
    for c, n in [("adsh", "q2_adsh"), ("period_dt", "q2_period"), ("filed", "q2_filed"), ("R", "R_q2"),
                 ("O", "O_q2"), ("qlen", "qlen_q2"), ("R_status", "q2_R_status")]:
        lab[n] = src[c].where(has)
    lab["n_cand_q2"] = lk["n"]
    deadline = o["T"] + pd.Timedelta(days=LABEL_DAYS)
    lab["deadline"] = deadline
    lp = later_periodic[["cik", "filed"]].drop_duplicates()
    mm = lp.merge(o[["cik", "T"]].reset_index(), on="cik")
    n_later = mm[(mm["filed"] > mm["T"]) & (mm["filed"] <= e_date)].groupby("index").size()
    lab["n_later_periodic"] = n_later.reindex(o.index).fillna(0).astype(int)
    known, ok = weeks_comparable(lab["qlen_q2"], lab["qlen_qm2"])
    status = pd.Series("scored", index=o.index, dtype=object)
    reason = pd.Series("", index=o.index, dtype=object)

    def setif(cond, st, why):
        nonlocal status, reason
        m = cond & (status == "scored")
        status = status.mask(m, st)
        reason = reason.mask(m, why)

    nof = lk["n"] == 0
    setif(nof & (lab["n_later_periodic"] == 0), "exited", "no_later_periodic_filing")
    hole = pd.Series(False, index=o.index)
    if holes is not None and len(holes):
        hh = holes[["cik", "filed"]].merge(o[["cik", "T"]].reset_index(), on="cik")
        hh = hh[(hh["filed"] > hh["T"]) & (hh["filed"] <= hh["T"] + pd.Timedelta(days=LABEL_DAYS))]
        hole = pd.Series(o.index.isin(hh["index"]), index=o.index)
    setif(nof & hole, "missing", "unresolved_hole_in_window")
    setif(nof, "missing", "no_filing_for_q2")
    setif(lk["n"] > 1, "noncomparable", "ambiguous_q2_link")
    late = has & ((lab["q2_filed"] > deadline) | (lab["q2_filed"] > e_date))
    setif(late, "late", "filed_after_270_days_or_E")
    setif(has & (lab["q2_filed"] <= o["T"]), "noncomparable", "q2_filed_on_or_before_T")
    setif(has & lab["R_q2"].isna(), "noncomparable", "R_q2_unavailable")
    setif(has & lab["R_q2"].notna() & (lab["R_q2"] <= 0), "noncomparable", "R_q2_nonpositive")
    setif(has & ~known, "noncomparable", "length_unknown")
    setif(has & known & ~ok, "noncomparable", "week_length_mismatch")
    setif(has & (lab["R_qm2"].isna() | (lab["R_qm2"] <= 0)), "noncomparable", "R_qm2_unavailable")
    lab["label_status"] = status
    lab["label_reason"] = reason
    sc = status == "scored"
    lab["Y"] = np.where(sc, 100 * (lab["R_q2"] / lab["R_qm2"].where(lab["R_qm2"] > 0) - 1), np.nan)
    lab["label_filed"] = lab["q2_filed"].where(sc)
    return lab
