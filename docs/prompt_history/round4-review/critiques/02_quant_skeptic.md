# Critique 02: Backtesting skeptic and multiple-testing statistician

## Verdict
Round 3 earns its headline, though for partly different reasons than the report gives. The null on R3-state-01 is real. The best evidence for it is the realised confidence bound the run auditor computed (an upper bound of roughly 0.0001 to 0.0002 incremental R-squared, `audit/round3_run_audit.md` finding 5), not the simulated MDE. The power gate itself has a labelling bug, a pass-favourable design revision that was presented as balanced, and assumptions that leave out the features that sank the test (fat tails and a time-varying effect). The trial accounting will not carry over to stock tests: a Holm family "across every test ever registered" cannot be defined while it keeps growing, and the ledger stores counts, not statistics. The proposed AI direction is sound as a thesis. Its claim that a forward stock test "may build power in 6-12 months" is false for return premia by roughly an order of magnitude, and Round 4 must check that by simulation before it spends anything.

## What Round 3 got right
- The power gate ran on predictors only and was committed before any outcome was loaded (commit `ff41851` precedes `1459105`). The test was run once and code refuses a second run (`run.py`).
- It simulated the full conjunctive threshold. Its size under the null is 0.000 in 1,000 draws.
- R3-state-02 was not redesigned after its narrow miss, and an independent audit reproduced every statistic.

## Top flaws or risks

**1. "Power at plausible 0.975" is the power at the MDE, not at the plausible effect.** In `round3/power/R3-state-01/stage_a_v2.json`, `at_plausible` carries the note "plausible OOS R-squared above what the scanned grid produced". The scan in `power_gate` stops at the first grid point that passes (0.005, median OOS R-squared 0.0047). The plausible value of 0.010 is never reached, so the code reports the MDE point as "plausible". The error runs in the conservative direction, but the report, the gate record and the sensitivity file all repeat the wrong label. The reported MDE is also only an upper bound, because power is 0.687 at 0.0025.
> Fix: "The power gate scans effect sizes until the median simulated OOS R-squared reaches the plausible value, then bisects. MDE and plausible-effect power come from separate searches. Any record whose `at_plausible` carries a note is invalid and blocks the gate."

**2. Design v2 favoured passing on net, but was disclosed as balanced.** SPEC_R3 4.4 says the director adopted winsorising (which helps passing) and heteroskedastic errors (which hurt it). On the raw predictor, the card adversary measured heteroskedasticity cutting power at 0.005 from 0.98 to 0.58. Once the COVID window was excluded, the same assumption cost almost nothing: 0.975 registered against 0.953 fully heteroskedastic (`sensitivity.json`). Because the gate is outcome-blind, size is unharmed. The problem is that the stated offset was illusory. The adversary's own illustrative power runs also appear nowhere in `power_log.tsv`, even though spec v4 5.1 caps and logs design versions.
> Fix: "Any power computation on a real predictor, by any agent, is a logged design version that counts toward the five-version cap. A design change disclosed as offsetting must show the gate power with and without each component, measured in the final design."

**3. The sensitivity checks left out what actually drove the result.** The simulation assumes Gaussian shocks, a constant coefficient, and baselines that are pure noise. The realised failure came from one decade: the 2002-2011 coefficient is -0.035, while the other two subperiods are +0.002 and +0.0015. In other words, the coefficient varied over time and 2008-09 had heavy tails, and neither was simulated. It was also post-run, at 300 draws (audit finding 6).
> Fix: "Before the gate: sensitivity at 1,000 draws for (a) Student-t shocks with 4 degrees of freedom, (b) a coefficient that switches sign in one registered subperiod, (c) baselines with real persistence. Report the worst case. A design is 'well powered' only if it passes in the worst case."

**4. The equivalence claim needs a realised bound as its primary evidence.** `equivalence_bound_incremental_population_r2` holds the simulated MDE, not a tested bound. Power describes a design; a confidence bound describes the data.
> Fix: "Every fail reports a one-sided 95% upper confidence bound on the registered-sign coefficient, using the most conservative standard error, mapped to incremental R-squared. The simulated MDE is reported beside it, labelled 'design MDE'. 'Well-powered null' requires the realised bound to sit below the plausible effect."

**5. The Holm family is ill-defined, and its alpha is not the constraint that binds.** Spec v4 5.5 runs Holm "across every confirmatory test the lab has ever registered", so the critical value for a past test changes every time a new test is added. A Round 3 pass at alpha/5 would fail retroactively once the family reaches 8. Meanwhile the z > 3 clause, with a one-sided p of 0.00135, is stricter than Clark-West at alpha/m for any m below 37 (critical values 2.33 at 5, 2.58 at 10, 3.00 at 37). Power and data are the scarce resources, not alpha.
> Fix: "Replace the open-ended Holm family with a lab-lifetime family-wise error budget of 0.05, spent by weighted Bonferroni. Each confirmatory test is assigned its alpha at registration, recorded in the ledger, and never changed. Unspent alpha cannot be moved to a test after its outcome is seen. Keep z > 3.0 as a fixed per-test bar."

**6. The ledger counts trials but stores no statistics.** The deflated Sharpe ratio (Bailey and López de Prado, 2014) needs both the number of trials and the variance of their Sharpe ratios. `trial_ledger.csv` has neither a test statistic nor a Sharpe column.
> Fix: "Each ledger row records the primary statistic, its p-value, alpha assigned, the Sharpe ratio if a return series exists, and every specification choice (exposure measure, mapping, sort, weighting, universe filter, horizon, risk model)."

## On the proposed AI / cross-sectional direction

**Agree:** use the pre-2024 automation analog to calibrate the design only, never as evidence about AI. Freeze the design and test it forward. Keep stock hypotheses to one small family.

**Disagree on forward power for returns.** The t-statistic of a long-short return grows as the annualised Sharpe ratio times the square root of years. With 80% power at t > 3 (the lab's bar), the long-short needs an annual Sharpe of 3.84 over one year, 2.72 over two and 2.22 over three. Even at a 0.025 one-sided bar, the figures are 2.8, 1.98 and 1.62. A Sharpe of 0.5 would take about 31 years at 0.025, or 59 years at t > 3. Adding more stocks does not rescue this. Exposure is assigned by industry, so stocks share industry and style shocks: the effective cross-section is the number of distinct industry exposure values, and the noise is the factor noise, not idiosyncratic noise. The published post-ChatGPT exposure result already exists (Eisfeldt, Schubert and Zhang, "Generative AI and Firm Values", NBER w31222). Post-publication decay should also shrink any plausible Sharpe: McLean and Pontiff (2016, Journal of Finance) report anomaly returns about 58% lower after publication.

**Change:**
- (a) The scoping step must be a power simulation with a factor structure (market, industry and style shocks, industry-clustered exposure). It returns the forward months needed at a plausible Sharpe anchored to published post-publication decay, not to author judgement.
- (b) Pre-commit a stop rule: if more than 36 forward months are needed, the return test is labelled untestable within the project horizon.
- (c) Shift forward power to outcomes with idiosyncratic noise and many independent units, such as firm margins, earnings revisions or metro employment by exposure. Make it explicit that these are not trades.
- (d) Forward tests use one registered evaluation date, or a pre-registered alpha-spending boundary. Monthly peeking is otherwise a forking path.
- (e) Any analog run on 1990-2023 returns counts as a trial and is author-known. The models have seen those returns.

## Must-have clauses for the Round 4 prompt
- "The lab's lifetime family-wise error budget is 0.05, allocated by weighted Bonferroni at registration and recorded in the ledger. Round 4 may register at most three confirmatory tests, and at most one per channel. Every confirmatory test keeps z > 3.0 under the most conservative standard error."
- "Each specification choice (exposure measure, occupation-to-industry weights, sort breakpoints, weighting, universe filters, holding period, risk model) is fixed in the card before any return is loaded. Any alternative run on returns is a counted exploratory trial with its statistic logged."
- "Cross-sectional inference clusters by industry and by time (two-way, or Driscoll-Kraay over industry portfolios). The card states the effective number of independent exposure units, and power is simulated with that clustering."
- "The deflated Sharpe ratio uses the ledger's full trial count and the variance of logged trial Sharpe ratios. Report it beside every backtest Sharpe."
- "A forward test registers its start date, its single evaluation date or alpha-spending boundary, and its minimum detectable Sharpe before the first forward observation. No interim look changes the decision rule."
- "Power gate: report power at the plausible effect and the MDE from separate searches. Include worst-case sensitivity (fat tails, a time-varying coefficient, persistent baselines) at 1,000 draws before the gate. Log every power run on a real predictor as a design version."
- "Every fail reports the realised one-sided 95% upper confidence bound in effect units. 'Well-powered null' requires that bound to sit below the plausible effect."
