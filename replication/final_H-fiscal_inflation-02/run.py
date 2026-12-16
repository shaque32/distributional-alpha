"""Final independent replication of H-fiscal_inflation-02 (frozen confirmatory test C2).

Usage:  python3 -I replication/final_H-fiscal_inflation-02/run.py [workspace]

Inputs: the registry row and frozen card/mapping for H-fiscal_inflation-02, the frozen C1 card it
references, governance/policy_cycles.yaml, and official raw files under data/raw_ro.
Development sample only; nothing dated 2024-01-01 or later is parsed. No network access.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import rt_data as rd  # noqa: E402
import stats as st  # noqa: E402

HYP = "H-fiscal_inflation-02"
C1 = "H-rates_front_end-01"
DEV_TARGET_END = dt.date(2023, 12, 31)          # C1 card: targets realised by 2023-12-31
LAST_ORIGIN_YM = (2022, 10)                     # C1 card: origins through 2022-10
DECISION_MONTHS = (1, 4, 7, 10)
NW_LAGS = 6                                     # C1 card: "lag at least 6 quarters"
MIN_NONOVERLAP_K0 = 10                          # C1 card: first forecast origin rule
CORE_THRESHOLD = 3.0
ALPHA = 0.05

# My own resolution of the frozen mapping's symbolic names to official series (no original code read).
CE_ITEM = {"FOOD_HOME": "FOODHOME", "NATURAL_GAS": "NATRLGAS", "ELECTRICITY": "ELECTRIC",
           "FUEL_OIL_OTHER": "OTHRFUEL", "GASOLINE": "GASOIL", "RENTED_DWELLINGS": "RNTDWELL",
           "TOTAL": "TOTALEXP"}
CE_QUINT = {"Q1": "02", "Q5": "06"}
CPI_ID = {"CPI_U_NSA_FOOD_HOME": "CUUR0000SAF11", "CPI_U_NSA_HH_ENERGY": "CUUR0000SAH21",
          "CPI_U_NSA_MOTOR_FUEL": "CUUR0000SETB", "CPI_U_NSA_RENT_PRIMARY": "CUUR0000SEHA",
          "CPI_U_NSA_LESS_FOOD_SHELTER_ENERGY": "CUUR0000SA0L12E", "CPI_U_NSA_ENERGY": "CUUR0000SA0E",
          "CPI_U_NSA_CORE": "CUUR0000SA0L1E", "CPI_U_NSA_HEADLINE": "CUUR0000SA0"}
CPI_FILE = {"CUUR0000SAF11": "cu_data_11_USFoodBeverage", "CUUR0000SAH21": "cu_data_12_USHousing",
            "CUUR0000SEHA": "cu_data_12_USHousing", "CUUR0000SETB": "cu_data_14_USTransportation",
            "CUUR0000SA0L12E": "cu_data_20_USCommoditiesServicesSpecial",
            "CUUR0000SA0E": "cu_data_20_USCommoditiesServicesSpecial",
            "CUUR0000SA0L1E": "cu_data_20_USCommoditiesServicesSpecial",
            "CUUR0000SA0": "cu_data_20_USCommoditiesServicesSpecial"}
PAYROLL_ID, UNEMP_ID, MEDIAN_ID, DECILE_ID = "CES0000000001", "LNS14000000", "LEU0252881500", "LEU0252911200"

BASE_C1 = ["const", "rx_lag", "slope_2y_3m", "cp_factor", "payroll_g12", "unemp", "cpi_headline_12m",
           "cpi_core_12m", "median_earn_g4q", "K"]
BASE_C2 = BASE_C1 + ["cpi_energy_12m", "gap_x_K"]
FULL_C2 = BASE_C2 + ["q", "q_x_K"]
CP_COLS = ["const", "y1", "f2", "f3", "f4", "f5"]


def jclean(o):
    if isinstance(o, dict):
        return {str(k): jclean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jclean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if not math.isfinite(float(o)) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, (dt.date, dt.datetime)):
        return o.isoformat()
    return o


def svensson_yield(p: dict, n: float) -> float:
    """Continuously compounded zero-coupon yield at maturity n (years) from GSW parameters."""
    b0, b1, b2, b3, t1, t2 = p["BETA0"], p["BETA1"], p["BETA2"], p["BETA3"], p["TAU1"], p["TAU2"]
    x1 = n / t1
    a1 = (1 - math.exp(-x1)) / x1
    y = b0 + b1 * a1 + b2 * (a1 - math.exp(-x1))
    if b3 != 0 and t2 > 0:
        x2 = n / t2
        y += b3 * ((1 - math.exp(-x2)) / x2 - math.exp(-x2))
    return y


# =============================================================================== data assembly
def build_grid():
    grid = [rd.last_business_day(y, m) for y in range(1988, 2024) for m in DECISION_MONTHS]
    return [d for d in grid if d <= DEV_TARGET_END]


def precondition_ce(store, mapping, grid, log):
    """Card precondition, evaluated before any target (yield-curve) data are loaded."""
    rel, info = rd.ce_annual_release_dates(store.path("BLS_CE_QUINTILE_SHARES", "release_archive_cesan"))
    items = sorted({i for g in mapping["groups"].values() for i in g["ce_items"]} | {mapping["total_item"]})
    sids = {(it, q): "CXU%sLB01%sM" % (CE_ITEM[it], CE_QUINT[q]) for it in items for q in ("Q1", "Q5")}
    last_origin = rd.last_business_day(*LAST_ORIGIN_YM)
    ce_vals, dropped = rd.read_bls_series(store.path("BLS_CE_QUINTILE_SHARES", "cx_data_1_AllData"),
                                          set(sids.values()), last_origin, "A")
    years_complete = sorted(y for y in range(1980, 2023)
                            if all((y, 1) in ce_vals[s] for s in sids.values()))
    documented = sorted(y for y in years_complete if y in rel)
    undocumented = sorted(y for y in years_complete if y not in rel)
    first_pub = min(rel[y] for y in documented)
    usable = [d for d in grid if first_pub < d <= last_origin]
    # non-overlapping origins: decision dates at least 12 months apart, greedy from the first usable one
    nonoverlap = usable[0::4]
    status = "met" if len(nonoverlap) >= 10 else "not_met_downgrade_to_exploratory"
    out = {
        "text": "CE income-quintile tables with documented publication dates exist back far enough to give "
                "ten non-overlapping origins",
        "status": status,
        "checked_before_target_data_load": True,
        "ce_survey_years_with_all_mapped_series": [years_complete[0], years_complete[-1]],
        "documented_publication_dates": {str(y): rel[y].isoformat() for y in documented},
        "survey_years_without_documented_publication_date_not_used": undocumented,
        "first_documented_publication": first_pub.isoformat(),
        "first_usable_decision_date_for_q": usable[0].isoformat(),
        "n_decision_dates_with_documented_table": len(usable),
        "n_non_overlapping_origins_available": len(nonoverlap),
        "required": 10,
        "caveats": [
            "Publication dates are those of the annual CE news release (cesan) in the stored BLS archive index; the "
            "index documents the release date, not which tables each release carried.",
            "Values are the current LABSTAT vintage of each annual table; first-print vintages are not stored.",
            "Quintile columns for 1984-2003 cover complete income reporters (per the frozen mapping note).",
        ],
        "archive_parse": info,
        "ce_series_resolved": {"%s_%s" % k: v for k, v in sids.items()},
        "ce_lines_past_cutoff_dropped_unparsed": dropped,
    }
    log.append("precondition evaluated (status=%s) before target load" % status)
    return out, rel, ce_vals, sids


def load_predictors(store, log):
    last_origin = rd.last_business_day(*LAST_ORIGIN_YM)
    notes = {}
    cpi_rel, notes["cpi_archive"] = rd.monthly_release_dates(store.path("BLS_CPI", "release_archive_cpi"), "cpi")
    emp_rel, notes["empsit_archive"] = rd.monthly_release_dates(
        store.path("BLS_CES_PAYROLLS", "release_archive_empsit"), "empsit")
    wk_rel, notes["wkyeng_archive"] = rd.quarterly_release_dates(
        store.path("BLS_CPS_WEEKLY_EARNINGS_DECILES", "release_archive_wkyeng"))
    cpi = {}
    by_file = {}
    for sid, kind in CPI_FILE.items():
        by_file.setdefault(kind, set()).add(sid)
    dropped = 0
    for kind, sids in by_file.items():
        vals, d = rd.read_bls_series(store.path("BLS_CPI", kind), sids, last_origin, "M")
        dropped += d
        for s in sids:
            cpi[s] = rd.RealTimeSeries(vals[s], cpi_rel, "M", s)
    v, d = rd.read_bls_series(store.path("BLS_CES_PAYROLLS", "ce_data_00a_TotalNonfarm_Employment"),
                              {PAYROLL_ID}, last_origin, "M")
    dropped += d
    payroll = rd.RealTimeSeries(v[PAYROLL_ID], emp_rel, "M", PAYROLL_ID)
    v, d = rd.read_bls_series(store.path("BLS_CPS_UNEMPLOYMENT", "ln_data_1_AllData"), {UNEMP_ID}, last_origin, "M")
    dropped += d
    unemp = rd.RealTimeSeries(v[UNEMP_ID], emp_rel, "M", UNEMP_ID)
    v, d = rd.read_bls_series(store.path("BLS_CPS_WEEKLY_EARNINGS_DECILES", "le_data_1_AllData"),
                              {MEDIAN_ID, DECILE_ID}, last_origin, "Q")
    dropped += d
    median = rd.RealTimeSeries(v[MEDIAN_ID], wk_rel, "Q", MEDIAN_ID)
    decile = rd.RealTimeSeries(v[DECILE_ID], wk_rel, "Q", DECILE_ID)
    notes["predictor_lines_past_cutoff_dropped_unparsed"] = dropped
    log.append("predictors loaded (reference periods <= %s)" % last_origin)
    return cpi, payroll, unemp, median, decile, notes


def pct12(series, key):
    prev = series.shift(key, 12 if series.freq == "M" else 4)
    return 100.0 * (series.values[key] / series.values[prev] - 1.0)


def log_growth(series, key):
    prev = series.shift(key, 12 if series.freq == "M" else 4)
    return 100.0 * math.log(series.values[key] / series.values[prev])


def build_predictor_panel(grid, mapping, ce_rel, ce_vals, ce_sids, cpi, payroll, unemp, median, decile):
    last_origin = rd.last_business_day(*LAST_ORIGIN_YM)
    rows = []
    core = cpi[CPI_ID["CPI_U_NSA_CORE"]]
    ce_years = sorted(y for y in ce_rel if all((y, 1) in ce_vals[s] for s in ce_sids.values()))
    for pos, t in enumerate(grid):
        if t > last_origin:
            continue
        r = {"pos": pos, "date": t}
        # ---- CPI block (one release calendar for all CPI-U series)
        km = core.latest_before(t)
        r["cpi_ref_month"] = "%d-%02d" % km
        r["cpi_pub_basis"] = core.basis[km]
        pi = {name: pct12(cpi[sid], km) for name, sid in CPI_ID.items()}
        r["cpi_core_12m"], r["cpi_headline_12m"] = pi["CPI_U_NSA_CORE"], pi["CPI_U_NSA_HEADLINE"]
        r["cpi_energy_12m"] = pi[mapping["energy_baseline"]]
        r["K"] = 1.0 if r["cpi_core_12m"] > CORE_THRESHOLD else 0.0
        gap = float(np.mean([pi[c] for c in mapping["unweighted_gap"]["components"]])) - pi[mapping["unweighted_gap"]["minus"]]
        r["gap"], r["gap_x_K"] = gap, gap * r["K"]
        # ---- labour block
        kp = payroll.latest_before(t)
        r["payroll_ref_month"], r["payroll_pub_basis"] = "%d-%02d" % kp, payroll.basis[kp]
        r["payroll_g12"] = log_growth(payroll, kp)
        ku = unemp.latest_before(t)
        r["unemp"] = unemp.values[ku]
        kq = median.latest_before(t)
        r["earn_ref_quarter"], r["earn_pub_basis"] = "%dQ%d" % kq, median.basis[kq]
        r["median_earn_g4q"] = log_growth(median, kq)
        # C1's W would be defined here (used only to date the alternative sample reading; W itself is not used)
        kd = decile.latest_before(t)
        r["c1_W_defined"] = bool(kd is not None and decile.shift(kd, 4) in decile.values)
        # ---- CE shares: latest annual table with a documented publication date strictly before t
        avail = [y for y in ce_years if ce_rel[y] < t]
        if avail:
            y = max(avail, key=lambda yy: ce_rel[yy])
            r["ce_table_year"], r["ce_pub_date"] = y, ce_rel[y]
            diff_total, q = 0.0, 0.0
            for gname, g in mapping["groups"].items():
                w = {}
                for qq in ("Q1", "Q5"):
                    tot = ce_vals[ce_sids[(mapping["total_item"], qq)]][(y, 1)]
                    w[qq] = sum(ce_vals[ce_sids[(it, qq)]][(y, 1)] for it in g["ce_items"]) / tot
                d = w[mapping["quintiles"]["low"]] - w[mapping["quintiles"]["high"]]
                r["dw_" + gname] = d
                diff_total += d
                q += d * pi[g["cpi"]]
            r["dw_residual"] = -diff_total          # residual share = 1 - sum of group shares, for both quintiles
            q += -diff_total * pi[mapping["residual"]["cpi"]]
            r["q"], r["q_x_K"] = q, q * r["K"]
        else:
            r["ce_table_year"], r["q"], r["q_x_K"] = None, float("nan"), float("nan")
        rows.append(r)
    return rows


def add_yields(rows, grid, gsw, log):
    """Targets and curve-based baseline variables. Called only after the precondition check."""
    fallbacks = {}

    def curve(d):
        if d in gsw:
            return gsw[d]
        # The source has an NA row on this decision date: use the latest earlier curve from the same file.
        for back in range(1, 6):
            e = d - dt.timedelta(days=back)
            if e in gsw:
                fallbacks[d.isoformat()] = e.isoformat()
                return gsw[e]
        raise RuntimeError("no GSW curve on or within 5 days before decision date %s" % d)
    ycache = {}

    def y(pos, n):
        key = (pos, n)
        if key not in ycache:
            c = curve(grid[pos])
            col = "SVENY%02d" % int(n) if float(n).is_integer() and 1 <= n <= 5 else None
            ycache[key] = c[col] if col else svensson_yield(c, n)
        return ycache[key]

    def ysv(pos, n):                      # Svensson-parameter yield (used for the quarterly legs)
        return 0.0 if n == 0 else svensson_yield(curve(grid[pos]), n)

    def rx(pos, n):                       # 12-month excess return on an n-year zero, origin at pos
        return n * y(pos, n) - (n - 1) * y(pos + 4, n - 1) - y(pos, 1)

    max_dev = 0.0
    for r in rows:
        p = r["pos"]
        r["y1"], r["y2"] = y(p, 1), y(p, 2)
        r["rx12"] = rx(p, 2)
        r["rx_lag"] = rx(p - 4, 2)
        r["slope_2y_3m"] = y(p, 2) - y(p, 0.25)
        for n in range(2, 6):
            r["f%d" % n] = n * y(p, n) - (n - 1) * y(p, n - 1)
        r["avg_rx_2_5"] = float(np.mean([rx(p, n) for n in range(2, 6)]))
        r["target_realised_on"] = grid[p + 4]
    # quarterly legs for Hodrick-type inference: leg j realised over (g-1, g]
    legs = {}
    for g in range(min(r["pos"] for r in rows) + 1, max(r["pos"] for r in rows) + 5):
        for j in range(1, 5):
            a = -(2 - j / 4) * ysv(g, 2 - j / 4) + (2 - (j - 1) / 4) * ysv(g - 1, 2 - (j - 1) / 4)
            b = -(1 - j / 4) * ysv(g, 1 - j / 4) + (1 - (j - 1) / 4) * ysv(g - 1, 1 - (j - 1) / 4)
            legs[(g, j)] = a - b
    for r in rows:
        s = sum(legs[(r["pos"] + j, j)] for j in range(1, 5))
        max_dev = max(max_dev, abs(s - r["rx12"]))
    log.append("targets built; max |sum of quarterly legs - rx12| = %.5f pct (Svensson vs published rounding)" % max_dev)
    if fallbacks:
        log.append("GSW NA on decision date(s), previous business day used: %s" % json.dumps(fallbacks, sort_keys=True))
    return legs, max_dev, fallbacks


# =============================================================================== estimation
def mat(rows, cols, cp=None):
    X = np.empty((len(rows), len(cols)))
    for j, c in enumerate(cols):
        if c == "const":
            X[:, j] = 1.0
        elif c == "cp_factor":
            X[:, j] = cp
        else:
            X[:, j] = [r[c] for r in rows]
    return X


def cp_fit(train_rows, apply_rows):
    Z = mat(train_rows, CP_COLS)
    g, _ = st.ols(Z, np.array([r["avg_rx_2_5"] for r in train_rows]))
    return mat(apply_rows, CP_COLS) @ g


def count_nonoverlap_k0(train_rows):
    n, last = 0, None
    for r in train_rows:
        if r["K"] == 0.0 and (last is None or r["pos"] - last >= 4):
            n, last = n + 1, r["pos"]
    return n


def walk_forward(rows, base_cols, full_cols):
    """Expanding walk-forward. Training set at origin t = sample origins whose target is realised by t."""
    out, started, n_rank_def = [], False, 0
    for i, r in enumerate(rows):
        train = [s for s in rows[:i] if s["pos"] <= r["pos"] - 4]
        if not started:
            if count_nonoverlap_k0(train) < MIN_NONOVERLAP_K0:
                continue
            started = True
        cp = cp_fit(train, train + [r])
        ytr = np.array([s["rx12"] for s in train])
        f = {}
        for name, cols in (("base", base_cols), ("full", full_cols)):
            X = mat(train + [r], cols, cp)
            b, keep = st.ols(X[:-1], ytr)
            f[name] = float(X[-1] @ b)
            if name == "full" and len(keep) < len(cols):
                n_rank_def += 1
        out.append({"pos": r["pos"], "date": r["date"], "y": r["rx12"], "f_base": f["base"], "f_full": f["full"],
                    "n_train": len(train), "K": r["K"]})
    return out, n_rank_def


def oos_summary(wf):
    if len(wf) < 8:
        return {"n_oos": len(wf), "oos_r2": None, "clark_west_stat": None, "clark_west_p": None,
                "first_oos_origin": wf[0]["date"] if wf else None}
    y = [w["y"] for w in wf]
    f0 = [w["f_base"] for w in wf]
    f1 = [w["f_full"] for w in wf]
    cw = st.clark_west(y, f0, f1, [w["pos"] for w in wf], NW_LAGS)
    return {"n_oos": len(wf), "first_oos_origin": wf[0]["date"], "last_oos_origin": wf[-1]["date"],
            "oos_r2": st.oos_r2(y, f0, f1), "clark_west_stat": cw["stat"], "clark_west_p": cw["p_one_sided"],
            "n_train_at_first_origin": wf[0]["n_train"], "n_oos_K1": int(sum(w["K"] for w in wf)),
            "rmse_base": float(np.sqrt(np.mean((np.array(y) - np.array(f0)) ** 2))),
            "rmse_full": float(np.sqrt(np.mean((np.array(y) - np.array(f1)) ** 2)))}


def coef_report(b, V, df, cols, method, extra=None):
    """Coefficients on q and q*K, their sum, SEs and one-sided p-values (Student t with df)."""
    iq, ik = cols.index("q"), cols.index("q_x_K")
    se_q, se_k = math.sqrt(V[iq, iq]), math.sqrt(V[ik, ik])
    s = b[iq] + b[ik]
    se_s = math.sqrt(max(V[iq, iq] + V[ik, ik] + 2 * V[iq, ik], 0.0))
    out = {"method": method, "identified": True, "df": df,
           "b_q": b[iq], "se_q": se_q, "t_q": b[iq] / se_q, "p_q_gt0_one_sided": st.t_sf(b[iq] / se_q, df),
           "b_qK": b[ik], "se_qK": se_k, "t_qK": b[ik] / se_k, "p_qK_lt0_one_sided": st.t_sf(-b[ik] / se_k, df),
           "b_sum": s, "se_sum": se_s, "t_sum": s / se_s if se_s > 0 else float("nan"),
           "p_sum_lt0_one_sided": st.t_sf(-s / se_s, df) if se_s > 0 else float("nan"),
           "p_sum_gt0_one_sided": st.t_sf(s / se_s, df) if se_s > 0 else float("nan")}
    out.update(extra or {})
    return out


def full_sample_inference(rows, legs, cols=FULL_C2, do_all=True):
    n, k = len(rows), len(cols)
    pos = np.array([r["pos"] for r in rows])
    y = np.array([r["rx12"] for r in rows])
    cp = cp_fit(rows, rows)
    X = mat(rows, cols, cp)
    res = {}
    keep = st.independent_columns(X)
    if len(keep) < k:
        miss = [cols[j] for j in range(k) if j not in keep]
        res["newey_west"] = {"method": "newey_west", "identified": False, "not_identified_columns": miss}
        return res, None
    b = np.linalg.solve(X.T @ X, X.T @ y)
    e = y - X @ b
    res["newey_west"] = coef_report(b, st.nw_cov(X, e, pos, NW_LAGS), n - k, cols, "newey_west",
                                    {"nw_lags_quarters": NW_LAGS, "n": n, "k": k})
    coefs = {c: float(b[j]) for j, c in enumerate(cols)}
    if not do_all:
        return res, coefs
    # ---- Hodrick (1992) 1B, generalised to the ageing-bond quarterly legs (null: legs unpredictable)
    gmin, gmax = int(pos.min()) + 1, int(pos.max()) + 4
    legmean = {j: float(np.mean([legs[(int(p) + j, j)] for p in pos])) for j in range(1, 5)}
    W = np.zeros((gmax - gmin + 1, k))
    for i, p in enumerate(pos):
        for j in range(1, 5):
            W[int(p) + j - gmin] += X[i] * (legs[(int(p) + j, j)] - legmean[j])
    XtXi = np.linalg.inv(X.T @ X)
    res["hodrick_1b"] = coef_report(b, XtXi @ (W.T @ W) @ XtXi, n - k, cols, "hodrick_1b", {"n": n, "k": k})
    # ---- non-overlapping January regression (classical OLS standard errors, Student t)
    jan = [r for r in rows if r["date"].month == 1]
    Xj = mat(jan, cols, cp_fit(jan, jan))
    yj = np.array([r["rx12"] for r in jan])
    keepj = st.independent_columns(Xj)
    if len(keepj) < k or len(jan) - k < 1:
        miss = [cols[j] for j in range(k) if j not in keepj]
        res["non_overlapping_january"] = {
            "method": "non_overlapping_january", "identified": False, "n": len(jan), "k": k,
            "n_K1": int(sum(r["K"] for r in jan)), "not_identified_columns": miss,
            "reason": "design matrix rank deficient: too few K=1 January origins to separate K, gap*K and q*K"
            if miss else "no residual degrees of freedom"}
    else:
        bj = np.linalg.solve(Xj.T @ Xj, Xj.T @ yj)
        ej = yj - Xj @ bj
        Vj = np.linalg.inv(Xj.T @ Xj) * float(ej @ ej) / (len(jan) - k)
        res["non_overlapping_january"] = coef_report(bj, Vj, len(jan) - k, cols, "non_overlapping_january",
                                                     {"n": len(jan), "k": k, "n_K1": int(sum(r["K"] for r in jan))})
    # ---- IVX-type sign check (Kostakis-Magdalinos-Stamatogiannis instruments, HAC covariance for overlap)
    rho = 1.0 - 1.0 / n ** 0.95
    Z = np.empty_like(X)

    def filt(x):
        z = np.zeros(len(x))
        for t in range(1, len(x)):
            z[t] = rho * z[t - 1] + (x[t] - x[t - 1])
        return z
    Kv = np.array([r["K"] for r in rows])
    for j, c in enumerate(cols):
        if c in ("const", "K"):
            Z[:, j] = X[:, j]
        elif c == "gap_x_K":
            Z[:, j] = filt(np.array([r["gap"] for r in rows])) * Kv
        elif c == "q_x_K":
            Z[:, j] = filt(np.array([r["q"] for r in rows])) * Kv
        else:
            Z[:, j] = filt(X[:, j])
    try:
        ZXi = np.linalg.inv(Z.T @ X)
        if np.linalg.cond(Z.T @ X) > 1e12:
            raise np.linalg.LinAlgError("ill-conditioned Z'X")
        biv = ZXi @ (Z.T @ y)
        eiv = y - X @ biv
        Viv = ZXi @ st.nw_meat(Z * eiv[:, None], pos, NW_LAGS) @ ZXi.T * (n / (n - k))
        res["ivx"] = coef_report(biv, Viv, n - k, cols, "ivx", {"rho_z": rho, "n": n, "k": k})
    except np.linalg.LinAlgError as exc:
        res["ivx"] = {"method": "ivx", "identified": False, "reason": str(exc)}
    return res, coefs


def analyse(rows, legs, cycles, label, log):
    """Full registered test on one sample (list of panel rows in time order)."""
    out = {"sample_label": label, "n_decision_dates": len(rows), "first_decision_date": rows[0]["date"],
           "last_decision_date": rows[-1]["date"], "last_target_realised_on": rows[-1]["target_realised_on"],
           "n_K1_dates": int(sum(r["K"] for r in rows)),
           "K1_dates": [r["date"] for r in rows if r["K"] == 1.0],
           "n_dates_core_within_0p05_of_threshold": int(sum(abs(r["cpi_core_12m"] - CORE_THRESHOLD) < 0.05 for r in rows)),
           "ar1_q_quarterly": st.ar1([r["q"] for r in rows])}
    wf, n_rd = walk_forward(rows, BASE_C2, FULL_C2)
    o = oos_summary(wf)
    out.update({k: o[k] for k in o})
    out["n_oos_windows_with_rank_deficient_full_model"] = n_rd
    inf, coefs = full_sample_inference(rows, legs)
    out["inference"] = inf
    out["full_sample_coefficients_all_regressors"] = coefs
    core = ["newey_west", "hodrick_1b", "non_overlapping_january"]
    ident = [m for m in core if inf.get(m, {}).get("identified")]
    not_ident = [m for m in core if m not in ident]
    ivx = inf.get("ivx", {})

    def cons(key):
        return max(inf[m][key] for m in ident) if ident else None
    s1_p, s2_p = cons("p_q_gt0_one_sided"), cons("p_sum_lt0_one_sided")
    s1_point = all(inf[m]["b_q"] > 0 for m in ident) if ident else False
    s2_point = all(inf[m]["b_sum"] <= 0 for m in ident) if ident else False
    ivx_ok = bool(ivx.get("identified"))
    out["sign_conditions"] = {
        "methods_in_most_conservative": ident,
        "methods_not_identified": not_ident,
        "q_gt_0": {"most_conservative_p": s1_p,
                   "most_conservative_method": max(ident, key=lambda m: inf[m]["p_q_gt0_one_sided"]) if ident else None,
                   "point_estimate_positive_all_methods": s1_point,
                   "ivx_sign_agrees": bool(ivx_ok and ivx["b_q"] > 0),
                   "pass": bool(s1_point and s1_p is not None and s1_p < ALPHA and ivx_ok and ivx["b_q"] > 0)},
        "q_plus_qK_le_0": {"most_conservative_p_for_sum_lt_0": s2_p,
                           "most_conservative_method": max(ident, key=lambda m: inf[m]["p_sum_lt0_one_sided"]) if ident else None,
                           "point_estimate_le_0_all_methods": s2_point,
                           "ivx_sign_agrees": bool(ivx_ok and ivx["b_sum"] <= 0),
                           "pass_point_estimate_reading": bool(s2_point and ivx_ok and ivx["b_sum"] <= 0),
                           "pass_strict_significance_reading": bool(s2_point and s2_p is not None and s2_p < ALPHA)},
        "strict_reading_requires_all_three_methods_identified": len(not_ident) == 0,
    }
    # ---- leave-one-cycle-out
    loco = []
    for c in cycles:
        inside = [r for r in rows if c["start"] <= r["date"] <= c["end"]]
        if not inside:
            loco.append({"cycle": c["name"], "n_deleted": 0, "status": "no sample origins in this cycle"})
            continue
        kept = [r for r in rows if not (c["start"] <= r["date"] <= c["end"])]
        wfc, nrd = walk_forward(kept, BASE_C2, FULL_C2)
        oc = oos_summary(wfc)
        infc, _ = full_sample_inference(kept, legs, do_all=False)
        nw = infc["newey_west"]
        e = {"cycle": c["name"], "n_deleted": len(inside), "n_remaining": len(kept),
             "n_K1_remaining": int(sum(r["K"] for r in kept)),
             "n_oos": oc["n_oos"], "first_oos_origin": oc["first_oos_origin"], "oos_r2": oc["oos_r2"],
             "clark_west_stat": oc["clark_west_stat"], "clark_west_p": oc["clark_west_p"],
             "n_oos_windows_with_rank_deficient_full_model": nrd, "identified": nw.get("identified", False)}
        if nw.get("identified"):
            for key in ("b_q", "se_q", "p_q_gt0_one_sided", "b_qK", "se_qK", "b_sum", "se_sum", "p_sum_lt0_one_sided"):
                e["nw_" + key] = nw[key]
            e["direction_survives"] = bool(oc["oos_r2"] is not None and oc["oos_r2"] > 0 and nw["b_q"] > 0 and nw["b_sum"] <= 0)
            e["strict_survives"] = bool(e["direction_survives"] and oc["clark_west_p"] < ALPHA
                                        and nw["p_q_gt0_one_sided"] < ALPHA)
        else:
            e["not_identified_columns"] = nw.get("not_identified_columns")
            e["direction_survives"] = False
            e["strict_survives"] = False
        loco.append(e)
    out["leave_one_cycle_out"] = loco
    applicable = [e for e in loco if e["n_deleted"] > 0]
    out["loco_survives_direction_reading"] = bool(all(e["direction_survives"] for e in applicable))
    out["loco_survives_strict_reading"] = bool(all(e["strict_survives"] for e in applicable))
    # ---- auxiliary for the card's reading clause: the unweighted mechanism against the C1 baseline
    wfu, _ = walk_forward(rows, BASE_C1, BASE_C2)
    ou = oos_summary(wfu)
    out["unweighted_mechanism_auxiliary"] = {
        "comparison": "C1 baseline + {12m energy CPI, gap*K} against the C1 baseline (no q terms)",
        "n_oos": ou["n_oos"], "oos_r2": ou["oos_r2"], "clark_west_stat": ou["clark_west_stat"],
        "clark_west_p": ou["clark_west_p"],
        "passes_oos": bool(ou["oos_r2"] is not None and ou["oos_r2"] > 0 and ou["clark_west_p"] < ALPHA)}
    log.append("analysis done for sample '%s' (%d dates)" % (label, len(rows)))
    return out


def verdict(a, pre, n_registry):
    sc = a["sign_conditions"]
    checks = {
        "precondition_met": pre["status"] == "met",
        "oos_r2_gt_0": bool(a["oos_r2"] is not None and a["oos_r2"] > 0),
        "clark_west_p_lt_0.05": bool(a["clark_west_p"] is not None and a["clark_west_p"] < ALPHA),
        "sign_q_gt_0": sc["q_gt_0"]["pass"],
        "sign_q_plus_qK_le_0": sc["q_plus_qK_le_0"]["pass_point_estimate_reading"],
        "survives_each_policy_cycle_deletion": a["loco_survives_direction_reading"],
    }
    ps = [p for p in (a["clark_west_p"], sc["q_gt_0"]["most_conservative_p"]) if p is not None]
    p_h = max(ps) if len(ps) == 2 else None
    if p_h is None:
        holm = "fail"
    elif p_h < ALPHA / n_registry:
        holm = "pass"
    elif p_h >= ALPHA:
        holm = "fail"
    else:
        holm = "indeterminate_depends_on_other_registry_p_values"
    checks["holm_across_registry"] = holm == "pass"
    failed = [k for k, v in checks.items() if not v]
    v = "PASS" if not failed else "FAIL"
    if failed == ["holm_across_registry"] and holm.startswith("indeterminate"):
        v = "INDETERMINATE_PENDING_HOLM"
    unw = a["unweighted_mechanism_auxiliary"]["passes_oos"]
    reading = None
    if v == "FAIL":
        reading = ("price squeeze matters, distribution adds nothing" if unw else
                   "fail: neither the distributional term nor the unweighted mechanism passes out of sample")
    return {"verdict": v, "checks": checks, "failed_checks": failed,
            "holm": {"family_size_registry_rows": n_registry, "hypothesis_level_p": p_h,
                     "definition": "max(Clark-West p, most conservative one-sided p for q > 0)", "status": holm,
                     "bonferroni_first_step_alpha": ALPHA / n_registry},
            "threshold_text_reading": reading,
            "counts_toward_central_question": v == "PASS"}


# =============================================================================== main
def main():
    ws = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[1]
    log = []
    card = yaml.safe_load(open(ws / "hypotheses" / "frozen" / (HYP + ".yaml")))
    mapping = yaml.safe_load(open(ws / "hypotheses" / "frozen" / (HYP + ".mapping.yaml")))
    c1 = yaml.safe_load(open(ws / "hypotheses" / "frozen" / (C1 + ".yaml")))
    cyc = yaml.safe_load(open(ws / "governance" / "policy_cycles.yaml"))["cycles"]
    cycles = [{"name": c["name"], "start": c["start"], "end": c["end"]} for c in cyc]
    with open(ws / "hypotheses" / "registry.csv", newline="") as fh:
        reg = list(csv.DictReader(fh))
    n_registry = len(reg)
    row = [r for r in reg if r["id"] == HYP][0]
    assert card["horizon_months"] == 12 and int(row["horizon"]) == 12
    store = rd.RawStore(ws)
    grid = build_grid()

    # 1. precondition (before any target data are loaded)
    pre, ce_rel, ce_vals, ce_sids = precondition_ce(store, mapping, grid, log)
    # 2. predictors, real-time aligned
    cpi, payroll, unemp, median, decile, notes = load_predictors(store, log)
    rows = build_predictor_panel(grid, mapping, ce_rel, ce_vals, ce_sids, cpi, payroll, unemp, median, decile)
    rows = [r for r in rows if r["ce_table_year"] is not None]
    if pre["status"] != "met":
        log.append("precondition not met: test downgraded to exploratory before target load")
    # 3. targets
    gsw, stopped = rd.read_gsw(store.path("FRB_GSW_NOMINAL_CURVE", "feds200628"))
    log.append("GSW curve loaded after precondition; last curve date parsed %s; a line dated after %s was "
               "encountered and reading stopped there: %s" % (max(gsw), DEV_TARGET_END, bool(stopped)))
    legs, max_dev, gsw_fallbacks = add_yields(rows, grid, gsw, log)
    assert all(r["target_realised_on"] <= DEV_TARGET_END for r in rows)
    assert max(d for d in gsw) <= DEV_TARGET_END

    # 4. registered test on the primary sample reading, and the alternative reading as a labelled sensitivity
    primary = analyse(rows, legs, cycles, "A: all decision dates with C2 inputs available in real time, "
                      "targets realised by 2023-12-31", log)
    rows_b = [r for r in rows if r["c1_W_defined"]]
    sens_b = analyse(rows_b, legs, cycles, "B: restricted to decision dates on which C1's predictor W is defined "
                     "(first-decile series starts 2000Q1)", log)
    vd = verdict(primary, pre, n_registry)
    vd_b = verdict(sens_b, pre, n_registry)

    basis_counts = {}
    for r in rows:
        for k in ("cpi_pub_basis", "payroll_pub_basis", "earn_pub_basis"):
            basis_counts.setdefault(k, {}).setdefault(r[k], 0)
            basis_counts[k][r[k]] += 1
    nw, hd, jn, ivx = (primary["inference"].get(m, {}) for m in
                       ("newey_west", "hodrick_1b", "non_overlapping_january", "ivx"))
    sc = primary["sign_conditions"]
    metrics = {
        "hypothesis_id": HYP,
        "replication": "final (independent; original and shadow code not read)",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "registry_row": {"timestamp": row["timestamp"], "git_sha": row["git_sha"], "horizon": row["horizon"]},
        "holdout": {"approved_window": "empty (sealed holdout from 2024-01-01 stays sealed)",
                    "max_yield_date_parsed": max(gsw).isoformat(),
                    "max_predictor_reference_period_end": rd.last_business_day(*LAST_ORIGIN_YM).isoformat(),
                    "holdout_metrics": None},
        # ---- headline metrics (primary sample reading A)
        "n_decision_dates": primary["n_decision_dates"],
        "first_decision_date": primary["first_decision_date"],
        "last_decision_date": primary["last_decision_date"],
        "first_oos_origin": primary["first_oos_origin"],
        "n_oos": primary["n_oos"],
        "oos_r2": primary["oos_r2"],
        "clark_west_stat": primary["clark_west_stat"],
        "clark_west_p": primary["clark_west_p"],
        "coef_q": {m: {k: d.get(k) for k in ("identified", "b_q", "se_q", "p_q_gt0_one_sided")}
                   for m, d in primary["inference"].items()},
        "coef_qK": {m: {k: d.get(k) for k in ("identified", "b_qK", "se_qK", "p_qK_lt0_one_sided")}
                    for m, d in primary["inference"].items()},
        "coef_sum_q_plus_qK": {m: {k: d.get(k) for k in ("identified", "b_sum", "se_sum", "p_sum_lt0_one_sided",
                                                         "p_sum_gt0_one_sided")}
                               for m, d in primary["inference"].items()},
        "most_conservative_p": {"q_gt_0": sc["q_gt_0"]["most_conservative_p"],
                                "q_plus_qK_le_0__p_for_sum_lt_0": sc["q_plus_qK_le_0"]["most_conservative_p_for_sum_lt_0"],
                                "methods_included": sc["methods_in_most_conservative"],
                                "methods_not_identified": sc["methods_not_identified"]},
        "leave_one_cycle_out": primary["leave_one_cycle_out"],
        "loco_survives": primary["loco_survives_direction_reading"],
        "precondition_status": pre["status"],
        "preconditions": [pre],
        "threshold_verdict": vd,
        "primary": primary,
        "sensitivity_sample_reading_B": {"note": "Not the headline. Reported because the card's 'Development sample "
                                                 "as C1' admits this second reading; see judgment_calls[0].",
                                         "threshold_verdict": vd_b, **sens_b},
        "real_time": {"rule": "a value is used at decision date t only if its publication date is strictly before t",
                      "conservative_lag_days_when_no_archive_entry": rd.CONSERVATIVE_LAG_DAYS,
                      "publication_basis_counts_over_sample": basis_counts,
                      "archives": notes},
        "data_checks": {"max_abs_leg_sum_minus_rx12_pct": max_dev,
                        "gsw_na_decision_dates_previous_business_day_used": gsw_fallbacks,
                        "raw_files_used": list(store.used.values())},
        "run_log": log,
    }
    metrics["judgment_calls"] = json.load(open(HERE / "judgment_calls.json"))
    with open(HERE / "metrics.json", "w") as fh:
        json.dump(jclean(metrics), fh, indent=1)
    # decision-date panel (development sample only)
    cols = ["date", "pos", "rx12", "target_realised_on", "q", "K", "q_x_K", "gap", "gap_x_K", "cpi_energy_12m",
            "cpi_core_12m", "cpi_headline_12m", "payroll_g12", "unemp", "median_earn_g4q", "rx_lag", "slope_2y_3m",
            "y1", "y2", "f2", "f3", "f4", "f5", "avg_rx_2_5", "ce_table_year", "ce_pub_date", "cpi_ref_month",
            "cpi_pub_basis", "payroll_ref_month", "payroll_pub_basis", "earn_ref_quarter", "earn_pub_basis",
            "dw_food_at_home", "dw_household_energy", "dw_motor_fuel", "dw_rent_of_primary_residence", "dw_residual",
            "c1_W_defined"]
    with open(HERE / "panel.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in rows:
            w.writerow([("%.6f" % r[c]) if isinstance(r[c], float) else r[c] for c in cols])
    # console summary (numbers come from the code)
    print(json.dumps(jclean({k: metrics[k] for k in (
        "n_decision_dates", "first_decision_date", "first_oos_origin", "n_oos", "oos_r2", "clark_west_stat",
        "clark_west_p", "coef_q", "coef_qK", "coef_sum_q_plus_qK", "most_conservative_p", "loco_survives",
        "precondition_status")}), indent=1))
    print("verdict:", json.dumps(jclean(vd), indent=1))


if __name__ == "__main__":
    main()
