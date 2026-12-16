<!-- template: report v1 -->
> Exploratory research produced with AI agents. Not investment advice. Results may contain errors, are not validated for trading, and backtested performance does not predict future returns.

# Distributional Alpha Research Lab: Round 2 final report

Status: draft for Gate 4. Every number is a placeholder that code resolves from a run directory or a code-written file; the rendered copy is `reports/rendered/report_2.md`. Small counts written as words are not statistics.

## Executive summary

**The question.** Using only information available at each decision date, do measures of household distributional stress predict the macro outcomes the Fed reacts to, and then the pricing of front-end Treasuries and consumer credit, beyond what those markets and standard macro data already contain?

**The answer.** With free public data, this question cannot be tested with enough statistical power. That is the third of the three outcomes the Round 2 brief allowed (a passing signal, a well-powered null, or untestable with free data). It describes the evidence available. It is not a finding that the effect is absent.

**Why.** Round 2 was built to fix Round 1's main flaw: its tests could not have detected any plausible effect. Before any target was loaded, a code-enforced power gate simulated the full promotion threshold for every candidate. Ten cards produced 14 tests, and 0 passed. The gate needs power of at least 0.821 at the card's own plausible effect; the best test reached 0.465. The smallest effect any test could detect, as an out-of-sample R-squared, was 0.023, for a test (`R2-rates-03` Stage B) whose plausible effect was 0.010. Across all cards, the cited literature supports effects no larger than 0.030, while most tests could only detect effects several times that size.

**What was not done, by design.** No Round 2 hypothesis was frozen or run. No Treasury return, charge-off rate or other target was loaded, and no trial was spent: the ledger stands at 4 trials, all from Round 1. The sealed 2024-onward holdout was not opened. No backtest was run and no strategy is listed as viable. Running underpowered tests as confirmatory would have repeated Round 1's mistake.

**What would change the answer.** Data the lab may not use, because it is paid, restricted or not cleared for automated use: historical fed funds and SOFR futures settlements (for a true market-surprise target), consensus forecasts of payrolls, unemployment and CPI (to measure surprises rather than outcomes), lender-level or state-level consumer loss panels (cross-sectional power for credit), a long monthly series of means-tested transfers, and a first-print archive of industry earnings. Each is named against the cards it would help in the table below.

## Round 1 diagnosis (Wave R1)

Re-derived by code in `reports/ROUND1_DIAGNOSIS.md` without reading any target.

- **Power.** At the largest effect Round 1 simulated (population R-squared 0.600), power was 0.419 for C1 and 0.095 for C2, against a target of 0.800.
- **Sample.** C1 had 20 non-overlapping observations and 9 baseline regressors; C2 had 22 and 11.
- **Spanning.** C2's predictor had an R-squared of 0.902 on its own baseline: mostly ordinary inflation, re-weighted.
- **Composition (C1).** Not established either way: the correlation with the twelve-month unemployment change was 0.399, but the partial correlation given the macro baseline was -0.094 and the sign varied by subperiod.
- **Design levers.** History length mattered most. Monthly origins from the early 1970s at a one-month horizon gave the smallest detectable out-of-sample R-squared, 0.028; the Round 1 design detected nothing on the grid.

## Status of Round 2 hypotheses

No Round 2 hypothesis is confirmatory. C1 and C2 stay closed as Round 1 fails; nothing in Round 2 re-tests them.

| Card | What it proposed | Stage A target (macro) | Stage B target (market) | Adversaries | Power gate |
|---|---|---|---|---|---|
| `R2-rates-01` | Low-wage (leisure and hospitality) pay growth lagging total private pay | Core CPI, three months | Two-year Treasury excess return, one month | reject / revise | fail |
| `R2-rates-02` | Aggregate hourly pay growth below its five-year trend | Core CPI, three months | Same | reject / reject | fail |
| `R2-rates-03` | Low-wage wage bill (jobs times pay) lagging the private total | Unemployment change, three months | Same | revise / revise | fail |
| `R2-rates-04` | Rent inflation outpacing pay | Unemployment change, three months | none | reject / reject | fail |
| `R2-fiscal_inflation-01` | Rental vacancy below its five-year norm | Rent inflation change, three months | Two-year excess return, three months | revise / revise | fail |
| `R2-fiscal_inflation-02` | SNAP and TANF cash flow from the Daily Treasury Statement | Core CPI change, three months | none | reject / reject | fail (no MDE on the grid) |
| `R2-fiscal_inflation-03` | Rent and food-at-home inflation above core | Unemployment change, three months | none | revise / revise | fail |
| `R2-fiscal_inflation-04` | Low-wage payroll share growth | Rent inflation change, three months | none | reject / reject | fail |
| `R2-credit-01` | Renter squeeze: rent inflation minus low-wage pay growth | Credit card charge-off change, one quarter | none (credit capped at claim level three) | revise / revise | fail |
| `R2-credit-02` | Low-wage wage bill minus rent inflation | Same | none | reject / reject | fail |

## Power table

Every Round 2 test, its plausible effect (an out-of-sample R-squared justified from published results, checked by the citation verifier), the power the full threshold reaches at that effect, the minimum detectable effect (MDE) at the target power, and the equivalence bound a fail would have established. Full table with design details: `reports/rendered/ROUND2_POWER.md`.

| Test | Plausible OOS R-squared | Power at plausible | MDE as OOS R-squared | Equivalence bound (incremental population R-squared) | Data that would help |
|---|---|---|---|---|---|
| `R2-rates-01` Stage A | 0.020 | 0.258 | 0.077 | 0.097 | Consensus CPI forecasts; first-print earnings |
| `R2-rates-01` Stage B | 0.010 | 0.391 | 0.028 | 0.040 | Fed funds and SOFR futures settlements |
| `R2-rates-02` Stage A | 0.010 | 0.135 | 0.092 | 0.116 | Consensus CPI forecasts |
| `R2-rates-02` Stage B | 0.010 | 0.348 | 0.036 | 0.050 | Futures settlements |
| `R2-rates-03` Stage A | 0.030 | 0.447 | 0.058 | 0.072 | Consensus unemployment forecasts; state-level wage bills |
| `R2-rates-03` Stage B | 0.010 | 0.465 | 0.023 | 0.028 | Futures settlements |
| `R2-rates-04` Stage A | 0.010 | 0.144 | 0.081 | 0.105 | Metro-level rent and pay panels |
| `R2-fiscal_inflation-01` Stage A | 0.030 | 0.406 | 0.076 | 0.102 | Metro-level vacancy and new-lease rent indexes |
| `R2-fiscal_inflation-01` Stage B | 0.010 | 0.157 | 0.076 | 0.100 | Futures settlements |
| `R2-fiscal_inflation-02` Stage A | 0.010 | 0.011 | not reached by 0.890 (population) | none | A monthly means-tested transfer series back to the 1960s |
| `R2-fiscal_inflation-03` Stage A | 0.010 | 0.157 | 0.068 | 0.087 | Consensus unemployment forecasts |
| `R2-fiscal_inflation-04` Stage A | 0.020 | 0.287 | 0.069 | 0.078 | Metro-level rent and pay panels |
| `R2-credit-01` Stage A | 0.030 | 0.177 | 0.152 | 0.184 | Lender- or state-level card loss panels; monthly trust data |
| `R2-credit-02` Stage A | 0.020 | 0.165 | 0.124 | 0.142 | Same |

Because no test was run, none of these equivalence bounds was established. They show what each design could have ruled out.

Each simulation used 1,000 draws. At most 2 design versions were used for any card (one per stage); no design was changed after power was seen (`round2/decisions/R3_rulings.md`, R3-6).

## Evidence for and against

**For a real but small effect.** The mechanisms have published support at the aggregate level: rental vacancy leads rent inflation, labour-market flows forecast unemployment beyond its own lags, and cash-flow stress precedes consumer delinquency. The citation verifier confirmed every number the cards attribute to a source.

**Against a detectable effect with free data.** The same literature puts the incremental forecasting gain of distributional measures at or near zero for core inflation and one-month bond returns. The card adversaries rejected half the cards on design grounds: some predictors were aggregates rather than distributional splits, several were largely spanned by unemployment or inflation, and early CPI rent and pre-1983 core CPI carry measurement artefacts that could produce or hide a sign.

**Net.** Even under simplifications that, on balance, favour passing (`audit/round2_R3_power_and_ingest.md`, finding 4), no test came near the gate. The gap is between two and several times the plausible effect, which no permitted design lever closes.

## Data sources and vintage modes

`round2/decisions/R2_data.md` lists every source. All Round 2 inputs are free federal data: BLS hourly earnings and employment by industry (latest vintage, no first-print archive), BLS CPI (not revised), BLS unemployment (latest vintage), and the Census rental vacancy rate (as published, conservative lag). FRED and ALFRED, the Philadelphia Fed real-time data and SPF, Michigan, Atlanta Fed, OECD, BIS, BEA and every paid source were excluded.

## Limitations

- The answer is limited to free public data and to the claim levels Round 2 allowed: macro outcomes (level three) and Treasury excess returns (level four). Credit and equity prices remain untestable without a licensed price source.
- Power depends on each card's plausible effect, which is a judgement anchored on published results. A larger true effect would have been detectable; the equivalence bounds show how large.
- Design simplifications (spanning measured on available non-target terms, no full-baseline clause, no Stambaugh correlation, business days without holidays) move power by small amounts in both directions. None changes a verdict.
- One domain author saw published 2024 to 2026 charge-off values on a documentation page. No statistic was computed and no credit card was run (ruling R3-4).

## Reproducibility and trial counts

- Trial ledger (`round2/trial_ledger.csv`): 4 trials in total, 4 from Round 1 and 0 from Round 2. Power runs read no target and are not trials.
- Round 2 registry rows: 0.
- Untouched segment: Round 1 estimation touched Treasury returns from 1984-01-31 on; earlier history was available as an untouched segment for any frozen rates card. None was frozen, so no untouched-segment result exists.
- Holdout lock hash: `governance/holdout.lock`, unchanged (48e3c8b84c0de754909c70ca4be4d9dddd0e7de977c62d9bc731cf32bc9a9c1e).
- Reproduce the gate: `python -m src.round2.designs` (builds designs; never overwrites a simulated one), `python -m src.round2.cli power <design>` (append-only, hash-logged records), `python -m src.round2.power_summary`, `python -m src.round2.report_facts`, then render this file with `python -m src.evaluation.render_report reports/report_2.md`.

## Backtests, risk and paper trading

None. Under spec v4 section 7 no hypothesis reached Gate 2, so no backtest, risk memo or paper-trading record was produced.

## Governance and deviations

- Arsh instructed the lab to run without a human at the gates. Reviews were by independent agents: citation verifiers, two card adversaries (Fable and Opus), a priority scorer and a code auditor; their files are under `reviews/round2/` and `audit/`.
- Auto mode blocked the director from writing the formal Gate 1 file under `approvals/`. The decision is recorded as ruling R3-9 in `round2/decisions/R3_rulings.md`, and the formal file is left for Arsh. The stop needs no approval to take effect.
- The code audit passed with fixes; its findings and the director's rulings are R3-8.

## Open questions

- Would a state-level panel (local rent, local low-wage pay, state unemployment and, where licensed, state-level consumer loss data) give the cross-sectional power the national time series cannot? This is the most promising free-data route not tried, and it would need new cards and a fresh power gate.
- Would licensed futures and consensus data turn Stage A outcomes into true surprises? This is outside the lab's no-paid-data rule.
- Forward paper trading remains the only clean test of any future candidate.
