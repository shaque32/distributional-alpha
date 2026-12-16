<!-- template: results_adversary v1 -->
# Results adversary review: H-fiscal_inflation-02 (C2)

Reviewer model: opus. Date: 2026-12-16.

Inputs read (nothing else):
- hypotheses/registry.csv, row H-fiscal_inflation-02. The file has no row filter, so the whole file was opened. The C1 row was visible but was not used.
- hypotheses/frozen/H-fiscal_inflation-02.yaml (frozen card) and hypotheses/frozen/H-fiscal_inflation-02.mapping.yaml
- experiments/C2/runs/20261216T034055Z/metrics.json: all sections, including interpretations, limitations and preconditions (the run's model card)
- replication/shadow_H-fiscal_inflation-02/delta.json (code-produced shadow comparison)

Not read: code, notes, decision logs, audit files, the C1 card or run. I did not recompute the card and mapping hashes recorded in metrics.json. Every number below is quoted from metrics.json or delta.json, with its key. Numbers marked "reviewer arithmetic" are my own sums or counts. Code should confirm them before anyone cites them.

## Verdict: DO NOT PROCEED

Do not run Wave 5 backtests on this hypothesis and do not spend a Gate 3 holdout look on it. Report the development-sample result as final.

1. The run fails all six threshold clauses, and none of the failures is marginal. The added terms make forecasts worse than the nested baseline. The Clark-West statistic is negative. The registered sign of q is wrong under every inference method. No leave-one-cycle-out deletion produces a positive OOS R-squared. The Holm-adjusted p is 1.0.
2. The verdict does not depend on how the sample is read. Under the shadow's 1994 reading the test still fails at least the Clark-West, second-sign and Holm clauses.
3. Before any target was loaded, the run recorded the design as unable to detect an effect (MDE "detectable": false). A shorter holdout would have even less power. A holdout look could not establish anything, and it would spend sealed data and widen the holdout Holm family.
4. The regime half of the hypothesis (q*K, sign condition 2) rests on six origins from one episode in 2021-2022. Neither the development sample nor a short holdout can test it.

## Threshold clauses (metrics.json `threshold.clauses`)

| Clause | Result | Pass |
|---|---|---|
| OOS R-squared > 0 | `walk_forward.oos_r2` = -0.192 on 46 test origins (first 2011-07-29) | no |
| Clark-West p < 0.05 | normal p 0.859, simulated-null p 0.807, t = -1.08; MSPE unrestricted 3.25 vs restricted 2.72 | no |
| q > 0 (largest one-sided p) | wrong sign under every method: NW -0.79 (p 0.89), Hodrick 1B -0.61 (p 0.79), January non-overlap -2.90 (p 0.90), IVX -0.066 (p 1.0) | no |
| q + qK <= 0 (OLS point estimate) | +0.183 | no |
| Leave-one-cycle-out | 0 of 9 rows survive (`loco.all_survive` false) | no |
| Holm across registry | own p 1.0; family {C1 0.973, C2 1.0}; both adjusted 1.0 | no |

## 1. Is the effect beyond the pre-registered baseline?

No. Adding {q_CE, q_x_K} raises the out-of-sample MSPE (`walk_forward.clark_west.mspe_unrestricted` 3.25 vs `mspe_restricted` 2.72). The Clark-West statistic is negative (-0.183). Clark-West adds back the squared forecast difference that pure estimation noise would cost. A negative statistic after that correction means the extra terms push forecasts in the wrong direction. Estimation noise alone does not explain it.

The non-distributional mechanism fails too (`unweighted_mechanism`: OOS R-squared -0.036, CW p 0.845). So the card's fallback reading, "price squeeze matters, distribution adds nothing", does not apply. Section 8c explains why that sub-test is close to degenerate in this sample anyway.

## 2. Does it survive the most conservative standard errors?

The question does not arise, because the point estimate already has the wrong sign. Even the least conservative method gives one-sided p 0.79 for q > 0, and the most conservative method (IVX) gives 1.0.

The second sign condition is the only clause whose failure depends on the estimator. The OLS point estimate is +0.183, which fails. The January non-overlapping estimate (-2.91, 7 dof) and the Hodrick 1B estimate on r1q (-0.27) would both pass. Director decision 3 fixes the OLS point estimate as the rule, and the other four clauses fail regardless. This clause is the weakest failure, but it does not decide the verdict.

## 3. Leave-one-cycle-out

Every one of the nine rows fails. Three rows (easing_1990_1993, tightening_1994_1995, mid_1995_2000) drop no origins (`n_dropped` 0) because the sample starts in 2001. They are copies of the full run, not real deletions. The six in-sample deletions all leave OOS R-squared negative:

| Deleted cycle | OOS R-squared | n_test |
|---|---|---|
| 2001-2003 | -0.050 | 33 |
| 2004-2006 | -0.110 | 32 |
| 2007-2015 ZLB | -0.003 | 11 |
| 2015-2018 | -0.275 | 28 |
| 2019-2021 | -0.561 | 31 |
| 2022-2023 | -0.417 | 39 |

Two rows matter most:
- Deleting 2022-2023 removes every K=1 origin and leaves a pure K=0 test. The OOS R-squared gets worse, not better. The fail therefore does not come from the handful of regime-1 test dates.
- Deleting 2007-2015 is the only row where both signs take the registered direction (beta_q +1.26, beta_qK -1.66). It does so on 11 test origins, with OOS R-squared still below zero and simulated-null p 0.40. The coefficient's sign depends on which single episode is in the sample. That shows instability. It is not a hidden effect.

## 4. Trial-count-deflated Sharpe

This was not computed (`promotion_gate_spec7.deflated_sharpe`: "no strategy returns before Gate 2"). It would not matter. With OOS R-squared below zero and a wrong-signed coefficient there is no positive Sharpe to deflate. C2 is trial 2 in the registry. Adopting the shadow's 1994 sample reading now would be a further counted trial chosen after seeing the result. Deflation would make any rescued Sharpe worse.

## 5. Family-wise control

The run fails. Holm uses the intersection-union p (`holm.pvalue_definition` "iut_max"). The own p is 1.0 and the adjusted p is 1.0, and the family is complete. Under the shadow reading the Clark-West p alone is 0.120. With C1 at 0.973, the Holm step for C2 would double it to about 0.24, which still fails (reviewer arithmetic).

## 6. Is it a hidden duration, carry or recession bet?

There is no effect to unmask, but the structure shows where any apparent effect would come from:
- **Most of q_CE is already in the baseline.** The MDE design records `baseline_r2` = 0.90: the baseline columns explain 90% of the variance of q_CE. The test is identified off the remaining tenth, so small changes to the baseline can flip the sign of q. That is what the shadow shows (section 8).
- **On its own, q_CE predicts in the registered direction; with controls it does not.** The single-predictor Stambaugh regression of rx12 on q*(1-K) gives +0.30. Once inflation, energy, cycle and curve controls enter, the sign turns negative. Whatever univariate content q_CE has is therefore a headline-inflation or energy-cycle exposure. For a long-2y/short-1y target, that is an "energy squeeze, then slowdown, then front-end rally" bet, which is a recession/easing bet. It is not a distributional channel.
- **The shadow's gain plausibly rests on the same exposure.** The shadow turns OOS R-squared slightly positive only by adding test origins from 2004-04 to 2011-04, a window that includes the 2008 energy spike and the move to the zero lower bound. delta.json does not show whether the shadow is positive on the 46 test origins it shares with the original. Without that, the shadow's gain should be presumed to be a recession/GFC episode effect.
- **Duration and carry exposures are hard-wired.** The target is a duration position by construction. The unconditional mean of rx12 is 0.325 (NW SE 0.291), a premium rather than mispricing. Carry is meant to be absorbed by slope_2y_3m and cp. The shadow's slope_2y_3m correlates only 0.886 with the original's, so the two runs do not control carry with the same object.

## 7. Is the effective N large enough?

No.
- **Whole sample.** There are 87 overlapping quarterly origins but only 22 non-overlapping ones (`effective_sample.T_over_h` 21.75). The full model estimates 14 coefficients (constant, 11 baseline, 2 predictors). The January non-overlap regression has 7 degrees of freedom.
- **First training window.** The first walk-forward window has 37 overlapping origins (`mde.design.train_sizes`). That is roughly nine independent years for 14 coefficients (reviewer arithmetic).
- **Regime K=1.** K=1 holds on only 6 of 87 origins (`n_regime0_origins` 81). The 2022-2023 deletion sets beta_q_x_K to exactly 0.0, so all six lie in 2021-2022: one episode, about 1.5 non-overlapping years. The interaction coefficient, gap_x_K, the level of C, and sign condition 2 all rest on that episode.
- **Power.** The pre-target MDE gives power at most 0.0945 at the largest effect on its grid, against size 0.025. The run marks it "detectable": false. The normal Clark-West test over-rejects in this design (simulated size 0.1345 at nominal 0.05). That is why the size-adjusted critical value is 2.65.

A fail on this design cannot rule out a modest true effect. It does show that the data give no support to the registered direction.

## 8. Is the reported failure itself trustworthy?

On balance, yes as a binary verdict. Its magnitudes and signs are not robust.

### 8a. Sample reading

The card says only "Development sample as C1". The original run starts on 2001-04-30. That date is also `preconditions.checks.ce_documented_origins.first_documented_origin`. The shadow applies the same rule from 1994-01-31.

metrics.json declares no interpretation for the sample window. The `interpretations.declared` block covers rounding, Hodrick, subperiods, W, IVX, tolerances, undated availability, the curve lag and revised series, but not the sample. The reading is therefore genuinely ambiguous and undeclared. The registered LOCO cycle list and the "1990_2007" subperiod both anticipate data from 1990, which suggests the window rule could reach earlier than C1's realized start.

On my reading of the availability rules, the pre-2001 origins in the shadow can use only CE tables without documented release dates, which enter through the assumed-lag rule (`interpretations.declared.undated_period_availability`). That is weaker point-in-time evidence than the original's documented-origin window. The frozen run's reading should stand. The 1994 reading is a sensitivity check, and promoting it now would be a new trial chosen after the result was known.

### 8b. Shadow deltas: what is and is not explained

| Quantity | Original | Shadow |
|---|---|---|
| First decision date | 2001-04-30 | 1994-01-31 |
| n_oos (first OOS origin) | 46 (2011-07-29) | 75 (2004-04-30) |
| OOS R-squared | -0.192 | +0.015 |
| Clark-West p | 0.859 | 0.120 |
| b on q | -0.795 | +0.733 |
| b on q*K | +0.978 | +2.072 |
| q + qK | +0.183 | +2.80 (reviewer arithmetic) |
| Card outcome | fails all clauses | still fails CW, sign 2 and Holm; other clauses not reported |

Explained:
- **Inputs that match.** On the 87 common origins, q_CE, rx12, K, payroll_g12, ur, cpi_g12, core_g12 and energy_g12 are identical (max abs diff 0). The predictor under test and the target were reproduced exactly, so neither a predictor nor a target construction error produced the fail, at least not one the two pipelines do not share.
- **Extra test origins.** The 29 extra OOS origins are 2004-04-30 to 2011-04-29. The 46 test origins from 2011-07-29 to 2022-10-31 appear in both runs (reviewer count; it matches delta 29).
- **n_decision_dates is not like-for-like.** 116 equals 87 realizable origins plus 29 dates from 1994-01 to 2001-01. That suggests the shadow counts only realizable origins, while the original's 91 includes four unrealizable 2023 dates. The reported delta of 25 compares different definitions (reviewer arithmetic).

Not explained:
- **Curve features.** lag_rx12 differs on all 87 common dates (max 0.749, corr 0.984). slope_2y_3m differs on all 87 (max 1.13, corr 0.886). A correlation of 0.886 is too low to come from a stale-by-a-few-days curve alone. It points to different construction, for example the source of the 3-month yield. cp, gap_x_K and C are not compared at all.
- **med_wage_g4.** It differs on 12 dates, starting 2001-04-30. This fits the documented first-print versus revised-basis window of 2000-2003 in `limitations`, but delta.json does not confirm it.
- **No attribution.** delta.json does not separate the effect of the sample from the effect of the baseline features. Because the baseline explains 90% of q_CE, either one could flip b_q. The missing diagnostics are the shadow engine on the 2001 sample, the original engine on the 1994 sample, and both engines' OOS R-squared on the 46 shared test origins.

Conclusion: no plausible engine, data or sample-reading difference turns this fail into a pass, because the shadow fails three clauses independently. The deltas are not fully explained. They show that the sign of q, and whether OOS R-squared is above or below zero, depend on defensible implementation choices. That fragility is itself evidence against the hypothesis.

### 8c. Engine observations (none change the verdict)

- **Interaction terms are unidentified out of sample.** On my reading of the design, the K-interaction columns (q_x_K, gap_x_K, and the level C) are zero in every training window until a K=1 origin's target has been realized, which can only happen near the end of 2022. Their coefficients are therefore unidentified for all but at most the last one or two test origins. Two consequences follow. The OOS test of C2 is in practice a test of q_CE alone; it never evaluates the registered regime flip. And the unweighted-mechanism comparison (MSPE 2.631 vs 2.725) is decided by those last one or two origins only. Code should confirm this from per-origin loss differentials.
- **A zero is reported where the coefficient is unidentified.** In the 2022-2023 LOCO row the engine returns exactly 0.0 for beta_q_x_K. The sign-2 check on that row then silently reduces to "q <= 0". The output should say "unidentified" there.
- **IVX sign p is set to 1.0 when the sign is wrong.** IVX `p_sign_positive` is 1.0 although the Wald p is 0.73. That is conservative, and harmless here because NW, Hodrick and January non-overlap all have the wrong sign too.
- **The two single-predictor sign checks disagree.** The Stambaugh check on rx12 gives +0.30, while IVX on r1q gives -0.066 for the same column. Because they use different dependent variables, they disagree in sign, which is more evidence of fragility.
- **Inconsistent HAC labels.** `walk_forward.clark_west.hac_pairs` says "by time position" but `walk_forward.settings.cw_hac_pairs` says "by distance in origin periods". The two differ whenever test origins have gaps, which they do in mid-sample LOCO deletions.
- **The MDE design differs slightly from the test.** It simulates 1 extra predictor where the test has 2, and computes `baseline_r2` with f1-f5 in place of cp. This mismatch is unlikely to turn a grid-maximum power of 0.0945 into a detectable design.
- **Subperiod fits are over-parameterized.** They fit about 11 regressors to 22-32 overlapping origins. Their betas (-0.66, +0.65, +2.76) are informational only and carry essentially no weight.

## 9. Would a skeptic accept it?

No. Nothing in the original run would persuade a skeptic. A skeptic would also reject a rescue based on the shadow:
- its +0.015 OOS R-squared is economically trivial and not significant (p 0.120);
- it comes from a sample window chosen after the fail, whose pre-2001 CE inputs have no documented release dates;
- its gain plausibly comes from test origins spanning the GFC;
- it still violates the registered regime sign (q + qK > 0).

## 10. Wave 5 and Gate 3 recommendation

Report the development-sample result as final for C2. Spend no holdout look on it, and do not carry it into Wave 5 backtests.
- The holdout starts on 2024-01-01 (`design.holdout_start`). With a 12-month horizon, only a small number of realized origins can be scored. Power would be even lower than the development design's, which was already recorded as unable to detect an effect.
- Including C2 in the holdout family would raise the Holm burden on every hypothesis that does go to Gate 3, with essentially no chance of a C2 pass.
- Backtesting a predictor whose sign flips between defensible implementations would be backtesting noise. Any resulting Sharpe would invite post-hoc reinterpretation.

Suggested wording for the report: "C2 failed every clause of its frozen threshold on the development sample. The design was recorded before any target was loaded as unable to detect an effect of the registered size. Point estimates have the wrong sign and are unstable across samples and implementations. The distributional price-squeeze channel, as specified, receives no support. This is a non-detection, not proof that no small effect exists. The registered regime flip could not be tested out of sample, because K=1 occurs in only one episode."

If the lab wants to keep exploring the idea, for example the 1994 window or alternative mappings, label that work exploratory, count every variant as a trial, and keep it out of Gate 3.

## 11. Items for the director (non-blocking)

1. Record a formal decision on how to read "Development sample as C1". The frozen run's 2001-04-30 start stands, and the 1994 reading is sensitivity only. Add the sample window to the declared interpretations for future cards.
2. Ask for a decomposition of the shadow deltas:
   - the shadow engine on 2001-2022 and the original engine on 1994-2022;
   - OOS R-squared on the 46 shared test origins;
   - comparisons of cp, gap_x_K and C;
   - the cause of the slope_2y_3m difference (corr 0.886) and the lag_rx12 difference;
   - confirmation that the 12 med_wage_g4 differences are the documented 2000-2003 first-print window.
3. Make n_decision_dates in delta.json like-for-like: realizable origins in both runs.
4. In LOCO output, mark cycles outside the sample as "not in sample" rather than "fail".
5. In the engine output, label unidentified interaction coefficients as unidentified rather than 0.0.
6. Reconcile the two Clark-West HAC-pair labels.
7. For future cards, consider requiring an MDE that is detectable before a confirmatory trial is spent. Also consider requiring enough regime-1 origins to identify any K interaction out of sample.
