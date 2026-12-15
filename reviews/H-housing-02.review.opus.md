# Card adversary review: H-housing-02 (version 1)

- Template: card_adversary v1. Reviewer model: opus (claude-opus-5-5). Date: 2026-12-15.
- Inputs read: hypotheses/H-housing-02.yaml, reviews/H-housing-02.citations.md, SPEC.md sections 1 to 3.
- Disclosure: this review was written in one session with three other card reviews (H-automation_history-02, H-rates_front_end-01, H-rates_front_end-03), so those cards were also read. H-rates_front_end-01 is used here only where this card brings it in by reference (its baseline and its target proxy). H-rates_front_end-04 and FACTS.yaml were not read.
- Citation caveat: the citation review checked quotes through a summarizing fetch (WebFetch reader output), not against raw page text. "quote_found: yes" means the reader said it found the quote. The rent budget-share chart values and the "BLS and Cleveland Fed authors" attribution were not checked. None of the cited items tests the card's central link (Census vacancy and asking rent leading CPI shelter). The card files that link as speculation.

## Attacks

### 1. Is the target a market forecasting error net of premia and carry?
- Outcome leg: the change in 12-month CPI shelter inflation is a level 3 predictable outcome, and the card says so. The market's inflation expectation (CPI fixings, inflation swaps) is paid and was not obtained. So this leg can never show that the pipeline is unpriced. It can only show that the pipeline forecasts the CPI.
- Rates leg: rx12 is a Treasury holding-period excess return, net of carry and roll-down in form. It still contains the forward term premium and the Treasury convenience yield. The card correctly makes only g2, the conditional term, the claim. This is the only leg that could carry market-error content.

### 2. Does the baseline already contain the signal?
- The card's own evidence says the Chair named new-lease rents as the indicator the Committee watches (evidence item 3). The card's sign-flip condition (2) calls the "priced" outcome the expected result. Its causal-chain step 4 ("if C = 1 the Fed responds to measured inflation") conflicts with its own evidence that the Committee looks through the lag.
- In the only C = 1 episode, the lagged shelter and core CPI terms plus the SEP-minus-path term already in the baseline probably carry whatever v carries. The overlap is close to mechanical.
- The outcome-leg baseline omits the private new-lease indexes that the card says markets watch. Beating an autoregressive model with free Census series would therefore show forecastability, not unpriced information.
- The baseline inherited from H-rates_front_end-01 lacks survey forecasts, credit spreads and a Ludvigson-Ng factor, which spec section 2 requires. Any pass would be incremental to a reduced baseline only.

### 3. Stock vs flow misuse
- No misuse. The predictors are four-quarter changes and growth gaps.
- Minor: median asking rent for units vacant for rent depends on which units are vacant. That pool changes over the cycle, so part of its "growth" is composition, not price.

### 4. Construct validity of the distributional split
- There is no distributional split. Every predictor has split_unit aggregate.
- The distributional content is a level 1 incidence argument: the lowest income quintile has a larger rent budget share. That share is a static 2021 figure plus a 2006 to 2023 average inflation gap. It does not vary over the sample, so it cannot create time variation in the signal.
- Spec section 1 asks whether measures of household distributional stress predict errors. National rental tightness is not such a measure. A pass would be a shelter-inflation result relabelled.

### 5. Effective sample size and testability
- The rates leg is not testable. The card's own figure is n_eff_estimate 3: one C = 1 episode (2021 onward) on a regime variable that exists only from the start of the SEP. That start is unverified; the card says 2012 by recollection.
- The falsification rule says to reject g2 "if g2 is negative only because of 2021 to 2023 (leave-one-cycle-out)". Leaving out the only C = 1 cycle leaves no C = 1 data, so g2 is undefined. Any negative g2 is "only because of 2021 to 2023" by construction. The leg can be rejected or undefined, but it cannot pass.
- The C = 0 term is predicted as g1 = 0, with the competing prediction g1 > 0 under a "heavy rent burden" squeeze. That squeeze is not a registered variable. Zero and positive are both accommodated, and the rule never says that g1 < 0 rejects anything.
- The outcome leg is testable at level 3: about 35 years and a handful of rent cycles (counted from memory, not dated). It needs Stambaugh and IVX inference, as the card notes.

### 6. Regime dependence and unpredicted sign flips
- The definition of C conflicts across cards. This card says C "as registered in H-rates_front_end-04" needs real-time core PCE, and it proposes an SEP-only substitute. H-rates_front_end-01 (version 2) describes C in card 04 as core CPI above 3.0 OR SEP core PCE above 2.5.
- The card's current-regime statement reads "C = 1 on the core PCE rule (core PCE 3.3 percent)". H-rates_front_end-01 reports the same 3.3 as the December 2026 SEP median projection, while this card says FACTS.yaml does not record that projection. One of the two labels is wrong. Code must settle this from the primary source before any C-dependent card is frozen.
- Under the core-CPI clause alone, today's recorded core CPI gives C = 0. So the card's live call depends on which definition is frozen.
- The SEP "current-year" projection changes meaning through the year. In December it is close to a realized value; in March it is a forecast.
- Sign-flip conditions (1) "heavy rent burden" and (3) "surge of completions" are not operationalized. As written they can explain any sign after the fact.

### 7. Look-ahead and vintage problems
- HVS vintages "can probably be rebuilt", but the completeness of the archive was not checked. If the historical tables reflect current population controls (re-based in Q2 2026), using them is look-ahead.
- Q2 2020: CPS/HVS data collection was disrupted. From recollection, the homeownership rate jumped anomalously that quarter. The card does not list this break, and its treatment must be fixed in advance.
- release_lag_days 28 rests on one release. Historical lags differ, including funding-lapse quarters, so actual release dates must be used.
- The 2.5 threshold and the SEP substitute were proposed by an author who knows the path from 2021 to 2026. The card admits this.
- The target is fine: NSA CPI is not revised. Possible CPI rent methodology changes are recollection and unchecked.

### 8. Data licensing and feasibility
- All predictors are federal releases, but the catalog is not approved.
- The rates target uses the Board zero-coupon curve. H-rates_front_end-01 records that this curve is not yet cleared and that raw capture by code was blocked for federalreserve.gov and bls.gov in Wave 0. Both the CPI and the yield data come from those hosts, so the feasibility of both legs has not been shown.
- Inflation swaps and fixings are paid. That alone keeps the outcome leg from ever being a market-error test.

### 9. Competing explanations
The card's list is good. Add three more:
- (a) In C = 1 periods the rates effect, if any, runs through lagged measured inflation that is already in the baseline.
- (b) Vacancy moves with household formation and immigration, which also move labour supply and aggregate demand. The signal may be aggregate, not housing.
- (c) Composition of the vacant-unit pool drives the asking-rent median.

## Verdict
**reject** (as a confirmatory card).

Strongest reason: the only market-error leg (g2 on v*C) has about three effective observations from a single C = 1 episode. Its own leave-one-cycle-out rule removes that episode, so it cannot pass any test. What remains is an aggregate shelter-inflation forecast (level 3, no distributional split), and the card's own evidence says the Committee already watches that information.

The outcome leg may be kept as an exploratory level 3 study, defined below.

## Registered test I would accept for freezing
**None for the confirmatory set.** The rates leg cannot be tested: n_eff is about 3 and leave-one-cycle-out is undefined. The outcome leg is neither a market error nor distributional.

If the director wants an exploratory registration (it does not use a confirmatory slot and may not be reported as alpha), I would accept only this:
- Predictor: v(t) = equal-weight sum of two series, each standardized recursively, both as published by the actual release date before t: (a) minus the four-quarter change in the national rental vacancy rate (HVS Table 1); (b) four-quarter growth of median asking rent (HVS Table 11A/B) minus 12-month growth of CPI rent of primary residence (NSA).
- Target: change over the next four quarters in 12-month CPI shelter inflation (NSA).
- Horizon: 12 months, quarterly decision dates.
- Sign: h > 0.
- Baseline: lagged CPI shelter, rent and owners' equivalent rent inflation (3-month annualized and 12-month), lagged 12-month core CPI, and four-quarter FHFA purchase-only HPI growth with a three-month lag. Lagged-target terms must be fully realized at t.
- Test: expanding walk-forward, out-of-sample R-squared against the nested baseline, one-sided Clark-West with HAC for overlap, Stambaugh-corrected and IVX coefficient inference.
- Threshold: OOS R-squared above zero, Clark-West p below 0.05, and survival when each rent cycle is left out. The cycles must be dated in the frozen file before any target is computed. The treatment of Q2 2020 and Q4 2025 must be fixed in advance.

## Required before any resubmission as a rates card
- Reconcile the definition of C and its current value with H-rates_front_end-04 and FACTS.yaml, from primary sources, by code.
- Define the rent-burden condition as a registered variable or delete sign-flip (1). State that g1 < 0 under C = 0 rejects.
- Show that the rates leg has enough C = 1 history, or drop the leg.
