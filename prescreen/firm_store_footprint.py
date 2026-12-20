"""PS-2: predictor-only pre-screen for firm exposure to lower-income customers (see prescreen/README.md).

    uv run python -m prescreen.firm_store_footprint        # writes prescreen/firm_store_footprint.{json,yaml}

No outcome data is loaded and no network request is made. Every number in the outputs is computed here from the
anchor figures below (checked against the raw text of the anchor PDF) and the stated assumptions.
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import yaml
from scipy.stats import norm, t as tdist

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "prescreen" / "firm_store_footprint.json"
OUT_YAML = ROOT / "prescreen" / "firm_store_footprint.yaml"
PRESCREENS = ROOT / "closeout" / "facts" / "prescreens.jsonl"
PRESCREEN_TYPE = "PS-2 firm lower-income store-footprint pre-screen, predictor only"

ANCHOR = {
    "citation": "Smajlbegovic, E., Regional Economic Activity and Stock Returns, JFQA 54(3) 2019, 1051-1082; "
                "figures from the 2015 working-paper version",
    "url": "https://ideas.repec.org/jmp/2015/psm196.pdf",
    "ssrn": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2348352",
    "sample": "1995-07 to 2014-06",
    "months": 228,
    "firms_per_month": 4100,
    "ew_alpha_pct_month": 0.467, "ew_t": 4.85,
    "vw_alpha_pct_month": 0.431, "vw_t": 3.03,
    "verification": "numbers matched by grep against pdftotext output of the PDF, 2026-12-20",
    "data_ends_before_2024": True,
}
HAIRCUT = 0.42 * 0.5            # cut 58 percent, then halve
SERIES_RULE = 14.8              # years needed = 14.8 / SR^2 (REOPEN item 6)
HORIZON_MONTHS = 36
Z_NORMAL = 3.8416
SIGMA_IDIO_PCT = (8.0, 10.0, 12.0)   # monthly idiosyncratic SD, stated range (unverified)


def quintile_gap_sd() -> float:  # noqa: D401
    """Mean of the top minus bottom quintile of a standard normal."""
    return float(2 * norm.pdf(norm.ppf(0.8)) / 0.2)


def series_years(alpha: float, t: float, months: int, haircut: float) -> dict:
    sr_m = t / math.sqrt(months)
    sr_a = sr_m * math.sqrt(12)
    sr_h = sr_a * haircut
    return {"sr_annual_raw": sr_a, "sr_annual_haircut": sr_h,
            "years_needed_raw": SERIES_RULE / sr_a ** 2, "years_needed_haircut": SERIES_RULE / sr_h ** 2,
            "horizon_years": HORIZON_MONTHS / 12}


def units_needed(b_pct: float, sigma_pct: float, months: int = HORIZON_MONTHS) -> dict:
    df = months - 1
    k_t = float(tdist.ppf(0.99865, df) + tdist.ppf(0.80, df))
    n_normal = (Z_NORMAL * sigma_pct / b_pct) ** 2 / months
    n_t = (k_t * sigma_pct / b_pct) ** 2 / months
    return {"df": df, "t_multiplier": k_t, "n_eff_needed_normal_floor": n_normal, "n_eff_needed_t_bar": n_t}


def bars_at(n_eff: float, sigma_pct: float, months: int = HORIZON_MONTHS) -> dict:
    df = months - 1
    se = sigma_pct / math.sqrt(n_eff * months)
    return {"normal_floor_pct": Z_NORMAL * se, "t_bar_pct": float(tdist.ppf(0.99865, df) + tdist.ppf(0.80, df)) * se}


def compute() -> dict:
    gap = quintile_gap_sd()
    n_cap = ANCHOR["firms_per_month"]
    out = {"anchor": ANCHOR, "haircut_multiplier": HAIRCUT, "quintile_gap_sd": gap, "n_eff_upper_bound": n_cap,
           "sigma_idio_pct_month_stated_range": list(SIGMA_IDIO_PCT), "weightings": {}}
    for w in ("ew", "vw"):
        alpha, t = ANCHOR[f"{w}_alpha_pct_month"], ANCHOR[f"{w}_t"]
        b_raw = alpha / gap
        b_h = alpha * HAIRCUT / gap
        units = {f"sd{int(s)}pct": {"raw": units_needed(b_raw, s), "haircut": units_needed(b_h, s),
                                     "bars_at_upper_bound": bars_at(n_cap, s)} for s in SIGMA_IDIO_PCT}
        out["weightings"][w] = {
            "per_sd_effect_pct_month_raw": b_raw, "per_sd_effect_pct_month_haircut": b_h,
            "series": series_years(alpha, t, ANCHOR["months"], HAIRCUT), "units": units}
    ew = out["weightings"]["ew"]
    min_needed_raw = min(ew["units"][k]["raw"]["n_eff_needed_normal_floor"] for k in ew["units"])
    out["checks"] = {
        "series_fails_even_unhaircut": bool(ew["series"]["years_needed_raw"] > ew["series"]["horizon_years"]),
        "units_fail_even_unhaircut_at_upper_bound": bool(min_needed_raw > n_cap),
        "units_fail_after_haircut_at_upper_bound": bool(min(ew["units"][k]["haircut"]["n_eff_needed_normal_floor"]
                                                            for k in ew["units"]) > n_cap),
        "min_n_eff_needed_unhaircut_normal_floor": float(min_needed_raw),
    }
    out["verdict"] = "FAIL" if (out["checks"]["series_fails_even_unhaircut"]
                               or out["checks"]["units_fail_after_haircut_at_upper_bound"]) else "NEEDS_N_EFF"
    return out


def fields(res: dict) -> dict:
    ew = res["weightings"]["ew"]
    s, u10 = ew["series"], ew["units"]["sd10pct"]
    r = lambda x, d=2: round(x, d)  # noqa: E731
    return {
        "theme": "firm exposure to lower-income customers via 10-K store footprints by state",
        "verdict": res["verdict"],
        "fields": {
            "1_unit": {"pass": True, "value": "listed US retailers and restaurants; exposure varies by firm (store-"
                       "weighted lower-income household share across states)"},
            "2_effective_units": {"pass": False, "value": f"not measured (no sec.gov contact used); upper bound "
                                  f"{res['n_eff_upper_bound']} (anchor's all-sector universe); needed at sigma 10% "
                                  f"after haircut: {r(u10['haircut']['n_eff_needed_normal_floor'], 0):.0f}; needed even "
                                  f"unhaircut at the most favourable sigma: "
                                  f"{r(res['checks']['min_n_eff_needed_unhaircut_normal_floor'], 0):.0f}"},
            "3_df_and_bars": {"pass": False, "value": f"Fama-MacBeth df {u10['raw']['df']}; at the upper bound and "
                              f"sigma 10%: normal floor {r(u10['bars_at_upper_bound']['normal_floor_pct'], 3)}%, t-bar "
                              f"{r(u10['bars_at_upper_bound']['t_bar_pct'], 3)}% a month per SD"},
            "4_anchor": {"pass": True, "value": f"{res['anchor']['citation']}; per-SD effect "
                         f"{r(ew['per_sd_effect_pct_month_raw'], 3)}% a month raw, "
                         f"{r(ew['per_sd_effect_pct_month_haircut'], 4)}% after haircut"},
            "5_noise": {"pass": True, "value": "series noise from the anchor's own t-stat; monthly idiosyncratic SD "
                        "8 to 12 percent as a stated range (unverified)"},
            "6_power": {"pass": False, "value": f"one long-short series: annual SR {r(s['sr_annual_raw'])} raw, "
                        f"{r(s['sr_annual_haircut'])} after haircut; years needed {r(s['years_needed_raw'], 1)} raw, "
                        f"{r(s['years_needed_haircut'], 0):.0f} after haircut, against {s['horizon_years']:.0f}"},
            "7_forward_wait": {"pass": False, "value": "36 monthly periods fit the horizon, but the power above "
                               "cannot be reached inside it"},
            "8_licence_hosts": {"pass": False, "value": "sec.gov: allowlisted, terms partly read, no approved contact "
                                "(not needed for this verdict); state income: www2.census.gov file server reachable, "
                                "api.census.gov needs a key (no sign-ups)"},
            "9_instrument": {"pass": True, "value": "listed retail and restaurant stocks, long-short; tradable at "
                             "USD 100k to 1M; costs not estimated because the screen fails earlier"},
            "10_inequality_content": {"pass": False, "value": "closest published finding is the anchor itself "
                                      "(regional activity, all sectors); a lower-income version is a narrower subset "
                                      "of a published effect, so not clearly distinct"},
        },
    }


def head_sha() -> str:
    return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def log_prescreen(commit: str, verdict: str) -> bool:
    if PRESCREENS.exists() and any(json.loads(l).get("type") == PRESCREEN_TYPE
                                   for l in PRESCREENS.read_text().splitlines() if l.strip()):
        return False
    import datetime as dt
    row = {"type": PRESCREEN_TYPE, "utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "commit": commit, "output": "prescreen/firm_store_footprint.yaml", "verdict": verdict,
           "outcome_data_loaded": False, "not_a_trial": True}
    with open(PRESCREENS, "a") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")
    return True


def main() -> None:
    res = compute()
    res["commit"] = head_sha()
    OUT_JSON.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    OUT_YAML.write_text(yaml.safe_dump(fields(res), sort_keys=False, width=110))
    logged = log_prescreen(res["commit"], res["verdict"])
    print(json.dumps({"verdict": res["verdict"], **res["checks"], "logged": logged}, indent=1))


if __name__ == "__main__":
    main()
