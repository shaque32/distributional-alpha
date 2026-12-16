"""Real-time panel construction for H-rates_front_end-01 (independent final replication)."""
from __future__ import annotations

import calendar
import datetime as dt

import numpy as np
import pandas as pd

import data

SERIES = {
    "d1_current": "LEU0252911200",   # first decile, full-time wage and salary workers 16+, NSA, quarterly
    "median_current": "LEU0252881500",  # median, same universe
    "core_cpi": "CUUR0000SA0L1E",    # CPI-U all items less food and energy, U.S. city average, NSA
    "head_cpi": "CUUR0000SA0",       # CPI-U all items, NSA
    "payrolls": "CES0000000001",     # total nonfarm employment, SA (current vintage)
    "unrate": "LNS14000000",         # unemployment rate 16+, SA (current vintage)
}
QUARTER_MONTHS = (1, 4, 7, 10)
STD_MIN_OBS = 8          # judgment call J3
WINSOR_SD = 3.0
C_THRESHOLD = 3.0
DEV_LAST_TARGET_DATE = dt.date(2023, 12, 31)


def last_weekday(year: int, month: int) -> dt.date:
    d = dt.date(year, month, calendar.monthrange(year, month)[1])
    while d.weekday() >= 5:
        d -= dt.timedelta(days=1)
    return d


def decision_dates(first_year: int = 1985, last: dt.date = dt.date(2023, 12, 31)) -> list[dt.date]:
    out = []
    for y in range(first_year, last.year + 1):
        for m in QUARTER_MONTHS:
            d = last_weekday(y, m)
            if d <= last:
                out.append(d)
    return out


def latest_published(release: pd.Series, t: dt.date):
    """Latest reference period whose release date is strictly before decision date t."""
    ok = release[release < t]
    return ok.index.max() if len(ok) else None


def build(std_min_obs: int = STD_MIN_OBS, earnings_vintage: str = "first_print",
          c_rule: str = "published_rounded") -> tuple[pd.DataFrame, dict]:
    audit: dict = {}

    # ------------------------------------------------------------------ yields
    gsw = data.load_gsw()
    audit["gsw_first_date"] = str(gsw.index.min())
    audit["gsw_last_date_read"] = str(gsw.index.max())
    dates = decision_dates()
    gsw_dates = np.array(gsw.index)
    rows, fallback = [], []
    mats = [0.25 * k for k in range(1, 21)]
    max_param_gap = 0.0
    for t in dates:
        use = t
        if t not in gsw.index or not np.isfinite(gsw.loc[t, ["SVENY01", "SVENY02", "BETA0", "TAU1"]].astype(float)).all():
            prior = gsw_dates[gsw_dates < t]
            prior = [d for d in prior[-10:] if np.isfinite(gsw.loc[d, ["SVENY01", "SVENY02"]].astype(float)).all()]
            if not prior or (t - prior[-1]).days > 7:
                continue
            use = prior[-1]
            fallback.append((str(t), str(use)))
        r = gsw.loc[use]
        rec = {"date": t, "curve_date": use}
        for n in mats:
            rec[f"y{int(round(n * 100)):03d}"] = data.svensson_yield(r, n)
        for n in (1, 2, 3, 4, 5):
            pub = r[f"SVENY0{n}"]
            rec[f"pub_y{n}"] = pub
            if np.isfinite(pub):
                max_param_gap = max(max_param_gap, abs(pub - rec[f"y{n * 100:03d}"]))
        rows.append(rec)
    yc = pd.DataFrame(rows).set_index("date")
    audit["decision_dates_with_curve_fallback"] = fallback
    audit["max_abs_gap_param_vs_published_zero_yield_pct"] = max_param_gap

    idx = list(yc.index)
    pos = {d: i for i, d in enumerate(idx)}

    def at(d, k):  # row k quarters after decision date d, or None
        i = pos[d] + k
        if i < 0 or i >= len(idx):
            return None
        a, b = idx[pos[d]], idx[i]
        if (b.year - a.year) * 12 + (b.month - a.month) != 3 * k:
            return None
        return idx[i]

    panel = pd.DataFrame(index=yc.index)
    y1, y2 = yc["pub_y1"], yc["pub_y2"]
    rx12, rxbar, incr = {}, {}, {j: {} for j in (1, 2, 3, 4)}
    for t in idx:
        t4 = at(t, 4)
        if t4 is None or t4 > DEV_LAST_TARGET_DATE:
            continue
        rx12[t] = 2 * y2[t] - y1[t4] - y1[t]
        rxbar[t] = np.mean([n * yc.loc[t, f"pub_y{n}"] - (n - 1) * yc.loc[t4, f"pub_y{n - 1}"] - y1[t]
                            for n in (2, 3, 4, 5)])
        # news increments d_j(t), j = 1..4 (sum to rx12 up to rounding of the published columns)
        f_prev = 2 * yc.loc[t, "y200"] - yc.loc[t, "y100"]
        for j in (1, 2, 3, 4):
            tj = at(t, j)
            long_m, short_m = 2 - j / 4, 1 - j / 4
            f_now = long_m * yc.loc[tj, f"y{int(round(long_m * 100)):03d}"]
            if short_m > 0:
                f_now -= short_m * yc.loc[tj, f"y{int(round(short_m * 100)):03d}"]
            incr[j][t] = -(f_now - f_prev)
            f_prev = f_now
    panel["rx12"] = pd.Series(rx12)
    panel["rxbar"] = pd.Series(rxbar)
    for j in (1, 2, 3, 4):
        panel[f"d{j}"] = pd.Series(incr[j])
    gap = (panel[["d1", "d2", "d3", "d4"]].sum(axis=1, min_count=4) - panel["rx12"]).abs().max()
    audit["max_abs_gap_sum_of_increments_vs_rx12_pct"] = float(gap)
    panel["lag_rx"] = [rx12.get(at(t, -4)) if at(t, -4) is not None else np.nan for t in idx]
    panel["slope"] = yc["pub_y2"] - yc["y025"]
    panel["f1"] = yc["pub_y1"]
    for n in (2, 3, 4, 5):
        panel[f"f{n}"] = n * yc[f"pub_y{n}"] - (n - 1) * yc[f"pub_y{n - 1}"]

    # ------------------------------------------------------------------ release calendars
    rel_cpi = data.monthly_release_dates("BLS_CPI/release_archive_cpi/*")
    rel_emp = data.monthly_release_dates("BLS_CES_PAYROLLS/release_archive_empsit/*")
    rel_wk = data.quarterly_release_dates("BLS_CPS_WEEKLY_EARNINGS_DECILES/release_archive_wkyeng/*")
    audit["release_calendar_first_reference_period"] = {
        "cpi": str(rel_cpi.index.min()), "empsit": str(rel_emp.index.min()), "wkyeng": str(rel_wk.index.min())}

    # ------------------------------------------------------------------ macro series
    cpi = data.load_bls_series("BLS_CPI/cu_data_20_USCommoditiesServicesSpecial/*",
                               [SERIES["core_cpi"], SERIES["head_cpi"]])
    core = data.monthly_series(cpi, SERIES["core_cpi"])
    head = data.monthly_series(cpi, SERIES["head_cpi"])
    ces = data.load_bls_series("BLS_CES_PAYROLLS/ce_data_00a_TotalNonfarm_Employment/*", [SERIES["payrolls"]])
    pay = data.monthly_series(ces, SERIES["payrolls"])
    ln = data.load_bls_series("BLS_CPS_UNEMPLOYMENT/ln_data_1_AllData/*", [SERIES["unrate"]])
    unrate = data.monthly_series(ln, SERIES["unrate"])

    core12 = 100 * (core / core.shift(12) - 1)
    head12 = 100 * (head / head.shift(12) - 1)
    pay12 = 100 * np.log(pay / pay.shift(12))
    core12_pub = np.floor(core12 * 10 + 0.5 + 1e-9) / 10  # BLS publishes the 12-month change to one decimal

    # ------------------------------------------------------------------ weekly earnings: first prints
    fp = data.load_first_prints()
    le = data.load_bls_series("BLS_CPS_WEEKLY_EARNINGS_DECILES/le_data_1_AllData/*",
                              [SERIES["d1_current"], SERIES["median_current"]])
    d1_cur = data.quarterly_series(le, SERIES["d1_current"])
    med_cur = data.quarterly_series(le, SERIES["median_current"])
    cmp = pd.DataFrame({"d1_first_print": fp["d1"], "d1_current": d1_cur, "median_first_print": fp["median"],
                        "median_current": med_cur}).dropna()
    rev_d1 = cmp[cmp.d1_first_print != cmp.d1_current]
    rev_med = cmp[cmp.median_first_print != cmp.median_current]
    cal_mismatch = [str(q) for q, r in fp.iterrows() if rel_wk.get(q) != r["release_date_from_filename"]]
    audit["precondition_decile_history"] = {
        "current_vintage_first_quarter_first_decile": str(d1_cur.index.min()),
        "current_vintage_first_quarter_median": str(med_cur.index.min()),
        "first_print_archive_first_quarter": str(fp.index.min()),
        "first_print_archive_last_quarter_read": str(fp.index.max()),
        "n_first_print_releases_parsed": int(len(fp)),
        "n_quarters_compared": int(len(cmp)),
        "first_decile_revised_quarters": [str(q) for q in rev_d1.index],
        "median_revised_quarters": [str(q) for q in rev_med.index],
        "max_abs_revision_first_decile_usd": float((cmp.d1_current - cmp.d1_first_print).abs().max()),
        "max_abs_revision_median_usd": float((cmp.median_current - cmp.median_first_print).abs().max()),
        "values_are_revised": bool(len(rev_d1) or len(rev_med)),
        "last_revised_quarter": str(max(list(rev_d1.index) + list(rev_med.index))) if (len(rev_d1) or len(rev_med)) else None,
        "release_dates_filename_vs_index_mismatches": cal_mismatch,
        "action": "first prints archived and used for every quarter (levels at both ends of the 4-quarter change)",
    }
    rel_fp = fp["release_date_from_filename"]

    if earnings_vintage == "first_print":
        d1_q, med_q = fp["d1"].astype(float), fp["median"].astype(float)
        w_raw_q = -100 * (np.log(d1_q / d1_q.shift(4)) - np.log(med_q / med_q.shift(4)))
        medg_q = 100 * np.log(med_q / med_q.shift(4))
    elif earnings_vintage == "vintage_at_t_2003_break":
        # sensitivity only: from the 2003-04-17 release ("all data revised back to January 2000") the year-ago
        # level is the revised (current-vintage) value; before it, first prints.
        d1_q, med_q = fp["d1"].astype(float), fp["median"].astype(float)
        d1_lag = d1_q.shift(4).copy(); med_lag = med_q.shift(4).copy()
        for q in fp.index:
            if q >= pd.Period("2003Q1", freq="Q") and (q - 4) in d1_cur.index:
                d1_lag[q] = d1_cur[q - 4]; med_lag[q] = med_cur[q - 4]
        w_raw_q = -100 * (np.log(d1_q / d1_lag) - np.log(med_q / med_lag))
        medg_q = 100 * np.log(med_q / med_lag)
    else:
        raise ValueError(earnings_vintage)
    w_raw_q = w_raw_q.dropna(); medg_q = medg_q.dropna()
    # recursive standardization over the published history (expanding mean and SD, ddof = 1), winsorized at 3 SD
    exp_mean = w_raw_q.expanding(min_periods=std_min_obs).mean()
    exp_sd = w_raw_q.expanding(min_periods=std_min_obs).std(ddof=1)
    w_z_q = ((w_raw_q - exp_mean) / exp_sd).clip(-WINSOR_SD, WINSOR_SD)
    audit["w_raw_first_quarter"] = str(w_raw_q.index.min())
    audit["w_z_first_quarter"] = str(w_z_q.dropna().index.min())
    audit["n_quarters_winsorized"] = int(((w_raw_q - exp_mean) / exp_sd).abs().gt(WINSOR_SD).sum())

    # ------------------------------------------------------------------ real-time alignment
    recs = []
    for t in idx:
        rec = {"date": t}
        m_cpi = latest_published(rel_cpi, t)
        m_emp = latest_published(rel_emp, t)
        q_wk = latest_published(rel_fp, t)
        if m_cpi is not None and m_cpi in core12.index and np.isfinite(core12[m_cpi]):
            rec.update(cpi_ref=str(m_cpi), cpi_release=rel_cpi[m_cpi], cpi_core=core12[m_cpi],
                       cpi_head=head12[m_cpi], cpi_core_published=core12_pub[m_cpi])
            v = core12_pub[m_cpi] if c_rule == "published_rounded" else core12[m_cpi]
            rec["C"] = int(v > C_THRESHOLD)
            rec["C_unrounded_rule"] = int(core12[m_cpi] > C_THRESHOLD)
        if m_emp is not None and m_emp in pay12.index and np.isfinite(pay12[m_emp]):
            rec.update(emp_ref=str(m_emp), emp_release=rel_emp[m_emp], payroll_g=pay12[m_emp], unrate=unrate[m_emp])
        if q_wk is not None and q_wk in w_z_q.index and np.isfinite(w_z_q[q_wk]):
            rec.update(wk_ref=str(q_wk), wk_release=rel_fp[q_wk], W_raw=w_raw_q[q_wk], W=w_z_q[q_wk],
                       med_g=medg_q[q_wk])
        recs.append(rec)
    rt = pd.DataFrame(recs).set_index("date")
    panel = panel.join(rt)
    panel["WC"] = panel["W"] * (1 - panel["C"])
    panel.index = pd.Index(panel.index, name="date")

    need = ["rx12", "rxbar", "d1", "d2", "d3", "d4", "lag_rx", "slope", "f1", "f2", "f3", "f4", "f5",
            "payroll_g", "unrate", "cpi_head", "cpi_core", "med_g", "C", "W", "WC"]
    sample = panel.dropna(subset=need).copy()
    # contiguity check (quarterly, no gaps)
    q = [d.year * 4 + (d.month - 1) // 3 for d in sample.index]
    audit["sample_is_contiguous_quarterly"] = bool(all(b - a == 1 for a, b in zip(q[:-1], q[1:])))
    sample["qidx"] = q
    audit["holdout_guard"] = dict(data.GUARD)
    audit["latest_reference_periods_used"] = {
        "cpi": str(sample["cpi_ref"].max()), "empsit": str(sample["emp_ref"].max()),
        "wkyeng": str(sample["wk_ref"].max()), "last_origin": str(sample.index.max()),
        "last_target_realization_date": str(max(d for d in idx if d <= DEV_LAST_TARGET_DATE))}
    return sample, audit
