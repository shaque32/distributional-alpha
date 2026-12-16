# Results adversary review: H-rates_front_end-01 (C1)

- Template: templates/results_adversary.md v1 (as filled in by the director's brief)
- Run reviewed: experiments/C1/runs/20261216T033935Z/metrics.json (confirmatory, trial_number 1, trial_counted true, confirmatory_status "valid")
- Inputs read: row `H-rates_front_end-01` of hypotheses/registry.csv; hypotheses/frozen/H-rates_front_end-01.yaml; the full metrics.json, including its interpretations, limitations and preconditions sections; replication/shadow_H-rates_front_end-01/delta.json. I did not read any code, notes or other reviews.
- Scope note: the file reader also showed registry line 3 (H-fiscal_inflation-02) in the same view. I did not use it. Its role in the Holm family is taken from metrics.json `holm.family`.
- Numbers: every value below is quoted from metrics.json or delta.json, with its key path. I computed no new numbers.

## Verdict: DO NOT PROCEED

Report the development-sample fail as the final result for this id. Do not take it to Wave 5 backtests, and do not spend a Gate 3 holdout look on it.

The hypothesis fails every threshold clause (`threshold.clauses.*.pass` = false; `threshold.pass` = false). Several of those clauses would still fail under any sign-convention error in the predictor or the target. The coefficient points against the registered direction in the full sample and after every policy-cycle deletion. The design was underpowered before any target was loaded (`mde.detectable` = false). With the shadow comparison, the failure is trustworthy, with one baseline-feature delta still unexplained (section 9c). That delta cannot reverse the outcome.

## 1. Is the effect beyond the pre-registered baseline?

No.
- Out of sample, the augmented model does worse than the nested baseline. `walk_forward.oos_r2` = -0.0592 over `walk_forward.n_test` = 39 origins from `walk_forward.first_origin` 2013-04-30. `walk_forward.clark_west.mspe_unrestricted` = 2.786 against `mspe_restricted` = 2.631.
- The Clark-West mean itself is negative: `walk_forward.clark_west.stat` = -0.116, `t_stat` = -1.21, `p_value` = 0.888. The Clark-West adjustment term is non-negative by construction. A negative mean therefore says the extra term's errors exceed the baseline's by more than the allowance for estimation noise. There is no incremental content in either direction.
- Full sample: `coefficients.ols_beta.W_1mC` = -0.236, against the registered `b > 0`.

The walk-forward re-estimates the coefficient in each window. So OOS R-squared and Clark-West are invariant to the sign of W, and a reversed-sign hypothesis would fail the same OOS test on this window.

## 2. The most conservative standard errors

It fails under the most conservative method, and also under the most favourable one.
- Decisive method: Newey-West, `coefficients.terms.W_1mC.most_conservative.p_one_sided` = 0.9726, `t_method` = -1.920.
- Hodrick 1B (on r1q, per `interpretations.declared.hodrick_series`): estimate -0.233, t -1.685, p 0.954.
- Non-overlapping January regression, the only positive estimate: +0.095, t 0.391, p 0.353, `coefficients.nonoverlap_january.dof` = 9. This is noise.
- Persistence: `coefficients.persistence.ar1` = 0.673, below the 0.9 threshold, so the Stambaugh correction and IVX were not required. They were reported anyway, and both point the wrong way: Stambaugh `beta_corrected` = -0.261, and IVX (single predictor, no controls, r1q) `beta` = -0.146 with `p_sign_negative` = 0.031.

Warning to the director: do not repackage the wrong-signed evidence (Newey-West t of -1.92, IVX directional p of 0.031 for a negative coefficient) as a finding, for these reasons:
- It is unregistered.
- The IVX run has no controls.
- The non-overlapping January estimate and the first subperiod are positive.
- The direction-agnostic OOS test finds nothing.
- The development sample is now author-known.
- Section 6 gives a plausible artifact that would produce this sign.

## 3. Leave-one-cycle-out

It does not survive (`loco.all_survive` = false).
- Every deletion leaves OOS R-squared negative and the full-sample `beta_W_1mC` negative. The range runs from -0.571 (easing_zlb_2007_2015 dropped) to -0.074 (easing_2019_2021 dropped). No single cycle drives the wrong sign, and no deletion restores the registered sign.
- Three registered cycles (easing_1990_1993, tightening_1994_1995, mid_1995_2000) end before the first decision date, 2003-01-31 (`design.first_decision_date`). They have `n_dropped` = 0 and simply repeat the full-sample result. They are vacuous and should be labelled as such. The effective coverage is `effective_sample.n_policy_cycles_covered` = 6.
- Dropping the ZLB cycle leaves `n_test` = 3, so that row's OOS figures carry no information. Its full-sample beta (-0.571) still shows that the ZLB years were not hiding a positive effect.

## 4. Trial-count-deflated Sharpe

Not computed: `promotion_gate_spec7.deflated_sharpe` = "not computed: no strategy returns before Gate 2". The question is moot rather than open. A deflated Sharpe discounts a positive signal for the number of trials. Here the signal in the registered direction has a wrong-signed coefficient and a negative OOS R-squared, so a strategy following `b > 0` would be expected to lose in sample. Building returns now would only add a trial.

## 5. Family-wise control

It fails: `threshold.clauses.holm.value` = 1.0, `holm.own_family_p` = 0.9726 (`pvalue_definition` "iut_max").
- The family is incomplete: `holm.provisional` = true, and H-fiscal_inflation-02 enters at a placeholder p = 1.
- This cannot matter. A Holm-adjusted p is never below the raw p, and the raw p is already 0.9726.

## 6. Hidden duration, carry or recession bet

- By construction, `b > 0` means going long front-end duration when bottom-decile wage growth lags the median, switched off when core inflation is high. That is a duration bet conditioned on labour-market slack, which is close to a recession bet.
- The baseline controls carry/roll (`slope_2y_3m`), the term-premium factor (`cp`), momentum (`lag_rx12`) and the cycle (`ur`, `payroll_g12`, `cpi_g12`, `core_g12`, `med_wage_g4`). The incremental term fails against it, so no hidden premium is being claimed.
- No unconditional duration premium is detectable in the sample for a long-biased signal to collect: `unconditional_mean_rx12.mean` = 0.175, `nw_se` = 0.286.
- In the full sample, `ols_beta.C` = -4.14 is identified only from the few C = 1 origins at the end of the sample, in 2021-2022 (`mde.design.active_mask`; `effective_sample.n_regime0_origins` against `n_realized_origins`). In sample, C acts as a dummy for the 2022 sell-off and has no interpretation of its own.
- Conjecture, not tested: the wrong sign may itself come from a recession artifact. CPS usual-weekly-earnings deciles describe the employed. In downturns, losses of low-wage jobs mechanically raise the first decile of those still employed. That lowers W just when policy eases and rx12 is high, which produces a negative b. The subperiod pattern fits this but does not establish it. The coefficient is positive only in 2003-2007, which has no recession, and negative in 2008-2015 and 2016-2022, which contain the financial crisis and COVID (`subperiods[*].beta`). The consequence is that this measure cannot separate the distributional mechanism from composition-driven cycle timing. That is one more reason not to read the wrong sign as evidence of anything.

## 7. Is the effective N large enough?

No, either for confirmation or for a sharp null.
- `effective_sample`: 80 overlapping origins, `T_over_h` = 20, `n_nonoverlapping` = 20, `n_nonoverlapping_regime0` = 19.
- The full model has 11 parameters (`coefficients.names`). The non-overlapping January regression has 9 degrees of freedom.
- The OOS window runs from 2013-04-30 to 2022-10-31 and holds only `walk_forward.n_test` = 39 overlapping 12-month outcomes.
- Power: `mde.detectable` = false and every `*_at_mde` field is null. At the largest effect simulated in `mde.grid`, power is 0.419, against `power_target_mc_adjusted` = 0.815. No simulated effect size reaches target power.
- Size: under the normal reference the Clark-West test over-rejects in this design (`walk_forward.clark_west_size_check.simulated_size` = 0.116 at alpha 0.05). The size-adjusted critical value is 2.76 against a nominal 1.96 (`mde.critical_value_used`). This does not affect the fail, since the simulated-null p is 0.783. It does mean a nominal pass in this design would not have been reliable.

So the fail cannot rule out small positive effects. The point estimates are also wrong-signed, though, so the data give no support for `b > 0`; the problem is not only low power.

## 8. Would a skeptic accept it?

A skeptic accepts the fail without difficulty. I checked the objections a sympathetic reader might raise:
- "The OOS window is dominated by the ZLB and forward guidance." Dropping the ZLB cycle makes the full-sample beta more negative (-0.571), and the most negative subperiod is 2016-2022 (-0.738).
- "Revised payrolls and unemployment make the baseline too strong" (`limitations`, kind revised_series_at_latest_vintage). That could bias the test toward a fail. It cannot plausibly turn a wrong-signed full-sample coefficient into a significant positive one. The shadow also gets the same sign with different curve features.
- "The mixed-basis decile quarters distort W." They touch four dates. The shadow puts the effect at b = -0.210 against -0.236 (`delta.json metrics.b_registered_term`).
- "It is underpowered." True, and that is why the fail must be reported with the MDE and not as proof of zero (section 11).

## 9. Is the failure itself trustworthy?

### 9a. Validity gates

- `preconditions.binding_all_pass` = true.
- Decile history starts 2000-01-01 for D1.
- First prints are archived for all 95 quarters of both series (`first_print_check.coverage.missing` = []). Of 190 compared values, 19 mismatches all fall inside one documented revision window (the Census 2000 population controls), and `undocumented_mismatch_share` = 0.0.
- The report's and the store's source-row hashes match.
- The MDE was recorded before the target load.
- Target construction was checked against the published curve: `curve_contract.max_abs_diff_pp` = 0.0003 against `tol_pp` = 0.005 over 46,803 comparisons.
- The C-rule rounding sensitivity reclassifies 0 dates.
- `design.realized_matches_design`, `walk_forward.first_origin_matches_design` and `clark_west_size_check.scored_forecasts_match_design` are all true.

### 9b. Could an engine or data error have produced a false fail?

Not plausibly.
1. A flipped sign on W or rx12 changes only the sign clauses. OOS R-squared, Clark-West and the LOCO OOS conditions are invariant to it. The t > 3 promotion clause is also out of reach: the largest absolute t among the registered methods is 1.92. Even the most likely engine error therefore cannot turn this into a pass.
2. Look-ahead errors bias toward a false pass, not a fail.
3. The stale curve baseline (`interpretations.declared.curve_baseline_lag`) and the late availability of undated periods both weaken the baseline or the predictor. The baseline effect leans toward a pass. The predictor effect is tiny, because the D1 series is dated by archived release dates in nearly every row (`availability.LE_D1_USUAL_WEEKLY_EARNINGS.rules`).
4. The one channel that leans toward a fail is the revised payroll and unemployment series in the baseline. It is unquantified, second-order, and cannot explain a negative coefficient on W that holds under every cycle deletion.
5. The baseline is heavy for the training windows: 9 terms plus a constant, with `mde.design.train_sizes` starting at 37 overlapping origins. This lowers power, but the augmented model pays for only one extra parameter, and Clark-West allows for that.

### 9c. Shadow deltas, item by item

All headline metrics have the same sign in the shadow, and the shadow fails just as clearly: `oos_r2` -0.045, `clark_west_p` 0.760, `b_registered_term` -0.210, `most_conservative_p` 0.960.

- **n_decision_dates, 84 against 80.** A counting convention. The original counts all decision dates, including four unrealizable 2023 origins; its realizable count is `design.n_realizable_targets` = 80, which equals the shadow. Explained.
- **first_oos_origin, 2013-04-30 against 2013-01-31; n_oos, 39 against 40.** This matches the original's 7-day embargo (`design.embargo_rule`). At 2013-01-31, the 2012-01-31 origin's target ends on that same decision date, so the embargo excludes it. That leaves the training window one non-overlapping C = 0 origin short of the card's ten. The original's `mde.design.train_sizes` and `first_test` agree with this reading. The shadow appears to admit that origin. The original is the more conservative convention. delta.json does not state this cause, so the shadow owner should confirm it.
- **Target and macro features.** `rx12`, `payroll_g12`, `ur`, `cpi_g12`, `core_g12`, `core_g12_published` and `C` are identical (max_abs_diff 0). The target is not in question.
- **W_raw and med_wage_g4.** These differ at exactly four dates (2003-04-30 to 2004-01-30). Those are the four `mixed_basis_quarters` (2003Q1 to 2003Q4) listed in `limitations` for both decile series. Standardized W differs at 79 dates (corr 0.998) because the expanding mean and SD (`interpretations.declared.w_standardization`) carry those four values forward. Explained by the `decile_revision_window` reading; the shadow evidently used a single basis.
- **lag_rx12 and slope_2y_3m: not explained by delta.json.**
  - `lag_rx12` differs at all 80 dates (corr 0.983, max 0.749) and `slope_2y_3m` at all 80 dates (corr 0.877, max 1.130).
  - The stale-curve convention (`curve_baseline_lag`; `target_and_lag_tolerance`, which anchors lag_rx12 on the newest available curve row) plausibly accounts for lag_rx12.
  - A publication lag of days should not bring a quarterly 2y-3m slope down to a correlation of 0.877. A different 3-month leg is the more likely cause. The 3-month point sits at the short edge of what the Board curve is fitted to, and H.15 3-month data are also in the store.
  - This needs a written attribution produced by code in the replication record, for example by recomputing the shadow's two features under the original's conventions. That is not a re-test.
  - It cannot reverse the verdict, because two different baselines both find no incremental value and the same wrong sign.
- **Independence.** My inputs do not show whether the shadow shares code with the original. If it does, its agreement is weaker evidence than it looks.

### 9d. Open items (none of them changes the verdict)

1. Attribution of the slope_2y_3m and lag_rx12 deltas (section 9c).
2. `first_print_check.hand_review.required` = true. Nothing in my inputs records that the hand review of the 19 mismatches was done. Note also that `mismatch_share` (0.1) equals `max_mismatch_share` (0.1). The pass depends on all 19 being documented revisions.
3. Confirm how the walk-forward treats the all-zero C column in training windows for C = 1 test origins, before the first C = 1 target is realized. The handling must be deterministic and identical for the restricted and unrestricted models.
4. Label the vacuous 1990s LOCO rows, and the `1990_2007` subperiod, which actually covers 2003 to 2007 (`n_regime0` = 20).
5. `mde.design.embargo` is 0 while `walk_forward.settings.embargo_days` is 7. The train sizes show the embargo was applied, so only the label is wrong.
6. Precondition 2 asks code to "compute the minimum detectable OOS R-squared and record it". Code recorded "not detectable within the grid" with null values, and the gate marked this as a pass. I read the precondition as satisfied, since power was known before any target was loaded. A stricter reading would have stopped the run. The director should note the decision.

## 10. Wave 5 backtests and the Gate 3 holdout

Do not proceed to either. Report the development-sample result as final and spend no holdout look on this id.
1. It fails every clause, including clauses that hold up against engine and sign-convention errors (sections 1 and 9b).
2. There is nothing to backtest. The only directional signal in the data is wrong-signed and unregistered, and a backtest would be a new trial that invites flipping the sign after the fact.
3. A holdout look would tell the lab almost nothing.
   - Few holdout origins have realized targets.
   - The card already says C = 1 holdout dates are uninformative for b. From general knowledge, not checked by code, core CPI inflation was above 3 percent for much of 2024, so many holdout dates are likely to be C = 1. Code should count them before anyone argues otherwise.
   - Claim level 4 also needs eight non-overlapping C = 0 origins after the freeze date, which is years away whatever happens.
4. A sealed look is a finite resource and counts as a trial. Spending one where a pass is effectively impossible only weakens later family-wise inference.
5. Under the card's fixed reading, nothing makes the holdout a rescue path for a development fail.

Any follow-up idea must be a new hypothesis id and labelled exploratory. That includes a reversed sign, a W adjusted for composition, and the card's `exploratory_only` terms. None of them may cite this run's wrong-signed estimate as confirmatory support.

## 11. What the fail report must contain (the card's fixed reading)

- **Wording.** "The Stevenson-type mechanism does not generalize for this target", at no claim level.
- **Interval for b.** metrics.json gives only the estimate and SE (`coefficients.terms.W_1mC.methods.newey_west`). Code must produce the interval under the most conservative method; the director must not write it by hand.
- **Minimum detectable effect.** `mde.detectable` = false with null values. The report must say that the MDE lies above the largest effect simulated in `mde.grid`. Optionally, code can extend the grid so that an actual MDE value exists. That simulation uses the design only and no target values, but it must be labelled as computed after the result.
- **Narrative.** It should say two things together: the estimate points the wrong way, and the test was underpowered. It must not claim evidence for the opposite sign.

## 12. Limits of this review

- I did not read code, so I could not verify the frozen-card or config hashes, the walk-forward's handling of a degenerate C column, or whether the shadow is independent of the original.
- The causes I give for the shadow deltas are inferences from the declared readings and the delta pattern. delta.json does not state them.
- The statement about 2024 core inflation in section 10 comes from general knowledge, not from code.
