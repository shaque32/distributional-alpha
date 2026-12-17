"""Code-derived facts for reports/report_4.md placeholders. Reads code-written records only.
Writes round4/report_facts.json."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _j(p):
    return json.loads((ROOT / p).read_text())


def r(x, n=3):
    return None if x is None else round(float(x), n)


def _search(sc: dict) -> dict:
    """Director correction of the search count: Round 1-3 totals as counted by code, plus Round 4 cards that were
    written as designs (a card file without a 'not built' status) and distinct (card, design_version) power runs on
    a real predictor in round4/power_log.tsv (header and repeat runs of one version excluded)."""
    import yaml
    br = sc["by_round"]
    pre_cards = sum(br[k]["cards_written"] for k in br if k in ("1", "2", "3"))
    pre_tests = sum(1 for t in sc["card_tests_reaching_a_power_gate"] if t[:1] in ("C", "R") and not t.startswith("R4"))
    r4_cards = [p for p in sorted((ROOT / "round4/cards").glob("R4-*.yaml"))
                if "not built" not in str(yaml.safe_load(p.read_text()).get("status", ""))]
    rows = list(csv.DictReader(open(ROOT / "round4/power_log.tsv"), delimiter="\t"))
    r4_tests = len({(x["card"], x["design_version"]) for x in rows})
    return {"pre_round4_cards": pre_cards, "pre_round4_card_tests": pre_tests, "round4_cards": len(r4_cards),
            "round4_power_tests": r4_tests, "cards_total": pre_cards + len(r4_cards),
            "card_tests_total": pre_tests + r4_tests,
            "deflated_sharpe_trial_count": max(pre_tests + r4_tests, len(list(csv.DictReader(open(ROOT / "round2/trial_ledger.csv")))))}


def main() -> int:
    pw = _j("round4/power/R4-L/v1_power.json")
    ym = _j("round4/power/R4-M/years_needed.json")
    sc = _j("round4/facts/search_count.json")
    cor = _j("round4/facts/r3_corrections.json")
    ex = _j("round4/exposure/summary.json")
    cal = _j("round4/power/R4-L/calibration.json")
    led = list(csv.DictReader(open(ROOT / "round2/trial_ledger.csv")))
    d = pw["design"]
    sens = {k: r(v["power"]) for k, v in pw["sensitivity"]["scenarios"].items()}
    out = {
        "trial_count_total": len(led),
        "trial_count_round4": sum(row["round"] == "4" for row in led),
        "holdout_lock_sha256": hashlib.sha256((ROOT / "governance/holdout.lock").read_bytes()).hexdigest(),
        "r4l": {
            "plausible": pw["plausible"], "required_power": r(pw["required_power"]),
            "power_at_plausible": r(pw["power_at_plausible"]),
            "power_at_0_03": r(pw["power_at_effects"]["0.030"]["power"]),
            "power_at_0_015": r(pw["power_at_effects"]["0.015"]["power"]),
            "mde": r(pw["mde_theta"], 4), "mde_ratio": r(pw["mde_theta"] / pw["plausible"], 1),
            "sd_effect": r(pw["at_plausible"]["sd_effect"], 4),
            "sensitivity": sens, "n_sims": pw["n_sims"],
            "effective_units": r(d["effective_independent_units"], 1),
            "units": d["units"], "states": d["states"], "n_cells": d["n_cells"],
            "df_twoway": r(d["satterthwaite_df"]["twoway"], 1), "df_unit": r(d["satterthwaite_df"]["unit"], 1),
            "df_naics3": r(d["satterthwaite_df"]["naics3"], 1),
            "tcrit_twoway": r(d["t_crit_0.00135"]["twoway"], 2), "tcrit_unit": r(d["t_crit_0.00135"]["unit"], 2),
            "tcrit_naics3": r(d["t_crit_0.00135"]["naics3"], 2),
            "top_unit_title": d["top_leverage_units"][0]["title"],
            "top_unit_share": r(d["top_leverage_units"][0]["share"], 2),
            "verdict_date": pw["forward"]["verdict_date_if_t_reg_2026_12_17"],
            "passes": pw["passes"], "commit_at_run": pw.get("commit_at_run"),
            "run_contract": pw.get("run_contract"),
        },
        "r4m": {k: ym[k] for k in ym if k not in ("source", "consumer_rule")},
        "search": sc.get("totals", sc),
        "exposure": {"naics4_units": ex["naics4"]["n_units"],
                     "variance_kept": r(ex["naics4"]["variance_kept"]["variance_kept"]),
                     "coverage": r(ex["naics4"]["coverage_overall"])},
        "controls": {"corr_rti": r(ex["controls_naics4"]["corr_exposure_rti_empw"], 2),
                     "sector_r2": r(ex["controls_naics4"]["r2_exposure_on_sector_effects_empw"], 2)},
        "search_corrected": _search(sc),
        "calibration": {k: cal[k] for k in cal if isinstance(cal[k], (int, float, str))},
        "corrections_verified": [k for k, v in cor.get("items", cor).items() if isinstance(v, dict) and v.get("verified")],
        "r3_bound": cor.get("items", cor).get("C3", {}),
    }
    p = ROOT / "round4/report_facts.json"
    p.write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
