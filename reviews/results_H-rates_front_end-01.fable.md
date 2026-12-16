# Results adversary review: H-rates_front_end-01 (experiment C1)

- Template: templates/results_adversary.md v1
- Reviewer model: claude-fable-5-2
- Review date: 2026-12-16
- Run reviewed: experiments/C1/runs/20261216T033935Z (trial 1, confirmatory, status completed, confirmatory_status valid)

## Verdict

**Do not proceed.** The hypothesis fails every clause of its frozen threshold, with point estimates on the wrong side of zero in the two main tests. It should not go to Wave 5 backtests or to the sealed holdout at Gate 3. The lab should report the development-sample result as final under the reading fixed in advance, and spend no holdout look on it.

The failure itself is trustworthy enough to report. No error I can construct from the evidence would turn it into a pass. Several items below are unverified and should be recorded with the result, but none of them blocks the verdict.

## What I read

Read: the registry row for H-rates_front_end-01, the frozen card (hypotheses/frozen/H-rates_front_end-01.yaml), the whole of metrics.json for the run, the shadow comparison replication/shadow_H-rates_front_end-01/delta.json, and the template.

Not read: any code, notes, decisions, audits, other reviews, or governance files. Everything below that depends on how the code behaves is inference from the metrics file and is labelled as such.

Numbers are quoted from metrics.json or delta.json with their keys. The few values I derived myself are collected in the last section and are reviewer arithmetic, not code output; they should not be copied into a report.

## The template's questions

### Is the effect beyond the pre-registered baseline?

No. Adding W(1-C) to the baseline makes forecasts worse.

- `walk_forward.oos_r2` = -0.0592 on `n_test` = 39. The unrestricted MSPE (2.786) is above the restricted one (2.631).
- `walk_forward.clark_west`: the statistic is negative (-0.116, t = -1.21), p = 0.888 by the normal reference and 0.783 under the simulated null. The threshold needs p < 0.05.
- The shadow agrees: OOS R-squared -0.045, Clark-West p 0.760.

### Does it survive the most conservative standard errors?

No, and this is not a standard-error question. The registered sign is b > 0. The full-sample estimate is `coefficients.ols_beta.W_1mC` = -0.236.

| Method | Estimate | SE | t in registered direction | One-sided p |
|---|---|---|---|---|
| Newey-West, 6 lags | -0.236 | 0.123 | -1.92 | 0.973 |
| Hodrick 1B (on r1q) | -0.233 | 0.138 | -1.68 | 0.954 |
| Non-overlapping January (n 20, dof 9) | +0.095 | 0.243 | +0.39 | 0.353 |

The largest p is 0.973. Even the one method with a positive point estimate is nowhere near 5 percent. No choice among the registered methods, and no alternative lag length, can make a negative Clark-West statistic or a negative coefficient significant in the positive direction.

The promotion gate (t above 3.0) fails at -1.92.

### Does it survive leave-one-cycle-out?

No. `loco.all_survive` is false and no row survives.

- Three cycles (1990-1993, 1994-1995, 1995-2000) drop zero dates, because the sample starts in 2003. They are not informative deletions; six are.
- In all six informative deletions OOS R-squared is negative (from -0.011 to -0.971) and the coefficient stays negative (from -0.074 to -0.571).
- The ZLB deletion leaves `n_test` = 3. Its statistics mean nothing, but it counts as not surviving either way.

### Subperiod signs

Fail. `subperiods[].beta`: +0.143 (2003 to 2007 in practice, 20 dates), -0.031 (2008 to 2015, 32 dates), -0.738 (2016 to 2022, 22 dates). The card needs all three positive.

Caution on reading these: each is a regression of about ten parameters on 20 to 32 overlapping observations. The signs are noisy. They are still what the card registered.

### Trial-count-deflated Sharpe

Not computed and not applicable. `promotion_gate_spec7.deflated_sharpe` says "not computed: no strategy returns before Gate 2". `trial_number` is 1, so there is no deflation to apply, and there is no positive effect to deflate. The report should say "not computed", not "passed" or "failed".

### Family-wise control

Fail. `holm.own_adjusted_p` = 1.0, family size 2. The result is marked provisional because H-fiscal_inflation-02 has no result and enters at p = 1. That cannot change the outcome here: a Holm-adjusted p is never below the raw family p, which is 0.973.

### Is it a hidden duration, carry or recession bet?

There is no positive effect to attribute to anything. Three related points a skeptic would raise:

1. **No premium to explain.** `unconditional_mean_rx12.mean` = 0.175 with NW SE 0.286. The target's average is not distinguishable from zero in this sample.
2. **The regime gate is one episode.** The MDE `active_mask` has zeros only on the last six realized origins, and `n_regime0_origins` = 74 of 80. So C = 1 only from 2021-07 to 2022-10. The C intercept (`ols_beta.C` = -4.14) is a dummy for the 2022 selloff. Any conditional claim of the form "the term works when core inflation is at or below 3 percent" cannot be separated, in this sample, from "the term works if 2021 to 2022 is excluded".
3. **The negative coefficient is an episode effect, not a baseline proxy.** The uncontrolled Stambaugh regression gives -0.250 (corrected -0.261), almost the same as the controlled -0.236, so slope, forward factor and lagged return do not explain it. But deleting the 2019-2021 cycle shrinks it to -0.074, and the 2016-2022 subperiod carries -0.738. The wrong-signed result leans on the pandemic cycle.

### Is the effective N large enough?

No, and the lab knew this before the test ran.

- `effective_sample`: 80 overlapping origins, 20 non-overlapping, 19 non-overlapping with C = 0. The full regression has 11 parameters. The January regression has 9 degrees of freedom.
- The out-of-sample window is 39 overlapping forecasts, roughly ten independent years, from training windows of 37 to 75 overlapping observations.
- The first-decile series starts in 2000 (`preconditions.checks.decile_history_start`), so the card's "1990-2007" subperiod is really 2003 to 2007 and the first policy cycle contributes six origins.
- `mde.detectable` is false. On the simulated grid, power reaches only 0.419 at the largest grid value (0.6) and is 0.069 at 0.1. The size-adjusted critical value is 2.76.

Consequence: a pass was close to impossible before any target was loaded. The Clark-West failure alone is therefore weak evidence against the mechanism. What makes the result more than a null is the wrong-signed coefficient under Newey-West and Hodrick, and negative OOS R-squared in every deletion.

### Would a skeptic accept it?

A skeptic would accept "no evidence for the mechanism on this target, and mild evidence against the registered sign". A skeptic would not accept "the mechanism is refuted", because the design could not detect even large effects and the non-overlapping interval for b covers positive values.

A skeptic would also reject any attempt to read the negative coefficient as a finding. See "The flipped sign" below.

## Is the reported failure trustworthy?

I looked for ways an engine or data error could have produced a false fail. I found none that survive.

**Checks that support the failure**

- **Internal arithmetic is consistent.** I recomputed from the stored pieces: OOS R-squared from the two MSPEs, each t from estimate and SE, the normal p-values, the IVX Wald as the square of its t, the Stambaugh correction, the subperiod counts summing to 74, the 39 test origins, the training sizes starting at 37, and the January degrees of freedom. All agree with the reported values.
- **The out-of-sample clauses do not depend on the sign of W.** OLS forecasts are unchanged if a predictor is multiplied by -1. A sign error in building W could not have caused the negative OOS R-squared or the Clark-West failure. A sign error would flip the coefficient table, but then the January estimate turns negative and the largest-p rule still fails.
- **Size distortion runs the liberal way.** `clark_west_size_check.simulated_size` is 0.116 at a nominal 0.05. The test over-rejects in this design and still did not reject.
- **The target replicates exactly.** delta.json shows rx12 identical on all 80 common dates (max difference 0.0). `curve_contract` passes with a maximum difference of 0.0003 percentage points over 46,803 comparisons.
- **The predictor replicates.** W_raw is identical except on four dates, C is identical, and the standardized W correlates 0.998.
- **Both preconditions passed before targets**, and the series ids resolve to the right titles (first decile and median, full-time wage and salary, unadjusted).
- **The freeze precedes the data.** Registry timestamp 2026-12-15T09:06Z; decile ingest 2026-12-16T01:08Z; run 03:39Z.
- **The failure does not hinge on the C = 1 dates.** Deleting the 2022-2023 cycle removes every C = 1 origin, and OOS R-squared is still -0.046 with b = -0.192.

**Unverified items to record with the result**

None of these can plausibly rescue seven failed clauses, but they are open.

1. **Shadow independence.** rx12, payrolls, unemployment and CPI terms differ by exactly 0.0. That suggests the shadow reads the same data store. If so, the shadow tests feature construction and the engine, not the raw data.
2. **The forward-spread factor is not compared.** delta.json has no `cp` row. That is the baseline term with the most estimation in it.
3. **Rank-deficient C column.** C is zero in every training window until the first C = 1 target is realized in 2022. The C column is then collinear with the constant. The metrics file does not show how the engine handles that. It affects both models equally, so it is unlikely to matter for the comparison.
4. **Hand review.** `first_print_check.hand_review.required` is true for the 19 mismatches. The metrics file does not record that the review happened. All 19 are documented by the April 2003 release and `undocumented_mismatch_share` is 0.0.
5. **Boundary pass.** `mismatch_share` is 0.1 and `max_mismatch_share` is 0.1. The precondition passes exactly at its limit.
6. **Two labels for the same thing.** `walk_forward.clark_west.hac_pairs` says "by time position" while `walk_forward.settings.cw_hac_pairs` says "by distance in origin periods". These are the same on the full sample and differ on LOCO samples with gaps. The statistic is negative, so the pairing cannot change the outcome.
7. **Hodrick sample.** Hodrick 1B runs on r1q through 2023-07, a different dependent variable and end date from the card's sample. This is declared and stays inside the development period.
8. **The power curve looks flat.** Power of 0.419 at a grid value of 0.6 is surprisingly low, and the grid's x-axis is not labelled in the file (coefficient or population R-squared). Someone with code access should confirm it. The verdict does not depend on the answer: if power is understated, the failure is more informative; if it is right, there is still nothing to carry forward.
9. **Hashes.** I could not verify `frozen_card.sha256` or that the run used code at the frozen commit. The metrics file records a config hash but no code commit.
10. **Registry text.** The registry row's predictor field is cut off mid-sentence ("C(t) = 1 if the latest publis"). The frozen card has the full text.

## Are the shadow deltas explained?

Partly. delta.json has no explanation field, no tolerance and no verdict, so what follows is my inference from the declared readings in metrics.json.

| Delta | Size | Likely cause | Status |
|---|---|---|---|
| Decision dates 84 vs 80 | 4 | Original counts the four 2023 origins with unrealized targets (`design.n_realizable_targets` = 80) | Explained |
| First OOS origin 2013-04 vs 2013-01; n_oos 39 vs 40 | one quarter | Original applies a 7-day embargo with a strict inequality (`design.embargo_rule`); the shadow appears not to | Inferred, not documented |
| W_raw and med_wage_g4 on 4 dates (2003-04 to 2004-01) | up to 0.49 | Exactly the declared `mixed_basis_quarters`; the shadow handles the 2000-2002 revision window differently | Explained by declared reading |
| W on 79 dates | mean 0.063, corr 0.998 | Four early differences propagate through the expanding mean and SD | Plausible |
| lag_rx12 on all 80 dates | max 0.75, corr 0.983 | Declared curve publication lag and lag tolerance in the original | Plausible, size not confirmed |
| slope_2y_3m on all 80 dates | max 1.13, corr 0.877 | Same lag, or a different three-month leg | **Not explained** |

The slope correlation of 0.877 is the one that needs an answer. A staleness of a day or two should not produce differences above one percentage point; a longer assumed lag or a different three-month source would. I cannot tell which from these files.

This does not threaten the verdict. Every headline metric has the same sign in both runs (`same_sign` true throughout), the target is identical, and the uncontrolled regression gives the same negative coefficient without any baseline term. But the checkpoint should not call the failure "independently replicated" until code records the cause of the curve-feature deltas and adds `cp` to the comparison.

## Wave 5 and the Gate 3 holdout

Do not proceed to either.

1. **The card decides this.** A pass is claim level 3; a fail "is reported". Nothing in the card sends a failed hypothesis forward.
2. **There is nothing to backtest.** A strategy on the registered sign has a negative in-sample coefficient. A strategy on the flipped sign is a different hypothesis.
3. **The holdout cannot inform b.** The holdout starts 2024-01-01. By my calendar count there are about two to three non-overlapping origins with realized targets, depending on how the 2023 origins are classed. The card says holdout dates with C = 1 "are reported as not informative for b". My recollection, which is not evidence from these files, is that published core inflation was above 3.0 percent through 2023 and 2024, which would leave perhaps one non-overlapping C = 0 origin. Code can count C = 0 holdout origins from features alone, without loading any holdout target, if the lab wants the number.
4. **Level 4 is out of reach regardless.** It needs eight non-overlapping C = 0 origins after the freeze date and a survey-error or futures replication.
5. **The look has a cost to the other hypothesis.** The registry says H-fiscal_inflation-02 uses a target "identical to C1". Opening holdout rx12 for a hypothesis that has already failed would expose the same target data C2 depends on.
6. **No outcome would change the decision.** A holdout failure confirms what is known. A holdout "success" on one or two effective observations, after a development failure on every clause, would not be believed.

## The flipped sign

The negative coefficient is close to conventional significance in the wrong direction: Newey-West t = -1.92, and the IVX test (not triggered, since the AR(1) of W is 0.673 against a threshold of 0.9) gives `p_sign_negative` = 0.031.

This must not become a finding.

- It is the opposite of the registered sign. The card says any change is a new hypothesis id.
- The January non-overlapping estimate is positive.
- It is concentrated in 2016 to 2022 and shrinks by about two thirds when the 2019-2021 cycle is deleted.
- A new hypothesis on the flipped sign would be written after seeing this whole development sample.

A conjecture, from general knowledge and not from these files: the 2020 to 2021 composition shift in full-time employment moved first-decile earnings growth sharply relative to the median just before the 2022 selloff. If the lab wants to follow that up, it is exploratory work under a new id.

## What the final report needs

1. The fixed wording for a fail ("the Stevenson-type mechanism does not generalize for this target"), together with the two items the card attaches to it.
2. **A code-produced interval for b.** metrics.json holds estimates and standard errors but no interval. The card requires one. It should come from the most conservative method, and the report should show that the non-overlapping interval includes positive values.
3. **The minimum detectable effect, stated as it is:** not detectable at any grid value, with the power figures, so that the fail is not read as a refutation.
4. The label "reduced baseline relative to spec section 2", as the card requires.
5. Holm marked provisional until C2 completes, with a note that it cannot change this result.
6. Deflated Sharpe as "not computed".
7. The open items listed under "Unverified items", in particular the unexplained slope delta, the missing `cp` comparison and the hand review of the 19 mismatches.

## Reviewer arithmetic (not code output; do not copy into a report)

- Newey-West two-sided 95 percent interval for b: roughly -0.48 to +0.01. One-sided 95 percent upper bound: roughly -0.03.
- January non-overlapping two-sided 95 percent interval (Student t, 9 dof): roughly -0.45 to +0.64.
- Clark-West adjustment term implied by the stored MSPEs and statistic: about +0.039, positive as it must be.
- Holdout origins with realized 12-month targets as of 2026-12-16: 2024-01 through 2025-10 (eight overlapping, two non-overlapping), plus the four 2023 origins if the lab classes them as holdout.
