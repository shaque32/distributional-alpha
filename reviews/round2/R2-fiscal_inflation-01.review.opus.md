# Card adversary review: R2-fiscal_inflation-01 (Opus half of the panel)

Reviewer: card_adversary_opus, Round 2 Wave R3, 2026-12-16.

Read:
- round2/cards/R2-fiscal_inflation-01.yaml
- reviews/round2/R2-fiscal_inflation-01.citations.md
- SPEC.md sections 1 to 3
- revised_prompt_v4.md sections 4 and 5
- round2/closed_hypotheses.yaml

The other Round 2 cards were read only to rule on overlaps. I opened no data file, power result, research note, other review or director prose. Every number is quoted from the card or its citation review.

**Verdict: revise**

**Single strongest reason.** For the first quarter-century of its registered sample, the Stage A target does not measure the channel being tested.
- The card argues that tightness reaches measured rent through new and renewing leases.
- The Philadelphia Fed source the card cites says the CPI rent index "tended to omit rent increases when units had a change of tenants or were vacant" until the end of 1977.
- The citation verifier adds that the same source says "substantial bias remained until 1985".

The registered sample starts in 1961-05, and the sign-stability clause covers subperiods 1961 to 1977 and 1978 to 1999. In those years the test checks measurement error, not the hypothesis. No target has been loaded yet, so a start date justified by measurement can still be registered now. v4 5.2 asks for "the longest history the predictor and target honestly support", and a target that leaves out the channel does not honestly support it. The card registers the 1978 start only as an exploratory run, on the grounds that "shortening the sample to pass is not a permitted lever after the fact". Before any target load, that reasoning does not apply.

**Re-parameterisation of a closed test (v4 section 4): No.**
- The predictor is a Census housing-unit vacancy rate. It has no wage-decile component (C1) and no income-weighted CPI (C2).
- The Stage A target is CPI rent.
- The Stage B target is a 3-month return on the 2-year zero over the 3-month yield. That is not the closed 12-month 2-year-over-1-year return.
- No closed estimate is cited.

**Is plausible_oos_r2 honest? Stage A is acceptable but generous; Stage B is honest but its justification misdescribes its anchor.**

Stage A (0.03) is bracketed by Kishor's implied increments, which the citation review confirms as correct arithmetic:
- 0.07 over 2018 to 2023, a pandemic-dominated window.
- -0.05 before the pandemic, where the differences are "typically not statistically significant".
- The market-rent indicator in that paper is a more direct measure than a quarterly vacancy rate.

The honest centre of that bracket is about zero, so 0.03 sits at its generous end. It is below 0.05 and labelled as a judgement, so I accept it.

Stage B (0.01) cites Gargano, Pettenuzzo and Timmermann's 0.81, 0.36 and 4.59 percent as "linear-model" figures and "the size published for single yield-curve predictors". Those are the Bayesian linear-model column. The OLS single-predictor values in the same table are 0.09, -1.72 and -0.40 percent, as the citation reviews of the rates cards record. The wording should be corrected. The value itself is small and stands.

## Attacks
1. **Is the target a genuine forecasting error?**
   - Stage A is a macro price outcome at claim level 3, and the consensus note is correct.
   - Design flaw: y(t) = pi12(m+3) - pi12(m) equals the coming 3-month log change minus the 3-month change for the same months a year earlier. The card notes that the second term is known at t, but it is not in the core baseline. The lag_target term uses different months.
   - Vacancy tightness is persistent and leads rent, so it is correlated with that omitted, known term. The omitted term enters the target with a negative sign, which biases the coefficient toward zero and wastes power.
   - Fix: add the known term to the core baseline, or redefine the target as the forward 3-month change with a one-sided seasonal rule, as the rates cards do.
   - Stage B (sign negative) is an excess return net of carry but not of roll-down, and SPEC section 2 asks for both to be netted out.
2. **Spanning.** The core baseline holds lag_target, a catch-up gap and the 12-month change in unemployment. The full baseline adds shelter, core, payrolls and slope. A housing-unit rate is unlikely to be spanned above 0.5, and in any case the gate decides. The residualisation rule is stated in advance.
3. **Stock vs flow.** The flow label is wrong but harmless. A vacancy rate is a state variable, not a flow. But the rationale for the SPEC section 2 stock rule (slow, valuation-driven, heavily revised distributional shares) does not apply to an unrevised survey rate expressed against its own trailing mean.
4. **Construct validity.**
   - The predictor has no distributional split. It measures housing-market tightness. The distributional content lies only in who pays the target: the larger rent budget share at the bottom, and the SHED homeownership rates by income, both confirmed.
   - A pass would be a level-3 shelter-pipeline result, close to the known relation between vacancy and rent. It would not be evidence that a measure of household distributional stress predicts anything.
   - The director should record it as a mechanism leg for the inflationary direction (seed 4), not as a distributional predictor.
5. **Effective sample and testability.**
   - The predictor changes once a quarter and is held constant across monthly origins. It is persistent by construction (a five-year trailing mean), so the number of independent predictor observations is much smaller than the number of origins.
   - The author expects both stages to fail the power gate. The card quotes a Round 1 three-month minimum detectable effect near 0.08 against a plausible 0.03.
   - It is not testable as a confirmatory claim. Its value is an equivalence bound.
6. **Regime dependence.**
   - The sign is predicted positive in every regime, with honest flip reasons: completions, rent controls in 1971 to 1973, measurement, and cycle proxy.
   - The rent controls (author recollection) and the measurement problem both sit in the first subperiod. This is a further reason to start after the measurement problem ends.
7. **Look-ahead, vintage and timing table.**
   - The HVS is used as published and not revised (Census FAQ, confirmed).
   - The timing table is honest: the predictor is published later than the CPI, and the claim is a lease-turnover lead.
   - Risk: the store applies a fixed 45-day lag to all history. Historical HVS release dates before the online era are not documented on the pages opened. If early releases came out later than 45 days after quarter end, the as-of rule looks ahead. Code should verify this, or use a longer lag for early decades.
   - Survey redesigns or re-weighting (for example to new decennial census controls) could shift the level of the series. A trailing-mean deviation turns any such step into a spurious tightness swing lasting five years. Code should test for breaks without using the target.
   - The catch-up-gap baseline term uses all-items CPI. Before January 1983 that index included mortgage interest under the asset-price approach (the BLS page the card cites, confirmed). This distorts the baseline fit in 1979 to 1982.
8. **Licensing and feasibility.** Census HVS, BLS CPI and the Board's GSW curve are all public and in the store. No issue.
9. **Competing explanations.**
   - Rental tightness may proxy the labour cycle. The core unemployment term partly handles this.
   - Rent controls.
   - Measurement.
   - For Stage B, the card says the pipeline is public doctrine, citing the Fed Chair's November 2022 speech. That makes a market error unlikely in the recent sample, as the card admits.
10. **Re-parameterisation.** No. See the ruling above.
11. **plausible_oos_r2.** See the ruling above. Correct the Stage B anchor wording.

## Overlaps
- **Against R2-fiscal_inflation-04 (same Stage A target):** keep R2-fiscal_inflation-01. Card 04's distinctive mechanism claim is contradicted by its own cited source, and both forces in its predictor work against its registered sign. Card 01 has a documented mechanism (the natural vacancy rate) and a clear lead structure. The author of card 04 agrees that both should not be frozen.
- **Stage B against the rates cards:** the 3-month horizon and 3-month financing leg differ from the rates cards' 1-month design. The director should harmonise them, as the card itself flags.

## Required before any freeze
1. Register a measurement-justified Stage A start now: 1985 or later, per the source's "until 1985", or at the latest 1978. Report the earlier years as a non-test subsample.
2. Remove the known base-year term from the target, or put it in the core baseline.
3. Correct the Stage B justification so the OLS and Bayesian columns are not confused.
4. Have code verify historical HVS release timing and check for level breaks, without using the target.
5. Classify the card in the Gate 1 record as a non-distributional mechanism leg.
