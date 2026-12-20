# Critique 02 — Quant researcher / backtesting skeptic

## Verdict
The prompt names the right test (forecast the market error, not the macro outcome) but sets no gates. Sections 5 and 7 ask for "account for" and "meaningful" where they should name specific tests and thresholds. A 12-agent setup that generates 60+ hypotheses, run on quarterly or annual distributional data with very few independent observations, will produce false discoveries unless every trial is registered and counted before any data is touched.

## Top flaws

**1. Inference is left vague (§5: "Account for overlapping forecast horizons, autocorrelation, multiple testing, and parameter uncertainty").** The agent will default to OLS t-stats with a Newey-West afterthought. Replace with:
> "For h-period-ahead targets sampled more often than h, report Hodrick (1992) 1B standard errors and Newey-West with lag ≥ 1.5h, plus a non-overlapping-sample regression. Where they disagree, report the most conservative result."

**2. Persistent predictors are ignored.** Wealth shares and debt-service ratios are close to unit-root series. Stambaugh bias inflates in-sample t-stats. Add:
> "For any predictor with AR(1) ρ > 0.9, report the Stambaugh bias-corrected coefficient and IVX (Kostakis-Magdalinos-Stamatogiannis) inference. Do not use a plain OLS t-stat as evidence."

**3. The promotion gate has no criteria (§7 Phase IV: "Advance only hypotheses that show meaningful incremental predictive power").** "Meaningful" has no definition. Replace with:
> "Promotion requires all of: (a) out-of-sample R² > 0 against the nested conventional baseline, with Clark-West p < 0.05 one-sided (use Diebold-Mariano only for non-nested comparisons); (b) the sign is stable in each pre-defined sub-period; (c) the result survives the multiple-testing adjustment in §5b."

**4. There is no trial accounting (Phase I: "at least five testable hypotheses" × 12 agents).** That is more than 60 hypotheses, plus many specification choices behind each one. Add §5b:
> "Keep `hypotheses/registry.csv`, appended before any target data is loaded. Each row holds: ID, timestamp, git hash, predictor, target, horizon, sign, baseline, test, and promotion threshold. Every specification run counts as a trial. Control the family with Romano-Wolf or Hansen SPA (White's Reality Check at minimum) and require t > 3.0 (Harvey-Liu-Zhu). Report backtests with the deflated Sharpe ratio (Bailey-López de Prado) using the total trial count."

**5. The holdout is optional (§5: "Where possible, reserve a genuinely untouched final evaluation period").** "Where possible" means it will not happen. Replace with:
> "Before Phase III, fix and commit a holdout window per asset class (e.g. 2022-01 onward). The holdout may be evaluated once per hypothesis, only after its specification is frozen in the registry. Any second look counts as a new trial and must be logged."

**6. The target conflates error with premium (§5: `market_error = realized_future_rate - market_implied_future_rate`).** Futures-implied rates include a time-varying term or risk premium. Distributional variables that "predict" this error may only proxy for known premium predictors. Add:
> "The conventional baseline must include the term spread, credit spread, Cochrane-Piazzesi and Ludvigson-Ng factors (where reconstructible point-in-time), and survey forecast errors (SPF/Blue Chip). Report results both for raw futures-implied errors and for survey-based expectation errors."

**7. The model class is too large for the sample (§5: "Regularized regression; Regime-dependent models; Tree-based machine learning where justified").** With roughly 140 quarterly observations (the DFA starts in 1989), and fewer when a regime split is applied, tree models and regime switching will overfit almost surely. Replace with:
> "Univariate and at most three-variable linear models only, unless N_eff > 200. Regime models need the regime defined ex ante from a variable fixed in the registry."

**8. The opportunity scoring is subjective (§6: 0–10 scores on ten criteria).** "Evidence of market mispricing" and "Historical predictive evidence" should be test statistics, not scores. Replace with:
> "Evidence fields report the registry test results (OOS R², CW p-value, adjusted p-value, deflated SR, N_eff). Subjective 0–10 scores are allowed only for research-priority ranking, never for viability."

## Missing items I would insist on
- **Effective sample size and power first.** For each hypothesis, report N_eff = T/h (non-overlapping), the number of distinct rate or credit cycles, and the minimum detectable OOS R² at 80% power. If the claim cannot be tested with the data, call it untestable rather than "promising". A 12-month horizon on post-1989 quarterly data gives about 35 independent observations and roughly 4 tightening cycles.
- **Vintage discipline.** The prompt mentions ALFRED but never requires vintages to be used. Require first-release vintages for every revised series and use publication dates, not reference dates. For example, DFA and Z.1 data appear about 10–11 weeks after quarter end. Fail the build if a feature timestamp is later than its decision date.
- **Ordering conflict (§9: "Do not stop after producing a plan... Launch... immediately").** This invites data snooping before registration. Insert: "No agent may load target (market-error) data until its hypotheses are registered and committed." Literature review and predictor exploration are allowed before that point.
- **Replication standard (Phase VI).** The replicator works from the frozen registry spec and the raw data only, and reports the coefficient, standard error and OOS R² deltas.
- **Unverified premise (§1: "reportedly exploited...").** Stevenson's account comes from his own memoir and has not been independently audited. Treat it as a hypothesis source, not as evidence that the edge existed.
