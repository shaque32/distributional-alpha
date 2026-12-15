# Code and leakage audit: wave4_engine

Template: code_auditor v1. Auditor inputs: `audit/diff_wave4_engine.patch`, `audit/test_wave4_engine.log`. Run directories: none (no runs yet).

## Verdict: fail

Two blocking findings (1 and 2). Both are cheap to clear. Every statistic I could check against its published definition is implemented correctly (table below); the fail is for one selection rule that is anti-conservative and one evidence gap in the test log.

## Scope and limits

- Read: the diff (4 new files: `src/evaluation/inference.py`, `src/models/walkforward.py`, `tests/test_engine_inference.py`, `tests/test_engine_walkforward.py`) and the test log. I confirmed the on-disk `inference.py` (677 lines) and `walkforward.py` (294 lines) match the diff by line count and by spot-checking 35 key lines. Line numbers below are on-disk file lines.
- Not read (outside the brief): `SPEC.md`, `src/asof.py`, `governance/`, the pre-existing tests. So I did not verify what `assert_embargo` enforces, the spec's date convention, or the content of the known-answer tests.
- Nothing was executed (no shell). All statistical checks are by reading the code and deriving by hand. Published definitions are from my own knowledge of the papers; no paper text was consulted (no network, restricted read scope).

## Findings

### Blocking

1. **`most_conservative` selects on t-statistics that have different reference distributions.** `src/evaluation/inference.py:254-266` (selection at line 265). The docstring claim "the most conservative inference ... is the one with the smallest t-statistic" is false when the methods differ in reference distribution. `nonoverlap_ols` uses Student t with n-k degrees of freedom (lines 250-251); Hodrick 1B and Newey-West are referred to the normal; IVX yields a chi-square Wald p-value and a deliberately conservative directional p-value that cannot be expressed as a t at all. With few non-overlapping origins (the diff's own example rule is 10, `walkforward.py:98`) a non-overlapping t that is larger than the Hodrick t can still have the larger p-value, so the function returns the less conservative method. Illustration from standard tables, not computed: one-sided 5 percent critical value is 1.645 for the normal and 1.860 for t with 8 degrees of freedom, so any pair with Hodrick t in (1.645, t_nonoverlap) and t_nonoverlap below 1.860 is called significant by the "most conservative" rule although the non-overlapping test does not reject. Anti-conservative. Fix: take `{method: one-sided p-value}` and return the largest p (NaN counts as 1), with each p computed from that method's own reference distribution; let IVX enter through `p_sign_positive`/`p_sign_negative`.

2. **The test log does not identify the two skipped tests, so "statistics match known-answer tests" cannot be attested.** `audit/test_wave4_engine.log:1-2` (68 passed, 2 skipped, quiet mode, no skip reasons). The diff adds 37 tests with no skip markers, so the skips are in pre-existing tests. They sit at positions 62 and 70 of 70, which under default collection order places them after the `test_engine_*` files, where known-answer or leakage test files would sort. I cannot tell from the evidence whether the protected known-answer tests ran, were skipped, or exercise this engine at all. The only evidence that the statistics are right is the builder's own new tests. Clear by attaching a `-v -rs` log; if any known-answer or leakage test is skipped, that needs to be resolved before a run uses this engine.

### Non-blocking

3. **Embargo strictness depends on day-of-month.** `src/models/walkforward.py:168` and `:180` (also `:75`, `:89`, `:275`). `realized_end = index + DateOffset(months=h) + embargo_days`, strict `<`. `DateOffset(months=...)` does not roll to month end, so with month-end decision dates a training origin exactly h periods back is admitted whenever the shifted date falls short of the later month end (for example 30 April plus one month is 30 May, before 31 May; 28 February plus twelve months is 28 February, before 29 February in a leap year). The stated rule (`s + horizon + embargo < t`) and the MDE simulation (`inference.py:543`) exclude that origin. For a 12-month horizon this is one origin every four years and the admitted target ends on the test date itself, not after it; for 1, 3 or 6 month horizons on month-end dates it is frequent. The builder's own tests sidestep it by re-indexing to quarter-start dates (`tests/test_engine_walkforward.py:46`). I could not read `src/asof.py` or the spec calendar convention. Becomes blocking if decision dates are month-end and any horizon is not a multiple of 12 months. Fix: compute realization in origin periods or with a month-end-aware offset, and add a month-end test.

4. **Holdout guard is weaker than its comment says.** `src/models/walkforward.py:34`, `:51-55`: if `governance/holdout.lock` is missing the code silently falls back to a hard-coded date; that is not fail-closed (raise instead). `:66-69`: `allow_holdout=True` only checks that `approvals/gate_3.yaml` exists, with no content or provenance check. No holdout data is touched by this diff and there are no runs.

5. **MDE simulation: mechanics match the walk-forward; the data-generating process is stylized, and every simplification understates the MDE.** `src/evaluation/inference.py:508-584`, `:629-677`. Verified by reading: strict embargo (`:543`), expanding-window OLS for both nested models, overlapping h-period errors (`:524-527`), Clark-West with Bartlett lags `ceil(1.5 h)`, one-sided normal p, optional OOS R-squared > 0 (`:561-584`, identical to `clark_west`/`oos_r2`). Differences from the real design:
   - (a) `n_origins` and `first_test` are typed in by hand; there is no helper deriving them from the real dates and first-origin rule.
   - (b) Baseline regressors are independent of the predictor and of the target with zero true coefficients (`:532-539`). Real baselines correlated with the predictor reduce power.
   - (c) Power is at the unadjusted `alpha` (default 0.05). If the confirmatory family is Holm-adjusted, the MDE must be run at the Holm threshold.
   - (d) `size` is reported (`:648`) but not enforced or used to size-adjust; if size exceeds alpha the power is inflated.
   - (e) Gaussian homoskedastic shocks; `innov_corr` defaults to 0 (no Stambaugh structure).
   - (f) The MDE is the first simulated crossing of the power target with no Monte Carlo standard error, a small downward selection bias at 1000 simulations.
   - (g) Naming: `min_detectable_oos_r2_by_simulation` returns `mde_population_r2` (population R-squared of the predictor term), not an OOS R-squared. A report must not label it "minimum detectable OOS R-squared"; `median_oos_r2_at_mde` is the OOS quantity.

6. **MDE equivalence test is narrow.** `tests/test_engine_inference.py:259-290`: 2 replications, one effect size, no embargo, no mask, `innov_corr = 0`, and it compares forecasts only, not `_detect` against `clark_west`/`oos_r2`.

7. **IVX exposes a p-value the builder documents as too liberal.** `src/evaluation/inference.py:400` (`p_one_sided_positive`, normal tail of the IVX t). The docstring (`:349-353`) says to use `p_sign_positive`/`p_sign_negative`. Remove or rename the liberal one so it cannot reach a report. Also `:396-397`: `wald = A**2 / Q` is computed before the `Q > 0` check.

8. **IVX parameter choice.** `src/evaluation/inference.py:318-324`. `c_z = -1`, `beta = 0.95` agrees with my recollection of Kostakis, Magdalinos and Stamatogiannis (2015) (C_z = -I, beta = 0.95 in their simulations and applications), and the estimator matches the structure of their long-horizon procedure. Not checked against the paper text in this audit, so the builder's "to be checked before any citation" note stays open. Documented deviation: AR(1) for the predictor is fitted with an intercept (`:368`), which is benign.

9. **Loose Monte Carlo tolerances.** `tests/test_engine_inference.py:192-193`: IVX Wald size accepted anywhere in [0.02, 0.08] at 600 replications. `:165`: Stambaugh correction passes with up to 30 percent of the OLS bias remaining. `:100`: Hodrick ratio band 0.88 to 1.12. These catch a wrong formula but not a moderate size distortion.

10. **Hodrick 1B default null with baseline controls.** `src/evaluation/inference.py:173-174`. `null_resid="demean"` imposes that nothing in X predicts. If baseline regressors do predict, the score is not a martingale difference and the standard error is not valid for the incremental predictor. State which option the confirmatory tests use. The estimator also requires the target to be an exact sum of one-period outcomes at the origin frequency.

11. **`nonoverlap_ols` does not check non-overlap.** `src/evaluation/inference.py:208-251`. Horizon is not an argument; selection is one origin per calendar year by month (`:226-231`). Targets longer than 12 months, or origins on varying days within the month, overlap without warning. `month=None` defaults to the first usable origin's month (`:224-225`); the month should be registered, not chosen after the fact.

12. **Clark-West small-sample behaviour.** `src/evaluation/inference.py:102-126`, `:64-85`. No small-sample correction and no guard on lags relative to the number of scored forecasts; Bartlett variance is biased down when lags are large relative to P. In `walk_forward`, scored forecasts with gaps (NaN targets, leave-one-cycle-out deletions) are treated as adjacent (`walkforward.py:222-231`).

13. **Walk-forward robustness.** `src/models/walkforward.py:186`: the first-origin rule sees rows with a realized target even if their features are incomplete and they are dropped from the fit. `:211-212`: rank-deficient fits are accepted (rank is recorded, never checked). `:292`: `_full_sample_betas` ignores `feature_fn` and will fail or misreport if predictors are built by it. `:201`: the `feature_fn` leakage check only catches a changed index; it cannot detect a closure that reads future rows.

14. **Labels.** `oos_r2` (`inference.py:91-99`) is the Campbell-Thompson formula, but in `walk_forward` the benchmark is the restricted model, which is the historical mean only when `baseline=[]`. Leave-one-cycle-out default `drop="origin"` (`walkforward.py:273`) leaves training targets whose windows run into the deleted cycle.

15. **Stambaugh scope.** `src/evaluation/inference.py:272-312`. Single predictor, no controls, no standard error; phi is estimated from uncorrected AR(1) residuals (`:300-307`).

## Statistics against published definitions

| Statistic | Location | Result |
|---|---|---|
| Newey-West Bartlett | `inference.py:57-58`, `:64-85` | Correct. Weights 1 - l/(L+1), S = G0 + sum w_l (G_l + G_l'), sandwich. No small-sample factor (documented). |
| Clark-West | `inference.py:115`, `:118-121` | Correct. adj = e0^2 - (e1^2 - (f0 - f1)^2), HAC variance of the mean, one-sided normal. |
| Campbell-Thompson OOS R-squared | `inference.py:91-99` | Correct formula; see finding 14 on the benchmark. |
| Hodrick (1992) 1B | `inference.py:142-192` | Correct. Rolled-back regressor sums times one-period null residual, no autocovariance terms, sandwich with X'X of the regression origins. Edge terms kept with partial sums instead of dropped (documented, asymptotically equivalent). Index arithmetic at `:179-184` checked. |
| Stambaugh | `inference.py:272-312` | Correct for h = 1: -phi (1 + 3 rho)/n, corrected slope b - bias. The h > 1 extension is the builder's own; I checked that it implies the Marriott-Pope/Kendall bias of the lag-j sample autocorrelation, so it is internally consistent to first order. rho correction is the Amihud-Hurvich second-order form (`:308`). |
| IVX | `inference.py:327-404` | Matches KMS: instrument recursion and timing (`:377-382`, no look-ahead), demeaned Y and X with undemeaned Z, one-sided Bartlett Omega_eu using u_t e_{t-l} and two-sided Omega_uu (`:374-376`), bandwidth floor(n^(1/3)), M with the FM correction on the squared mean of the aggregated instrument (`:394`), long-horizon aggregation, chi-square(1). |
| Holm | `inference.py:410-430` | Correct. Multipliers m..1 on sorted p, running maximum, cap at 1, input order restored; rejection equals the step-down rule. NaN p-values raise, so a failed test cannot silently shrink the family. |
| MDE simulation | `inference.py:436-677` | Walk-forward mechanics reproduced; see findings 5 and 6. |

## Template checklist

- As-of correctness: no feature construction in this diff; `walk_forward` trusts its input columns to be point-in-time. `feature_fn` receives only embargoed training rows and a test row without the target (`walkforward.py:199-201`). IVX instrument and Hodrick rolled-back sums use only information dated at or before the origin.
- Train/test embargo: strict inequality and `assert_embargo` called at every step (`walkforward.py:180-184`); see finding 3.
- Vintage handling: not present in this diff; not applicable to these modules.
- Holdout dates untouched: guard present (`walkforward.py:63-77`), tests use synthetic pre-holdout data; see finding 4.
- Trial counter: no reference to any trial counter in the diff.
- Statistics match known-answer tests: not attestable from the log; finding 2.
- No hard-coded results: none found. Hard-coded constants are the IVX parameters, the MDE grid and the fallback holdout date.
- No weakened tests: the diff only adds two new test files; no existing test, template, governance, approvals, conductor or gates file is touched.
- No secrets: none.
