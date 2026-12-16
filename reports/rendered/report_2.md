<!-- template: report v1 -->
> Exploratory research produced with AI agents. Not investment advice. Results may contain errors, are not validated for trading, and backtested performance does not predict future returns.

# Distributional Alpha Research Lab: Round 2 final report

Status: draft for Gate 4, revised after two report fact-check rounds (`reviews/report_2.md`). Every number is a placeholder that code resolves from a code-written file; the rendered copy is `reports/rendered/report_2.md`. Small counts written as words are not statistics. The ratio range in the summary covers the tests that have a minimum detectable effect.

## Executive summary

**The question (Round 2 brief, §1).** Using only information available at each decision date, do measures of household distributional stress predict errors in market pricing (rates, consumer credit, consumer equities) beyond what rates, spreads, earnings and surveys already price, in ways that are executable after costs, carry and risk?

**What Round 2 could reach.** With free, cleared data, Round 2 could reach two parts of that question: whether distributional measures predict the national macro outcomes the Fed reacts to (claim level three), and whether they predict excess returns on Treasury zeros from the Board's fitted curve (level four, as a proxy for front-end rates). Consumer credit could be reached only as an outcome (card charge-offs, level three), not as a price. Consumer equities could not be reached at all, because no free licensed price source was cleared. Executability after costs, carry and risk (claim levels five and six) could only have followed a passing test, so it was out of reach.

**The answer.** None of the ten Round 2 designs built on free national time series had enough statistical power to test its hypothesis. This is the third outcome the Round 2 brief allowed (a passing signal, a well-powered null, or untestable with free data), in a specific form: the national monthly and quarterly series available for free are too short and too noisy for effects of the size the cards' authors judged plausible from related published results. It is not a finding that the effect is absent, and it does not rule out free routes the lab did not try, such as state or metro panels (see Open questions).

**Why.** Round 2 was built to fix Round 1's main flaw: its tests could not have detected any plausible effect. Before any outcome was loaded as a target, a code-enforced power gate simulated the promotion threshold for every candidate (every clause except the full-baseline robustness clause, with Gaussian shocks). Ten cards produced 14 tests, and 0 passed. The gate needs power of at least 0.821 at the card's own plausible effect (the target of 0.800 plus a Monte Carlo margin); the best test reached 0.465. The smallest detectable out-of-sample R-squared of any test was 0.023, for a test (`R2-rates-03` Stage B) whose plausible effect was 0.010. The cards' plausible effects are author judgements anchored on published results for related, mostly aggregate, predictors, and none exceeds 0.030. Across tests, the detectable effect was between 1.917 and 9.170 times the plausible one.

**What was not done, by design.** No Round 2 hypothesis was frozen, registered or run, and no exploratory run was made (the option in brief §5.1, item four was not used, because brief §7 stops the round before Wave R4 when no card passes, and an exploratory result could not have been read without power; ruling R3-9). No Treasury return, charge-off rate or forward Stage A outcome was used. Past values of the Stage A outcome series (core CPI, CPI rent, unemployment) did enter the spanning measure of seven Stage A power designs as baseline terms, which the director ruled is allowed because the brief puts the lagged outcome in the core baseline (ruling R3-8; the code audit called the reading defensible). No trial was spent: the ledger stands at 4 trials, all from Round 1. The 2024-onward holdout was not opened; one exposure of published 2024 to 2026 charge-off values on a documentation page is recorded in ruling R3-4. No backtest was run and the trading-viability list is empty.

**What might change the answer.** The director's judgement, not simulated: cross-sectional free data the lab did not try (state and metro panels of rent, pay and unemployment); paid data (historical fed funds and SOFR futures settlements for a true market-surprise target; consensus forecasts, which would change the target from outcomes to surprises rather than add power); and data that is restricted or unavailable (lender-level loss panels, a long monthly transfer series, a first-print archive of industry earnings). Each test's entry is in the power table.

## Round 1 diagnosis (Wave R1)

Re-derived by code in `reports/ROUND1_DIAGNOSIS.md`. No statistic used a target; the contamination scan opened saved Round 1 files with return columns only to see which dates held values (ruling R1-1).

- **Power.** At the largest effect Round 1 simulated (total population R-squared 0.600, not incremental over the baseline), power was 0.419 for C1 and 0.095 for C2, against a target of 0.800. Round 1 simulated only two clauses of its threshold, so these figures are an upper bound on its real power.
- **Sample.** C1 had 20 non-overlapping observations and 9 baseline regressors; C2 had 22 and 11.
- **Spanning.** C2's predictor had an R-squared of 0.902 on its own baseline: mostly ordinary inflation, re-weighted.
- **Composition (C1).** Not established either way: the correlation with the twelve-month unemployment change was 0.399, but the partial correlation given the macro baseline was -0.094 and the sign varied by subperiod.
- **Design levers.** History length mattered most. Monthly origins from the early 1970s at a one-month horizon gave the smallest detectable out-of-sample R-squared, 0.028; the Round 1 design detected nothing on the grid.

## Status of Round 2 hypotheses

No Round 2 hypothesis is confirmatory. C1 and C2 stay closed as Round 1 fails; nothing in Round 2 re-tests them, and both adversary panels found no card to be a re-parameterisation of a closed test.

| Card | What it proposed | Stage A target (macro) | Stage B target (market) | Adversaries (Fable / Opus) | Strongest adversary reason | Power gate |
|---|---|---|---|---|---|---|
| `R2-rates-01` | Low-wage (leisure and hospitality) pay growth lagging total private pay | Core CPI, three months | Two-year Treasury excess return, one month | reject / revise | Partly a cycle and industry-mix proxy; no slack term in the core baseline | fail |
| `R2-rates-02` | Aggregate hourly pay growth below its five-year trend | Core CPI, three months | Same | reject / reject | Not distributional: production workers are most of private payrolls | fail |
| `R2-rates-03` | Low-wage wage bill (jobs times pay) lagging the private total | Unemployment change, three months | Same | revise / revise | Registered sign contradicted in goods-led recessions; the low-wage leg is never isolated | fail |
| `R2-rates-04` | Rent inflation outpacing pay | Unemployment change, three months | none | reject / reject | A slow proxy for the inflation regime; weaker duplicate of `R2-fiscal_inflation-03` | fail |
| `R2-fiscal_inflation-01` | Rental vacancy below its five-year norm | Rent inflation change, three months | Two-year excess return, three months | revise / revise | Known base-year term missing from the baseline; early CPI rent bias | fail |
| `R2-fiscal_inflation-02` | SNAP and TANF cash flow from the Daily Treasury Statement | Core CPI change, three months | none | reject / reject | Too few origins; the informative episode is the one the brief forbids leaning on | fail |
| `R2-fiscal_inflation-03` | Rent and food-at-home inflation above core | Unemployment change, three months | none | revise, exploratory only, otherwise reject / revise | Pre-1983 core CPI builds in a policy-driven relation of the opposite sign | fail |
| `R2-fiscal_inflation-04` | Low-wage payroll share growth | Rent inflation change, three months | none | reject / reject | Its cited source does not support the claim that rent responds more than other core components; duplicates other cards | fail |
| `R2-credit-01` | Renter squeeze: rent inflation minus low-wage pay growth | Credit card charge-off change, one quarter | none (credit capped at level three) | revise / revise | Published delinquency already leads charge-offs and is missing from the core baseline | fail |
| `R2-credit-02` | Low-wage wage bill minus rent inflation | Same | none | reject / reject | Largely spanned by unemployment; residual has no reason to carry the sign | fail |

## Power table

Every Round 2 test: its plausible effect (an out-of-sample R-squared that the card's author judged from published results; the citation verifiers confirmed the cited numbers, not the judgement), the power at that effect, the minimum detectable effect (MDE) as the median simulated out-of-sample R-squared at the target power, and the equivalence bound a fail would have set, in incremental population R-squared. The population-unit bound depends on the spanning setting of the design (`R2-rates-03` and `R2-credit-02` were simulated with zero spanning under their registered residualisation rules); the out-of-sample MDE is the stable figure (code audit, finding 4). Full design details: `reports/rendered/ROUND2_POWER.md`.

| Test | Plausible OOS R-squared | Power at plausible | MDE, median simulated OOS R-squared | Equivalence bound (incremental population R-squared) | Data that might help (director's judgement; status) |
|---|---|---|---|---|---|
| `R2-rates-01` Stage A | 0.020 | 0.258 | 0.077 | 0.097 | Consensus CPI forecasts (paid); first-print industry earnings (unavailable) |
| `R2-rates-01` Stage B | 0.010 | 0.391 | 0.028 | 0.040 | Fed funds and SOFR futures settlements (paid) |
| `R2-rates-02` Stage A | 0.010 | 0.135 | 0.092 | 0.116 | Consensus CPI forecasts (paid) |
| `R2-rates-02` Stage B | 0.010 | 0.348 | 0.036 | 0.050 | Futures settlements (paid) |
| `R2-rates-03` Stage A | 0.030 | 0.447 | 0.058 | 0.072 | State-level wage bills and unemployment (free, not tried) |
| `R2-rates-03` Stage B | 0.010 | 0.465 | 0.023 | 0.028 | Futures settlements (paid) |
| `R2-rates-04` Stage A | 0.010 | 0.144 | 0.081 | 0.105 | Metro-level rent and pay panels (free in part, not tried) |
| `R2-fiscal_inflation-01` Stage A | 0.030 | 0.406 | 0.076 | 0.102 | Metro-level vacancy and new-lease rent indexes (free in part, not tried) |
| `R2-fiscal_inflation-01` Stage B | 0.010 | 0.157 | 0.076 | 0.100 | Futures settlements (paid) |
| `R2-fiscal_inflation-02` Stage A | 0.010 | 0.011 | not reached (grid stopped at incremental population R-squared 0.890, the most this design allows, with power 0.808) | none | A monthly means-tested transfer series back to the 1960s (unavailable) |
| `R2-fiscal_inflation-03` Stage A | 0.010 | 0.157 | 0.068 | 0.087 | State-level unemployment and price panels (free in part, not tried) |
| `R2-fiscal_inflation-04` Stage A | 0.020 | 0.287 | 0.069 | 0.078 | Metro-level rent and pay panels (free in part, not tried) |
| `R2-credit-01` Stage A | 0.030 | 0.177 | 0.152 | 0.184 | Lender- or state-level card loss panels (paid or restricted); monthly card-trust data (not cleared) |
| `R2-credit-02` Stage A | 0.020 | 0.165 | 0.124 | 0.142 | Same as `R2-credit-01` |

No test was run, so none of these bounds was established; they show what each design could have ruled out. `R2-fiscal_inflation-02` was designed by hand with assumed persistence and spanning, because the Daily Treasury Statement was not loaded (ruling R3-3).

Each simulation used 1,000 draws. At most 2 design versions were used for any card (one per stage). The director judged that no permitted design lever could close gaps of this size and tried no second version of any test (ruling R3-6); that judgement was not simulated.

## Research-priority map and trading-viability list

Priority scores from the independent scorer (`round2/scores.csv`; ordinal research priority only, never used for the gate):

| Card | Plausibility | Novelty | Data access | Feasibility | Total |
|---|---|---|---|---|---|
| `R2-fiscal_inflation-01` | 7 | 4 | 8 | 4 | 23 |
| `R2-rates-03` | 4 | 5 | 9 | 4 | 22 |
| `R2-fiscal_inflation-03` | 3 | 5 | 9 | 3 | 20 |
| `R2-fiscal_inflation-04` | 4 | 4 | 9 | 3 | 20 |
| `R2-credit-01` | 5 | 6 | 6 | 2 | 19 |
| `R2-rates-01` | 3 | 4 | 9 | 3 | 19 |
| `R2-rates-04` | 2 | 5 | 9 | 2 | 18 |
| `R2-credit-02` | 4 | 5 | 6 | 2 | 17 |
| `R2-rates-02` | 2 | 3 | 9 | 2 | 16 |
| `R2-fiscal_inflation-02` | 3 | 7 | 3 | 1 | 14 |

Trading-viability list: empty. No hypothesis reached a backtest.

## Evidence for and against

**For a real but small effect.** The mechanisms have published support at the aggregate level: rental vacancy leads rent inflation, labour-market flows forecast unemployment beyond its own lags, and cash-flow stress precedes consumer delinquency. The citation verifiers found every number they checked in the source the card cites, with caveats: two sources on `R2-fiscal_inflation-01` were not fetched, only one date of the Treasury statement layout was checked, some text came through a summarising reader, some verdicts were partial (for example, the Barnichon and Nekarda horizon claim and the Crone, Nakamura and Voith rent-bias dates), and one card (`R2-fiscal_inflation-04`) overstated its source's mechanism claim.

**Against a detectable effect with free data.** The cited studies find little or no out-of-sample gain from related aggregate predictors: hourly earnings for core inflation, and single macro predictors by OLS for one-month bond returns (a Bayesian model with a broad macro factor reached a few percent in one study). None of the cited studies tests the distributional measures themselves out of sample. The card adversaries rejected half the cards on design grounds: some predictors were aggregates rather than distributional splits, several were largely spanned by unemployment or inflation, and early CPI rent and pre-1983 core CPI carry measurement artefacts.

**Net.** No test came near the gate. The code audit re-ran six designs, mostly `R2-rates-03`, with individual settings changed (spanning, the innovation correlation, the first scored origin, the cycle and subperiod clauses, the IVX rule). Single changes moved power by modest amounts in both directions, and the most favourable combinations it tried stayed well below the gate (`audit/round2_R3_power_and_ingest.md`, findings 3 and 4). It did not vary the full-baseline clause or the shock distribution.

## Data sources and vintage modes

`round2/decisions/R2_data.md` lists every source.
- Loaded for Round 2: BLS hourly earnings and employment of production and nonsupervisory workers by industry (latest vintage, no first-print archive; the leisure and hospitality history before the 2003 NAICS conversion is a BLS reconstruction), BLS CPI aggregates (not revised; CPI rent missed turnover increases until the late 1970s with bias reported until 1985; core CPI included mortgage interest before 1983), BLS unemployment (latest vintage), and the Census rental vacancy rate (as published, conservative lag).
- Reloaded from Round 1 unchanged: the GSW curve (its shortest maturities are extrapolations), H.15 yields, CE expenditure shares, CPS earnings deciles.
- Cleared but not loaded: Board charge-off rates, the Daily Treasury Statement, NY Fed EFFR, SOFR and ACM.
- Excluded: FRED and ALFRED, the Philadelphia Fed real-time data and SPF, Michigan, Atlanta Fed, OECD, BIS, BEA and every paid source.

## Limitations

- The answer covers the ten designs, the free national series and the claim levels Round 2 allowed. Credit and equity prices remain untestable without a licensed price source, and cross-sectional designs were not tried.
- Power depends on each card's plausible effect, a judgement. A true effect at or above a test's MDE would have been detected with at least the target power; `R2-fiscal_inflation-02` has no MDE on the grid.
- The design builder read the whole store file into memory, curve rows included, and then selected series by id; no curve, return or charge-off value entered any computation, while past Stage A outcome values entered seven spanning measures as stated above (code audit, last finding).
- The simulation omits the full-baseline clause and the Stambaugh correlation, uses Gaussian shocks, ignores holidays in business-day dates, and measures spanning on the core terms it could read without touching a market target or an unloaded series.
- Open design issues the adversaries and auditor raised, for any future test of these cards: the base-year term in targets built as changes in twelve-month inflation; delinquency missing from the credit core baseline; roll-down not netted from Stage B returns; the rates cards' last target publishing after the holdout start; the lagged-outcome spanning rule (R3-8); the ten-year first-origin rule (R3-2); and a month-end date error in the design builder, corrected after the runs with negligible effect (R3-8).

## Reproducibility and trial counts

Full trial ledger, both rounds (`round2/trial_ledger.csv`):

| Trial | Round | Run | Hypothesis | Kind |
|---|---|---|---|---|
| 1 | 1 | `C1` | `H-rates_front_end-01` | confirmatory |
| 2 | 1 | `C2` | `H-fiscal_inflation-02` | confirmatory |
| 3 | 1 | `C1x_h15` | `H-rates_front_end-01` | exploratory |
| 4 | 1 | `C2x_residual_core` | `H-fiscal_inflation-02` | exploratory |

Totals by code: 4 trials, 4 from Round 1 and 0 from Round 2. Power runs read no target and are not trials. Round 2 registry rows: 0.

- Untouched segment: no Round 1 estimate touched Treasury returns before 1984-01-31. That history is untouched, not unseen: Round 1 code computed twelve-month returns in memory from the late 1950s and discarded them before estimation, and every model's training data includes the post-war rate history (ruling R0-1). No rates card was frozen, so no untouched-segment result exists.
- Holdout lock: `governance/holdout.lock` unchanged (sha256 48e3c8b84c0de754909c70ca4be4d9dddd0e7de977c62d9bc731cf32bc9a9c1e).
- Reproduce: each record under `round2/power/` embeds the design it simulated, the seed and the draw count; re-running `power_gate` on that embedded design in memory reproduces it (the code auditor did this for three records). Re-running the command line tool would log a new design version instead. Then run `python -m src.round2.power_summary`, `python -m src.round2.report_facts` and `python -m src.evaluation.render_report reports/report_2.md`.

## Backtests, risk and paper trading

None. Under spec v4 section 7 no hypothesis reached Gate 2, so no backtest, risk memo or paper-trading record was produced.

## Governance and deviations

- Under the Round 2 brief (§2) and `governance/approval_mode.yaml` (director_auto), the director was to write and commit each gate record itself, as Arsh confirmed. In this session auto mode blocked the director from writing under `approvals/`, so the Round 2 Gate 1 and Gate 4 records do not exist as files. The Gate 1 outcome is recorded as ruling R3-9; the Gate 4 decision on this report is recorded in `round2/decisions/R6_gate4.md`. The stop before Wave R4 needs no approval to take effect. Committing the two formal files is left to Arsh.
- Deviation from brief §5.1 item two: the power simulation did not include the full-baseline clause or the Stambaugh correlation (see Limitations).
- Independent reviews: the R0 code auditor (three rounds, `audit/round2_R0_power_and_checks.md`), the R1 results adversaries (`reviews/round2_R1_diagnosis.*.md`), citation verifiers and card adversaries (`reviews/round2/`), the priority scorer (`round2/scores.csv`), the R3 code auditor (`audit/round2_R3_power_and_ingest.md`, pass with fixes; the date rule, builder residualisation and no-overwrite rule were fixed, the remaining Census parser gaps it noted were not changed, and the other findings were ruled on in R3-8) and this report's fact-check (`reviews/report_2.md`).
- Rulings that shape the result: quarterly decision dates for the credit cards (R3-5), the hand-built `R2-fiscal_inflation-02` design (R3-3), the design rules (R3-2) and no further design versions (R3-6).

## Open questions

- Would state or metro panels (local rent, low-wage pay and unemployment, and, where licensed, local consumer loss data) give the cross-sectional power the national series cannot? This is the most promising free route not tried. It needs new cards and a fresh power gate.
- Would licensed futures settlements make the Stage B target a true market surprise, and would consensus forecasts make Stage A a surprise test? Both are outside the no-paid-data rule.
- Forward paper trading remains the only clean test of any future candidate.
