"""Shadow replication of H-fiscal_inflation-02 (C2): build the decision-date panel.

Independent implementation. Reads only the stored official raw files (data/raw_ro), the frozen card,
the frozen mapping and governance/policy_cycles.yaml. Nothing dated 2024-01-01 or later is ever kept:
every loader drops holdout-dated observations and holdout-dated releases at parse time.

Run:  .venv/bin/python build_panel.py   (from this directory)
Writes: panel.csv, build_log.json
"""
from __future__ import annotations

import csv
import glob
import html
import json
import math
import os
import re
from datetime import date, timedelta

import numpy as np
import pandas as pd
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CLONE = os.path.abspath(os.path.join(HERE, "..", ".."))
RAW = os.path.join(CLONE, "data", "raw_ro")
HYP = "H-fiscal_inflation-02"

HOLDOUT_START = date(2024, 1, 1)          # nothing on or after this date is read into memory
DEV_TARGET_END = date(2023, 12, 31)       # targets must be realized by this date
FALLBACK_LAG_DAYS = 45                    # conservative lag after reference period end, undocumented releases

MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
     "November", "December"])}

# My own resolution of the frozen mapping's catalog names to BLS series ids (from cu.series / cx.series titles).
CPI_SERIES = {
    "CPI_U_NSA_ALL": "CUUR0000SA0",                         # All items
    "CPI_U_NSA_CORE": "CUUR0000SA0L1E",                     # All items less food and energy
    "CPI_U_NSA_FOOD_HOME": "CUUR0000SAF11",                 # Food at home
    "CPI_U_NSA_HH_ENERGY": "CUUR0000SAH21",                 # Household energy
    "CPI_U_NSA_MOTOR_FUEL": "CUUR0000SETB",                 # Motor fuel
    "CPI_U_NSA_RENT_PRIMARY": "CUUR0000SEHA",               # Rent of primary residence
    "CPI_U_NSA_LESS_FOOD_SHELTER_ENERGY": "CUUR0000SA0L12E",  # All items less food, shelter, and energy
    "CPI_U_NSA_ENERGY": "CUUR0000SA0E",                     # Energy
}
CE_ITEMS = {
    "TOTAL": "TOTALEXP",            # Average annual expenditures
    "FOOD_HOME": "FOODHOME",        # Food at home
    "NATURAL_GAS": "NATRLGAS",      # Natural gas
    "ELECTRICITY": "ELECTRIC",      # Electricity
    "FUEL_OIL_OTHER": "OTHRFUEL",   # Fuel oil and other fuels
    "GASOLINE": "GASOIL",           # Gasoline, other fuels, and motor oil (1984-2023; published line item)
    "RENTED_DWELLINGS": "RNTDWELL",  # Rented dwellings
}
CE_QUINTILE_CODE = {"Q1": "02", "Q5": "06"}   # cx.characteristics for LB01 (quintiles of income before taxes)


def raw_file(*parts: str) -> str:
    hits = sorted(glob.glob(os.path.join(RAW, *parts)))
    if len(hits) != 1:
        raise RuntimeError(f"expected exactly one stored file for {parts}, found {len(hits)}")
    return hits[0]


def month_end(y: int, m: int) -> date:
    return (date(y + (m == 12), (m % 12) + 1, 1)) - timedelta(days=1)


# --------------------------------------------------------------------------------------------------
# BLS flat files (streamed; holdout rows dropped on read)
# --------------------------------------------------------------------------------------------------
def read_bls_series(path: str, wanted: set[str]) -> dict[str, dict[tuple[int, str], float]]:
    out: dict[str, dict[tuple[int, str], float]] = {s: {} for s in wanted}
    with open(path, encoding="utf-8", errors="replace") as fh:
        next(fh)
        for line in fh:
            sid = line[:line.find("\t")].strip()
            if sid not in wanted:
                continue
            parts = line.rstrip("\n").split("\t")
            year = int(parts[1])
            if year >= HOLDOUT_START.year:
                continue
            val = parts[3].strip()
            if val in ("", "-"):
                continue
            out[sid][(year, parts[2].strip())] = float(val)
    return out


def monthly(d: dict[tuple[int, str], float]) -> pd.Series:
    idx, vals = [], []
    for (y, p), v in sorted(d.items()):
        if p.startswith("M") and p != "M13":
            idx.append(pd.Period(year=y, month=int(p[1:]), freq="M"))
            vals.append(v)
    return pd.Series(vals, index=pd.PeriodIndex(idx, freq="M")).sort_index()


def quarterly(d: dict[tuple[int, str], float]) -> pd.Series:
    idx, vals = [], []
    for (y, p), v in sorted(d.items()):
        if p.startswith("Q") and p in ("Q01", "Q02", "Q03", "Q04"):
            idx.append(pd.Period(year=y, quarter=int(p[2:]), freq="Q"))
            vals.append(v)
    return pd.Series(vals, index=pd.PeriodIndex(idx, freq="Q")).sort_index()


# --------------------------------------------------------------------------------------------------
# Release-date archives (stored BLS index pages)
# --------------------------------------------------------------------------------------------------
def parse_release_date(token: str) -> date | None:
    """cpi_07122023 -> 2023-07-12 ; cpi_021794 -> 1994-02-17."""
    digits = token.split("_")[-1]
    try:
        if len(digits) == 8:
            return date(int(digits[4:]), int(digits[:2]), int(digits[2:4]))
        if len(digits) == 6:
            return date(1900 + int(digits[4:]), int(digits[:2]), int(digits[2:4]))
    except ValueError:
        return None
    return None


def monthly_release_dates(path: str, stem: str, title: str) -> dict[pd.Period, date]:
    text = open(path, encoding="utf-8", errors="replace").read()
    out: dict[pd.Period, date] = {}
    for item in re.findall(r"<li>(.*?)</li>", text, flags=re.S):
        plain = html.unescape(re.sub(r"<[^>]+>", " ", item))
        m = re.search(r"(January|February|March|April|May|June|July|August|September|October|November|December)"
                      r"\s+(\d{4})\s+" + title, plain)
        h = re.search(r"/(" + stem + r"_\d{6,8})\.(?:htm|txt)", item)
        if not (m and h):
            continue
        rel = parse_release_date(h.group(1))
        if rel is None or rel >= HOLDOUT_START:
            continue
        ref = pd.Period(year=int(m.group(2)), month=MONTHS[m.group(1)], freq="M")
        gap = (rel - month_end(ref.year, ref.month)).days
        if not (0 < gap < 120):
            raise RuntimeError(f"implausible release gap for {stem} {ref}: {rel}")
        out[ref] = min(rel, out.get(ref, rel))
    return out


def wkyeng_release_dates(path: str) -> dict[pd.Period, date]:
    text = open(path, encoding="utf-8", errors="replace").read()
    out: dict[pd.Period, date] = {}
    qname = {"First": 1, "Second": 2, "Third": 3, "Fourth": 4}
    year = None
    for tok in re.finditer(r"<h4[^>]*>(.*?)</h4>|<li>(.*?)</li>", text, flags=re.S):
        if tok.group(1) is not None:
            m = re.search(r"(\d{4})\s+Usual Weekly Earnings", re.sub(r"<[^>]+>", " ", tok.group(1)))
            year = int(m.group(1)) if m else None
            continue
        item = tok.group(2)
        plain = re.sub(r"<[^>]+>", " ", item)
        m = re.search(r"(First|Second|Third|Fourth)\s+Quarter", plain)
        h = re.search(r"/(wkyeng_\d{6,8})\.(?:htm|txt)", item)
        if not (m and h and year):
            continue
        rel = parse_release_date(h.group(1))
        if rel is None or rel >= HOLDOUT_START:
            continue
        ref = pd.Period(year=year, quarter=qname[m.group(1)], freq="Q")
        qend = month_end(ref.year, ref.quarter * 3)
        gap = (rel - qend).days
        if not (0 < gap < 120):
            raise RuntimeError(f"implausible release gap for wkyeng {ref}: {rel}")
        out[ref] = rel
    return out


def ce_release_dates(path: str) -> dict[int, date]:
    """Reference year -> documented date of the annual Consumer Expenditures news release."""
    text = open(path, encoding="utf-8", errors="replace").read()
    out: dict[int, date] = {}
    for item in re.findall(r"<li>(.*?)</li>", text, flags=re.S):
        plain = html.unescape(re.sub(r"<[^>]+>", " ", item))
        if "Consumer Expenditures Surveys" not in plain or "Midyear" in plain:
            continue
        m = re.search(r"(\d{4})\s*Consumer Expenditures Surveys", plain)
        h = re.search(r"/(cesan_\d{6,8})\.(?:htm|txt)", item)
        if not (m and h):
            continue
        rel = parse_release_date(h.group(1))
        if rel is None or rel >= HOLDOUT_START:
            continue
        out[int(m.group(1))] = rel
    return out


class Availability:
    """Latest reference period published strictly before a decision date."""

    def __init__(self, documented: dict[pd.Period, date], freq: str):
        self.doc = documented
        self.freq = freq
        self.n_fallback_used = 0

    def release(self, ref: pd.Period) -> tuple[date, bool]:
        if ref in self.doc:
            return self.doc[ref], True
        end = ref.end_time.date()
        return end + timedelta(days=FALLBACK_LAG_DAYS), False

    def latest_before(self, t: date, have: pd.PeriodIndex) -> tuple[pd.Period, date, bool]:
        ref = pd.Period(t, freq=self.freq)
        for _ in range(12):
            if ref in have:
                rel, documented = self.release(ref)
                if rel < t:
                    return ref, rel, documented
            ref = ref - 1
        raise RuntimeError(f"no published observation before {t}")


# --------------------------------------------------------------------------------------------------
# GSW curve
# --------------------------------------------------------------------------------------------------
def load_gsw() -> pd.DataFrame:
    path = raw_file("FRB_GSW_NOMINAL_CURVE", "feds200628", "*feds200628.csv")
    keep = ["BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2"] + [f"SVENY0{i}" for i in range(1, 6)]
    rows, idx = [], []
    with open(path, encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.reader(fh)
        header = None
        for rec in reader:
            if header is None:
                if rec and rec[0] == "Date":
                    header = rec
                    pos = [header.index(k) for k in keep]
                continue
            if not rec or rec[0] >= HOLDOUT_START.isoformat():
                continue
            idx.append(date.fromisoformat(rec[0]))
            rows.append([float(rec[p]) if rec[p] not in ("NA", "") else np.nan for p in pos])
    df = pd.DataFrame(rows, index=pd.Index(idx, name="date"), columns=keep).sort_index()
    return df


def svensson_yield(row: pd.Series, n: float) -> float:
    b0, b1, b2, b3, t1, t2 = (row[k] for k in ["BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2"])
    x1 = n / t1
    term1 = (1 - math.exp(-x1)) / x1
    y = b0 + b1 * term1 + b2 * (term1 - math.exp(-x1))
    if b3 != 0 and not np.isnan(b3) and not np.isnan(t2) and t2 != 0:
        x2 = n / t2
        y += b3 * ((1 - math.exp(-x2)) / x2 - math.exp(-x2))
    return y


def last_weekday(y: int, m: int) -> date:
    d = month_end(y, m)
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return d


# --------------------------------------------------------------------------------------------------
def main() -> None:
    log: dict = {"hypothesis": HYP, "holdout_start": HOLDOUT_START.isoformat(),
                 "fallback_lag_days": FALLBACK_LAG_DAYS, "cpi_series": CPI_SERIES, "ce_items": CE_ITEMS}
    mapping = yaml.safe_load(open(os.path.join(CLONE, "hypotheses", "frozen", f"{HYP}.mapping.yaml")))
    assert mapping["quintiles"] == {"low": "Q1", "high": "Q5"}

    # ---- CPI (NSA, unrevised) -------------------------------------------------------------------
    wanted = set(CPI_SERIES.values())
    cpi_raw: dict[str, dict] = {s: {} for s in wanted}
    for f in sorted(glob.glob(os.path.join(RAW, "BLS_CPI", "cu_data_*", "*"))):
        got = read_bls_series(f, wanted)
        for s in wanted:
            for k, v in got[s].items():
                if k in cpi_raw[s] and abs(cpi_raw[s][k] - v) > 1e-9:
                    raise RuntimeError(f"conflicting CPI values for {s} {k}")
                cpi_raw[s][k] = v
    cpi = pd.DataFrame({name: monthly(cpi_raw[sid]) for name, sid in CPI_SERIES.items()})
    cpi_yoy = 100.0 * (cpi / cpi.shift(12) - 1.0)
    cpi_avail = Availability(monthly_release_dates(
        raw_file("BLS_CPI", "release_archive_cpi", "*cpi.htm"), "cpi", "Consumer Price Index"), "M")
    log["cpi_documented_release_months"] = [str(min(cpi_avail.doc)), str(max(cpi_avail.doc)), len(cpi_avail.doc)]

    # ---- payrolls, unemployment (current-vintage values, documented Employment Situation dates) -----
    pay = monthly(read_bls_series(raw_file("BLS_CES_PAYROLLS", "ce_data_00a_TotalNonfarm_Employment", "*"),
                                  {"CES0000000001"})["CES0000000001"])
    une = monthly(read_bls_series(raw_file("BLS_CPS_UNEMPLOYMENT", "ln_data_1_AllData", "*"),
                                  {"LNS14000000"})["LNS14000000"])
    pay_yoy = 100.0 * (pay / pay.shift(12) - 1.0)
    emp_avail = Availability(monthly_release_dates(
        raw_file("BLS_CES_PAYROLLS", "release_archive_empsit", "*empsit.htm"), "empsit", "Employment Situation"), "M")
    log["empsit_documented_release_months"] = [str(min(emp_avail.doc)), str(max(emp_avail.doc)), len(emp_avail.doc)]

    # ---- median usual weekly earnings (C1 baseline term) ------------------------------------------
    med = quarterly(read_bls_series(raw_file("BLS_CPS_WEEKLY_EARNINGS_DECILES", "le_data_1_AllData", "*"),
                                    {"LEU0252881500"})["LEU0252881500"])
    med_g = 100.0 * np.log(med / med.shift(4))
    wk_avail = Availability(wkyeng_release_dates(
        raw_file("BLS_CPS_WEEKLY_EARNINGS_DECILES", "release_archive_wkyeng", "*wkyeng.htm")), "Q")
    log["wkyeng_documented_release_quarters"] = [str(min(wk_avail.doc)), str(max(wk_avail.doc)), len(wk_avail.doc)]

    # ---- CE quintile shares -------------------------------------------------------------------------
    ce_ids = {f"CXU{item}LB01{code}M": (name, q) for name, item in CE_ITEMS.items()
              for q, code in CE_QUINTILE_CODE.items()}
    ce_raw = read_bls_series(raw_file("BLS_CE_QUINTILE_SHARES", "cx_data_1_AllData", "*"), set(ce_ids))
    recs = []
    for sid, (name, q) in ce_ids.items():
        for (y, p), v in ce_raw[sid].items():
            if p == "A01":
                recs.append((y, q, name, v))
    ce = pd.DataFrame(recs, columns=["year", "quintile", "item", "value"]).pivot_table(
        index=["year", "quintile"], columns="item", values="value")
    groups = mapping["groups"]
    shares = pd.DataFrame({g: ce[spec["ce_items"]].sum(axis=1, min_count=len(spec["ce_items"])) / ce["TOTAL"]
                           for g, spec in groups.items()})
    shares["residual"] = 1.0 - shares.sum(axis=1, skipna=False)
    diff = shares.xs("Q1", level="quintile") - shares.xs("Q5", level="quintile")    # w_k,Q1 - w_k,Q5 by ref year
    ce_rel = ce_release_dates(raw_file("BLS_CE_QUINTILE_SHARES", "release_archive_cesan", "*news_release_archive.htm"))
    ce_rel = {y: d for y, d in ce_rel.items() if y in diff.index and not diff.loc[y].isna().any()}
    diff = diff.loc[diff.index <= max(ce_rel)]       # drop reference years first published in the holdout period
    log["ce_documented_release_dates"] = {str(y): d.isoformat() for y, d in sorted(ce_rel.items())}
    log["ce_reference_years_in_flat_file"] = [int(diff.index.min()), int(diff.index.max())]
    log["ce_reference_years_without_documented_date"] = [
        int(y) for y in diff.index if y not in ce_rel and y >= min(ce_rel)]
    diff.to_csv(os.path.join(HERE, "ce_share_differences.csv"))

    # ---- GSW curve and decision dates ---------------------------------------------------------------
    gsw = load_gsw()
    log["gsw_last_date_loaded"] = gsw.index.max().isoformat()
    dec = [last_weekday(y, m) for y in range(1985, 2024) for m in (1, 4, 7, 10)]
    missing_curve = [d.isoformat() for d in dec if d not in gsw.index or
                     gsw.loc[d, ["SVENY01", "SVENY02", "SVENY05", "BETA0", "TAU1"]].isna().any()]
    log["decision_dates_without_curve_row"] = missing_curve
    dec = [d for d in dec if d.isoformat() not in missing_curve]

    def plus12(d: date) -> date:
        return last_weekday(d.year + 1, d.month)

    y = {n: gsw[f"SVENY0{n}"] for n in range(1, 6)}
    rows = []
    first_ce = min(ce_rel.values())
    curve_ok = [d for d in gsw.index if not gsw.loc[d, ["SVENY01", "SVENY02"]].isna().any()]
    lag_origin_substitutions: dict[str, list[str]] = {}
    for t in dec:
        t12 = plus12(t)
        if t12 > DEV_TARGET_END or t12 not in gsw.index:
            continue                                   # development sample: target realized by 2023-12-31
        if not first_ce < t:
            continue                                   # no CE table with a documented publication date yet
        g, g12 = gsw.loc[t], gsw.loc[t12]
        r = {"date": t.isoformat(), "target_date": t12.isoformat()}
        r["rx12"] = 2 * g["SVENY02"] - g12["SVENY01"] - g["SVENY01"]
        tm12 = last_weekday(t.year - 1, t.month)
        if tm12.isoformat() in missing_curve:
            # the curve file has an all-NA row on this lag origin: use the last date of the same month with a curve
            prior = [d for d in curve_ok if d < tm12 and (d.year, d.month) == (tm12.year, tm12.month)]
            lag_origin_substitutions[t.isoformat()] = [tm12.isoformat(), prior[-1].isoformat()]
            tm12 = prior[-1]
        gm = gsw.loc[tm12]
        r["lag_rx12"] = 2 * gm["SVENY02"] - g["SVENY01"] - gm["SVENY01"]   # rx12(t-12m), realized at t
        y3m = svensson_yield(g, 0.25)
        r["y3m_svensson"] = y3m
        r["slope_2y_3m"] = g["SVENY02"] - y3m
        for n in range(2, 6):
            fwd = n * g[f"SVENY0{n}"] - (n - 1) * g[f"SVENY0{n-1}"]
            r[f"fs{n}"] = fwd - g["SVENY01"]
        r["rxbar"] = float(np.mean([n * g[f"SVENY0{n}"] - (n - 1) * g12[f"SVENY0{n-1}"] - g["SVENY01"]
                                    for n in range(2, 6)]))
        # quarterly holding-period pieces of rx12 (for the Hodrick-1B type covariance):
        # piece_j = m_{j-1} y(m_{j-1}; tau_{j-1}) - m_j y(m_j; tau_j) - y1(t)/4, m_j = 2 - j/4, tau_j = t + 3j months
        taus, mm, yy = [t], t.month, t.year
        for _ in range(4):
            mm += 3
            if mm > 12:
                mm -= 12
                yy += 1
            taus.append(last_weekday(yy, mm))
        assert taus[-1] == t12
        lp = [-(2 - j / 4) * svensson_yield(gsw.loc[taus[j]], 2 - j / 4) for j in range(5)]   # log prices (x100)
        for j in range(1, 5):
            r[f"piece{j}"] = (lp[j] - lp[j - 1]) - g["SVENY01"] / 4.0
        r["piece_check"] = sum(r[f"piece{j}"] for j in range(1, 5)) - r["rx12"]

        # CPI: latest published month strictly before t
        ref, rel, documented = cpi_avail.latest_before(t, cpi_yoy.dropna().index)
        r["cpi_ref_month"], r["cpi_release"], r["cpi_release_documented"] = str(ref), rel.isoformat(), documented
        pi = cpi_yoy.loc[ref]
        r["cpi_headline_12m"] = pi["CPI_U_NSA_ALL"]
        r["cpi_core_12m"] = pi["CPI_U_NSA_CORE"]
        r["cpi_energy_12m"] = pi["CPI_U_NSA_ENERGY"]
        r["K"] = int(pi["CPI_U_NSA_CORE"] > 3.0)
        r["K_if_rounded_to_1dp"] = int(round(pi["CPI_U_NSA_CORE"], 1) > 3.0)
        ug = mapping["unweighted_gap"]
        r["ugap"] = float(np.mean([pi[c] for c in ug["components"]]) - pi[ug["minus"]])

        # CE weights: latest annual table with a documented publication date strictly before t
        ce_year = max(yr for yr, d in ce_rel.items() if d < t)
        r["ce_ref_year"], r["ce_release"] = ce_year, ce_rel[ce_year].isoformat()
        w = diff.loc[ce_year]
        q = sum(w[gname] * pi[spec["cpi"]] for gname, spec in groups.items())
        q += w["residual"] * pi[mapping["residual"]["cpi"]]
        r["q"] = float(q)
        for gname in list(groups) + ["residual"]:
            r[f"wdiff_{gname}"] = float(w[gname])

        ref, rel, documented = emp_avail.latest_before(t, pay_yoy.dropna().index.intersection(une.index))
        r["empsit_ref_month"], r["empsit_release"], r["empsit_release_documented"] = str(ref), rel.isoformat(), documented
        r["payroll_12m"] = pay_yoy.loc[ref]
        r["unemp"] = une.loc[ref]

        ref, rel, documented = wk_avail.latest_before(t, med_g.dropna().index)
        r["wkyeng_ref_quarter"], r["wkyeng_release"], r["wkyeng_release_documented"] = str(ref), rel.isoformat(), documented
        r["median_earn_4q"] = med_g.loc[ref]
        rows.append(r)

    panel = pd.DataFrame(rows)
    panel["qK"] = panel["q"] * panel["K"]
    panel["ugapK"] = panel["ugap"] * panel["K"]
    assert panel["piece_check"].abs().max() < 0.02, panel["piece_check"].abs().max()
    assert (pd.to_datetime(panel["target_date"]) <= pd.Timestamp(DEV_TARGET_END)).all()
    panel.to_csv(os.path.join(HERE, "panel.csv"), index=False)

    log["n_decision_dates"] = int(len(panel))
    log["lag_origin_substitutions"] = lag_origin_substitutions
    log["first_decision_date"] = panel["date"].iloc[0]
    log["last_decision_date"] = panel["date"].iloc[-1]
    log["max_abs_piece_check"] = float(panel["piece_check"].abs().max())
    log["svensson_formula_check_max_abs_err_y1_y2"] = float(max(
        abs(svensson_yield(gsw.loc[date.fromisoformat(d)], 1.0) - gsw.loc[date.fromisoformat(d), "SVENY01"]) +
        abs(svensson_yield(gsw.loc[date.fromisoformat(d)], 2.0) - gsw.loc[date.fromisoformat(d), "SVENY02"])
        for d in panel["date"]))
    log["n_K1"] = int(panel["K"].sum())
    log["K1_dates"] = panel.loc[panel["K"] == 1, "date"].tolist()
    log["K_differs_if_rounded"] = panel.loc[panel["K"] != panel["K_if_rounded_to_1dp"], "date"].tolist()
    log["undocumented_release_fallbacks"] = {
        "cpi": panel.loc[~panel["cpi_release_documented"], "date"].tolist(),
        "empsit": panel.loc[~panel["empsit_release_documented"], "date"].tolist(),
        "wkyeng": panel.loc[~panel["wkyeng_release_documented"], "date"].tolist(),
    }
    json.dump(log, open(os.path.join(HERE, "build_log.json"), "w"), indent=2)
    print(json.dumps({k: log[k] for k in ["n_decision_dates", "first_decision_date", "last_decision_date", "n_K1",
                                           "K1_dates", "K_differs_if_rounded", "decision_dates_without_curve_row",
                                           "max_abs_piece_check", "svensson_formula_check_max_abs_err_y1_y2",
                                           "undocumented_release_fallbacks",
                                           "ce_reference_years_without_documented_date"]}, indent=1))


if __name__ == "__main__":
    main()
