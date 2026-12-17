"""Power facts (close-out E2, E3, E5): arithmetic on the stored R4-L power record. No simulation, no outcome read.

    python -m src.closeout.power_facts      # writes closeout/facts/power_facts.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from scipy.stats import norm

from src.round4.common import head_sha, root, sha256_file, utc_now, write_json

Z_PASS = 3.0
Z_POWER = 0.8416
Z_MULT = Z_PASS + Z_POWER          # 3.8416, one-sided rule used in the lab (3.0 + 0.8416)
REC = "round4/power/R4-L/v1_power.json"
CARD = "round4/cards/R4-L.yaml"
EXPO = "round4/exposure/summary.json"


def plain_power(effect: float, sd: float) -> float:
    return float(norm.cdf(abs(effect) / sd - Z_PASS))


def compute(rt: Path | None = None) -> dict:
    rt = root(rt)
    rec = json.loads((rt / REC).read_text())
    sd = float(rec["at_plausible"]["sd_effect"])
    plaus = float(rec["plausible"])
    theta_pl = float(rec["at_plausible"]["theta"])
    mde_cr2 = float(rec["mde_theta"])
    mde_plain = Z_MULT * sd
    d = rec["design"]
    dfs, tcs = d["satterthwaite_df"], d["t_crit_0.00135"]
    clauses = {}
    for name in rec["pass_rule"]["ses"]:
        tc = abs(float(tcs[name]))
        clauses[name] = {
            "df": float(dfs[name]), "critical_t": tc,
            "mde_from_stored_fields": None,
            "mde_null_reason": "the per-clause standard error is not stored in the record (only the SD of the "
                               "estimate across draws and the CR2 MDE under the most conservative clause)",
            "mde_if_clause_se_equals_recorded_sd": (tc + Z_POWER) * sd,
            "approximation_note": "(critical t + 0.8416) x recorded SD of the estimate; assumes the clause's CR2 "
                                  "standard error equals that SD, which is an approximation",
        }
    binding = max(clauses, key=lambda k: clauses[k]["critical_t"])
    for k, v in clauses.items():
        v["binding"] = k == binding
    bb = rec["sensitivity"]["scenarios"]["block_bootstrap_predictor"]
    card_text = (rt / CARD).read_text()
    m = re.search(r"target-free proxy[^:]*:\s*(\d+)\s+weighted,\s*(\d+)\s+unweighted", card_text)
    ex = json.loads((rt / EXPO).read_text())["controls_naics4"]
    return {
        "written_utc": utc_now(), "commit": head_sha(rt), "generator": "python -m src.closeout.power_facts",
        "source": {"record": REC, "record_sha256": sha256_file(rt / REC),
                   "card": CARD, "exposure_summary": EXPO,
                   "note": "arithmetic on stored fields; no simulation, no outcome read, not a design version"},
        "recorded_sd_of_estimate": sd, "recorded_sd_of_estimate_pct": round(sd * 100, 4),
        "plain_normal": {
            "rule": "z above 3.0 plus 0.8416 (one-sided 80 percent power) => MDE = 3.8416 x SD",
            "multiplier": Z_MULT, "mde": mde_plain, "mde_ratio_to_plausible": mde_plain / plaus,
            "power_at_0_020": plain_power(0.020, sd), "power_at_0_0207": plain_power(theta_pl, sd),
            "power_formula": "Phi(|effect| / SD - 3.0)", "plausible_theta_used_0_0207": theta_pl,
            "verdict_note": "fails under both the plain-normal and the CR2 rule"},
        "cr2_recorded": {
            "mde": mde_cr2, "mde_ratio_to_plausible": mde_cr2 / plaus,
            "power_at_plausible": float(rec["power_at_plausible"]),
            "required_power": float(rec["required_power"]), "plausible": plaus,
            "binding_clause": binding},
        "clauses": clauses, "binding_clause": binding,
        "bootstrap_predictor_scenario": {
            "median_effective_units": float(bb["eff_units_median"]),
            "median_df_twoway": float(bb["df_twoway_median"]),
            "power": float(bb["power"]), "gating": bool(bb["gating"]),
            "min_power_required": float(rec["sensitivity"]["min_power_non_registered"])},
        "target_free_proxy_units": {
            "weighted": int(m.group(1)) if m else None, "unweighted": int(m.group(2)) if m else None,
            "source": f"{CARD} (target-free proxy recorded before any power run)",
            "design_effective_units_in_record": float(d["effective_independent_units"])},
        "exposure_controls_e5": {
            "sector_r_squared": float(ex["r2_exposure_on_sector_effects_empw"]),
            "routine_task_correlation": float(ex["corr_exposure_rti_empw"]),
            "source": EXPO},
    }


def main(argv=None) -> int:
    rt = root()
    res = compute(rt)
    write_json(rt / "closeout" / "facts" / "power_facts.json", res)
    print(json.dumps({k: res[k] for k in ("recorded_sd_of_estimate", "plain_normal", "binding_clause")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
