<!-- template: report v1 -->
> Exploratory research produced with AI agents. Not investment advice. Results may contain errors, are not validated for trading, and backtested performance does not predict future returns.

# Distributional Alpha Research Lab: Round 3 final report (state and metro panels)

Status: final for Round 3. Every number is a placeholder resolved by code from a code-written file (`round3/report_facts.json`); the rendered copy is `reports/rendered/report_3.md`. Rules: `round3/SPEC_R3.md`. Gate record: `round3/decisions/G1_freeze.md`.

## Executive summary

**The question.** Round 2 found that free national series were too short and noisy to test any distributional hypothesis with power. Round 3 asked whether state and metro panels, where fifty states and DC give many more independent observations, could fix that, and added three ideas from a video on AI and wages: low-wage and junior workers lose out first, falling worker income weakens demand, and AI displaces entry-level jobs.

**The answer.** Panels fixed the power problem for one design, and that design's hypothesis was then rejected. The low-wage job gap card (`R3-state-01`: leisure and hospitality job growth lagging total private job growth in a state predicts a relative rise in that state's unemployment over the next three months) passed the power gate with power {{run:round3/report_facts.json#gate.R3-state-01_stage_a.power_at_plausible}} against {{run:round3/report_facts.json#required_power}} required. Run once on 1990 to 2023 data, it failed every clause. The point estimate had the wrong sign (z = {{run:round3/report_facts.json#run.z_conservative}} against the +{{run:round3/report_facts.json#run.t_promotion}} needed) and was indistinguishable from zero. The out-of-sample R-squared was {{run:round3/report_facts.json#run.oos_r2_incremental}}. Under the registered simulation assumptions the design would have detected an incremental population R-squared of {{run:round3/report_facts.json#run.equivalence_bound_incremental_population_r2}} with at least the target power ({{run:round3/report_facts.json#gate.R3-state-01_stage_a.required_power}} after the Monte Carlo margin), so this is the lab's first well-powered null: within those assumptions, effects of that size or larger are ruled out.

**The video ideas.** The demand channel at state level (`R3-state-02`, low-wage wage bill predicting retail jobs) narrowly missed the gate (power {{run:round3/report_facts.json#gate.R3-state-02_stage_a.power_at_plausible}}). The metro rent squeeze (`R3-metro-01`) and the national labour share (`R3-national-01`) missed it widely. The AI displacement card (`R3-state-03`) was rejected before the gate: the development sample holds about ten post-November-2022 months, and everything later sits in the sealed 2024 holdout. None of these was run.

**Discipline kept.** One trial was spent (the ledger now stands at {{run:round3/report_facts.json#trial_count_total}}). C1 and C2 stay closed, the 2024 onward holdout stayed sealed (no 2024 or later observation stored; lock sha256 {{run:round3/report_facts.json#holdout_lock_sha256}}), and predictors and power were fixed and committed before any outcome series was loaded.

## Power gate (before any outcome load)

| Test | Plausible OOS R-squared | Power at plausible | Passes | MDE (incremental population R-squared) |
|---|---|---|---|---|
| `R3-state-01` low-wage job gap to unemployment | {{run:round3/report_facts.json#gate.R3-state-01_stage_a.plausible_oos_r2}} | {{run:round3/report_facts.json#gate.R3-state-01_stage_a.power_at_plausible}} | {{run:round3/report_facts.json#gate.R3-state-01_stage_a.passes}} | {{run:round3/report_facts.json#gate.R3-state-01_stage_a.mde_incremental_population_r2}} |
| `R3-state-02` low-wage wage bill to retail jobs | {{run:round3/report_facts.json#gate.R3-state-02_stage_a.plausible_oos_r2}} | {{run:round3/report_facts.json#gate.R3-state-02_stage_a.power_at_plausible}} | {{run:round3/report_facts.json#gate.R3-state-02_stage_a.passes}} | {{run:round3/report_facts.json#gate.R3-state-02_stage_a.mde_incremental_population_r2}} |
| `R3-metro-01` metro rent squeeze to job growth | {{run:round3/report_facts.json#gate.R3-metro-01_stage_a.plausible_oos_r2}} | {{run:round3/report_facts.json#gate.R3-metro-01_stage_a.power_at_plausible}} | {{run:round3/report_facts.json#gate.R3-metro-01_stage_a.passes}} | {{run:round3/report_facts.json#gate.R3-metro-01_stage_a.mde_incremental_population_r2}} |
| `R3-national-01` Stage A, labour share to unemployment | {{run:round3/report_facts.json#gate.R3-national-01_stage_a.plausible_oos_r2}} | {{run:round3/report_facts.json#gate.R3-national-01_stage_a.power_at_plausible}} | {{run:round3/report_facts.json#gate.R3-national-01_stage_a.passes}} | {{run:round3/report_facts.json#gate.R3-national-01_stage_a.mde_incremental_population_r2}} |
| `R3-national-01` Stage B, labour share to 2-year Treasury excess return | {{run:round3/report_facts.json#gate.R3-national-01_stage_b.plausible_oos_r2}} | {{run:round3/report_facts.json#gate.R3-national-01_stage_b.power_at_plausible}} | {{run:round3/report_facts.json#gate.R3-national-01_stage_b.passes}} | {{run:round3/report_facts.json#gate.R3-national-01_stage_b.mde_incremental_population_r2}} |

Required power: {{run:round3/report_facts.json#required_power}} (the target power plus a Monte Carlo margin), with {{run:round3/report_facts.json#gate.R3-state-01_stage_a.n_sims}} simulations per effect size. Panel simulations use the real predictor panel, with time fixed effects, Census-division and heterogeneous common shocks, AR(1) shocks, and heteroskedastic errors that scale with predictor dispersion. Sensitivity for `R3-state-01` ({{run:round3/report_facts.json#sensitivity_n_sims}} draws, target-free, finished after the run): power at plausible {{run:round3/report_facts.json#sensitivity.persistent_clustered.power_at_plausible}} with persistent and clustered shocks, and {{run:round3/report_facts.json#sensitivity.fully_heteroskedastic.power_at_plausible}} with fully heteroskedastic errors.

## The confirmatory test (trial {{run:round3/report_facts.json#trial_count_total}})

| Clause | Result |
|---|---|
| Walk-forward Clark-West above size-adjusted critical value, OOS R-squared above zero | {{run:round3/report_facts.json#run.clauses.wf_cw}} (CW t {{run:round3/report_facts.json#run.cw_t}} against {{run:round3/report_facts.json#run.cw_crit_size_adjusted}}; OOS R-squared {{run:round3/report_facts.json#run.oos_r2_incremental}}) |
| Full-sample coefficient, conservative z above 3 in the registered direction | {{run:round3/report_facts.json#run.clauses.coef_t3}} (z {{run:round3/report_facts.json#run.z_conservative}}) |
| Sign kept in each of three subperiods | {{run:round3/report_facts.json#run.clauses.subperiods}} |
| Leave-one-cycle-out | {{run:round3/report_facts.json#run.clauses.loco}} ({{run:round3/report_facts.json#run_loco_cycles_passed}} of {{run:round3/report_facts.json#run_loco_cycles}} cycles passed; registered sign in none, wrong sign in {{run:round3/report_facts.json#run_loco_wrong_sign}}) |
| Leave-one-Census-region-out, sign kept | {{run:round3/report_facts.json#run.clauses.loro}} |

In-sample incremental R-squared: {{run:round3/report_facts.json#run.in_sample_incremental_r2}} on {{run:round3/report_facts.json#run.n_unit_months}} state-months. The independent audit (`audit/round3_run_audit.md`) reproduced every statistic from a rebuilt panel and found no bug that changes the result. It found the wrong-signed estimate comes from 2002 to 2011; without that decade the sign is as registered, but the test still fails by a wide margin.

## What this means

- The "low-wage workers go first" story, in this form, does not show up as a leading indicator. Across states, a lagging hospitality job market does not predict relatively rising unemployment three months later beyond what total job growth and unemployment's own recent path already say.
- The result is about the LAUS-modelled state unemployment rate, at latest vintage. LAUS uses payroll data as an input, so a pass could have been partly mechanical; a fail is not weakened by that.
- "Well-powered" holds under the registered simulation assumptions. The MDE comes from a coarse grid (the true value lies between the previous grid point and the reported MDE), and the run did not compute a confidence bound.

## Process notes and deviations

- Design changes before the gate were disclosed and committed first (`round3/SPEC_R3.md` section on disclosure). The card adversary's target-free checks showed the raw state predictor was dominated by 2020 to 2021, so the director registered a COVID exclusion window and winsorising, which help passing, together with heteroskedastic errors, which hurt it.
- `R3-state-02` missed by a small margin and was not redesigned: changing a design after seeing its power, in order to pass, is the forking the rules forbid.
- Citation checks (`round3/reviews/citations.md`) led to card wording fixes. The Brynjolfsson, Chandar and Chen figure was dated to its 2025 version, and the Lettau, Ludvigson and Ma claim was softened.
- Model use: card adversary on Fable; citation checks and the run audit on Sonnet; design, power code, gate decisions and this report by the director (Opus).
- Not simulated: the full-baseline robustness clause, and non-Gaussian tails.
- Gate records sit in `round3/decisions/`, not `approvals/`, because auto mode blocked that path in Rounds 1 and 2.

## What might change the answer next

- Forward test of the AI displacement idea once the holdout is opened, or as a paper-trading-style forward record, with a cleared occupational exposure measure and youth or entry-level outcomes (CPS microdata).
- Real-time state data (first-print SAE and LAUS) to rule out vintage effects.
- The demand channel with a richer outcome (state retail sales or card spending), which is likely paid or restricted.

## Reproducibility and trial ledger

`python -m src.round3.ingest predictors`, then `python -m src.round3.gate`, then (after the freeze record) `python -m src.round3.ingest outcomes` and `python -m src.round3.run R3-state-01` (refuses a second run). Facts: `python -m src.round3.report_facts`. Trial ledger: `round2/trial_ledger.csv`, {{run:round3/report_facts.json#trial_count_total}} trials, {{run:round3/report_facts.json#trial_count_round3}} from Round 3.
