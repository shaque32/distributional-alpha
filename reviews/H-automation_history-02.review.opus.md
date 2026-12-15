# Card adversary review: H-automation_history-02 (version 1)

- Template: card_adversary v1. Reviewer model: opus (claude-opus-5-5). Date: 2026-12-15.
- Inputs read: hypotheses/H-automation_history-02.yaml, reviews/H-automation_history-02.citations.md, SPEC.md sections 1 to 3.
- Disclosure: this review was written in the same session as reviews of H-housing-02, H-rates_front_end-01 and H-rates_front_end-03, so those cards were read too. H-rates_front_end-03 imports this card's gradient test as a classification override, and that matters here. H-automation_history-01, where N is defined, was not read; the definition restated in this card is used.
- Citation caveat: the citation review checked quotes through a summarizing fetch, not raw text. Several pages were served from a stored copy, and the reviewer says its independence from the author's fetches is not guaranteed.
  - The Treasury CSV rows are numeric data relayed by a reader model. Code must pull the files before any figure is used.
  - I redid the card's 2013 hand arithmetic from the quoted rows, and it is consistent with the card's figures. That does not replace a computation by code.
  - "Mainly a duration loss" for the SEC-filed fund is the author's inference, not something the filing states.

## Attacks

### 1. Is the target a market forecasting error net of premia and carry?
- The card is level 3 and makes no directional market-error claim. Its job is to classify other cards' results.
- rx12(m) is a holding-period excess return net of carry and roll-down in form, and unconditional means are reported as premium. That part is fine.
- The tested object is the profile g(m), and the measurement error lands on that object:
  - Par yields stand in for zero-coupon yields.
  - The 4-year and 9-year points are interpolated.
  - The par-yield approximation error grows with maturity and with the level of yields. It is largest in the late 1970s and 1980s, which dominate return variance in a sample starting in 1976.
  - N is nominal and moves with the yield level, so the error is correlated with both the predictor and the dimension being tested.
- The Board zero-coupon curve gives exact 1- to 10-year zero yields without interpolation. It should be primary if it is cleared.

### 2. Does the baseline already contain the signal?
- N is minus nominal wage growth of production and nonsupervisory employees. From recollection, that group is about four-fifths of private payroll employment, so N is close to aggregate wage growth.
- The baseline has payrolls, unemployment and CPI but no aggregate wage growth. If it did, N would have little left to add.
- The baseline includes "the 10-year ACM term premium level at the decision date, if its revision behaviour is cleared". ACM is a full-sample model output. H-rates_front_end-03 itself rules that ACM series may never be predictors. It must be removed, not made conditional.
- "Lagged 12-month excess return of the 10-year" must be the trailing return from t minus 12 months to t, which is fully realized at t. The card does not say so.
- Spec section 2 items are missing: SEP versus the market path, survey forecasts, credit spreads, and a Ludvigson-Ng factor.

### 3. Stock vs flow misuse
- None. N is a flow.

### 4. Construct validity of the distributional split and of the gradient
- **N is not distributional.** "Production and nonsupervisory" covers most of the private workforce, so split_unit "other" hides an aggregate series. N is also nominal, so it tracks inflation.
- **The gradient does not identify the channel.** g(m) = b(m)/(m-1) is the predicted shortfall of the (m-1)-year yield one year ahead relative to its forward.
  - With no premium (expectations hypothesis), suppose x predicts a short-rate deviation confined to the second year. Then b(m) is flat across maturities and g(m) falls like 1/(m-1).
  - If instead x predicts a persistent deviation of the whole path, g(m) is flat and b(m) rises with maturity.
  - So the shape of g measures the persistence of the predicted short-rate deviation, not whether it is policy path or premium.
- Two consequences follow:
  - A persistent policy-path signal would fail the policy-path test and be relabelled "duration or premium exposure". Examples are a long easing cycle or the r-star channel (iii) of spec section 2. The card's own competing explanation 3 says this, but the falsification rule ignores it.
  - A premium that is concentrated at the front end would pass as "policy path". An example is the countercyclical front-end premium that H-rates_front_end-03 cites.
- The classification fails in both directions.
- transmission_channel is labelled term_premium even though the card tests both channels. This is minor.

### 5. Effective sample size and testability
- The single-maturity n_eff of 47 is plausible. The test that matters, g(2) minus g(5), has no power calculation, and the card says it is probably poorly powered.
- The maturities are highly correlated, and a joint covariance is required (the card notes this).
- Because of low power, "not distinguishable" is the likely outcome. The rule then demotes by default, so the test carries little information.
- The falsification text needs fixing:
  - "g(5) or g(10) at least as large as g(2) with the difference not distinguishable from zero" is redundant. If g(5) is at least g(2), the one-sided test cannot reject anyway.
  - The rule tests only g(2) minus g(5). No test is stated for g(2) minus g(10).
  - "Void if b(2) is not distinguishable from zero" has no test level.
- The lower-bound alternative (peak at m = 3) is a second declared shape and a further trial, as the card says.
- Competing explanation 1 says that out-of-sample R-squared falls mechanically with maturity under a flat yield response. That is not generally true: with flat g, both b(m) and return volatility scale roughly with (m-1). Using g rather than R-squared is still right, but the R-squared ordering clause in the falsification rule inherits the confusion.

### 6. Regime dependence and unpredicted sign flips
- The 1976 to 1985 inflation and disinflation years dominate return variance at every maturity. In those years nominal wage growth and yields both followed inflation, so N would "predict" long-bond returns through the inflation channel. That is neither distributional nor policy path.
- No subperiod stability rule is registered.
- Balance-sheet policy years (2009 to 2014, 2020 to 2022) move term premia directly. The card names this as a reversal case but cannot test it separately.

### 7. Look-ahead and vintage problems
- CES average hourly earnings are revised twice monthly and benchmarked yearly. The baseline asks for "first-print values" from 1976, and N is labelled reconstructed. ALFRED is excluded, and the card does not show that first prints back to the 1970s can be recovered from BLS archives. If final-vintage values fill the gap, the predictor contains look-ahead.
- The ACM term premium in the baseline is a full-sample estimate (section 2).
- The trailing 60-month mean needs data from about 1971, which the card does not list.
- Employment Situation release delays (funding lapses) require actual release dates, not the 15-day rule.
- The motivating 2013 episode is known to the author model (the card says so).

### 8. Data licensing and feasibility
- H.15 and BLS are in the usable set, but the catalog is pending.
- The Board zero curve is not cleared. ACM is a candidate whose revision behaviour is undocumented.
- H-rates_front_end-01 records that raw capture by code was blocked for federalreserve.gov and bls.gov in Wave 0, so the data pipeline has not been shown to work.

### 9. Competing explanations
The card's four are sound. Add three:
- (a) Inflation channel: N is nominal. Long yields carry inflation expectations and an inflation risk premium.
- (b) Par versus zero measurement error correlated with the yield level (section 1).
- (c) Treasury supply and balance-sheet policy moving long-end premia in step with the cycle.

## Verdict
**revise.**

Strongest reason: the gradient g(m) measures the persistence of the predicted short-rate deviation, not the transmission channel. Under the expectations hypothesis, a persistent policy-path signal gives a flat g(m), and the falsification rule would relabel it as duration or premium exposure; the card's own competing explanation 3 says this. A front-loaded premium would pass as policy path. H-rates_front_end-03 applies this test as an override "whatever B shows", so the flaw spreads to the classification of card 01.

## Registered test I would accept for freezing
**Not as a confirmatory hypothesis.** The card makes no directional market-error claim, and its predictor N is aggregate wage growth, not a distributional split.

I would accept freezing a curve-hedged diagnostic as part of the registration of the card it classifies. It answers the spec section 8 "hidden duration bet" question and does not claim to identify the channel.
- Predictor: the registered predictor of the classified card. For H-rates_front_end-01 that is W(t)*(1 - C(t)) under its frozen definition. N is not used.
- Target: h(t) = rx12(2)(t) - beta(t)*rx12(10)(t), where:
  - rx12(m) = m*y_m(t) - (m-1)*y_(m-1)(t+12m) - y_1(t), on Board zero-coupon yields at 1, 2, 9 and 10 years;
  - the H.15 par yields with interpolation are allowed only as a labelled fallback, chosen before any target data are loaded;
  - beta(t) is the OLS slope of rx12(2) on rx12(10), estimated on non-overlapping returns fully realized by t, with an expanding window.
- Horizon: 12 months, on the classified card's decision dates.
- Sign: the classified card's sign (b > 0 for card 01).
- Baseline: the classified card's baseline, plus the trailing realized 12-month 10-year excess return up to t. No ACM series.
- Test: expanding walk-forward from the classified card's start, out-of-sample R-squared against the nested baseline, one-sided Clark-West with HAC for overlap. Coefficient inference is the most conservative of Hodrick, Newey-West (at least 6 quarters) and non-overlapping estimates.
- Threshold:
  - A pass of the classified card stands as a front-end result only if the hedged OOS R-squared is above zero, Clark-West p is below 0.05, and the hedged coefficient has the predicted sign. Otherwise the result is reported as duration exposure (level 3).
  - The diagnostic can only demote, never promote. It has the same low power as card 01, so it will demote often, which is acceptable for a demotion-only rule.
  - g(m) may be reported descriptively with the persistence caveat, but never as a classification rule.

## Required before resubmission
- Remove ACM from the baseline.
- Either replace N with a genuinely distributional flow or state plainly that N is aggregate wage growth.
- Rewrite the falsification rule as explicit one-sided tests for g(2) minus g(5) and g(2) minus g(10), with a stated level for the b(2) gate.
- Register a subperiod stability rule.
- Document where AHE first prints for 1976 onward will come from, or shorten the sample.
