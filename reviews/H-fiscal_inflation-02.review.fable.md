# Adversarial review: H-fiscal_inflation-02 (version 1)

- Reviewer: card adversary, model fable (claude-fable-5-2)
- Date: 2026-12-15
- Read: hypotheses/H-fiscal_inflation-02.yaml, reviews/H-fiscal_inflation-02.citations.md, SPEC.md sections 1 to 3. Nothing else.
- Independence: the card's author is the same model as this reviewer. Treat agreement between us as weak evidence.
- Items marked "recollection" are my memory of the historical record. I ran no code and loaded no data. They are leads for the code to confirm, not findings.

## Attacks

### 1. Is the target a market forecasting error net of premia and carry?
In form, yes: a 2-year over 1-year Treasury excess return from the fitted zero-coupon curve, with the unconditional mean reported apart from the conditional coefficient. In substance it is a proxy for futures the lab does not have, and the card holds itself to level 3. The channel check (later change in core CPI) and the SEP error are useful additions. Two cautions: the SEP is the Committee's view, not a market or survey expectation in the sense of spec section 2; and energy-driven predictability of bond returns is a natural candidate for a commodity-cycle premium, so even a clean pass on the mechanism test is premium until shown otherwise.

### 2. Does the baseline already contain the signal?
- The baseline holds lagged core CPI and the 12-month change in the CPI energy index. Headline minus core is, to a close approximation, a fixed combination of energy and food inflation relative to core. So the unweighted gap is nearly spanned by the baseline before it is added, and step (1) of the falsification rule ("against the baseline without the gap and its regime interaction") does not say whether the energy term stays. If it stays, step (1) is in effect a test of the regime interaction and of food prices. If it goes, the baseline is missing a headline aggregate release. The rule must say which.
- Oil and gasoline prices are market prices known daily. The spec baseline is the information the market has; the squeeze is built from data the market sees before BLS publishes it.
- No survey forecasts and no macro factors. The card does not state these gaps.

### 3. Stock vs flow
No misuse in the predictor: price changes are flows, and budget shares enter as lagged weights, which is a conditioning use. Note for attack 4 that the weights are the only distributional input and they are the stock-like part.

### 4. Construct validity of the distributional split
This is the decisive attack.
- q(t) is the sum over item groups of a weight difference (lowest quintile minus highest quintile budget share) times national item-group inflation. The weight differences move very slowly. Every bit of time variation in q comes from national CPI item indexes, which are aggregate releases that spec section 2 places in the baseline. q carries no distributional information that changes through time. It is a fixed linear combination of aggregate CPI components.
- It follows that the "distributional increment" in step (4) is a test of a coefficient restriction on aggregate data, not of distributional information. An unrestricted combination of the same item-group inflation rates would do at least as well in sample. The card says the weighting changes the variable "mainly through rent", so step (4) is close to asking whether rent inflation adds to headline minus core. Rent is the largest and stickiest part of core and a lagged housing-cycle series (the card's competing explanation 5). A pass on step (4) would be a shelter-inflation result described in distributional language.
- The card's own open risk 6 adds that prices are national averages, so differences in prices paid within an item group are ignored.
- The official quintile price series is annual with a lag of over a year, so it cannot be the predictor; the card uses it for validation only, but states no validation threshold.

### 5. Effective sample and testability
- The card is candid: with honest weights the distributional test has about 15 non-overlapping observations and a minimum detectable out-of-sample R-squared near 0.38, "close to untestable". I would drop "close to".
- The long-sample count of 61 is for the mechanism test, which the card says is not the distributional claim. So the testable part is not distributional and the distributional part is not testable.
- The mechanism test has about six squeeze episodes (card's count). Under the 3.0 percent rule K is an era marker: recollection, core CPI inflation was above 3 percent for most of the late 1960s through the mid-1990s and again from 2021. Then g1, the K = 0 coefficient, is estimated from squeezes between the mid-1990s and 2020, roughly 2000, 2005 to 2008 and 2011. A walk-forward estimate of g1 cannot begin until some of those have occurred, which leaves perhaps two episodes out of sample.
- "Zero or negative" for K = 1 is contradicted only by a positive estimate. Rule (2) fails the card on any positive point estimate of g1 + g2, however small; that is strict but arbitrary. A one-sided test would be better in both directions.

### 6. Regime dependence and unpredicted flips
- The author states that the 1970s, 2007 to 2008 and 2011 recollections "shaped the regime rule". The rule is fitted to the episodes that will test it.
- Episodes the card does not discuss, by recollection, for the code to check. 2005 to 2006: an energy squeeze with core CPI below 3 percent, so K = 0 and a positive excess return is predicted, while the Fed tightened steadily and front-end excess returns were negative. 1990: an oil spike with core CPI well above 3 percent, so K = 1 and zero or negative is predicted, while policy eased into recession and excess returns were positive. If these hold, each regime contains a wrong-signed episode among very few.
- The K = 0 episodes that do fit (2000 to 2001, 2007 to 2008) are followed by recessions with obvious other causes. Energy price spikes preceding recessions is an old finding and is not a statement about lower-income budgets.
- Two regime rules (core CPI above 3.0, core PCE above 2.5) classify the present differently, and the card declines to state a current sign until one is frozen. That is the right call, but until it is settled the card does not meet the spec section 1 requirement to state its regime.

### 7. Look-ahead and vintage
- Quintile weights exist from December 2005 and are lagged two years, so before about 2008 the weights post-date the forecast. The card says so. Because the weights barely move the look-ahead is small, which is the same fact as attack 4.
- Recollection: before 1983 the CPI-U priced home ownership through house prices and mortgage interest costs. If so, core CPI before 1983 contains interest rates, and both K and the level of core inflation in the baseline are mechanically related to the yields in the target for the part of the sample where K = 1 is most common.
- history_start 1962-01 and the zero-coupon curve were not verified; the curve page was not fetched. The fitted curve is thinly supported at short maturities in the early decades.
- Not-seasonally-adjusted CPI indexes are not revised, so reconstructed vintages are acceptable. Item-group definitions change over six decades and the mapping from the quintile weight categories to CPI item indexes is not specified; the number of groups is a forking path.
- The regime facts come from research/regime/FACTS.yaml, which I may not read; spec section 1 treats them as assumptions until verified.

### 8. Licensing and feasibility
BLS and Federal Reserve data, free; terms not yet confirmed by data_licensing. Feasible. Futures are paid and not obtained.

### 9. Competing explanations
The card's five are the right ones and the first is, in my view, correct: nothing distributional. Add the oil-and-recession link and the pre-1983 mortgage-rate content of core CPI.

## Citations
All seven items pass, checked through a summarizing reader that limits verbatim text and is not a byte-level match. Items 1 to 4 are data facts. Item 6 is the same paper as item 5 saying the demand effect of inequality is quantitatively small, which cuts against the mechanism. Item 7 is "partially" with unit mismatch: an aggregate tariff statement, with the link to lower-income budgets supplied by the card. The two episode claims that shaped the regime rule are unfetched recollections. No cited source bears on whether a price squeeze predicts front-end excess returns.

## Registered test I would accept for freezing
As a confirmatory distributional hypothesis: none. The honest-weight sample cannot detect any plausible effect, and on any sample the weighted measure is a fixed recombination of aggregate CPI data, so the test could not show that distributional information adds to the baseline.

I would accept the mechanism test alone, registered as a non-distributional regime-rule check inside the front-end rates family (it serves the spec section 1 instruction to test both signs), with these terms:

- Predictor: g(t) = 12-month headline CPI inflation minus 12-month core CPI inflation, and g(t) times K(t), with K = 1 when the latest published 12-month core CPI rate exceeds one threshold that is fixed for the whole family before any target data are loaded.
- Target: rx12 = 2*y2(t) - y1(t+12m) - y1(t) from the Federal Reserve zero-coupon curve, month-end origins from the first verified month through 2022-12.
- Horizon: 12 months.
- Sign: g1 above zero; g1 + g2 at or below zero.
- Baseline: lagged target; 2-year minus 3-month slope; forward-spread factor; lagged 12-month core CPI; 12-month change in the CPI energy index (kept in); payroll growth; unemployment rate; K intercept. The SEP gap is secondary, post-2012 only.
- Test: expanding-window walk-forward with the first estimation window fixed in writing in advance; out-of-sample R-squared of the model with g and g times K against the nested baseline; one-sided Clark-West; the more conservative of non-overlapping annual and Hodrick-corrected monthly estimates; IVX inference on the coefficients.
- Threshold: all of the following. Out-of-sample R-squared above zero and Clark-West p below 0.05 after the family's multiple-testing correction. One-sided IVX tests support g1 above zero and g2 below zero at 0.05, with the point estimate of g1 + g2 at or below zero. The result survives leaving out each policy cycle in turn, including 2007 to 2009. The result holds on origins from 1983-01 onward.
- Label on a pass: level 3, Treasury proxy, "price squeeze with a regime-dependent sign; no distributional content".

The weighted measure q may be run once as a labelled exploratory trial, on origins from 2008 only, against a baseline that contains energy, food-at-home and rent inflation separately and not just the gap, after q has met a pre-stated agreement threshold with the official lowest-minus-highest quintile inflation differential. Its result cannot be reported as support or as a valid negative for the distributional channel; the sample is too small for either.

## Verdict
Single strongest reason: the distributional split contributes only near-constant weights on aggregate CPI components already in the baseline, so the one test that bears on the central question is a restriction on aggregate data and, with honest weights, has about 15 observations; what remains testable is by the card's own statement not distributional.

verdict: revise
