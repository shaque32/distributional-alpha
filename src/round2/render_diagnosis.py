"""Render reports/ROUND1_DIAGNOSIS.md from round2/R1/diagnosis.json. Every number in the report is filled from the
JSON (which cites its run directory); the prose is the director's. Run after `python -m src.round2.diagnosis`."""
from __future__ import annotations

import json

from src.conductor.common import ROOT

DISCLAIMER = ("Research only. Nothing here is investment advice or a recommendation to trade. No real trades, "
              "brokerage connections, purchases or paid data were used.")


def f(x, nd=2):
    if x is None:
        return "not reached"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, (int,)):
        return str(x)
    return f"{x:.{nd}f}"


def main() -> int:
    d = json.loads((ROOT / "round2/R1/diagnosis.json").read_text())
    p, s, c, r, t, k = (d["D1_D8_power"], d["D2_D3_samples_and_baselines"], d["D4_composition"], d["D5_regimes"],
                        d["D7_timing"], d["D9_contamination"])
    L = [f"# Round 1 diagnosis by code (Wave R1)", "", f"_{DISCLAIMER}_", "",
         "Source of every number: `round2/R1/diagnosis.json`, written by `python -m src.round2.diagnosis` from the "
         "Round 1 run directories listed there, the store (predictors and release dates only) and target-free power "
         "simulations. No statistic in this wave uses a Treasury return, so no trial was spent (trial count unchanged). "
         "The contamination scan for D9 opens saved Round 1 files that contain return columns only to find which dates "
         "hold values (director ruling R1-1, `round2/decisions/R1_rulings.md`: not a trial).", "",
         "## Verdict on the starting hypotheses D1 to D9", "",
         "| # | Starting hypothesis (spec v4 §3) | Re-derived by code | Holds? |", "|---|---|---|---|"]
    L.append(f"| D1 | The design could not detect a plausible effect | C1: detectable at 80% power = {f(p['C1']['detectable'])}; "
             f"power at population R² {f(p['C1']['largest_simulated_population_r2'])} = {f(p['C1']['power_at_largest'])}. "
             f"C2: detectable = {f(p['C2']['detectable'])}; power at {f(p['C2']['largest_simulated_population_r2'])} = "
             f"{f(p['C2']['power_at_largest'])}. Round 1's grid is TOTAL population R² of the predictor term; incremental over "
             f"the baseline that is {f(p['C1']['largest_simulated_population_r2'] * (1 - s['C1']['predictor_on_baseline_r2']))} "
             f"for C1 and {f(p['C2']['largest_simulated_population_r2'] * (1 - s['C2']['predictor_on_baseline_r2']))} for C2. "
             "Clark-West and OOS clauses only, so an upper bound for the full threshold | yes |")
    L.append(f"| D2 | Too few independent observations | C1: {s['C1']['n_realized_origins']} overlapping origins, "
             f"{s['C1']['n_nonoverlapping']} non-overlapping, {s['C1']['n_oos_forecasts']} OOS forecasts, non-overlapping "
             f"regression with {f(s['C1']['nonoverlapping_regression_dof'])} dof. C2: {s['C2']['n_realized_origins']}, "
             f"{s['C2']['n_nonoverlapping']}, {s['C2']['n_oos_forecasts']} | yes |")
    L.append(f"| D3 | Overloaded baseline | C1: {s['C1']['n_baseline_regressors']} baseline regressors, first training window "
             f"{s['C1']['first_training_window']} origins; predictor-on-baseline R² {f(s['C1']['predictor_on_baseline_r2'])}. "
             f"C2: {s['C2']['n_baseline_regressors']} regressors; predictor-on-baseline R² {f(s['C2']['predictor_on_baseline_r2'])} | "
             "yes; note the R² figures in spec §3 are the predictor's spanning by the baseline, not the baseline's fit |")
    cc = c["corr"]
    sub = "; ".join(f"{k.replace('_', '-')}: {f(v['corr_unemployment_change_12m'])} (n {v['n']})" for k, v in c["by_subperiod"].items())
    bb = c["block_bootstrap_95"]
    L.append(f"| D4 (C1) | C1's employed-only decile measure moves with the cycle for mechanical reasons, with the wrong sign | "
             f"corr(W_raw, 12-month unemployment change) = {f(cc['unemployment_change_12m'])} (Spearman "
             f"{f(c['spearman_unemployment_change_12m'])}; block-bootstrap 95% interval {f(bb[0])} to {f(bb[1])}; after "
             f"removing C1's macro baseline terms {f(c['partial_corr_given_round1_macro_baseline'])}); by subperiod: {sub}. "
             f"corr with leisure-and-hospitality employment growth {f(cc['low_wage_LH_employment_growth_12m'])}; n = {c['n_dates']}. "
             "W_raw > 0 means the first decile grows more slowly than the median; the conjecture predicts a negative "
             "correlation | not established either way: the pooled sign is opposite to the conjecture, the subperiod "
             "signs alternate, and the partial correlation is near zero. A target-free correlation cannot say what drove "
             "C1's coefficient. The spec §5.3 rule still applies to Round 2 cards: an employed-only measure with a "
             "large cycle correlation must be replaced by a composition-robust one or justified |")
    c2 = c["c2_predictor_on_headline_core_energy_r2"]
    L.append(f"| D4 (C2) | C2's measure is mostly re-weighted headline, core and energy inflation | R² of q_CE on 12-month "
             f"headline, core and energy CPI inflation alone = {f(c2['r2'])} (n {c2['n']}) | yes |")
    L.append(f"| D5 | Regime interactions identified by one episode | C1 regime C=1: {r['C1']['by_value']['1.0']['n_origins']} origins, "
             f"{r['C1']['by_value']['1.0']['n_nonoverlapping']} non-overlapping, {r['C1']['by_value']['1.0']['episodes']} episode. "
             f"C2 regime K=1: {r['C2']['by_value']['1.0']['n_origins']} origins, {r['C2']['by_value']['1.0']['n_nonoverlapping']} "
             f"non-overlapping, {r['C2']['by_value']['1.0']['episodes']} episode "
             "(greedy calendar-window count; spec §3 counted one, from the January non-overlapping regression) | yes |")
    m1, m2 = d["D6_target"]["C1"], d["D6_target"]["C2"]
    L.append(f"| D6 | A low-variance, slow target with no measurable premium | unconditional mean (NW SE): C1 {f(m1['mean'])} "
             f"({f(m1['nw_se'])}), C2 {f(m2['mean'])} ({f(m2['nw_se'])}), recorded in Round 1 metrics | the absent premium "
             "holds; 'low-variance' is not shown by a number here |")
    ts = t["series"]
    L.append(f"| D7 | No information-timing advantage | median release lag after period end: CPS first decile "
             f"{f(ts['LE_D1_USUAL_WEEKLY_EARNINGS']['median_lag_days'], 0)} days (quarterly), CE quintile tables "
             f"{f(ts['CE_TOTAL_Q1']['median_lag_days'], 0)} days (annual), core CPI {f(ts['CPI_U_NSA_CORE']['median_lag_days'], 0)} "
             f"days, payrolls and unemployment {f(ts['CES_TOTAL_NONFARM_SA']['median_lag_days'], 0)} days (monthly) | yes for C1: "
             "its decile arrives after the monthly aggregates for every month of the quarter. For C2 the stale CE weights "
             "do not matter: all its time variation comes from the CPI release itself, so it has no lag and no advantage "
             "(its problem is overlap with the baseline, D3 and D4) |")
    L.append(f"| D8 | Clark-West over-rejects in this design | C1: size of the nominal test {f(p['C1']['cw_size_at_nominal_critical_value'], 3)} "
             f"at alpha {f(p['C1']['alpha'], 3)}; critical value raised from {f(p['C1']['critical_value_nominal'])} to "
             f"{f(p['C1']['critical_value_used'])} | yes (handled correctly in Round 1) |")
    L.append(f"| D9 | Author-known data | earliest Treasury target window that entered any Round 1 estimate or saved "
             f"output: {k['earliest_estimation_touched_window']}; computed in memory only (never estimated or saved) from "
             f"{k['computed_in_memory_only_from']} (ruling `{k['ruling']}`). The earliest date is conservative: those 1985 "
             "values were computed by the final C1 replication and dropped before estimation | yes, and wider than spec §3 assumed |")
    L += ["", "## Power by design lever (target-free, Round 2 threshold with simplifications, Holm family of five)", "",
          "Simplifications: " + d["power_by_design_lever"][0]["simplifications"] + ". 'Not reached' means the "
          "simulated power stays below the target up to the largest incremental R² the design can produce.", "",
          "| Design | Origins | Scored | Horizon | MDE (incremental population R²) | Same effect in one-month terms | "
          "Median OOS R² at MDE | Power where the scan stopped | Binding clause there |",
          "|---|---|---|---|---|---|---|---|---|"]
    for row in d["power_by_design_lever"]:
        L.append(f"| {row['lever']} | {row['n_origins']} | {row['scored_origins']} | {row['horizon']} | "
                 f"{f(row['mde_incremental_population_r2'], 3)} | {f(row['mde_one_month_equivalent_r2'], 3)} | "
                 f"{f(row['mde_median_oos_r2'], 3)} | {f(row['power_at_scan_stop'])} at {f(row['scan_stop'], 3)} | "
                 f"{row['binding_clause_at_scan_stop']} |")
    pt = f"{p['C1']['power_target']:.0%}"
    touched = k["earliest_estimation_touched_window"]
    L += ["", "## What the diagnosis means for Round 2 (director)", "",
          f"- The Round 1 design was not informative: under the full threshold it cannot reach {pt} power at any "
          "effect on the grid. Its fails say nothing about whether the mechanism exists.",
          "- History length is the lever that matters. With monthly origins over the long history the minimum detectable "
          "effect falls by a large factor; one-month and three-month horizons need about the same effect once both are "
          "expressed in one-month terms. Samples that start with the Round 1 window stay untestable at any plausible "
          "effect, whatever the horizon. Even the best design needs a one-month OOS R² that is high relative to the "
          "spec §5.1 justification line, so most Round 2 cards should be expected to fail the power gate.",
          "- The C1 composition story (D4) is neither confirmed nor refuted by target-free evidence. Round 2 wage cards "
          "use fixed-industry CES earnings rather than employed-only deciles anyway, which removes the question.",
          "- Both Round 1 predictors were published after the aggregates the market reacts to (D7). Round 2 cards must "
          "either use inputs released no later than those aggregates or explain the information advantage.",
          f"- The author-known window starts at {touched}, well before the Round 1 test window (D9). Untouched segments "
          "for Round 2 rates cards end before it and must carry the ruling's wording.",
          "- Nothing in this wave re-tests C1 or C2: no statistic used a target, no coefficient was estimated, and both remain "
          "closed (round2/closed_hypotheses.yaml).", ""]
    (ROOT / "reports/ROUND1_DIAGNOSIS.md").write_text("\n".join(L))
    print("wrote reports/ROUND1_DIAGNOSIS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
