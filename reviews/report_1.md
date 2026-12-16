<!-- template: report_factcheck v1 -->
# Report fact-check: reports/report_1.md

- Reviewer model: claude-fable-5-2. Date: 2026-12-16.
- Read: `reports/report_1.md` (source, for file and key of every placeholder) and `reports/report_1.rendered.md` (values); `src/evaluation/render_report.py`; `experiments/C1/runs/20261216T033935Z/metrics.json` and `experiments/C2/runs/20261216T034055Z/metrics.json` (whole files); `reports/figures/*.json`; `risk/outputs/*.json`, `risk/H-*.md`, `src/risk/diagnostics.py`; `replication/shadow_*/delta.json` and `metrics.json`, `replication/final_*/delta.json`, `metrics.json`, `mde.json`, `judgment_calls.json`; `hypotheses/frozen/*.yaml`; `hypotheses/ranking.csv`; `reviews/results_*.md`; `reports/CHECKPOINT_1` to `_5` (director narratives and conductor headers); `research/decisions/wave4.md`; `approvals/gate_0` to `gate_3`; `governance/state.json`, `approval_mode.yaml`, `holdout.lock`, `holdout_access.log`, `policy_cycles.yaml`; targeted searches of `SPEC.md`, `GOVERNANCE.md`, `data/catalog.yaml`, `data/MARKET_DATA_GAP.md`.
- Not read: `predictions.parquet` and `features.parquet` (no tool), any code other than the two files named above, raw data, the citation reviews, the individual cards outside `hypotheses/frozen/`.
- Numbers below are quoted from code-written files with their key paths. Anything marked "my inference" is not code output and must not be copied into the report. Suggested wording uses placeholders, never typed numbers.

## Verdict

The headline of the report (both frozen tests fail every clause; non-detection, not refutation; no backtest; holdout unopened; four counted trials) is supported by the cited runs. Every placeholder resolves to the file and key shown in the source, and all but the ones listed in findings 3 and 4 point at the quantity the prose describes.

Three findings are blocking, all in wording that a code-written file on disk now contradicts or that attaches a number to the wrong quantity:

1. The energy sentence in the C2 risk paragraph is out of date (confirmed).
2. The C1 risk paragraph attributes the 2022 loss to the signal and calls the attribution question open; replication outputs already answer it, and the answer is that the signal was switched off on those dates.
3. "on only 11 test forecasts" is attached to a coefficient that is not estimated on those forecasts.

Findings 4 to 19 are non-blocking: missing caveats, imprecise attributions and small wording points. Findings 5, 6, 7 and 8 are the ones I would fix before Gate 4.

## Blocking findings

### 1. [BLOCKING] C2 risk paragraph: "energy exposure ... was not measured by the diagnostics" is no longer true

- Report, "Risk analysis", C2 paragraph, last sentence: "Its energy exposure is built into the mapping but was not measured by the diagnostics." Same paragraph, first sentence: the tilt tracked slack and the forward factor, "not inflation".
- Evidence: `risk/outputs/C2.json#corr_tilt_with_state.energy_g12` = -0.2277534204889408. `src/risk/diagnostics.py` `STATE_COLS` now lists `energy_g12`, `gap_x_K` and `med_wage_g4`; `risk/outputs/C2.json#corr_tilt_with_state.gap_x_K` = 0.0494909096292254. The memo `risk/H-fiscal_inflation-02.md` still says "Energy inflation: not measured ... no energy correlation exists in either file", so the memo predates the current output; every other number the memo quotes from `C2.json` still matches the file.
- Effect on the neighbouring claim: energy is now the third-largest correlate in size after `ur` (-0.5845512885591536) and `cp` (-0.3780532391973627), and larger in size than headline (`cpi_g12` -0.15333651082329597) or core (`core_g12` 0.07020966168546225). "Not inflation" should become "more than any inflation measure".
- What the new number does and does not show: it is one pairwise correlation over `n_test` 46 overlapping forecasts with no standard error, and `energy_g12` is itself a C2 baseline regressor (`metrics.json#design.baseline`), so part of any tilt correlation with it is mechanical. It does not decompose how much of the squeeze variable's energy content (two of the four priced groups in the frozen mapping are energy items) reaches the forecasts.
- Suggested wording (replace the first and last sentences of the paragraph):

  > **C2.** The tilt tracked labour slack and the forward-rate factor (correlation with unemployment {{run:risk/outputs/C2.json#corr_tilt_with_state.ur}}; with the forward factor {{run:risk/outputs/C2.json#corr_tilt_with_state.cp}}) more closely than any inflation measure (energy {{run:risk/outputs/C2.json#corr_tilt_with_state.energy_g12}}; headline {{run:risk/outputs/C2.json#corr_tilt_with_state.cpi_g12}}; core {{run:risk/outputs/C2.json#corr_tilt_with_state.core_g12}}). [...] The energy correlation was added to the diagnostics after the risk memo was written; the memo says energy was not measured. It is a single pairwise figure with no standard error, and energy inflation is also a baseline term in this test, so the energy exposure built into the mapping is measured only loosely and has not been decomposed.

- Also note for the record: the same regenerated outputs changed what the memo's "trap 3" says about the exploratory variant (in `risk/outputs/C2x_residual_core.json` the largest correlate is now `energy_g12` -0.5101719204327445, ahead of `cpi_g12` -0.4960074443589751). The report does not quote that sentence, so no report change is needed, but the memo is stale on it.

### 2. [BLOCKING] C1 risk paragraph: the 2022 loss is attributed to the signal, and the attribution question is called open, when files on disk settle it

- Report, "Risk analysis", C1 paragraph: "three decision dates in 2022 account for ... In plain terms it behaved like a duration bet that lost in the 2022 tightening." "Limits" paragraph: "one question stays open: whether C1's 2022 losses fall on dates where the signal is switched off, in which case they come from re-estimated baseline coefficients."
- Evidence that the question is answered:
  - The three origins are `risk/outputs/C1.json#concentration.largest_3_origins` = 2022-07-29, 2022-04-29, 2022-01-31.
  - `replication/final_H-rates_front_end-01/metrics.json`: `n_c1_dates` 6, `n_oos_c1` 6, and `subperiods_c0.2016-2022.last` = 2021-04-30, so the six origins from 2021-07 to 2022-10 are the C = 1 dates. `replication/shadow_H-rates_front_end-01/metrics.json` agrees (`n_c1_dates` 6; `subperiods.2016-2022.last_date` 2021-04-30).
  - C is identical between the original and the shadow on all 80 common dates (`replication/shadow_H-rates_front_end-01/delta.json#features.C.max_abs_diff` 0.0), and the original has the same count (`effective_sample.n_realized_origins` 80 less `n_regime0_origins` 74).
  - The dates are also listed outright in `replication/final_H-fiscal_inflation-02/metrics.json#sensitivity_sample_reading_B.K1_dates` (2021-07-30, 2021-10-29, 2022-01-31, 2022-04-29, 2022-07-29, 2022-10-31); the C2 card sets K = C.
  - The final replicator states the consequence in its judgment calls (J12): on C = 1 origins "the two forecasts differ only through re-estimated baseline coefficients".
- So all three largest-loss origins are dates on which W(1 - C) is zero. Their loss differential (`largest_3_sum` -6.370698692402888, larger in size than `total_loss_differential` -6.070847802927112) is not a position taken by the signal. "It behaved like a duration bet that lost in the 2022 tightening" promotes the memo's conditional reading (memo section 2, last bullet, marked "Unverified") to a plain statement.
- The fail itself does not rest on those dates, and the report already cites the right number for that (`loco.rows.8.oos_r2`, every C = 1 origin deleted). The replications add two more: `replication/final_H-rates_front_end-01/metrics.json#oos_c0_origins_only.oos_r2` = -0.03479370077215438 over 34 origins and `replication/shadow_H-rates_front_end-01/metrics.json#oos_r2_c0_dates_only` = -0.0360734227484385.
- A related caveat on the first half of the paragraph: the tilt correlations (`core_g12` 0.57580795654534, `C` 0.4624777377192586) are computed over all 39 test origins, six of which are signal-off dates. The "inflation-conditioned" reading may itself be produced by those six dates. The diagnostics do not report the correlations on C = 0 origins alone (my inference that this matters; not tested).
- Suggested wording:

  > Its out-of-sample loss is concentrated: three decision dates in 2022 account for {{run:risk/outputs/C1.json#concentration.largest_3_sum}} of a total loss differential of {{run:risk/outputs/C1.json#concentration.total_loss_differential}} (negative means the added term made squared errors larger). All three are high-inflation dates, on which the signal is switched off: the replication records show {{run:replication/final_H-rates_front_end-01/metrics.json#n_oos_c1}} high-inflation test dates, the last low-inflation date being {{run:replication/final_H-rates_front_end-01/metrics.json#subperiods_c0.2016-2022.last}}. On those dates the two forecasts differ only because the baseline coefficients were re-estimated with the term in the model, so that loss is not the signal's own bet. Where the signal was on it still did not help: out-of-sample R-squared is {{run:experiments/C1/runs/20261216T033935Z/metrics.json#loco.rows.8.oos_r2}} with every high-inflation date deleted, and {{run:replication/final_H-rates_front_end-01/metrics.json#oos_c0_origins_only.oos_r2}} and {{run:replication/shadow_H-rates_front_end-01/metrics.json#oos_r2_c0_dates_only}} on low-inflation test dates in the two replications.

  and in "Limits", replace the open-question sentence with:

  > Per-date tables were not available to the analyst. The memo left open whether C1's 2022 losses fall on dates where the signal is switched off; the replication records show that they do. Still open: how the rest of the loss differential in the counted run splits between signal-on and signal-off dates, and whether the tilt correlations hold on low-inflation dates alone.

### 3. [BLOCKING] C2, "The sign is unstable": the sample size is attached to the wrong quantity

- Report, "Mechanism two", third contradicting bullet: "Deleting the zero-lower-bound cycle flips it to {{...loco.rows.5.beta_q_CE}}, on only {{...loco.rows.5.n_test}} test forecasts."
- Evidence: per `metrics.json#loco.rule`, the coefficient in a deletion row is "full-sample OLS on the reduced data". Row 5 (`easing_zlb_2007_2015`) has `n_dropped` 37 and `n_remaining` 54 decision dates; `n_test` 11 is the number of walk-forward forecasts scored on the reduced sample and applies to that row's `oos_r2` (-0.0029403492436963496) and `cw_p` (0.39980009995002497), not to the coefficient. The key is right for "test forecasts" but the sentence reads as if 1.256 were estimated on 11 observations.
- Suggested wording:

  > Deleting the zero-lower-bound cycle ({{run:experiments/C2/runs/20261216T034055Z/metrics.json#loco.rows.5.n_dropped}} of {{run:experiments/C2/runs/20261216T034055Z/metrics.json#design.n_decision_dates}} decision dates) flips the full-sample coefficient to {{run:experiments/C2/runs/20261216T034055Z/metrics.json#loco.rows.5.beta_q_CE}}. The walk-forward on what remains scores only {{run:experiments/C2/runs/20261216T034055Z/metrics.json#loco.rows.5.n_test}} forecasts, and its out-of-sample R-squared is still {{run:experiments/C2/runs/20261216T034055Z/metrics.json#loco.rows.5.oos_r2}}.

## Non-blocking findings

### 4. C2 "supporting evidence": the uncontrolled slope is mislabelled, has no uncertainty, and the other uncontrolled estimate has the opposite sign

- Report: "on its own, with no controls, the squeeze variable relates to the target in the registered direction (slope {{...coefficients.persistence.by_term.q_CE.stambaugh.beta_ols}})."
- Evidence: that block's `x_column` is `q_x_1mK`, the squeeze variable set to zero on high-inflation dates, not `q_CE` itself. The block carries no standard error. The same block's IVX estimate on the same column, also with no controls (dependent variable `r1q`), is `ivx.beta` -0.06555208153570118. The Opus results review (section 8c) points out the disagreement; the Fable review notes "no SE reported, not a card clause".
- Suggested wording: "Regressed alone on the squeeze variable for low-inflation dates (the variable is zero on high-inflation dates), the target has a slope of {{...stambaugh.beta_ols}} in the registered direction. The run reports no standard error for it, and the other uncontrolled estimate in the run, on a constructed quarterly return, is {{run:experiments/C2/runs/20261216T034055Z/metrics.json#coefficients.persistence.by_term.q_CE.ivx.beta}}."
- The second supporting sentence ("The replicators' longer sample also gives a positive coefficient") should carry its uncertainty too: `replication/final_H-fiscal_inflation-02/delta.json#headline.se_b_newey_west.final` is 0.9232178011825289 against `headline.b.final` 0.8621111875540952.

### 5. Trial count: the report publishes results from specifications that the counter does not include

- Report: "The trial count is {{lab:trial_count}}: C1, C2 and the two exploratory variants, one run each", and "Adopting the longer sample now would be a new trial".
- The counter value is right (`governance/state.json#trial_count` 4) and "counted trials" in the summary is accurate. The missing caveat is that replicators evaluated further specifications against development-sample targets, and some of those results are printed in this report:
  - C2, 1994 start, by both replicators (columns three and four of the C2 table). These also use an unrounded regime rule (finding 6), which decision 7 in `research/decisions/wave4.md` calls "a counted sensitivity trial, not the confirmatory rule".
  - C2 final replication, two sample readings (`metrics.json#primary` and `#sensitivity_sample_reading_B`).
  - C1 final replication, `metrics.json#sensitivity_not_primary`: five variants (burn-in of 4 and of 12 quarters, revised year-ago earnings level, unrounded regime rule, 8 Newey-West lags).
- `SPEC.md` section 7 says "Every specification run counts as a trial and is logged"; section 4 says only `src.run` increments the counter. Whether replication-side variants should count is a ruling for Arsh or the director, not for this review. The report should at least say that they exist, that they were not counted, and that any later deflated Sharpe would need a ruling on them.

### 6. C2 replication table: the "1994 start" columns differ from the counted run in the regime rule as well as the sample

- Evidence: `replication/final_H-fiscal_inflation-02/judgment_calls.json` id `K_rounding`: "Unrounded percent change ... the rounded variant was not run"; `metrics.json#primary.n_dates_core_within_0p05_of_threshold` 4 (and 0 under reading B). Shadow judgment call 9: under the one-decimal reading "1994-10-31, 1995-07-31 and 1996-01-31 ... would switch from K=1 to K=0, leaving a single pre-2021 K=1 date. Material ambiguity." The counted run uses the one-decimal rule (decision 7).
- Consequence: on the 2001 sample the two rules give the same K, so the like-for-like column is clean. On the 1994 sample, three or four of the four early K = 1 dates exist only under a rule the lab did not register. The figures the report uses to say "the second sign condition fails by more" (`b_q_plus_b_qK` 2.8045753412499597; `coef_sum_q_plus_qK.newey_west.b_sum` 1.1900430685132952) depend on those dates. No one has run the 1994 sample under the registered rounding rule, so "both readings fail" is established only for the unrounded version of the longer sample.
- Suggested addition after the C2 table: "The two 1994 columns also use an unrounded version of the regime rule, under which a few mid-1990s dates count as high-inflation; under the lab's registered one-decimal rule most of them would not. The longer sample has not been run under the registered rule."
- Related: the Clark-West p-values in the replication columns are normal-reference values (shadow judgment call 20; final `clark_west`), while the counted run uses the larger of the normal and simulated-null p. The counted design over-rejects under the normal reference (`walk_forward.clark_west_size_check.simulated_size` 0.1345 at 0.05), so the 1994 p-values would, if anything, be larger after the same adjustment. Worth one clause, since these are the numbers in the report that sit closest to the threshold.

### 7. C2 limitations: the reason given for preferring the 2001 sample rests on a reviewer premise the replication records contradict

- Report, "Reproducibility": "one reviewer judged its early inputs weaker as point-in-time evidence."
- That is the Opus results review, section 8a, which says "on my reading" the pre-2001 origins "can use only CE tables without documented release dates". The replication records say otherwise: shadow judgment call 5 and final `ce_publication_dates` both use only CE tables with documented release dates, starting with the release of 1993-11-08, and apply no lag assumption to CE.
- What the records do show as weaker in the early sample: median-earnings release dates are assumed for nine decision dates (`replication/final_H-fiscal_inflation-02/metrics.json#real_time.publication_basis_counts_over_sample.earn_pub_basis.conservative_lag` 9; shadow judgment call 8); CE quintile values are the current vintage and cover complete income reporters only before 2004 (final `preconditions[0].caveats`); and the regime rule is ambiguous on a few dates (finding 6).
- The attribution "one reviewer judged" is accurate, so this is not an error of fact in the report. It is a reason that should be replaced with the documented ones, because open question 4 ("Which C2 sample is right?") leans on it.

### 8. C1: "the signal made forecasts worse" is not robust to an unregistered burn-in choice, and the report does not say so

- Report: C1 "Adding the signal made forecasts worse than the baseline"; limitations list a sample-reading ambiguity for C2 only.
- Evidence: the C1 card gives no minimum history for the recursive standardisation; the counted run's start date follows from a setting (`interpretations.declared.w_standardization`: "missing until min_history_quarters quarters of W_raw exist"). The final replicator flags this (J3: "The card gives no minimum history") and reports `sensitivity_not_primary.standardization_min_obs_4`: `oos_r2` 0.033460743718589425, `clark_west_p` 0.023031462985660563 (normal reference), `b_hat` -0.2668018091491105. The pre-declared H.15 variant is also positive out of sample with a negative coefficient (`reports/figures/C1x_h15.json#oos_r2` 0.0045810057573009155; Newey-West interval -0.49343401226122896 to -0.026032270526393647).
- None of this rescues C1: in every version the coefficient has the wrong sign, so the sign clauses fail and "all three implementations fail" stands. But the robust statement is "the coefficient is wrong-signed everywhere; whether out-of-sample fit is slightly worse or slightly better depends on the burn-in and the yield source". Suggest one limitations bullet for C1 parallel to "C2 sample reading", and, in the exploratory-variants sentence, a clause that the H.15 variant's small positive out-of-sample R-squared comes with a coefficient opposite to the registered sign (CHECKPOINT_4 already says this; the report dropped it).
- The same replication files also contain leave-one-cycle-out rows with positive out-of-sample R-squared and wrong-signed coefficients (final C1, `tightening_2004_2006` and `easing_zlb_2007_2015`; the replicators delete by origin date, the counted run by target window). The report's "No policy-cycle deletion survived" is about the counted run and is correct; no change needed, but "negative in every deletion" should not be added anywhere on the strength of the results reviews, which saw only the counted run.

### 9. C2: the regime half of the hypothesis was not tested out of sample; the report says only that it "rests on one episode"

- Evidence: all six K = 1 origins are the last six realized origins (finding 2). With a twelve-month target and a seven-day embargo, a K = 1 observation can enter a training window only at the very end of the sample (my inference from `design.embargo_rule` and the dates; the Opus review, section 8c, reaches the same reading and asks code to confirm it). The final replication's like-for-like run reports `sensitivity_sample_reading_B.n_oos_windows_with_rank_deficient_full_model` 47 of `n_oos` 47, and its `non_overlapping_january` regression is `identified: false` for `gap_x_K` and `q_x_K`.
- So the walk-forward is in practice a test of the squeeze term alone; the "except in the high-inflation regime" clause in the executive summary was never evaluated out of sample. The Opus review's suggested sentence covers it: "The registered regime flip could not be tested out of sample, because K=1 occurs in only one episode." The report's "One high-inflation episode" limitation should say this explicitly.

### 10. "Code attributes the remaining shadow differences ..." overstates what `delta.json` shows

- Report, C1 reproducibility paragraph. Evidence in `replication/shadow_H-rates_front_end-01/delta.json#curve_attribution`: recomputing the original's slope at the decision date matches the shadow exactly (`slope_at_decision_date_vs_shadow.n_diff_gt_1e-6` 0). The lagged-return feature does not fully reconcile: `lag_rx12_at_decision_date_vs_shadow.n_diff_gt_1e-6` 25 of 80, `max_abs_diff` 0.17320000000000002. The file has no attribution for those 25 dates (decision 21 calls them "the lag-row convention", which is the director's explanation, not code output), none for the earnings differences (four dates for C1, which coincide with `limitations[].mixed_basis_quarters`; that match is an inference, also made by both reviewers), and no `cp` row at all (open question 8 admits the last point).
- Suggested wording: "Code shows that the slope difference is entirely the original's stricter as-of rule for the curve. The same recomputation leaves the lagged-return term differing on {{run:replication/shadow_H-rates_front_end-01/delta.json#curve_attribution.lag_rx12_at_decision_date_vs_shadow.n_diff_gt_1e-6}} dates, which the director attributes to the lag-row convention. The earnings differences fall on the four mixed-basis quarters of 2003. The forward-factor term was not compared."
- Also unstated: the replications score one more forecast than the counted run (`delta.json#metrics.n_oos` 39 against 40; final `headline.n_oos` the same), which both reviewers trace to the embargo. A footnote under the C1 table would do.

### 11. Power paragraph: say how large "the largest effect simulated" is, and that an independent simulation disagrees on the level

- Report: "the best power on the simulated grid was ... at the largest effect simulated", and "neither design could reliably detect an effect".
- Evidence: `reports/figures/C1.json#mde.largest_effect_on_grid` is 0.6 on an axis labelled "population R-squared of the predictor term". That is a very large effect, and saying so strengthens the non-detection caveat. The simulation uses `mde.alpha` 0.025 (Holm first step) and a size-adjusted critical value (`critical_value_used` 2.7595418092217963), and covers the Clark-West and out-of-sample clauses only.
- The final C1 replication ran its own power simulation before its test (`replication/final_H-rates_front_end-01/mde.json`): with a nominal one-sided 0.05 Clark-West test and no size or Holm adjustment, 80 percent power is `reached: true` at `mde_oos_criterion.population_incremental_r2` 0.3370083248464473 (`b_pct_per_sd_of_W` 0.5045426173369586). Its own null rejection rate is 0.1052, so that rule over-rejects. The two simulations agree that only very large effects are detectable and that modest ones are not; they disagree on whether anything on the grid is. The Fable C1 review asked for exactly this check ("The power curve looks flat ... someone with code access should confirm it").
- Suggest: name the grid maximum through `{{run:reports/figures/C1.json#mde.largest_effect_on_grid}}`, and change "could reliably detect an effect" to "could reliably detect any effect up to the largest simulated", with one sentence on the replication's simulation. Small point: the report quotes `power_target` 0.8 from `metrics.json`; the detection target code actually applied is `power_target_mc_adjusted` 0.8147120180916023 (also `reports/figures/C1.json#mde.power_target`).

### 12. Second sign condition for C2: stated flatly, with no uncertainty, and not reproduced like-for-like

- Report: "The second sign condition also failed (point estimate {{...sign_q_plus_qK.value}}, registered as zero or below)."
- Evidence: Newey-West standard error of that sum is `coefficients.terms.q_plus_qK.methods.newey_west.se` 1.0681326818656953; the Hodrick and January estimates of the same sum are negative (-0.2658555748369259, -2.91161657871938). The final replication on the same sample gets `sensitivity_sample_reading_B.inference.newey_west.b_sum` -0.4813558520855686, which would satisfy the lab's registered point-estimate rule (decision 3); that replication fails the clause only under its own stricter all-methods reading. The Fable review: "This clause fails on a coin flip."
- The verdict does not depend on this clause. Suggest adding the standard error by placeholder and "the sign of this sum differs across methods and implementations".
- Consistency with the executive summary: "Two independent clean-clone replications of each test agree on the fail" is true of the verdict (`verdicts_agree` true for both finals). For C2 only the final replication reproduces the counted sample; the shadow never ran it. The summary could add "for C2, on the sample the replicators themselves chose, the coefficient has the opposite sign", which the body already reports in full.

### 13. "No premium was visible to collect in the sample either"

- Evidence: `unconditional_mean_rx12` in the C1 run is 0.17513000718146646 with `nw_se` 0.2861101217990015 over 80 origins from 2003. The C2 run's sample gives 0.325199461686245 and 0.29067209756803386 over 87 origins. Both are positive point estimates whose intervals include zero and also include an economically meaningful premium.
- "Not distinguishable from zero in this sample" (the Fable review's wording) is what the number supports; "no premium was visible" is a little stronger. The sentence also sits under "Mechanisms researched but not tested", gives no sample period and no unit (the target is in percent). Suggest moving it to the hidden-bet paragraph of "Risk analysis" and rewording.

### 14. "Both reviewers read this as most of the 'distributional' variable being ordinary headline, core and energy inflation"

- Evidence: `mde.design.baseline_r2` 0.9015040340343644 is computed on `mde.baseline_r2_columns`, fifteen columns that include slope, lagged return, payrolls, unemployment, median wage growth, C, `gap_x_K` and five forward rates as well as the three inflation terms, on 87 overlapping observations. The Fable review does use the "headline, core and energy inflation" phrasing, and flags it as its reading of the MDE labels; the Opus review says "the baseline columns explain 90% of the variance" and speaks of "inflation, energy, cycle and curve controls".
- Suggest: "already spanned by the baseline columns, which include headline, core and energy inflation along with curve, labour and regime terms". Open question 5 can stay as it is.

### 15. Intervals: the Hodrick interval is for a different dependent variable and end date

- `coefficients.hodrick_1b.dependent_variable` is `r1q`, a constructed quarterly return, with `last` 2023-07-31 (`interpretations.declared.hodrick_series`). The report lists it beside Newey-West as an interval "for the coefficient" over a sample described as ending 2022-10-31. Both reviewers label it "(on r1q)". A parenthesis is enough.
- The interval placeholders themselves are right: I recomputed each bound in `reports/figures/C1.json` and `C2.json` from the estimate and standard error in `metrics.json` with the stated reference distribution, and they agree.

### 16. Claim level: only the C1 card fixes one

- Report, executive summary: "The frozen cards fixed in advance that a pass would have been a level three claim on a Treasury proxy." `hypotheses/frozen/H-rates_front_end-01.yaml#reading_fixed_in_advance` does. `hypotheses/frozen/H-fiscal_inflation-02.yaml` has no such field and names no claim level. Suggest "The frozen C1 card fixed ...; the C2 card names no level".

### 17. Governance paragraph: small precision points

- "lists no gate as passed by a human": `governance/state.json#gates_passed` is an empty list, so the state file lists no gate as passed at all, and `wave_status.0` still reads `awaiting_gate_0`. Suggest saying that plainly.
- `governance/state.json#holdout.locked` is `false`. No Python file in the repository reads or writes that field, so it looks unused, and the report rightly cites `ingested` and `accesses` instead (`holdout_access.log` is empty, consistent with zero accesses). Someone checking the report against the state file will see "locked: false" beside "sealed holdout"; a word of explanation, or a fix to the field by whoever owns the conductor, would avoid the question.
- The record of Arsh's instruction is a quotation in `governance/approval_mode.yaml`, `GOVERNANCE.md` and the header comment of `approvals/gate_2.yaml`. The report's "the governance record states" is the right strength. I could not verify the instruction against anything outside those files (this checkout has no git history).

### 18. Data section: counts and one overstated negative

- "Seven sources were cleared and loaded": ten catalog entries carry `status: cleared-gate1` (CHECKPOINT_3 and the conductor record: "10 ingestible"); seven were loaded for the frozen tests, and the SEP, NY Fed household debt data and Daily Treasury Statement were cleared for exploratory work only and not loaded. "Public-domain terms" is right for the seven. Suggest "Ten sources were cleared at Gate 1; the seven the frozen tests use were loaded".
- Status table, H2 row: "No free, licensed source ... exists". CHECKPOINT_1 says none "was found". Suggest "was found".
- "The Board curve is re-fitted and republished without an archive": correct, but the run also records that "Before 2006 the Board curve did not exist in real time; its availability there is a convention" (`interpretations.declared.curve_baseline_lag`). Both samples start before 2006. Worth adding to the "Curve" limitation, together with the direction the run gives for the stale-curve effect ("makes the incremental test easier, not harder"), which the report leaves out while giving the direction for the payroll and unemployment effect.

### 19. Minor wording

- "Code recorded 'not detectable on the grid'": the quotation marks suggest a string in the run file. The file has `mde.detectable: false` and `mde_status: computed` with null MDE values. Drop the quotation marks or quote the key.
- Loss differentials are quoted as negative numbers with no convention stated. `src/risk/diagnostics.py`: restricted squared error minus unrestricted, "positive where the registered term helps". One clause would help (included in the wording under finding 2).
- "Reviewers raised an untested conjecture that the measure is distorted in downturns": that specific conjecture is in the Opus C1 review (section 6). The Fable review's conjecture is narrower (the 2020 to 2021 composition shift). "One reviewer", or "reviewers raised composition conjectures", would be exact.
- C2 subperiod estimates are quoted without the note that they are informational for C2 (`interpretations.declared.subperiod_specification`), are fitted on low-inflation dates only, and that the first subperiod holds data from 2001 only. The report gives the equivalent note for C1.

## Placeholder audit

Every `{{run:...}}` and `{{lab:...}}` in the source was traced to its file and key and compared with the rendered value. Apart from findings 3 and 4, each points at the quantity, run and sign convention the surrounding prose describes. Specific checks:

- C1 and C2 headline values, clause values, `threshold.alpha`, sample dates and counts: match `metrics.json`. The Clark-West figures are the conservative p (larger of normal and simulated-null), as the threshold rule says.
- `loco.rows.8` (C1) is `tightening_2022_2023`; `loco.rows.7` (C1) is `easing_2019_2021`; `loco.rows.5` (C2) is `easing_zlb_2007_2015`. "Which removes every high-inflation date" is correct: the deletion is by target window, removes 11 dates from 2021-04 on, and the C2 row for the same cycle has `beta_q_x_K` 0.0.
- Holm values are taken from the C2 run, where the family is complete (`holm.provisional: false`). Correct choice.
- Replication tables: every cell matches `delta.json`; "Final, same sample" correctly uses `alternative_reading`, which `delta.json#like_for_like` names. The two sums match `replication/shadow_H-fiscal_inflation-02/metrics.json#coefficients.b_q_plus_b_qK` and `replication/final_H-fiscal_inflation-02/metrics.json#coef_sum_q_plus_qK.newey_west.b_sum`.
- Curve age: `delta.json#curve_attribution.original_curve_age_days` min 15, max 18. First-print figures: 190 compared, 171 matched, 19 documented, mismatch share 0.1 against a limit of 0.1 (decision 12: "at 10 percent or more ... fails closed", so "exactly at the fail line" is right), undocumented share 0.0.
- Risk figures: keys and values match `risk/outputs/C1.json` and `C2.json`. The C2 three largest-loss origins are the first scored origin and the next two, as stated.
- Lab state: `trial_count` 4, `holdout.ingested` false, `holdout.accesses` 0.

## Checked and supported (no change needed)

- "Fail, every clause" for both tests; "development sample only"; thresholds as listed match the frozen cards.
- The fixed wording for a C1 fail is quoted exactly from the card, and the report's limit on it (spec asked for the holdout and for 2009 to 2015 and 2021 onward) matches `SPEC.md` section 3.
- Exploratory variants: values match `reports/figures/C1x_h15.json` and `C2x_residual_core.json`; both verdicts are "fail"; trial numbers 3 and 4; the H.15 variant is in the card's `exploratory_only` list and both are named in decision 8 before any data load.
- "The negative coefficient must not be read as a finding in the other direction": consistent with both C1 reviews and the risk memo.
- Ranking list: order and the top-eight cut match `hypotheses/ranking.csv`; the two tested cards are ranks 4 and 7; scoring criteria match `templates/priority_scorer.md`.
- Rejected and withdrawn cards, the housing citation failure, "no card was rated keep", two tests frozen instead of three: match CHECKPOINT_2b and CHECKPOINT_3 and the two withdrawn card files.
- Mechanisms researched but not tested (housing, fiscal, international, credit and equities) and the losing-episode bullet: match the CHECKPOINT_1 and CHECKPOINT_2 narratives. I did not trace them back to the cards or sources.
- Deviations: first-print gate amendment (decisions 12, 16, 19), known-answer tests (decision 18), order of final replication (decision 24), C2 sample reading (decision 20), BLS contact address (CHECKPOINT_4) are reported as recorded. Platform limits match CHECKPOINT_0 to CHECKPOINT_3.
- "Backtests ... none were run" and "deflated Sharpe as not computed": `promotion_gate_spec7.deflated_sharpe` in both runs.
- Paper-trading section: the eight-origin and replication requirement is the card's level 4 condition; the holdout-regime warning is in CHECKPOINT_3.

## Limits of this review

- I could not open the parquet files, so the per-origin statements in finding 2 rest on the replication metrics and the date lists cited there, not on the counted run's own predictions. A per-origin table from code would confirm them directly.
- Director-written records (checkpoint narratives, decision log, approval files) were used as the source for process claims; I checked the report against them, not them against the events.
- I did not re-verify hashes, licences, citations or anything requiring code execution.
