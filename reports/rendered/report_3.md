<!-- template: report v1 -->
> Exploratory research produced with AI agents. Not investment advice. Results may contain errors, are not validated for trading, and backtested performance does not predict future returns.

# Distributional Alpha Research Lab: Round 3 final report (state and metro panels)

Status: final for Round 3. Every number is a placeholder resolved by code from a code-written file (`round3/report_facts.json`); the rendered copy is `reports/rendered/report_3.md`. Rules: `round3/SPEC_R3.md`. Gate record: `round3/decisions/G1_freeze.md`.

## Executive summary

**The question.** Round 2 found that free national series were too short and noisy to test any distributional hypothesis with power. Round 3 asked whether state and metro panels, where fifty states and DC give many more independent observations, could fix that, and added three ideas from a video on AI and wages: low-wage and junior workers lose out first, falling worker income weakens demand, and AI displaces entry-level jobs.

**The answer.** Panels fixed the power problem for one design, and that design's hypothesis was then rejected. The low-wage job gap card (`R3-state-01`: leisure and hospitality job growth lagging total private job growth in a state predicts a relative rise in that state's unemployment over the next three months) passed the power gate with power 0.975 against 0.821 required. Run once on 1990 to 2023 data, it failed every clause. The point estimate had the wrong sign (z = -1.216 against the +3.000 needed) and was indistinguishable from zero. The out-of-sample R-squared was -8.29e-05. Under the registered simulation assumptions the design would have detected an incremental population R-squared of 0.005 with at least the target power (0.821 after the Monte Carlo margin), so this is the lab's first well-powered null: within those assumptions, effects of that size or larger are ruled out.

**The video ideas.** The demand channel at state level (`R3-state-02`, low-wage wage bill predicting retail jobs) narrowly missed the gate (power 0.810). The metro rent squeeze (`R3-metro-01`) and the national labour share (`R3-national-01`) missed it widely. The AI displacement card (`R3-state-03`) was rejected before the gate: the development sample holds about ten post-November-2022 months, and everything later sits in the sealed 2024 holdout. None of these was run.

**Discipline kept.** One trial was spent (the ledger now stands at 5). C1 and C2 stay closed, the 2024 onward holdout stayed sealed (no 2024 or later observation stored; lock sha256 48e3c8b84c0de754909c70ca4be4d9dddd0e7de977c62d9bc731cf32bc9a9c1e), and predictors and power were fixed and committed before any outcome series was loaded.

## Power gate (before any outcome load)

| Test | Plausible OOS R-squared | Power at plausible | Passes | MDE (incremental population R-squared) |
|---|---|---|---|---|
| `R3-state-01` low-wage job gap to unemployment | 0.010 | 0.975 | yes | 0.005 |
| `R3-state-02` low-wage wage bill to retail jobs | 0.010 | 0.810 | no | 0.015 |
| `R3-metro-01` metro rent squeeze to job growth | 0.010 | 0.323 | no | 0.040 |
| `R3-national-01` Stage A, labour share to unemployment | 0.010 | 0.219 | no | 0.066 |
| `R3-national-01` Stage B, labour share to 2-year Treasury excess return | 0.010 | 0.204 | no | 0.087 |

Required power: 0.821 (the target power plus a Monte Carlo margin), with 1,000 simulations per effect size. Panel simulations use the real predictor panel, with time fixed effects, Census-division and heterogeneous common shocks, AR(1) shocks, and heteroskedastic errors that scale with predictor dispersion. Sensitivity for `R3-state-01` (300 draws, target-free, finished after the run): power at plausible 0.957 with persistent and clustered shocks, and 0.953 with fully heteroskedastic errors.

## The confirmatory test (trial 5)

| Clause | Result |
|---|---|
| Walk-forward Clark-West above size-adjusted critical value, OOS R-squared above zero | no (CW t 0.636 against 2.326; OOS R-squared -8.29e-05) |
| Full-sample coefficient, conservative z above 3 in the registered direction | no (z -1.216) |
| Sign kept in each of three subperiods | no |
| Leave-one-cycle-out | no (0 of 10 cycles passed; registered sign in none, wrong sign in 10) |
| Leave-one-Census-region-out, sign kept | no |

In-sample incremental R-squared: 8.78e-04 on 19,533 state-months. The independent audit (`audit/round3_run_audit.md`) reproduced every statistic from a rebuilt panel and found no bug that changes the result. It found the wrong-signed estimate comes from 2002 to 2011; without that decade the sign is as registered, but the test still fails by a wide margin.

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

`python -m src.round3.ingest predictors`, then `python -m src.round3.gate`, then (after the freeze record) `python -m src.round3.ingest outcomes` and `python -m src.round3.run R3-state-01` (refuses a second run). Facts: `python -m src.round3.report_facts`. Trial ledger: `round2/trial_ledger.csv`, 5 trials, 1 from Round 3.
