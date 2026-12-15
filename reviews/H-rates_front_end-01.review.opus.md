# Card adversary review: H-rates_front_end-01 (version 2)

- Template: card_adversary v1. Reviewer model: opus (claude-opus-5-5). Date: 2026-12-15.
- Inputs read: hypotheses/H-rates_front_end-01.yaml, reviews/H-rates_front_end-01.citations.md, SPEC.md sections 1 to 3.
- Disclosure: this review was written in the same session as the reviews of H-housing-02, H-automation_history-02 and H-rates_front_end-03, and those cards were read. This card makes its level-4 label depend on H-rates_front_end-03 and imports the gradient test of H-automation_history-02 through it, so both are relevant here. H-rates_front_end-04 (where C is registered), H-fiscal_inflation-01 (where m(t) is defined) and FACTS.yaml were not read.
- Citation caveat: the citation review checked quotes through a summarizing fetch that caps verbatim text at about 125 characters, not against raw text. None of the cited items tests the hypothesis; they are data facts and context. The FOMC-minutes item is household income, not the wage decile (unit_match: no).

## Attacks

### 1. Is the target a market forecasting error net of premia and carry?
- rx12 = 2*y2(t) - y1(t+12m) - y1(t) is a holding-period excess return net of carry and roll-down. It concerns the 1-year rate from month 12 to month 24, which is further out than a 12-month fed funds strip (months 0 to 12).
- It contains a forward term premium and the Treasury convenience yield. The convenience yield rises in flight to quality, which is correlated with stress. So a positive b can come from safety demand alone. Sign-flip (5) names this, but it is not operationalized.
- The card asserts claim_level 4. It also says a pass is an expectation error only if regression B of H-rates_front_end-03 passes. That route is invalid as written, for two reasons:
  - The ACM term premium is a function of the current yield curve. Any predictive content of W beyond the yield-curve baseline is therefore assigned to ERR by construction, so "B passes" is close to automatic.
  - Card 03 decomposes a 1-year yield against bills over months 0 to 12, not this card's rx12. Card 03 itself says it "cannot promote any claim above level 3".
- Until a survey-based split of the same return exists, the honest claim level is 3.

### 2. Does the baseline already contain the signal?
- The baseline is better than most: it includes the aggregate counterparts (median earnings growth, total delinquency transition), slope, a Cochrane-Piazzesi factor, the SEP gap, C and m(t).
- Spec section 2 items are omitted, and the card says so: survey forecasts, real PCE, credit spreads, and a Ludvigson-Ng factor. A pass is incremental to a reduced baseline only and must be labelled that way.
- W measures slack. The card's own NBER evidence ties wage compression to a tight labour market. The baseline holds the unemployment rate and payroll growth, but not the change in slope of the labour market. If W adds anything, it may be a better cycle measure, which is premium unless card 03 can say otherwise.
- The treatment of regressors that start mid-sample is unspecified: the SEP gap (2012), m(t) (2007) and D (2010). Zero-fill with an availability indicator and split regressions are different trials, and one must be frozen.
- "Lag rule" aggregates mean final-vintage values where BLS first-print archives are missing. That is probably conservative for W, but it breaks the point-in-time requirement and must be stated.

### 3. Stock vs flow misuse
- None. W and D are flows, and C is a regime variable.

### 4. Construct validity of the distributional split
- The split is the first decile of usual weekly earnings among full-time wage and salary workers, not household income. The card concedes this. Part-time workers, the unemployed and non-participants are excluded, and they are where demand-deficiency stress shows first.
- **Composition works against the predicted sign where it matters.** In downturns low earners lose full-time jobs, so the first decile of those still employed rises and W reads as strength. This happens in exactly the easing episodes that carry most of the variance of rx12 (2001, 2008, 2020). The card lists the problem and controls for nothing.
- **Wage floors.** Federal minimum-wage steps (around 1990 to 1991, 1996 to 1997 and 2007 to 2009) and widespread state increases after 2014 lift the first decile mechanically. The 2007 to 2009 federal steps overlap the largest easing in the sample. The card lists this explanation but has no control. One that is known ex ante would be an indicator for decision dates within four quarters of a federal step.
- **Measurement.**
  - The 1994 CPS redesign falls inside the 1990 to 2007 subperiod.
  - The method used to estimate deciles from reported earnings (interpolation within intervals, heaping at round dollar values) should be checked in the release's technical note, because steps in the decile unrelated to pay would enter W.
  - The quarterly first decile is noisy, and no sampling error is used.

### 5. Effective sample size and testability
- n_eff is 26 non-overlapping C = 0 origins (by recollection), and fewer after the walk-forward start in 2000. The minimum detectable OOS R-squared of 0.23 means only an implausibly large effect could be found.
- The years at the lower bound (2009 to 2015, 2020 to 2021) are in C = 0 but carry little variance in front-end returns, so the real information is less than the count.
- The subperiod sign rule uses a handful of non-overlapping observations per subperiod. A sign difference is likely from noise even under a true effect.
- Falsifier (5) rests on about 13 delinquency observations and adds another spurious-failure route.
- The expected outcome is failure whatever the truth. That is a valid "no robust evidence" result under spec section 1, but it must be reported as underpowered, not as evidence of absence.
- **No clean data for the claimed sign.**
  - The whole registered sample (1990 to 2022) is known to the author. The C rule, the delinquency source rule and the sign-flip clauses were written from the 2013, 2016 to 2018 and 2021 to 2023 episodes (the card says so).
  - The holdout from 2024 is mostly C = 1, so it tests only the zero-or-negative sign of card 04.
  - b > 0 never meets unseen data.

### 6. Regime dependence and unpredicted sign flips
- **Clause (4), the fiscal offset, is not in the regression.** It sets the predicted coefficient to zero when m(t) is high, but the registered equation is b*W*(1 - C) with m(t) only as a baseline control. As written it is an unregistered escape. Either implement it as a frozen multiplicative term or delete it.
- **Clause (5), flight to quality, is not a sign rule.** It is a confound that pushes toward the predicted sign and has no operational definition.
- **C changes definition mid-sample.** The SEP clause exists only from 2012, or later if published SEP medians of core PCE start later; this is unverified. So C is a CPI-only rule for 1990 to 2011 and CPI-or-SEP afterwards.
- The SEP "current year" also shifts meaning by quarter:
  - At the January decision dates the latest SEP is the December one, whose "current year" is the year just ended and is close to realized.
  - At the April dates the latest SEP is the March one, which is a forecast.
- **Today's regime depends on the clause.** Core CPI is recorded at 2.9 percent (C = 0 under the CPI clause). The SEP median is read as 3.3 percent (C = 1). The SEP clause alone decides that the card makes no live prediction.
- H-housing-02 records the same 3.3 as realized core PCE and says FACTS.yaml lacks the December SEP. Code must settle this from the primary source.
- The thresholds 3.0 and 2.5 were set by an author who knows the outcomes. Any sensitivity runs count as trials, not rescues.
- Spec section 3 asks for tests in 2009 to 2015 and 2021 onward. In the later window only the zero-or-negative sign is tested, which the spec allows only with an ex-ante reason. That reason was written ex post.

### 7. Look-ahead and vintage problems
- The 21-day release lag is one observation. Funding lapses delayed releases (October 2013, the 2025 lapse). Any historical quarter whose release came after the last business day of January, April, July or October must use the previous quarter. Actual release dates are required.
- The NSA CPS series is assumed unrevised "to be confirmed".
- The start of the published quarterly decile series (1979, by recollection) is unverified. If it starts later, the sample shrinks and the 1990 to 2007 subperiod may be undefined. A series rebuilt from CPS microdata would be a different series and a new trial.
- On the Board curve the 1-year point sits at the short edge of the fitted range (card 03 notes that bills are excluded), so fitting error enters both f(t) and y1(t+12m).
- The ridge penalty selection is unspecified. It must be chosen by recursive cross-validation inside each training window and frozen.

### 8. Data licensing and feasibility
- All inputs are in the usable set, but the catalog is pending.
- The Board curve is a staff research product and is not cleared; H.15 is the fallback.
- New York Fed terms are not recorded.
- The card states that raw capture by code was blocked for federalreserve.gov, bls.gov and newyorkfed.org in Wave 0. Feasibility of the registered test has not been shown.

### 9. Competing explanations
The card's list is good: premium, composition, noise, wage floors, small sample. Add three:
- (a) W as a labour-slack proxy (section 2).
- (b) Treasury convenience yield (section 1).
- (c) The 2020 pandemic easing. It produced a large rx12 that no decision-date predictor could carry. With about two dozen observations it can decide the sign of the OOS R-squared. Its treatment must be frozen: keep it, and report the result with it left out.

## Verdict
**revise.**

Strongest reason: the claimed positive sign cannot be confirmed on data the author has not seen. The whole registered sample (1990 to 2022) is author-known and was used to write the C rule, the source rule and the sign-flip clauses. The holdout from 2024 is C = 1 and never tests b > 0. A further problem: the level-4 route through H-rates_front_end-03 regression B is close to automatic and decomposes a different return.

## Registered test I would accept for freezing
- **Predictor:** W(t)*(1 - C(t)).
  - W exactly as in alternative_forecast: first-decile minus median four-quarter log growth of usual weekly earnings, full-time wage and salary workers aged 16 and over, NSA, sign reversed, recursively standardized, winsorized at 3 SD. It is taken from the release actually published by t, using historical release dates.
  - C must have one definition over the whole sample. I would accept the core-CPI clause alone (latest published 12-month NSA core CPI above 3.0). The SEP clause would be a counted sensitivity.
  - The director must fix C before anyone looks at today's W. Today's core CPI sits close to the threshold, so the live call is fragile either way.
- **Fiscal clause (4):** delete it from the test (m(t) stays a baseline control from 2007), or implement it as a frozen multiplicative term. It may not stay as prose.
- **Target:** rx12 = 2*y2(t) - y1(t+12m) - y1(t) on the Board zero-coupon curve. The labelled H.15 par fallback must be chosen before any target data are loaded.
- **Horizon:** 12 months. Decision dates are the last business day of January, April, July and October.
- **Sign:** b > 0.
- **Baseline:** the card's baseline_set.
  - Regressors that start mid-sample are zero-filled with an availability indicator, and that choice is frozen.
  - It is labelled "reduced relative to spec section 2 (no surveys, credit spreads or Ludvigson-Ng factor)".
- **Test:**
  - Expanding walk-forward from 2000-01, with the ridge penalty set by recursive cross-validation within each training window.
  - Out-of-sample R-squared against the nested baseline, one-sided Clark-West with HAC.
  - Coefficient inference is the most conservative of Hodrick, Newey-West (at least 6 quarters) and non-overlapping January estimates, with Stambaugh correction and IVX if the AR(1) of W exceeds 0.9.
  - The curve-hedged diagnostic in reviews/H-automation_history-02.review.opus.md replaces the gradient override and can only demote.
- **Threshold:** the card's failure conditions (1) to (5), with the left-out policy cycles listed by date in the frozen file.
  - A pass on 1990 to 2022 is reported as level 3 and exploratory, because the sample is contaminated by the author's knowledge.
  - The confirmatory evaluation is the forward period: all non-overlapping C = 0 decision dates after the freeze date. It passes on OOS R-squared above zero against the nested baseline, evaluated only once a minimum count of dates exists. That count is set by a code-computed power calculation before freezing. Until then the card is reported as "not yet testable".
- **Level 4:** not available until a survey-based split of this same return exists; the ACM split does not qualify. If the director wants that route, this card's target must be the one card 03 can split with survey data. That means the 1-year versus rolling-bill return over the four quarters the SPF forecasts, chosen before freezing.
