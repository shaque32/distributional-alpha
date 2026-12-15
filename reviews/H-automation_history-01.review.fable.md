# Adversarial review: H-automation_history-01 (version 1)

- Reviewer: card adversary, model fable (claude-fable-5-2)
- Date: 2026-12-15
- Read: hypotheses/H-automation_history-01.yaml, reviews/H-automation_history-01.citations.md, SPEC.md sections 1 to 3. Nothing else.
- Independence: the card's author is the same model as this reviewer. Treat agreement between us as weak evidence.
- Items marked "recollection" are my memory of the historical record. I ran no code and loaded no data. They are leads for the code to confirm, not findings.

## Attacks

### 1. Is the target a market forecasting error net of premia and carry?
Partly. The target is a cash Treasury excess return (2-year over 1-year, par constant-maturity yields), which has the form spec section 2 asks for, and the card separates the unconditional mean from the conditional coefficient. But it is a proxy: no futures, no OIS, no survey-error target (SPF excluded, SEP from 2012 only and not a market view). The card says level 3 and I agree it cannot be more. Most of the sample (before the late 1980s) has no tradable front-end contract at all, so a pass is a statement about Treasury term premia and expectations jointly.

### 2. Does the baseline already contain the signal?
This is the main defect, and it runs in an unusual direction: the baseline is too weak in exactly the place the predictor sits.
- N is nominal average hourly earnings growth of production and nonsupervisory employees. The card's own risk list puts that group at about four-fifths of private employees, and before 2006 it was the only monthly wage number in the Employment Situation release. It is an aggregate release. Spec section 2 puts lagged aggregate releases in the baseline. The card's baseline has payrolls, unemployment and CPI but no wage term, so Model A can pass simply because aggregate wage growth is missing from the baseline. That would not be a distributional increment.
- Model B removes the CPI terms from the baseline so that R times the regime indicator has something to explain. A test against a baseline with CPI deleted is not a test against the spec baseline.
- N and P are deviations from trailing 60-month means. That makes them close relatives of the inflation-trend and cycle variables known to forecast bond excess returns. The baseline has no trend-inflation term, so a coefficient on N may be that known effect measured with wages.
- Macro factors (Ludvigson-Ng type) and survey forecasts are absent. The card states the survey gap; it does not state the macro-factor gap.
- The baseline changes with the sample (SEP term from 2012, the H-rates_front_end-04 horse race from 2010). The primary baseline must be the one available on the whole sample; the others are secondary.

### 3. Stock vs flow
No misuse. Both predictors are 12-month growth rates. The 60-month detrending makes them slow, which matters for inference (the card asks for Stambaugh and IVX) but not for the stock rule.

### 4. Construct validity of the distributional split
Weak. There is no split: one group covering most workers, no comparison group before 2006, and P is an aggregate price index. The card concedes this in competing explanation 1 and in open risks. Two further problems:
- Composition bias is not just noise. Average hourly earnings jump when low-paid jobs are lost and fall back when they return. Recollection: in spring 2020 measured growth spiked, and twelve months later the base effect made N look like sharp nominal weakness at the moment the inflation episode began. So the measure can report "weak nominal pay" at a time when pay was not weak.
- CPI-W before the mid-1980s priced home ownership partly through mortgage interest costs (recollection: the change to rental equivalence came in 1985 for CPI-W). If so, P before that date moves with interest rates by construction, and P is both the regime switch and a relative of the target.

### 5. Effective sample and testability
- n_eff 47 is the count of non-overlapping years on the full sample. A walk-forward test needs a burn-in, so the out-of-sample count is well below 47 and the stated minimum detectable R-squared of 0.13 understates the hurdle. An increment of that size over a slope and forward-spread baseline at the front end would be very large.
- Model B's high-P coefficient rests on two large episodes (card's own statement), both known to the author.
- The falsification rule is laxer than the prediction. The card predicts bHigh at or below zero, but condition (2) fails the card only if bHigh is positive AND larger than bLow. A positive bHigh below bLow contradicts the prediction and passes.
- Conditions (2) to (4) put no out-of-sample or incremental requirement on Model B. Only Model A faces Clark-West. Model B can "pass" on in-sample signs alone.
- Sign stability across four subperiods means sign tests on roughly 8 to 17 annual observations each, with few P-above-zero months in the middle two. That condition will fail or pass by noise.
- A prediction of "zero or negative" can only be contradicted by a clearly positive estimate; it needs a stated one-sided test, not a point-estimate sign.

### 6. Regime dependence and unpredicted flips
- The regime switch is inflation relative to its own five-year average, not relative to any policy objective. After several years of high inflation the trailing mean rises and P can be at or below zero while inflation is still high (late in the 1979 to 1981 episode, and 2023 onward, by recollection). The reaction-function argument in the mechanism is about the level of inflation; the rule is about its acceleration. These are different rules and the card does not argue for the one it chose.
- 1994 is presented as outside the rule. Recollection: nominal earnings growth was then below its trailing mean, which makes N positive, so Model A predicts positive excess returns for a year in which they were sharply negative. That is a wrong-signed observation inside the rule, not an exemption.
- Mid-2008 and 2011 are conceded as wrong-signed for Model B. With 1994, three of the roughly eight cycles carry a known miss before any test.
- The large positive excess returns of the 1980s disinflation coincide with N positive and P negative (recollection). The card's "low-P" coefficient may be estimated mostly from that era, which is a disinflation and premium story, not a story about strain on lower-paid workers.

### 7. Look-ahead and vintage
- First-print archive depth is unverified (card: recollection, mid-1990s). Before that the data are final-vintage with a lag rule. For twelve-month earnings growth the revision risk is modest; it should still be measured on the period where both vintages exist.
- Series start dates (earnings 1964, 2-year yield June 1976) are recollections in the card.
- The 60-month window and the zero threshold were chosen by an author who knows every episode. The card says so. Only the registered-date forward test is clean.
- "Development data 1976-06 to 2023-12" does not say whether 2023-12 is the last forecast origin or the last target date. With a 12-month target that is a one-year difference at the holdout boundary. It must be stated as an origin date.
- The regime statement for today rests on research/regime/FACTS.yaml, which I may not read. Spec section 1 names that same description as an assumption until verified from primary sources. The card draws no directional forecast from it, so the consequence is small.

### 8. Licensing and feasibility
BLS and H.15 inputs are free federal data; catalog approval is pending. Feasible. The futures path is paid and not obtained, which caps the claim at level 3.

### 9. Competing explanations
The card's list is honest. Missing from it: (a) the trend-inflation and cycle literature on bond risk premia, as in attack 2; (b) the disinflation-era premium, as in attack 6; (c) mechanical mortgage-rate content in CPI-W before the mid-1980s, as in attack 4.

## Citations
The citation review passes all nine items but checked quotes through a summarizing reader, not raw page text, and some fetches came from a stored copy. Two points matter here. Items 5 and 6 are rows of numbers, the kind of text a summarizing reader is least reliable on; they need the byte-level code check. Item 8 is "partially": the letter argues lower yields only by implication and the fund return in the evidence text is not on the cited page. The hand arithmetic in items 5 and 6 is internally consistent with the quoted rows, but item 6 uses the last trading day of 2022, not a 12-month horizon from the start date, and code must recompute it. None of the nine items bears on predictive power; they document two episodes.

## Registered test I would accept for freezing
Not Model A: without an aggregate wage term in the baseline it cannot separate lower-paid workers from wages in general, and no such term exists before 2006. I would accept one test, Model B restated as an increment, frozen as the regime-assignment rule inside the H-rates_front_end-04 family and not as a separate confirmatory hypothesis:

- Predictor: R(t) times 1[P(t) at or below 0] and R(t) times 1[P(t) above 0], with R = N + P exactly as defined in the card (12-month changes, trailing 60-month means, zero threshold). No alternative windows or thresholds; each alternative is a counted trial.
- Target: rx12 = 2*y2(t) - y1(t+12m) - y1(t), H.15 constant-maturity yields, month-end origins from the first origin the data allow through 2022-12, so that no target uses a yield dated after 2023-12. The 6-month target is dropped or counted as a separate exploratory trial.
- Horizon: 12 months.
- Sign: bLow above zero, bHigh at or below zero.
- Baseline: lagged target; 2-year minus 3-month slope and the recursive forward-spread factor; first-print payroll growth, unemployment rate, 12-month headline and core CPI (CPI terms kept, not removed); N and P entered linearly; the trailing 60-month mean of CPI inflation; the intercept for P above zero. The SEP gap and the H-rates_front_end-04 horse race are reported as secondary on their shorter samples.
- Test: expanding-window walk-forward with the first estimation window fixed in writing before any target data are loaded; out-of-sample R-squared against the nested baseline; one-sided Clark-West; the more conservative of December-origin non-overlapping and Hodrick-corrected monthly estimates; IVX inference for the coefficients.
- Threshold: all of the following. Out-of-sample R-squared above zero with Clark-West p below 0.05 after the family's multiple-testing correction. A one-sided IVX test of bLow minus bHigh above zero at 0.05, with point estimates bLow above zero and bHigh at or below zero. Out-of-sample R-squared stays above zero when each policy cycle is left out in turn, 1978 to 1982 and 2021 to 2023 included, with the 1994, mid-2008 and 2011 origins kept in. The same result on origins from 1986 onward, after the CPI-W shelter change. The four-subperiod sign condition is dropped in favour of the leave-one-cycle-out condition.
- Label on a pass: level 3, Treasury proxy, wage and price regime rule; not a household-income-group result.

## Verdict
Single strongest reason: the predictor is the headline wage series for most workers, set against a baseline that contains no wage term (Model A) or has its CPI terms removed (Model B), so a pass could not be read as distributional information beyond the baseline; and the Model B fail condition is weaker than the Model B prediction.

verdict: revise
