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

## Round 2

- Reviewer model: claude-fable-5-2. Date: 2026-12-16. Brief: `templates/report_factcheck.md` v1, second round, after the report was revised and re-linted.
- Read this round: the revised source `reports/report_1.md` and its rendered copy, now at `reports/rendered/report_1.md` (the round-one path `reports/report_1.rendered.md` no longer exists); `risk/H-rates_front_end-01.md` and `risk/H-fiscal_inflation-02.md` (both revised since round one); `risk/outputs/C1.json` and `C2.json`; `src/risk/diagnostics.py` (state columns and the concentration block); `experiments/C1/runs/20261216T033935Z/metrics.json` (whole file) and the keys of `experiments/C2/runs/20261216T034055Z/metrics.json` behind every new or changed placeholder; the `mde` blocks of `reports/figures/*.json` and all of `C1x_h15.json`; `replication/final_H-rates_front_end-01/metrics.json`, `delta.json`, `mde.json` and the 2021 to 2022 rows of `forecasts.csv`; `replication/shadow_H-rates_front_end-01/metrics.json` and `delta.json`; `replication/final_H-fiscal_inflation-02/delta.json`, `judgment_calls.json` and the `preconditions`, `primary`, `sensitivity_sample_reading_B` and `real_time` blocks of `metrics.json`; `replication/shadow_H-fiscal_inflation-02/judgment_calls.json` and the headline keys of its `delta.json`; `research/decisions/wave4.md` (whole file, including the new decision 25); `governance/state.json`; `SPEC.md` (every line that mentions trials); the shadow-delta and conjecture sections of both C1 results reviews and the sample section of the Opus C2 results review; targeted searches of the frozen cards, `data/catalog.yaml`, `CHECKPOINT_3` and `approvals/gate_2.yaml`; a repository-wide search for the `locked` field.
- Not read: parquet files (no tool); `risk/outputs/C1x_h15.json` and `C2x_residual_core.json` (the report does not cite them); claims the revision left unchanged and that round one already checked.
- Same conventions as round one: numbers are quoted from code-written files with key paths, "my inference" marks anything that is not code output, and suggested wording uses placeholders or no numbers at all.

### Round 2 verdict

**Not release-ready as it stands.** One blocking finding (R2.1), wording only: five sentences in "Risk analysis" and "Open questions" describe the two risk memos as they were before their revision, and the memos on disk now say the opposite. No number, placeholder or result is affected. Once those sentences are corrected and the report is linted and rendered again, I have no blocking finding left and would call the report release-ready from the fact-check side; Gate 4 itself remains Arsh's decision.

The headline is unchanged and still supported: both frozen tests fail every clause, the result is a non-detection, no backtest was run, the holdout is unopened, and the counter stands at four. All three round-one blocking findings and all sixteen non-blocking findings were acted on. Every new or changed placeholder resolves to the quantity the prose describes; the two imprecisions I found (R2.3, R2.4) are non-blocking, and R2.4 comes from wording I suggested in round one.

Findings R2.2 to R2.8 are non-blocking. R2.2 is the one I would fix before Gate 4, because Arsh is asked to confirm the ruling it concerns.

### Blocking

#### R2.1 [BLOCKING] The report describes the risk memos as they were before they were revised

- The memos were revised after round one. `risk/H-fiscal_inflation-02.md` now opens with "Revision: R1 and R2 were regenerated with three more state columns ... The energy statements and trap 3 below are revised", and says "Energy inflation is now measured and is third in absolute size". `risk/H-rates_front_end-01.md` now says "The open question flagged in section 2 is resolved from F1 and F2", marks the attribution "Resolved (was 'unverified')", and its closing reading says the origins that carry the loss "are C = 1 dates where the registered term is switched off. The loss there is the cost of estimating the augmented model ... not the result of a wage-compression position."
- Report sentences that the memos on disk now contradict:
  1. "Risk analysis", opening paragraph: "The diagnostics were regenerated after the risk memos were written; where the two differ, this section follows the current code output and says so." The memos have been brought into line with the regenerated output; the figures the report quotes no longer differ from either memo.
  2. C1 paragraph: "The memo's conditional reading, a duration bet that lost in the 2022 tightening, is therefore not supported." The revised memo withdraws that reading itself, for the same reason.
  3. C2 paragraph: "the memo says energy was not measured." It now says the opposite. A reader who opens the memo will find the report misquoting it.
  4. "Limits": "Per-date tables were not available to the analyst. The memo left open whether C1's 2022 losses fall on dates where the signal is switched off". The revised memo resolves the question, and it used the final replication's per-date files (`forecasts.csv`, `panel.csv`); only the counted run's `predictions.parquet` was not opened.
  5. Open question 8: "and the stale risk memos". They are no longer stale.
- Sentences 1 to 4 are wording I suggested in round one or wording built on it; the memo revision overtook them. I cannot tell from this checkout (no git history) whether the memos were revised before or after the report; either way the present-tense statements are false against the files a reader will open.
- I checked the revised memos against their sources where the report leans on them: every figure the two memos quote from `risk/outputs/C1.json` and `C2.json` matches those files, and the rows of `replication/final_H-rates_front_end-01/forecasts.csv` for 2022-01-31, 2022-04-29 and 2022-07-29 do show `C` 1.0 and `WC` -0.0, as the C1 memo says. So the report's substantive claim (the signal was off on those dates) is now supported by a per-date table from the final replication as well as by the counts cited in round one.
- Suggested wording (no numbers needed):

  > Opening paragraph: "The diagnostics were regenerated after the risk memos were first written, and both memos were then revised against the regenerated output and the final replication records. This section follows the revised memos and the current code output."
  >
  > C1 paragraph: "The first version of the memo read this, conditionally, as a duration bet that lost in the 2022 tightening; the revised memo withdraws that reading for the same reason."
  >
  > C2 paragraph: "The energy correlation was added to the diagnostics after the first version of the risk memo, which said energy was not measured; the revised memo reports it as a secondary loading. It is a single pairwise figure with no standard error, [rest unchanged]."
  >
  > Limits: "Per-date tables from the counted run were not available to the analyst. The first version of the memo left open whether C1's 2022 losses fall on dates where the signal is switched off; the revised memo resolves it from the replication records, including the final replication's per-date forecasts, which show that they do. A per-date table from the counted run would confirm it directly."
  >
  > Open question 8: delete "and the stale risk memos".

### Non-blocking

#### R2.2 Trial-count ruling: the report does not say that decision 25 also departs from the director's own decision 7

- Report, "Uncounted replication diagnostics": the ruling is set against `SPEC.md` section 7 only.
- `research/decisions/wave4.md`, decision 7, made before any data load: "Unrounded is a counted sensitivity trial, not the confirmatory rule." Decision 25 rules the replicators' runs uncounted and does not mention decision 7. Runs under the unrounded rule on file: both C1 replicators (`replication/final_H-rates_front_end-01/metrics.json#sensitivity_not_primary.core_cpi_unrounded_threshold_rule`; shadow `sensitivity_to_judgment_calls.core_cpi_unrounded_threshold`), where it changes nothing (`n_dates_where_C_differs_under_unrounded_rule` 0), and both C2 replications as their primary rule (final judgment call `K_rounding`; shadow judgment call 9), where on the longer sample it does matter.
- The replicators themselves treated alternatives as trials: the shadow C2 record says its two switches "were left unused because the card counts alternatives as trials" (judgment call 29), and the frozen C2 card says "each alternative mapping is a counted trial".
- The report's list of what was run is accurate. I checked each item: burn-in lengths (final 4 and 12 quarters; shadow 2, 4 and 12), earnings-vintage rules, the unrounded rule, Newey-West lags (final 8; shadow 8 and 12), and the shadow's forward-factor and timing variants (`cp_forward_spreads_only`, `cp_estimated_on_all_decision_dates_since_1990`, `target_exact_calendar_12m`, `same_day_release_counts_as_published`). Decision 25 names only two of these groups as examples; its ruling is general.
- Whether the ruling stands is for Arsh, as the report says. The report should give him the conflicting record. Suggested addition after "is one for Arsh to confirm":

  > "The ruling also departs from the director's own earlier decision seven in the same file, made before any data was loaded, which called the unrounded regime rule a counted sensitivity trial. Both C1 replicators ran that rule, where it reclassifies {{run:replication/final_H-rates_front_end-01/metrics.json#n_dates_where_C_differs_under_unrounded_rule}} dates, and both C2 replications used it on the longer sample, where it changes the regime on the mid-1990s dates."

#### R2.3 C1 loss concentration: the three dates are the largest by absolute size and the figure nets their signs

- Report, C1 risk paragraph: "three decision dates in 2022 account for {{...largest_3_sum}} of a total loss differential of {{...total_loss_differential}} ... so that loss is not the signal's own bet."
- `src/risk/diagnostics.py` ranks by `loss_diff.abs()` and reports the plain sum of the top three, so `largest_3_sum` is a net figure and the file does not show that each of the three is a loss. The revised C1 memo makes the same point ("holds for the net ... not origin by origin"). In the final replication's own forecasts, the 2022-07-29 row has a smaller error with the term than without (`forecasts.csv`: `error_augmented` 0.3189212824787422 against `error_baseline` 0.7190577223073173); that is a different run from the one behind `risk/outputs/C1.json`, so it shows only that a gain on one of the three is possible.
- The report's sentence is true as a net statement and its conclusion is unaffected. Suggested wording: "the three decision dates with the largest loss differentials by absolute size, all in 2022, net to {{run:risk/outputs/C1.json#concentration.largest_3_sum}} against a total of {{run:risk/outputs/C1.json#concentration.total_loss_differential}}". The same clause fits the C2 paragraph ("the first three scored dates").

#### R2.4 C2 deletion row: the denominator includes decision dates with no realized target (my round-one wording)

- Report, "Mechanism two": "Deleting the zero-lower-bound cycle ({{...loco.rows.5.n_dropped}} of {{...design.n_decision_dates}} decision dates) flips the full-sample coefficient".
- `design.n_decision_dates` is 91; `design.n_realizable_targets` is 87, and the report gives 87 as the number of realized dates two bullets later. The four extra dates have no realized target and cannot enter the full-sample regression (my inference from the two keys; the Opus C2 review reads the 91 the same way). The deletion is by target window, and the cycle ends in 2015, so every dropped date is a realized one (my inference from the row's `start` and `end`).
- Suggest `{{run:experiments/C2/runs/20261216T034055Z/metrics.json#design.n_realizable_targets}}` as the denominator and "realized decision dates" in the prose.

#### R2.5 The embargo explanation of the extra forecast holds, and the replication records support it directly

- Report: "Both replications score one more forecast than the counted run, which the reviews trace to the embargo rule."
- Verified. Both C1 results reviews do say so (Opus section 9c; Fable shadow-delta table, marked "Inferred, not documented"). The replication records now settle it: shadow judgment calls J19 and J20 and final J11 admit a training date when its target is realized on or before the forecast date and start forecasting at the first date with ten non-overlapping low-inflation training dates, while the counted run requires `target_end(s) + embargo_days < t` with `embargo_days` 7 (`design.embargo_rule`). The first-origin dates differ by one quarter (`delta.json#metrics.first_oos_origin`: 2013-04-30 against 2013-01-31; final `headline.first_oos_origin` the same), and the training count at the first origin is 37 in both (`mde.design.train_sizes[0]`; shadow `n_train_at_first_oos_origin`). The C2 like-for-like run shows the same one-quarter shift (`alternative_reading.first_oos_origin`).
- `delta.json` still does not attribute the difference, so this remains a reading of the records, not a code attribution. Optional stronger wording: "which follows from the training rule: both replicators use a training date once its target is realized, and the counted run also waits out its embargo."

#### R2.6 Power paragraph: the two simulations state effect size on different scales

- Report: "at a population R-squared for the signal of {{...largest_effect_on_grid}} ... reaches the target only at an incremental population R-squared of {{...population_incremental_r2}}. The two simulations disagree on the level".
- The lab's grid axis is the population R-squared of the predictor term, not net of the baseline (`mde.labels.mde_population_r2`; `reports/figures/C1.json#mde.grid_axis`); the run defines a separate incremental measure that scales it by one minus `mde.design.baseline_r2` (`mde.labels.mde_incremental_population_r2`). The replication reports an incremental measure. The report uses the right word for each, but a reader will compare the two numbers directly.
- Suggest one clause: "the two figures are stated on different scales (the lab's is not net of the baseline)". On a common scale the gap between the lab's grid maximum and the replication's detectable effect would be narrower than the two numbers suggest (my inference from the label formula; not code output, so do not copy it). The conclusion that the simulations disagree on power is still right: the rules differ in level and size adjustment (`mde.alpha` 0.025 and `critical_value_used` against `alpha_one_sided` 0.05 with `null_rejection_rates.oos_criterion` 0.1052).

#### R2.7 "Wrong-signed in every version" is true of the full-sample coefficient only

- Report, "Mechanism one" ("The coefficient's sign holds in every version on file") and the "C1 burn-in" limitation ("the coefficient is wrong-signed in every version").
- Verified for the full-sample coefficient: negative in the counted run, the H.15 variant, both replications, every sensitivity in `sensitivity_not_primary` (final) and `sensitivity_to_judgment_calls` (shadow), and every deletion row in all three C1 records. The shadow says so itself (J08: "b_hat is negative in all of them"). "The shadow found the same pattern" is also verified (`std_min_obs_4`: `oos_r2` 0.02489355314120767, `b_hat` -0.25325659632716374; the same with a two-quarter burn-in).
- The non-overlapping January estimate is positive in every one of those records as well (counted `nonoverlap_january.estimate` 0.09490360873006626; final `b_hat_january` 0.24245618332271482; shadow 0.24475485140610242; H.15 figure 0.022497152796569855), and the earliest subperiod is positive in all three C1 implementations. The report says this for the counted run in the paragraph above. Suggest "full-sample coefficient" in both sentences so the two statements do not read as a contradiction.

#### R2.8 C2 early-sample weaknesses: one clause is the writer's inference, and one documented weakness is missing

- Report: "before 2004 the expenditure shares cover complete income reporters only, which touches far more of the longer sample".
- The record says "Quintile columns for 1984-2003 cover complete income reporters" (final `preconditions[0].caveats`; shadow judgment call 3). "Touches far more of the longer sample" is not in any file; it is a fair inference, and the same tables also feed the first years of the counted sample, which starts in 2001. No change needed if the clause is kept as is; "which also touches the first years of the counted sample" would be more exact.
- "An earlier reviewer concern ... is not borne out: the final replication's record uses only tables with documented release dates" is verified (final judgment call `ce_publication_dates`; `preconditions[0].first_documented_publication` 1993-11-08 and `n_decision_dates_with_documented_table` 116; shadow judgment call 5 says the same).
- The same records give a further documented weakness the report could list: survey years 1994 and 1995 have no documented release, so the 1993 shares stay in force until the release of 1998-10-09 (shadow judgment call 5; final: "makes the shares stale for some 1990s origins").
- The other two items are verified: assumed median-earnings release dates on nine decision dates (`earn_pub_basis.conservative_lag` 9; shadow judgment call 8), and the regime-rule ambiguity (shadow judgment call 9: three of the four mid-1990s dates would switch under the one-decimal rule).

### The five points the writer took from round one without an independent check

| Point | Result | Evidence |
|---|---|---|
| Embargo explains the extra replication forecast | Holds | See R2.5: both results reviews, and the training rules in shadow J19 and J20 and final J11 against `design.embargo_rule`. |
| Shadow C2 p-values use the normal reference | Holds | Shadow judgment call 20: "one-sided p from the standard normal". Final judgment calls `clark_west` ("normal one-sided p") and `p_value_reference_distribution`. The same is true for C1 (shadow J22, final J13), which supports "on the normal reference" in the burn-in limitation. "Would, if anything, be larger" holds by construction, since the counted rule takes the larger of the two p-values. |
| SPEC trial wording | Holds | `SPEC.md` section 7: "Every specification run counts as a trial and is logged." Section 4.5: "only src.run increments the trial counter". The report's citation of section 7 is right. |
| No code reads `holdout.locked` | Holds | The only occurrence of the field in any code, config or data file is `governance/state.json` itself. `src/conductor/cli.py` and `src/ingestion/guard.py` read `holdout.ingested` only. The one reader now is the report renderer, through the new `{{lab:holdout.locked}}` placeholder. |
| One-reviewer attribution of the composition conjecture | Holds | The downturn conjecture (low-wage job losses raise the first decile among those still employed) is in the Opus C1 results review, section 6, marked "Conjecture, not tested". The Fable C1 review's conjecture is the narrower 2020 to 2021 composition shift. |

### Status of round-one findings

- 1 (energy sentence): resolved in substance; the new C2 wording and its five placeholders match `risk/outputs/C2.json`. The sentence about the memo is now out of date (R2.1).
- 2 (C1 2022 attribution): resolved. The paragraph follows the suggested wording and adds the regime-flag match with the shadow (`delta.json#features.C.max_abs_diff` 0.0), which is correct. Residuals: R2.1 and R2.3.
- 3 (sample size on the wrong quantity): resolved. Residual: R2.4.
- 4 (uncontrolled slope): resolved; column, missing standard error, the IVX estimate and the replication standard error are all stated and match.
- 5 (uncounted specifications): resolved by disclosure and by decision 25, which the report reports accurately and flags for Arsh in three places. Residual: R2.2.
- 6 (regime rule and Clark-West reference on the 1994 columns): resolved; both caveats are in the report and every placeholder matches.
- 7 (reason for preferring the 2001 sample): resolved; the documented reasons replace the reviewer premise. See R2.8.
- 8 (C1 burn-in): resolved; new limitation bullet, values match `sensitivity_not_primary.standardization_min_obs_4`, and the H.15 sentence now carries the coefficient (`reports/figures/C1x_h15.json#terms.W_1mC.methods.newey_west.estimate` -0.2597331413938113).
- 9 (regime flip untested out of sample): resolved in the executive summary, the evidence bullet and the limitation; the rank-deficiency count matches (47 of 47), and the report correctly says the counted run does not report the equivalent count (no such key in its `metrics.json`).
- 10 (shadow attribution): resolved; each difference is now labelled as code-attributed, director-attributed, inferred or not compared.
- 11 (power paragraph): resolved; grid maximum, applied target and the replication's simulation are all stated and match `reports/figures/C1.json`, `C2.json` and `mde.json`. Residual: R2.6.
- 12 (second sign condition): resolved; standard error, the Hodrick estimate and the same-sample replication figure match.
- 13 (premium): resolved; moved to the hidden-bet paragraph with sample, unit and standard error.
- 14 (baseline columns): resolved.
- 15 (Hodrick interval): resolved by the parenthesis.
- 16 (claim level): resolved.
- 17 (governance precision): resolved; both state-file sentences match `governance/state.json`.
- 18 (data section): resolved; ten `status: cleared-gate1` entries confirmed again in `data/catalog.yaml`, and the curve limitation now carries both points from the run record.
- 19 (minor wording): resolved, all four points.

### New or changed claims checked and supported

- Executive summary: "The regime exception could not be tested out of sample"; the power figures (`power_target` 0.8, applied target 0.8147120180916023, `max_power_on_grid` 0.419 and 0.0945, `largest_effect_on_grid` 0.6 in both figure files); the replication's simulation (`null_rejection_rates.oos_criterion` 0.1052, `mde_oos_criterion.population_incremental_r2` 0.3370083248464473, `reached` true); "the C2 card names no level"; "on the longer sample the replicators themselves chose, the squeeze coefficient has the opposite sign" (`headline.b.same_sign` false).
- C2 table: all nine replication cells re-checked against the two `delta.json` files, including the like-for-like column.
- C1 risk paragraph: six high-inflation test dates and the last low-inflation date (`n_oos_c1` 6; `subperiods_c0.2016-2022.last` 2021-04-30; shadow J10 names the six origins); the two low-inflation-only figures (-0.03479370077215438 and -0.0360734227484385); "The memo reads this as a long front-end, inflation-conditioned, contrarian lean" still matches the revised memo, which adds its own qualification that the report's next sentence covers.
- C2 risk paragraph: "The memo calls this a lossy recession-state loading, not a distributional signal" still matches the revised memo.
- Hidden-bet paragraph: `unconditional_mean_rx12.mean` 0.17513000718146646, `nw_se` 0.2861101217990015, 80 origins from 2003.
- "Replicator sensitivities not counted as trials ... The ruling came after the fact-check raised the point": decision 25 cites the fact-check finding.
- Rendered copy: every new placeholder I traced shows the value in its source file at the rendered precision, and the source and rendered texts are otherwise identical.

### Limits of this round

- No git history in this checkout, so I cannot order the memo revision and the report revision in time (R2.1 does not depend on the order).
- The parquet files remain unreadable to me. Per-date statements about the counted run still rest on the risk outputs and the replication records; the per-date rows I did read are the final replication's.
- I did not run the linter or the renderer; I compared the source with the rendered copy by reading both.
- Director-written records were again used as the source for process claims.
