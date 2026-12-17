"""Effective units and bars for the paid-option candidates (SPEC_CLOSEOUT s5). Predictor only: no data is loaded.

    python -m src.closeout.effective_units      # writes closeout/effective_units.json, logs one pre-screen row

Bars: normal floor b = 3.8416 x sigma / sqrt(N); t-based bar = (t_{0.99865, N-1} + t_{0.80, N-1}) x sigma / sqrt(N).
Sigma is an assumed 3-day announcement-window SD (from reviewers, not measured). Verdicts are left null for the director.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
from pathlib import Path

from scipy.stats import t as tdist

from src.round4.common import head_sha, root, utc_now, write_json

SIGMAS = (0.04, 0.06, 0.07)
SIGMA_LABEL = "assumed 3-day announcement-window SD, from reviewers, not measured"
Z_MULT = 3.8416
N_LIST = (10, 12, 15, 20, 30, 34, 100, 150, 200)
ANCHOR_B = 0.0071
REG = dt.date(2027, 1, 15)
HORIZON_MONTHS = 36
PRESCREEN_TYPE = "effective-units pre-screen, predictor only"


def normal_floor(n: float, sigma: float) -> float:
    return Z_MULT * sigma / math.sqrt(n)


def t_bar(n: int, sigma: float) -> float | None:
    df = n - 1
    if df < 1:
        return None
    return float((tdist.ppf(0.99865, df) + tdist.ppf(0.80, df)) * sigma / math.sqrt(n))


def floors(n: int) -> dict:
    return {f"{s:.2f}": {"normal_floor": normal_floor(n, s), "t_bar": t_bar(n, s)} for s in SIGMAS}


def _add_months(d: dt.date, m: int) -> dt.date:
    y, mo = divmod(d.year * 12 + d.month - 1 + m, 12)
    return dt.date(y, mo + 1, 1) if d.day > 28 else dt.date(y, mo + 1, d.day)


def time_identified(reg: dt.date = REG, horizon_months: int = HORIZON_MONTHS, q_lag_months: int = 3,
                    m_lag_months: int = 1) -> dict:
    end = _add_months(reg, horizon_months)
    # quarters: data period starts after registration; published about q_lag_months after the quarter ends
    quarters, y, q = [], reg.year, (reg.month - 1) // 3 + 1
    while True:
        start = dt.date(y, 3 * (q - 1) + 1, 1)
        nxt = dt.date(y + (q == 4), 1 if q == 4 else 3 * q + 1, 1)          # first day after the quarter
        pub = _add_months(nxt, q_lag_months) - dt.timedelta(days=1)          # about q_lag months after quarter end
        if start > reg and pub <= end:
            quarters.append(f"{y}Q{q}")
        if start > end:
            break
        q += 1
        if q == 5:
            y, q = y + 1, 1
    months, y, m = [], reg.year, reg.month
    while True:
        start = dt.date(y, m, 1)
        nxt = dt.date(y + (m == 12), 1 if m == 12 else m + 1, 1)
        pub = _add_months(nxt, m_lag_months) - dt.timedelta(days=1)
        if start > reg and pub <= end:
            months.append(f"{y}-{m:02d}")
        if start > end:
            break
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return {
        "assumptions": [f"registration assumed {reg.isoformat()} (an assumption, not a scheduled date)",
                        f"horizon {horizon_months} months, ending {end.isoformat()}",
                        f"data periods must start after registration (only post-registration periods are evidence)",
                        f"quarterly data: publication lag about {q_lag_months // 3} quarter after quarter end",
                        f"monthly releases: publication lag about {m_lag_months} month after month end"],
        "horizon_end": end.isoformat(),
        "forward_quarters": len(quarters), "first_quarter": quarters[0] if quarters else None,
        "last_quarter": quarters[-1] if quarters else None,
        "monthly_releases": len(months), "first_month": months[0] if months else None,
        "last_month": months[-1] if months else None,
        "flag": "identification may not rest on fewer than 12 time periods: "
                + ("quarterly count %d is below 12" % len(quarters) if len(quarters) < 12 else "quarterly count ok")
                + ("; monthly count %d is below 12" % len(months) if len(months) < 12 else
                   "; monthly count %d is 12 or more, but a monthly signal in one national series is one "
                   "autocorrelated time series, not %d independent units" % (len(months), len(months))),
        "effective_units_quarterly": len(quarters), "effective_units_monthly_upper_bound": len(months)}


def compute(rt: Path | None = None) -> dict:
    rt = root(rt)
    ti = time_identified()
    nq = ti["forward_quarters"]
    cands = {
        "a": {"name": "customer-income exposure by spending category (BLS CE income-quintile tables)",
              "exposure_varies_at": "spending category (capped by the number of categories after a broad-sector effect)",
              "effective_units": None,
              "status": "not computed: needs the BLS CE income-quintile tables, and no BLS request is allowed "
                        "without LAB_CONTACT (unset); reviewer range 10 to 20 categories (unverified) shown for "
                        "illustration",
              "illustrative_units_unverified": {str(n): floors(n) for n in (10, 15, 20)},
              "external_anchor": "none public for categories at announcements",
              "verdict": None},
        "b": {"name": "time-identified designs (forward quarters and monthly releases in 36 months)",
              "exposure_varies_at": "date (one national signal)", "effective_units": nq,
              "effective_units_note": "units equal the number of dates; quarters used as the conservative count",
              "arithmetic": ti, "floors_at_quarterly_units": floors(nq) if nq >= 2 else None,
              "floors_at_monthly_units_upper_bound": floors(ti["monthly_releases"]),
              "external_anchor": "none", "verdict": None},
        "c": {"name": "dispersion of state low-wage earnings shocks before 2020", "exposure_varies_at": "state",
              "effective_units": None,
              "status": "not computed: no pre-2020 state earnings files on disk; a new load is not allowed",
              "external_anchor": "not assessed", "verdict": None},
        "d": {"name": "retailer and restaurant store footprints by state (10-K disclosures)",
              "exposure_varies_at": "firm (store footprint across states)", "effective_units": None,
              "status": "not computable without an approved sec.gov contact",
              "illustrative_units_unverified": {str(n): floors(n) for n in (30, 100, 200)},
              "illustrative_label": "reviewer guesses, tens to 200 effective firms (unverified)",
              "external_anchor": "none", "verdict": None},
        "e": {"name": "auto-loan ABS sponsors (Regulation AB II data on sec.gov)",
              "exposure_varies_at": "sponsor-month", "effective_units": None,
              "reviewer_effective_sponsor_months_unverified": 150,
              "status": "about 6 listed sponsors on one reviewer's list and about 150 effective sponsor-months "
                        "(unverified reviewer figures); sec.gov contact not approved",
              "floors_at_150": floors(150),
              "floor_at_0_04_percent": 100 * normal_floor(150, 0.04),
              "external_anchor": "none; mechanism test only", "verdict": None},
        "f": {"name": "bank branch-deposit footprints (FDIC)", "exposure_varies_at": "bank (branch footprint)",
              "effective_units": None,
              "status": "not computable: host not cleared, no licence record, no external effect anchor",
              "external_anchor": "none", "verdict": None},
        "g": {"name": "firm-level customer-income or card-panel data", "exposure_varies_at": "firm",
              "effective_units": None, "status": "not computable: price not public; no sample available",
              "external_anchor": "none public", "verdict": None},
    }
    anchor = {
        "source": "NBER w22366, reviewer reading: 0.71 percent after haircuts (unverified; the paper was not read)",
        "effect": ANCHOR_B,
        "concerns": "a proprietary firm-level real-time sales proxy and announcement returns, not a public "
                    "state-level or category-level signal",
        "units_needed_normal_floor_equals_anchor": {f"{s:.2f}": (Z_MULT * s / ANCHOR_B) ** 2 for s in SIGMAS},
        "units_needed_note": "N such that 3.8416 x sigma / sqrt(N) = 0.0071; the t-based bar needs somewhat more"}
    return {
        "written_utc": utc_now(), "commit": head_sha(rt), "generator": "python -m src.closeout.effective_units",
        "predictor_only": True, "data_loaded": "none", "not_a_trial": True,
        "sigma_label": SIGMA_LABEL, "sigmas": list(SIGMAS),
        "formulas": {"normal_floor": "b = 3.8416 x sigma / sqrt(N)",
                     "t_bar": "(t_0.99865(df = N - 1) + t_0.80(df = N - 1)) x sigma / sqrt(N)"},
        "bars": {str(n): {"n": n, **floors(n)} for n in N_LIST},
        "candidates": cands, "anchor": anchor,
    }


def log_prescreen(rt: Path, res: dict) -> bool:
    p = rt / "closeout" / "facts" / "prescreens.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() and any(json.loads(l).get("type") == PRESCREEN_TYPE for l in p.read_text().splitlines() if l.strip()):
        return False
    row = {"type": PRESCREEN_TYPE, "utc": utc_now(), "commit": res["commit"],
           "output": "closeout/effective_units.json", "outcome_data_loaded": False, "not_a_trial": True}
    with open(p, "a") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")
    return True


def _aliases(res: dict) -> dict:
    """Keys without dots (sigma 0.04 -> 'sd4pct') so report placeholders can resolve them."""
    c = res["candidates"]

    def sd(d):
        return None if d is None else {f"sd{round(float(k) * 100)}pct": v for k, v in d.items() if k != "n"}

    def pct(d):
        return None if d is None else {k: {kk: round(vv * 100, 2) for kk, vv in v.items()} for k, v in sd(d).items()}
    need = res["anchor"]["units_needed_normal_floor_equals_anchor"]
    return {"anchor_units_needed": sd(need),
            "anchor_units_needed_rounded_count": {k: int(round(v, -1)) for k, v in sd(need).items()},
            "b_floors_quarterly_pct": pct(c["b"].get("floors_at_quarterly_units")),
            "b_floors_monthly_pct": pct(c["b"].get("floors_at_monthly_units_upper_bound")),
            "e_floors_at_150_pct": pct(c["e"].get("floors_at_150")),
            "a_floors_at_10_pct": pct(c["a"]["illustrative_units_unverified"]["10"]),
            "a_floors_at_20_pct": pct(c["a"]["illustrative_units_unverified"]["20"]),
            "bars_at_200_pct": pct(res["bars"]["200"]) if "200" in res["bars"] else None,
            "bars_at_30_pct": pct(res["bars"]["30"]) if "30" in res["bars"] else None,
            "b_floors_quarterly": sd(c["b"].get("floors_at_quarterly_units")),
            "e_floors_at_150": sd(c["e"].get("floors_at_150"))}


def main(argv=None) -> int:
    rt = root()
    res = compute(rt)
    res["render_aliases"] = _aliases(res)
    write_json(rt / "closeout" / "effective_units.json", res)
    logged = log_prescreen(rt, res)
    ti = res["candidates"]["b"]["arithmetic"]
    print(json.dumps({"quarters": ti["forward_quarters"], "months": ti["monthly_releases"], "prescreen_logged": logged,
                      "e_floor_pct": res["candidates"]["e"]["floor_at_0_04_percent"],
                      "anchor_units": res["anchor"]["units_needed_normal_floor_equals_anchor"]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
