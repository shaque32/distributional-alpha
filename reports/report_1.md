<!-- template: report v1 -->
> Exploratory research produced with AI agents. Not investment advice. Results may contain errors, are not validated for trading, and backtested performance does not predict future returns.

# Distributional Alpha Research Lab: final report

Status: draft for Gate 4, revised after the report fact-check (`reviews/report_1.md`). It has not been approved for release or sharing.

Every number in this report is a placeholder that code resolves from a run directory, a code-written comparison file or the lab state; the rendered copy shows the values. Small counts written as words (for example, two tests) are not statistics. Card and file names are shown in code type.

## Executive summary

**The question.** Using only information available at each decision date, do measures of household distributional stress predict errors in market pricing (rates, consumer credit, consumer equities) beyond what rates, spreads, earnings and surveys already price?

**The answer, for now, is no.** The lab found no evidence of tradable, distribution-based mispricing. That answer is narrow and held with low confidence, for three reasons set out below: only a Treasury proxy for the rates market could be tested, the tests had little statistical power, and credit and equity prices could not be tested at all.

**What was tested.** Two hypotheses were frozen before any target data was loaded and each was run once on the development sample (decision dates from {{run:experiments/C1/runs/20261216T033935Z/metrics.json#design.first_decision_date}} for the first test and {{run:experiments/C2/runs/20261216T034055Z/metrics.json#design.first_decision_date}} for the second, through {{run:experiments/C1/runs/20261216T033935Z/metrics.json#design.last_realizable_origin}}). Both predict the same target: the twelve-month excess return on a two-year Treasury zero over the one-year yield.

- **C1, the spec's H1 (the Stevenson-type mechanism).** When low-wage earnings growth lags the median, and core inflation is not high, front-end rates should end lower than priced. Result: fail on every clause. In the counted run, adding the signal made forecasts worse than the baseline (out-of-sample R-squared {{run:experiments/C1/runs/20261216T033935Z/metrics.json#walk_forward.oos_r2}} over {{run:experiments/C1/runs/20261216T033935Z/metrics.json#walk_forward.n_test}} forecasts; Clark-West p {{run:experiments/C1/runs/20261216T033935Z/metrics.json#threshold.clauses.clark_west.value}}). The coefficient was {{run:experiments/C1/runs/20261216T033935Z/metrics.json#coefficients.ols_beta.W_1mC}}, opposite to the registered sign.
- **C2, the income-weighted price squeeze.** When prices of what low-income households buy rise faster than prices of what high-income households buy, the same return should be higher, except in the high-inflation regime. Result: fail on every clause (out-of-sample R-squared {{run:experiments/C2/runs/20261216T034055Z/metrics.json#walk_forward.oos_r2}} over {{run:experiments/C2/runs/20261216T034055Z/metrics.json#walk_forward.n_test}} forecasts; Clark-West p {{run:experiments/C2/runs/20261216T034055Z/metrics.json#threshold.clauses.clark_west.value}}; coefficient {{run:experiments/C2/runs/20261216T034055Z/metrics.json#coefficients.ols_beta.q_CE}} against a registered positive sign). The regime exception could not be tested out of sample.

**This is a non-detection, not a refutation.** Before any target was loaded, a power simulation showed that neither design could reliably detect any effect up to the largest simulated. Against a power target of {{run:experiments/C1/runs/20261216T033935Z/metrics.json#mde.power_target}} (applied as {{run:reports/figures/C1.json#mde.power_target}} after a simulation-error allowance), the best power on the grid was {{run:reports/figures/C1.json#mde.max_power_on_grid}} for C1 and {{run:reports/figures/C2.json#mde.max_power_on_grid}} for C2, at a population R-squared for the signal of {{run:reports/figures/C1.json#mde.largest_effect_on_grid}}, a very large effect. The final C1 replicator's own simulation, on a looser rule with no size or Holm adjustment (a rule that rejects a true null at a rate of {{run:replication/final_H-rates_front_end-01/mde.json#null_rejection_rates.oos_criterion}}), reaches the target only at an incremental population R-squared of {{run:replication/final_H-rates_front_end-01/mde.json#mde_oos_criterion.population_incremental_r2}}. The two simulations disagree on the level but agree that only very large effects were detectable. A pass was therefore unlikely from the start, and a fail says little about whether a modest true effect exists.

**Claim level.** Nothing here is an alpha claim (levels four to six of the spec's claim ladder). The frozen C1 card fixed in advance that a pass would have been a level three claim on a Treasury proxy; the C2 card names no level. Neither test passed, so the two mechanisms have no support on this target.

**What follows.** No hypothesis passed Gate 2, so no backtest was run, no strategy is listed as viable, and the sealed holdout was not opened (holdout ingested: {{lab:holdout.ingested}}; holdout accesses: {{lab:holdout.accesses}}). The lab spent {{lab:trial_count}} counted trials; sensitivity checks run by the replicators are disclosed as uncounted diagnostics. Two independent clean-clone replications of each test agree on the fail. For C2, on the longer sample the replicators themselves chose, the squeeze coefficient has the opposite sign (see "Reproducibility and trial counts").

**One thing the reader must know about process.** The governance record states that Arsh instructed the lab to run without a human at the gates. The director approved Gates 0 to 3 itself, with written decision records. No person reviewed those gates. See "Governance and deviations".

## Status of confirmatory hypotheses

| Spec hypothesis | What was actually tested | Pre-set threshold | Result |
|---|---|---|---|
| H1, rates | C1 (`H-rates_front_end-01`): low-wage earnings gap, active only when core inflation is at or below three percent, on a Treasury proxy target. Not tested on fed funds or SOFR futures, which are paid data. | All of: out-of-sample R-squared above zero; Clark-West p below {{run:experiments/C1/runs/20261216T033935Z/metrics.json#threshold.alpha}}; positive coefficient at the one-sided five percent level under the most conservative method; positive point estimate in each subperiod; survives deleting each policy cycle; Holm control across the registry; t-statistic above three. | **Fail, every clause.** Development sample only. |
| (no spec number) | C2 (`H-fiscal_inflation-02`): income-weighted price squeeze on the same target, required to add to an unweighted squeeze. | Out-of-sample R-squared above zero; Clark-West p below {{run:experiments/C2/runs/20261216T034055Z/metrics.json#threshold.alpha}}; both sign conditions; survives deleting each policy cycle; Holm control. | **Fail, every clause.** Development sample only. |
| H2, credit | Not tested as a market error. No free, licensed source of lender share prices or consumer-sector spreads was found (`data/MARKET_DATA_GAP.md`). Cards were rewritten to loss outcomes from public filings. | None frozen. | **Exploratory only.** No result. |
| H3, equities | Not tested as a market error, for the same price-data reason. Cards target revenue surprises from public filings. | None frozen. | **Exploratory only.** No result. |

**C1 in detail.** The most conservative one-sided p for the registered sign was {{run:experiments/C1/runs/20261216T033935Z/metrics.json#threshold.clauses.sign_W_1mC.value}}. Intervals for the coefficient at the {{run:reports/figures/C1.json#level}} level, by method:

- Newey-West: {{run:reports/figures/C1.json#terms.W_1mC.methods.newey_west.lower}} to {{run:reports/figures/C1.json#terms.W_1mC.methods.newey_west.upper}}.
- Hodrick (computed on a constructed quarterly return, not on the target itself): {{run:reports/figures/C1.json#terms.W_1mC.methods.hodrick_1b.lower}} to {{run:reports/figures/C1.json#terms.W_1mC.methods.hodrick_1b.upper}}.
- Non-overlapping January regression: {{run:reports/figures/C1.json#terms.W_1mC.methods.nonoverlap_january.lower}} to {{run:reports/figures/C1.json#terms.W_1mC.methods.nonoverlap_january.upper}}.

The widest interval comfortably includes positive values, which is why the result is "no support", not "disproved". Subperiod estimates on the low-inflation dates were {{run:experiments/C1/runs/20261216T033935Z/metrics.json#subperiods.0.beta}}, {{run:experiments/C1/runs/20261216T033935Z/metrics.json#subperiods.1.beta}} and {{run:experiments/C1/runs/20261216T033935Z/metrics.json#subperiods.2.beta}}; the card needed all three positive. No policy-cycle deletion survived in the counted run.

The frozen card fixed the wording for a fail in advance: "the Stevenson-type mechanism does not generalize for this target". Note the limit of that sentence. The spec asked for H1 to be judged in the holdout and in the 2009 to 2015 and 2021 onward subsamples; this fail is on the development sample, on a proxy target, and the holdout was not used.

**C2 in detail.** Intervals for the squeeze coefficient at the {{run:reports/figures/C2.json#level}} level: Newey-West {{run:reports/figures/C2.json#terms.q_CE.methods.newey_west.lower}} to {{run:reports/figures/C2.json#terms.q_CE.methods.newey_west.upper}}; Hodrick (same caveat as for C1) {{run:reports/figures/C2.json#terms.q_CE.methods.hodrick_1b.lower}} to {{run:reports/figures/C2.json#terms.q_CE.methods.hodrick_1b.upper}}; non-overlapping January {{run:reports/figures/C2.json#terms.q_CE.methods.nonoverlap_january.lower}} to {{run:reports/figures/C2.json#terms.q_CE.methods.nonoverlap_january.upper}}.

The second sign condition also failed on the registered point-estimate rule (point estimate {{run:experiments/C2/runs/20261216T034055Z/metrics.json#threshold.clauses.sign_q_plus_qK.value}} with a Newey-West standard error of {{run:experiments/C2/runs/20261216T034055Z/metrics.json#coefficients.terms.q_plus_qK.methods.newey_west.se}}, registered as zero or below). This clause is close to a coin flip: the sign of the sum differs across methods and implementations (Hodrick estimate {{run:experiments/C2/runs/20261216T034055Z/metrics.json#coefficients.terms.q_plus_qK.methods.hodrick_1b.estimate}}; final replication on the same sample {{run:replication/final_H-fiscal_inflation-02/metrics.json#sensitivity_sample_reading_B.inference.newey_west.b_sum}}). The verdict does not depend on it. The plain, unweighted squeeze failed too (out-of-sample R-squared {{run:experiments/C2/runs/20261216T034055Z/metrics.json#unweighted_mechanism.oos_r2}}), so the card's fallback reading, "price squeeze matters, distribution adds nothing", does not apply either.

**Family-wise control.** The Holm-adjusted p is {{run:experiments/C2/runs/20261216T034055Z/metrics.json#holm.adjusted.H-rates_front_end-01}} for C1 and {{run:experiments/C2/runs/20261216T034055Z/metrics.json#holm.own_adjusted_p}} for C2.

**Exploratory variants (pre-declared, counted as trials, never evidence).** The H.15 par-yield version of C1 had out-of-sample R-squared {{run:reports/figures/C1x_h15.json#oos_r2}} with Clark-West p {{run:reports/figures/C1x_h15.json#clark_west_p}}; that small positive out-of-sample figure comes with a coefficient opposite to the registered sign ({{run:reports/figures/C1x_h15.json#terms.W_1mC.methods.newey_west.estimate}}). The residual-core version of C2 had {{run:reports/figures/C2x_residual_core.json#oos_r2}} with p {{run:reports/figures/C2x_residual_core.json#clark_west_p}}. Both fail.

## Evidence for and against

### Mechanism one: low-wage earnings weakness leads to lower rates than priced (C1)

Supporting evidence is thin. The idea comes from one practitioner's own account, which the spec treats as a source of hypotheses, not evidence. In the data, the only estimates in the registered direction are the non-overlapping January estimate ({{run:reports/figures/C1.json#terms.W_1mC.methods.nonoverlap_january.estimate}}, far from significant) and the earliest subperiod.

Contradicting evidence:

- The full-sample coefficient is negative under Newey-West and Hodrick, and in the counted run the signal made out-of-sample forecasts worse. The coefficient's sign holds in every version on file; the sign of the out-of-sample result does not (see "C1 burn-in" under Limitations).
- Deleting the 2022 to 2023 tightening cycle, which removes every high-inflation date, still leaves a negative out-of-sample R-squared ({{run:experiments/C1/runs/20261216T033935Z/metrics.json#loco.rows.8.oos_r2}}).
- Wave 2 documented losing episodes for this reasoning. In the hiking cycle of the early 2020s real wages fell and delinquencies rose, yet rates ended far above what was priced.
- One reviewer raised an untested conjecture that the measure is distorted in downturns: low-wage job losses mechanically raise the first decile among those still employed.

The negative coefficient must not be read as a finding in the other direction. It was not registered, it leans on the pandemic-era cycle (it shrinks to {{run:experiments/C1/runs/20261216T033935Z/metrics.json#loco.rows.7.beta_W_1mC}} when the 2019 to 2021 cycle is deleted), and the design cannot separate signal from noise in either direction.

### Mechanism two: an income-weighted price squeeze slows demand (C2)

Supporting evidence is weak. Regressed alone on the squeeze variable for low-inflation dates (the variable is set to zero on high-inflation dates), the target has a slope of {{run:experiments/C2/runs/20261216T034055Z/metrics.json#coefficients.persistence.by_term.q_CE.stambaugh.beta_ols}} in the registered direction. The run reports no standard error for it, and the other uncontrolled estimate in the run, on a constructed quarterly return, is {{run:experiments/C2/runs/20261216T034055Z/metrics.json#coefficients.persistence.by_term.q_CE.ivx.beta}}. The replicators' longer sample also gives a positive coefficient, but one smaller than its standard error (final estimate {{run:replication/final_H-fiscal_inflation-02/delta.json#headline.b.final}}, standard error {{run:replication/final_H-fiscal_inflation-02/delta.json#headline.se_b_newey_west.final}}).

Contradicting evidence:

- Once the baseline is in place the sign is negative under every registered method, and forecasts get worse.
- The power simulation's design record puts the fit of the baseline columns to the squeeze variable at {{run:experiments/C2/runs/20261216T034055Z/metrics.json#mde.design.baseline_r2}}. Those columns include headline, core and energy inflation along with curve, labour and regime terms, so most of the "distributional" variable is already spanned by the baseline.
- The sign is unstable. Deleting the zero-lower-bound cycle ({{run:experiments/C2/runs/20261216T034055Z/metrics.json#loco.rows.5.n_dropped}} of {{run:experiments/C2/runs/20261216T034055Z/metrics.json#design.n_decision_dates}} decision dates) flips the full-sample coefficient to {{run:experiments/C2/runs/20261216T034055Z/metrics.json#loco.rows.5.beta_q_CE}}. The walk-forward on what remains scores only {{run:experiments/C2/runs/20261216T034055Z/metrics.json#loco.rows.5.n_test}} forecasts, and its out-of-sample R-squared is still {{run:experiments/C2/runs/20261216T034055Z/metrics.json#loco.rows.5.oos_r2}}. Subperiod estimates run {{run:experiments/C2/runs/20261216T034055Z/metrics.json#subperiods.0.beta}}, {{run:experiments/C2/runs/20261216T034055Z/metrics.json#subperiods.1.beta}} and {{run:experiments/C2/runs/20261216T034055Z/metrics.json#subperiods.2.beta}}; these are informational for C2, fitted on low-inflation dates only, and the first holds data from 2001 only.
- The regime half of the hypothesis rests on one episode and was not tested out of sample. Of {{run:experiments/C2/runs/20261216T034055Z/metrics.json#effective_sample.n_realized_origins}} realized dates, {{run:experiments/C2/runs/20261216T034055Z/metrics.json#effective_sample.n_regime0_origins}} are outside the high-inflation regime; the few inside it all fall in 2021 to 2022, at the very end of the sample.

Do not report a direction for this effect.

### Mechanisms researched but not tested

- **Housing.** With owners locked into low fixed mortgage rates and renters squeezed, the housing work expects shelter inflation to keep rates at or above what is priced in a high-inflation regime. That is the opposite of the Stevenson sign.
- **Fiscal.** Recent fiscal changes were found to favour the top, not low-income households; tariffs act as a price-level shock. Dated Treasury outlay flows are a usable predictor for future work.
- **International.** The cross-country sign is contested in the official literature and independent observations are very few. Conditioning evidence only.
- **Credit and equities.** Published work shows delinquency news is priced into lender shares within the quarter. The lab's cards therefore target loss outcomes and revenue surprises, which are predictable-outcome claims at most.

### Rejected hypotheses, with reasons

- **C1 and C2** failed their frozen thresholds, as above. Any revised version is a new hypothesis id.
- **`H-consumer_credit-02` and `H-consumer_credit-04`** were withdrawn by their author. Their return targets cannot be built without licensed single-name prices; the checkpoint record adds that one depended on excluded data and a single cycle and the other sat almost entirely inside the sealed holdout.
- **The automation null-result card** was rejected by both referees as unable to fail informatively.
- **`H-housing-01`** fails the citation check: one cited page could not be confirmed.
- **No third confirmatory test was frozen.** No other card had a clean distributional predictor, a usable target and a test both referees accepted. Several cards that sounded distributional reduced to aggregate wage or price series once the baseline was in place. In the referee round no card was rated "keep".

## Research-priority map and trading-viability list

**Research priority (from `hypotheses/ranking.csv`).** A scorer that wrote none of the cards scored them on plausibility, novelty, data access and feasibility; code ranked them. These are ordinal priorities set before any test. They are not evidence and never feed trading viability. In rank order as written by code:

- Top eight, sent to both referees: `H-automation_history-01`, `H-consumer_credit-05`, `H-automation_history-03`, `H-fiscal_inflation-02` (C2), `H-housing-02`, `H-automation_history-02`, `H-rates_front_end-01` (C1), `H-rates_front_end-03`.
- Next: `H-equities_kshape-02`, `H-rates_front_end-04`, `H-fiscal_inflation-01`, `H-equities_kshape-03`, `H-consumer_credit-01`, `H-equities_kshape-01`, `H-housing-03`, `H-consumer_credit-03`, `H-fiscal_inflation-03`, `H-fiscal_inflation-04`, `H-rates_front_end-02`.
- Lowest: `H-international-01`, `H-equities_kshape-04`, `H-international-03`, `H-international-02`, and last `H-housing-01` (weak citations).

The two tested cards ranked fourth and seventh. Their fails are now part of the record; the ranking itself has not been re-run.

**Trading viability.** The list is empty. No hypothesis passed its statistical gate, so nothing was backtested, costed or sized, and nothing may be labelled viable.

## Data sources and vintage modes

Ten sources were cleared at Gate 1. The seven that the frozen tests use were loaded from official hosts, all free and under public-domain terms; the other three were cleared for exploratory work only and were not loaded.

- Federal Reserve Board: the fitted zero-coupon yield curve (target and curve baseline) and H.15 yields.
- Bureau of Labor Statistics: CPI; usual weekly earnings by decile; Consumer Expenditure Survey shares by income quintile; payrolls; the unemployment rate.

Code tags every series in the counted runs as snapshot plus reconstructed: values as first captured by the lab, with availability dates rebuilt from release calendars and, where no calendar exists, from a conservative lag rule. No native-vintage source was available.

Exceptions to clean point-in-time data:

- **Earnings deciles.** First prints were archived from old releases for every quarter. Of {{run:experiments/C1/runs/20261216T033935Z/metrics.json#preconditions.checks.decile_not_revised_or_first_prints.first_print_check.compared}} values compared, {{run:experiments/C1/runs/20261216T033935Z/metrics.json#preconditions.checks.decile_not_revised_or_first_prints.first_print_check.matched}} match today's values and {{run:experiments/C1/runs/20261216T033935Z/metrics.json#preconditions.checks.decile_not_revised_or_first_prints.first_print_check.documented_revisions}} differ, all inside the 2000 to 2002 window that a 2003 release documents as revised.
- **Payrolls and unemployment** enter at their latest revision.
- **The Board curve** is re-fitted and republished without an archive, so past curves are today's fit.

**Excluded on licensing grounds:** fed funds and SOFR futures history (paid); single-name share prices and consumer-sector spreads (no free licensed source found); FRED and ALFRED (terms restrict storage and AI-related use); Michigan sentiment by income and Atlanta Fed wage growth by quartile (non-commercial or no-derivatives terms); OECD and BIS (terms unread or unclear). The Philadelphia Fed survey, BEA and consensus earnings data were not part of the cleared list for the frozen tests.

## Limitations

- **Proxy target.** The result speaks to Treasury pricing. It says nothing direct about the futures-implied policy path, and "beyond the market-implied path" could not be shown because that path is paid data.
- **Reduced baseline.** The baseline has no survey, credit-spread or macro-factor term, because no usable source was cleared. The cards label it as reduced relative to the spec.
- **Small samples.** C1 has {{run:experiments/C1/runs/20261216T033935Z/metrics.json#effective_sample.n_realized_origins}} overlapping decision dates but only {{run:experiments/C1/runs/20261216T033935Z/metrics.json#effective_sample.n_nonoverlapping}} non-overlapping ones; C2 has {{run:experiments/C2/runs/20261216T034055Z/metrics.json#effective_sample.n_realized_origins}} and {{run:experiments/C2/runs/20261216T034055Z/metrics.json#effective_sample.n_nonoverlapping}}. Each covers {{run:experiments/C1/runs/20261216T033935Z/metrics.json#effective_sample.n_policy_cycles_covered}} of the nine listed policy cycles; the three earliest cycles predate the sample, so their deletion rows are empty checks. The subperiod labelled 1990 to 2007 holds data from 2003 only for C1.
- **One high-inflation episode, untested regime flip.** The regime switch in both tests is identified from 2021 to 2022 alone, and those dates are the last of the sample. For C2 the regime terms could therefore not be estimated in the training windows: in the final replication's run on the counted sample the full model was rank-deficient in {{run:replication/final_H-fiscal_inflation-02/metrics.json#sensitivity_sample_reading_B.n_oos_windows_with_rank_deficient_full_model}} of {{run:replication/final_H-fiscal_inflation-02/metrics.json#sensitivity_sample_reading_B.n_oos}} forecast windows (the counted run's record does not report the equivalent count). The walk-forward in practice tested the squeeze term alone; the registered regime flip was not tested out of sample.
- **Latest-vintage controls.** Revised payrolls and unemployment carry hindsight into the baseline. The lab assumes, but has not shown, that this makes a pass harder.
- **Curve.** Besides the re-fit, the baseline uses a curve about {{run:replication/shadow_H-rates_front_end-01/delta.json#curve_attribution.original_curve_age_days.min}} to {{run:replication/shadow_H-rates_front_end-01/delta.json#curve_attribution.original_curve_age_days.max}} days old at each decision date under an assumed publication lag. That is safe against look-ahead but weakens the baseline, which the run record says makes the incremental test easier, not harder. Before 2006 the Board curve did not exist in real time, so its availability there is a convention; both samples start before 2006.
- **Earnings revision window.** Because revised 2000 to 2002 values are not backdated, four quarters of 2003 compare a revised value with a first print from a year earlier.
- **C1 burn-in.** The card gives no minimum history for the recursive standardisation of the earnings gap, so the counted run's start date follows from a setting, not from the card. The final replicator's uncounted diagnostic with a four-quarter burn-in gives a positive out-of-sample R-squared ({{run:replication/final_H-rates_front_end-01/metrics.json#sensitivity_not_primary.standardization_min_obs_4.oos_r2}}; Clark-West p {{run:replication/final_H-rates_front_end-01/metrics.json#sensitivity_not_primary.standardization_min_obs_4.clark_west_p}} on the normal reference, which over-rejects in this design) with a coefficient still opposite to the registered sign ({{run:replication/final_H-rates_front_end-01/metrics.json#sensitivity_not_primary.standardization_min_obs_4.b_hat}}). The shadow found the same pattern, as did the H.15 variant. The robust statement is that the coefficient is wrong-signed in every version; whether out-of-sample fit is slightly worse or slightly better depends on the burn-in and the yield source. No version passes.
- **C2 sample reading.** The card says only "development sample as C1". The counted run starts in 2001; both replicators read it as starting in 1994. The counted sample fails in the counted run and in the final replication. The longer sample also fails, but it has been run only under an unrounded regime rule that the lab did not register, so "both readings fail" is established only for that version (see "Reproducibility and trial counts"). The sign of the coefficient differs between the two samples.
- **Power precondition.** C1's card required code to compute the minimum detectable effect before the test. Code recorded the effect as not detectable on the grid (`mde.detectable` is false, with no minimum detectable value) and the run proceeded. A stricter reading would have stopped it.
- **Known period.** The development sample is history the models already know. The sealed holdout cannot rule that out either; only forward paper trading is fully clean.
- **Citations.** Licence terms and card quotes were first read through a summarising fetch tool. Card citations were re-checked by a model that did not write the card; the checkpoint records do not show the code check against raw page text that the spec calls for.

## Reproducibility and trial counts

Every result comes from a run directory holding the resolved config, input hashes and metrics. The trial count is {{lab:trial_count}}: C1, C2 and the two exploratory variants, one run each. Known-answer, leakage and schema tests ran before each counted run, with skips treated as failures.

**Uncounted replication diagnostics.** The counter does not include specifications that the replicators ran against development-sample targets, some of which are printed in this report: C2 on a 1994 sample with an unrounded regime rule (both replicators), the final C2 replication's two sample readings, and C1 variants (burn-in lengths, earnings-vintage rules, an unrounded regime rule, Newey-West lag choices and, in the shadow, forward-factor and timing variants). The director ruled (decision twenty-five in `research/decisions/wave4.md`) that these are replication diagnostics run by isolated checkers, not lab trials: they were not used to choose any specification, no counted result changed, and the counter stays at four. They are disclosed here as uncounted diagnostics and are never evidence for a hypothesis; any future confirmatory use of those readings is a new trial under a new id. The spec (§7) says every specification run counts as a trial, so this ruling, made without human review, is one for Arsh to confirm; any later deflated Sharpe ratio would depend on it.

Each confirmatory test was rebuilt twice in clean clones by agents that did not see the original code: a shadow replication before Gate 2 and a final replication in Wave 6. Replicators start from the same raw downloads, so they check feature construction and statistics, not the downloads themselves. Code compared the results.

**C1.** All three implementations fail.

| | Original | Shadow | Final |
|---|---|---|---|
| Out-of-sample R-squared | {{run:experiments/C1/runs/20261216T033935Z/metrics.json#walk_forward.oos_r2}} | {{run:replication/shadow_H-rates_front_end-01/delta.json#metrics.oos_r2.shadow}} | {{run:replication/final_H-rates_front_end-01/delta.json#headline.oos_r2.final}} |
| Clark-West p | {{run:experiments/C1/runs/20261216T033935Z/metrics.json#threshold.clauses.clark_west.value}} | {{run:replication/shadow_H-rates_front_end-01/delta.json#metrics.clark_west_p.shadow}} | {{run:replication/final_H-rates_front_end-01/delta.json#headline.clark_west_p.final}} |
| Coefficient | {{run:experiments/C1/runs/20261216T033935Z/metrics.json#coefficients.ols_beta.W_1mC}} | {{run:replication/shadow_H-rates_front_end-01/delta.json#metrics.b_registered_term.shadow}} | {{run:replication/final_H-rates_front_end-01/delta.json#headline.b.final}} |
| Forecasts scored | {{run:experiments/C1/runs/20261216T033935Z/metrics.json#walk_forward.n_test}} | {{run:replication/shadow_H-rates_front_end-01/delta.json#metrics.n_oos.shadow}} | {{run:replication/final_H-rates_front_end-01/delta.json#headline.n_oos.final}} |

Against the shadow, targets, CPI, payrolls, unemployment and the regime flag match exactly on shared dates. Code shows that the slope difference is entirely the original's stricter as-of rule for the curve (the shadow used the curve of the decision date itself). The same recomputation leaves the lagged-return term differing on {{run:replication/shadow_H-rates_front_end-01/delta.json#curve_attribution.lag_rx12_at_decision_date_vs_shadow.n_diff_gt_1e-6}} dates, which the director attributes to the lag-row convention; code does not attribute them. The earnings inputs differ on four dates, which line up with the four mixed-basis quarters of 2003 (inferred from the dates, not attributed by code). The forward-factor term was not compared. Both replications score one more forecast than the counted run, which the reviews trace to the embargo rule. The final comparison reports headline deltas only, without a feature-level attribution.

**C2.** All implementations fail, but the picture is less tidy and is reported in full.

| | Original (2001 start) | Final, same sample | Shadow (1994 start) | Final (1994 start) |
|---|---|---|---|---|
| Out-of-sample R-squared | {{run:experiments/C2/runs/20261216T034055Z/metrics.json#walk_forward.oos_r2}} | {{run:replication/final_H-fiscal_inflation-02/delta.json#alternative_reading.oos_r2.final}} | {{run:replication/shadow_H-fiscal_inflation-02/delta.json#metrics.oos_r2.shadow}} | {{run:replication/final_H-fiscal_inflation-02/delta.json#headline.oos_r2.final}} |
| Clark-West p | {{run:experiments/C2/runs/20261216T034055Z/metrics.json#threshold.clauses.clark_west.value}} | {{run:replication/final_H-fiscal_inflation-02/delta.json#alternative_reading.clark_west_p.final}} | {{run:replication/shadow_H-fiscal_inflation-02/delta.json#metrics.clark_west_p.shadow}} | {{run:replication/final_H-fiscal_inflation-02/delta.json#headline.clark_west_p.final}} |
| Squeeze coefficient | {{run:experiments/C2/runs/20261216T034055Z/metrics.json#coefficients.ols_beta.q_CE}} | {{run:replication/final_H-fiscal_inflation-02/delta.json#alternative_reading.b.final}} | {{run:replication/shadow_H-fiscal_inflation-02/delta.json#metrics.b_registered_term.shadow}} | {{run:replication/final_H-fiscal_inflation-02/delta.json#headline.b.final}} |

On the same sample as the counted run, the final replication reproduces the fail and the sign of the squeeze coefficient; the shadow did not run that sample. On the longer sample that both replicators chose, the squeeze coefficient is positive and the shadow's out-of-sample R-squared is slightly above zero, while the final replication's is below zero. That reading still fails the card: Clark-West p stays above the threshold, and the second sign condition fails by more (shadow sum {{run:replication/shadow_H-fiscal_inflation-02/metrics.json#coefficients.b_q_plus_b_qK}}, final sum {{run:replication/final_H-fiscal_inflation-02/metrics.json#coef_sum_q_plus_qK.newey_west.b_sum}}, registered as zero or below).

Two caveats apply to the 1994 columns:

- **Regime rule.** They use an unrounded version of the regime rule, under which a few mid-1990s dates count as high-inflation; under the lab's registered one-decimal rule most of them would not. In the final replication {{run:replication/final_H-fiscal_inflation-02/metrics.json#primary.n_dates_core_within_0p05_of_threshold}} dates of the longer sample sit within rounding distance of the threshold, against {{run:replication/final_H-fiscal_inflation-02/metrics.json#sensitivity_sample_reading_B.n_dates_core_within_0p05_of_threshold}} on the counted sample, where the two rules agree. The longer sample has not been run under the registered rule, and the sums quoted above depend on those dates.
- **Clark-West reference.** The replication p-values use the normal reference only. The counted run takes the larger of the normal and simulated-null values, and its design over-rejects under the normal reference (simulated size {{run:experiments/C2/runs/20261216T034055Z/metrics.json#walk_forward.clark_west_size_check.simulated_size}} at a nominal {{run:experiments/C2/runs/20261216T034055Z/metrics.json#walk_forward.clark_west_size_check.alpha}}). After the same adjustment the replication p-values would, if anything, be larger. These are the numbers in this report that sit closest to the threshold.

The counted run stands as the confirmatory result. Adopting the longer sample now would be a new trial chosen after seeing the data. Its early inputs are also weaker in documented ways: release dates for median earnings are assumed, not archived, on {{run:replication/final_H-fiscal_inflation-02/metrics.json#real_time.publication_basis_counts_over_sample.earn_pub_basis.conservative_lag}} of its decision dates; before 2004 the expenditure shares cover complete income reporters only, which touches far more of the longer sample; and the regime rule is ambiguous on the mid-1990s dates above. An earlier reviewer concern, that the early dates relied on expenditure tables without documented release dates, is not borne out: the final replication's record uses only tables with documented release dates. The honest reading is that the sign of this effect depends on defensible sample choices.

Code reports that verdicts agree for both final replications (C1: {{run:replication/final_H-rates_front_end-01/delta.json#verdicts_agree}}; C2: {{run:replication/final_H-fiscal_inflation-02/delta.json#verdicts_agree}}).

## Backtests, carry, drawdown and stress

None were run. This is by design, not omission. The spec allows backtests only after Gate 2, and the frozen cards send only a pass forward. Both tests failed, so there is no carry accounting, drawdown, stress-window result, cost sensitivity, capacity estimate or deflated Sharpe ratio to report; the run files record the deflated Sharpe as not computed.

Backtesting a signal that failed its pre-registered test would add trials, invite a search over trading rules after seeing the data, and could not change the verdict. For C1 the only directional pattern in the data has the unregistered sign; for C2 the sign depends on the sample start. Either backtest would be selection.

## Risk analysis

The risk analyst worked from code diagnostics on the walk-forward forecasts. There are no positions, so this is an account of what the failed signals leaned on, as a warning for any future version. The diagnostics were regenerated after the risk memos were written; where the two differ, this section follows the current code output and says so.

**C1.** The signal's forecast tilt was mostly one way (positive for a share of {{run:risk/outputs/C1.json#tilt.share_positive}} of test forecasts) and moved with baseline state variables: core inflation (correlation {{run:risk/outputs/C1.json#corr_tilt_with_state.core_g12}}), the curve slope ({{run:risk/outputs/C1.json#corr_tilt_with_state.slope_2y_3m}}) and past excess returns ({{run:risk/outputs/C1.json#corr_tilt_with_state.lag_rx12}}). The memo reads this as a long front-end, inflation-conditioned, contrarian lean. Those correlations are computed over all test forecasts, including the high-inflation dates on which the signal is switched off, so the inflation-conditioned reading may itself come from those dates. That has not been tested.

Its out-of-sample loss is concentrated: three decision dates in 2022 account for {{run:risk/outputs/C1.json#concentration.largest_3_sum}} of a total loss differential of {{run:risk/outputs/C1.json#concentration.total_loss_differential}} (negative means the added term made squared errors larger). All three are high-inflation dates, on which the signal is switched off: the replication records show {{run:replication/final_H-rates_front_end-01/metrics.json#n_oos_c1}} high-inflation test dates, the last low-inflation date being {{run:replication/final_H-rates_front_end-01/metrics.json#subperiods_c0.2016-2022.last}}, and the regime flag is identical between the counted run and the shadow. On those dates the two forecasts differ only because the baseline coefficients were re-estimated with the term in the model, so that loss is not the signal's own bet. The memo's conditional reading, a duration bet that lost in the 2022 tightening, is therefore not supported. The fail does not rest on those dates. Where the signal was on it still did not help: out-of-sample R-squared is {{run:experiments/C1/runs/20261216T033935Z/metrics.json#loco.rows.8.oos_r2}} with every high-inflation date deleted, and {{run:replication/final_H-rates_front_end-01/metrics.json#oos_c0_origins_only.oos_r2}} and {{run:replication/shadow_H-rates_front_end-01/metrics.json#oos_r2_c0_dates_only}} on low-inflation test dates in the two replications.

**C2.** The tilt tracked labour slack and the forward-rate factor (correlation with unemployment {{run:risk/outputs/C2.json#corr_tilt_with_state.ur}}; with the forward factor {{run:risk/outputs/C2.json#corr_tilt_with_state.cp}}) more closely than any inflation measure (energy {{run:risk/outputs/C2.json#corr_tilt_with_state.energy_g12}}; headline {{run:risk/outputs/C2.json#corr_tilt_with_state.cpi_g12}}; core {{run:risk/outputs/C2.json#corr_tilt_with_state.core_g12}}). Almost all of its loss ({{run:risk/outputs/C2.json#loss_differential_by_cycle.easing_zlb_2007_2015.sum}} of {{run:risk/outputs/C2.json#concentration.total_loss_differential}}) sits in the zero-lower-bound cycle, and most of that ({{run:risk/outputs/C2.json#concentration.largest_3_sum}}) in the first three scored dates, which had the shortest training windows. The memo calls this a lossy recession-state loading, not a distributional signal. The energy correlation was added to the diagnostics after the risk memo was written; the memo says energy was not measured. It is a single pairwise figure with no standard error, and energy inflation is also a baseline term in this test, so the energy exposure built into the mapping is measured only loosely and has not been decomposed.

**Limits.** The correlations carry no standard errors and are pairwise, not a decomposition. Per-date tables were not available to the analyst. The memo left open whether C1's 2022 losses fall on dates where the signal is switched off; the replication records show that they do, though a per-date table from the counted run would confirm it directly. Still open: how the rest of the loss differential in the counted run splits between signal-on and signal-off dates, and whether the tilt correlations hold on low-inflation dates alone.

**Hidden-bet question.** The results reviewers concluded there is no positive effect to attribute to duration, carry or recession exposure. The diagnostics add that any future version would need to show predictive content after removing slope, lagged return, inflation and slack. The plain premium on the target is also unresolved: over the C1 sample, from 2003, its average was {{run:experiments/C1/runs/20261216T033935Z/metrics.json#unconditional_mean_rx12.mean}} percent with a standard error of {{run:experiments/C1/runs/20261216T033935Z/metrics.json#unconditional_mean_rx12.nw_se}}. That is not distinguishable from zero in this sample, and the interval also admits an economically meaningful premium.

## Pre-registered paper-trading experiments

None were registered and none are warranted now. A paper trade needs an entry rule with a sign, and the evidence supplies none.

A future forward test would need, at least:

1. **A new frozen hypothesis id**, with sign, sample window, burn-in and every reading fixed before data, counted in the Holm family.
2. **A design that can detect something.** The power simulation must show a detectable effect before a confirmatory trial is spent, and there must be enough high-inflation dates to identify any regime switch.
3. **More low-inflation observations after the freeze.** C1's card asks for at least eight non-overlapping low-inflation decision dates after the freeze, plus a survey-error or futures replication, before any market-error claim. At one non-overlapping date a year, that is a wait of years.
4. **The sealed holdout, used once.** It remains unopened and available for one look by a named, frozen hypothesis. Referees warned that it falls mostly in the high-inflation regime, where the Stevenson sign is not expected to hold.
5. **A tradable instrument and its data.** Futures settlement history is paid; buying it needs Arsh's approval.
6. **Paper-trade terms written before entry**, as the spec requires: entry rule, size, expected monthly carry, price and time stops, invalidation signal and review date, with fills at the observed bid or ask and no edits after entry.

## Governance and deviations

**Approval mode.** The spec makes a human the only party who can pass a gate (§4.1 and §11). `governance/approval_mode.yaml` and `GOVERNANCE.md` record that in mid-December 2026 Arsh directed the lab to proceed without waiting for approvals, and `approvals/gate_2.yaml` records a later re-confirmation. From then the lab ran in `director_auto` mode: the director approved Gates 0 to 3 and three interim checkpoints with decision records that cite evidence, and code re-ran the checks listed for each gate. The conductor's state file marks every approval as director-auto. It lists no gate as passed at all, by a human or otherwise, and its entry for the first wave still reads as awaiting Gate 0.

What was kept: registration before target data, statistical gates decided by code, trial counting, the sealed holdout, checkers on a different model from authors, and shadow and final replication. What was lost: no person reviewed any gate, so an error of judgment by the director would not have been caught by a human. Gate 4, the release of this report, and any sharing of outputs remain Arsh's decisions.

**Deviations from the spec or the frozen procedure.**

- **First-print gate amended after seeing the ingestion check.** The live check found a mismatch share of {{run:experiments/C1/runs/20261216T033935Z/metrics.json#preconditions.checks.decile_not_revised_or_first_prints.first_print_check.mismatch_share}}, exactly at the fail line of {{run:experiments/C1/runs/20261216T033935Z/metrics.json#preconditions.checks.decile_not_revised_or_first_prints.first_print_check.max_mismatch_share}}. The director reviewed every mismatch by hand and amended the rule to exempt mismatches inside a revision window that an archived release documents and code verifies. The share of undocumented mismatches is {{run:experiments/C1/runs/20261216T033935Z/metrics.json#preconditions.checks.decile_not_revised_or_first_prints.first_print_check.undocumented_mismatch_share}}. The change came before any experiment ran and cannot alter the target, but it was made after seeing data and C1 could not have run without it.
- **Known-answer tests moved to unprotected files.** The published-value tests were still placeholders when the engine was ready. The builder filled them in by editing protected test files, which the deny rules should have blocked but did not. The director restored the protected files and placed the new tests in two unprotected files that run before every counted run. Those two files are not yet protected. One test fixture is partly derived from licensed data and is kept as a private test fixture only; that ruling is for Arsh to confirm.
- **Replicator sensitivities not counted as trials.** See "Uncounted replication diagnostics" above. The ruling came after the fact-check raised the point.
- **BLS contact.** BLS asks automated clients to identify themselves. Downloads carried a contact address that the checkpoint record says Arsh approved.
- **Order of final replication.** The final replications were launched after the Gate 3 decision but before the conductor's start of Wave 6 completed, because the Gate 3 check first required the risk memos. Replicators saw only the registry entry and raw data.
- **Scope.** Two confirmatory hypotheses were frozen, not three. The rates target is a Treasury proxy. The baseline is reduced.

**Platform limits.**

- Project hooks and deny rules did not fire in these sessions. Write limits were enforced after the fact by checking each agent's diff. That is tamper-evident, not tamper-proof.
- Research agents ran read-only shell commands in Waves 1 and 2 before reaching the no-shell rule (self-reported; nothing written).
- Cost was not reported by the platform, so the ledger holds tokens and time only.
- Code could not reach official data hosts until the environment was changed. An attempted workaround through a hosted job was blocked by safety controls and not pursued.
- The state file's `holdout.locked` field reads {{lab:holdout.locked}} although the holdout is sealed. The fact-check found no code that reads or writes this field, so it appears unused; this report relies on the ingested and access fields instead. Whoever owns the conductor should fix or remove the field.

## Open questions

1. Does the Stevenson-type mechanism show up on the instrument it was told about, fed funds and SOFR futures, and against the market-implied path? This needs paid data.
2. Can any design reach adequate power with about {{run:experiments/C2/runs/20261216T034055Z/metrics.json#effective_sample.n_nonoverlapping}} non-overlapping observations and one high-inflation episode, or is the rates question untestable at this horizon for now?
3. Is the low-wage earnings gap distorted by who stays employed in downturns? A composition-adjusted measure would be a new hypothesis.
4. Which C2 sample is right? The card was ambiguous, the sign of the estimate turns on it, and the longer sample has not been run under the registered regime rule. Future cards should state the sample window and any burn-in explicitly.
5. Does the income-weighted squeeze contain anything beyond headline and energy inflation?
6. Can H2 and H3 be tested as market errors at all without licensed prices? If not, they stay at predictable-outcome claims.
7. How much do latest-vintage payrolls and unemployment and the re-fitted curve move the baseline? Neither effect has been measured.
8. Open items from review: a per-date loss table from the counted C1 run (to confirm the signal-off attribution and split the remaining loss), tilt correlations on low-inflation dates alone, comparison of the forward-factor baseline term across implementations, protection of the two new test files, and the stale risk memos.
9. Should the approval mode return to human gates before any further trial or any holdout look is spent, and should the ruling that replicator sensitivities are uncounted stand?
