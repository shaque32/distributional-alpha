# Adversarial review: H-rates_front_end-01

- Card: hypotheses/H-rates_front_end-01.yaml, version 2, claim level 4
- Reviewer: card adversary (templates/card_adversary.md v1), model fable (claude-fable-5-2)
- Date: 2026-12-15
- Read for this card: the card, reviews/H-rates_front_end-01.citations.md, SPEC.md sections 1 to 3. No research
  notes (including EPISODES.md and FACTS.yaml), no other reviews, no director prose. Cards 02, 04,
  H-fiscal_inflation-01 and H-housing-01, on which this card depends, were not read for this review. No data were
  loaded and no page was fetched.
- Citation caveat: the citation review passed all eight quotes through a summarizing fetch limited to short
  quotations, not raw page text. Item 8's quote was copied from another card and not fetched by the author; its
  unit is household income, not the wage decile (unit_match: no). Item 7's wage measure was not checked against
  weekly-earnings deciles. No evidence item links W to front-end returns; item 1 shows that aggregate employment
  growth already predicts them, which is evidence for the baseline, not for the card.
- Statements marked "recollection" are the referee's memory and are unverified.

## Attacks

**1. Is the target a market forecasting error net of premia and carry?**
The target is the 12-month excess return of a 2-year over a 1-year Treasury zero from a fitted curve. Spec
section 2 names a tradable fed funds, SOFR or OIS contract as the primary target. The card relabels level 4 as
"an error in Treasury 1- to 2-year pricing", which is a narrower claim than H1 and must be reported as such every
time. The proxy differs from the spec target by the Treasury-to-overnight-index spread, which the card admits
moves with stress and so with the predictor. The fitted curve excludes bills, so its 1-year point rests on few
securities. The return covers the path 12 to 24 months ahead as seen in a year, not the first 12 months of
policy, which is a choice among several possible front-end proxies. The level 4 label is made conditional on
"regression B of H-rates_front_end-03", a decomposition that this card says nothing about and that, on the
evidence of this card alone, cannot be assessed. Until a survey error or a futures replication exists, a pass
here is conditional predictability on a proxy: level 3.

**2. Does the baseline already contain the signal?**
The baseline omits survey forecasts, real PCE, credit spreads and a macro factor, and says so. Spec section 2 says
a result "counts only if" it adds to those. Credit spreads and surveys are the two omitted items most likely to
carry the same cycle information as W. The omission is a deviation from the spec that the author cannot grant
himself; it needs Arsh's approval, and every statement of the result needs the words "reduced baseline".
Three specification holes remain open inside the baseline: the SEP term exists from 2012 and the transfer flow
from 2007, and the card does not say how they enter before those dates; the ridge penalty is unspecified, and a
Clark-West test on ridge forecasts is not the standard nested-OLS case; and the first forecast origin of 2000-01
leaves, by the card's own recollection that C = 0 begins about 1996, only three or four non-overlapping C = 0
years to estimate b, beside roughly eight baseline coefficients.

**3. Stock vs flow.**
W is a difference of growth rates, D a change in a transition rate, C a threshold on inflation rates. No stock is
used as a predictor. No objection.

**4. Construct validity of the distributional split.**
W is the first decile against the median of usual weekly earnings of full-time workers. It fails as a measure of
bottom-end stress in the states that matter:
- Composition. When low earners lose full-time jobs the first decile rises (the card's second competing
  explanation). W then reads "low-wage strength" in a recession, the opposite of the mechanism. The 2020 jump in
  measured weekly earnings is the textbook case (recollection).
- Wage floors. The first decile of full-time weekly pay sits close to the legal minimum in many states. Federal
  increases took effect in 1990, 1991, 1996, 1997 and 2007 to 2009 (recollection), the last set during the
  deepest stress of the sample, pushing W negative for legislative reasons.
- Coverage. Full-time workers only: part-time, unemployed and non-wage income, where stress shows first, are out.
- Noise. A decile from a quarterly household-survey subsample moves by amounts comparable to the signal (the
  card's third competing explanation), and survey quantiles of round-number weekly pay tend to move in steps
  (recollection).
The card correctly says this is not an income-group result. It is also not spec H1's predictor (bottom-two-quintile
real disposable income); it is nominal and relative. The mechanism asserts that low-wage earnings weaken before
aggregates; usual weekly earnings of people who kept full-time jobs is a lagging series, and the leading margin
is employment and hours.

**5. Effective sample size and testability.**
n_eff 26 and a minimum detectable out-of-sample R-squared of 0.23. An incremental 0.23 over a baseline that
already holds employment growth and curve factors is not a plausible effect size, so a pass would more likely be
a false positive or a badly inflated estimate than a discovery, and a fail cannot distinguish "no effect" from
"no power". The figures are also optimistic: 26 counts C = 0 origins from 1996, but forecasts start in 2000 and
the sample ends in 2022, so the evaluated C = 0 origins number about 21. Failure conditions (3) and (4) then ask
for a stable sign in subperiods holding roughly eight, eight and five such origins. Condition (5) can fail the
card on a delinquency leg with about 13 observations that the card itself says "cannot pass alone". The test is
runnable, but as designed it is close to a foregone fail, and the card would then report the Stevenson-type
mechanism as "not generalizing", which overstates what an underpowered null shows.

**6. Regime dependence and unpredicted sign flips.**
This is the main finding. The positive sign is claimed only where C = 0. By the card's own account C = 0 covers
1996 to 2021, all of it development data; the holdout from 2024 "appears to be mostly C = 1"; and 2021 onward is
C = 1. So:
- There is no period, past or holdout, in which b above zero can fail out of sample. Spec section 3's "fails its
  pre-set threshold in the holdout" is vacuous for this card.
- Spec section 3 requires H1 to be tested in the 2021 onward subsample. The predictor W(1 - C) is identically
  zero there. The requirement is met only by handing the period to card 04.
- The gate and the six sign rules were, in the card's words, "written from the losing episodes" by "a model that
  knows the 2013, 2016 to 2018 and 2021 to 2023 outcomes". Each losing episode has an exemption: 2021 to 2023
  by C = 1; 2016 to 2018 by W at or below zero "by recollection"; 1994 by core CPI "recollected as just above
  3.0", which is the threshold. A regime boundary that happens to pass just beside a known loss is a fitted
  parameter, not an ex-ante rule.
- Rule (5), flight to quality, has no operational definition and can excuse any failure in a crisis year.
  Rule (4), the fiscal offset, predicts a zero coefficient when the transfer flow is high, but the registered
  regression does not interact W with it. The sign rules and the registered test are not the same model.

**7. Look-ahead and vintage.**
The unadjusted decile series is "taken as unrevised (to be confirmed)". Two things need confirming before any
freeze: that it is unrevised, and that the first decile was actually published in the quarterly release in real
time through the 1990s rather than back-filled later (I do not know; if it was back-filled, the early sample
tests information nobody had). Release dates before the archived period come from a lag rule built on one
observed lag of 21 days. The 45-day delinquency lag is a version 1 value. The Board curve file is a research
product whose history can change with method. The target has two definitions (fitted curve, or constant-maturity
fallback); only one may be chosen, before yield data are loaded.

**8. Licensing and feasibility.**
All inputs are free; none is yet catalogued. The card records that raw capture by code was blocked in Wave 0 for
federalreserve.gov, bls.gov and newyorkfed.org, which are all three sources of the registered test. Unless that
is resolved the test cannot be run by code at all. The futures path, the spec's actual target, is paid.

**9. Competing explanations.**
The card's five are well chosen and the first and last (cycle premium; a constant explains 2009 to 2015) are
enough to sink a pass. Add: a slow decline in the neutral rate gave one-signed excess returns for most of 1996
to 2020, the only C = 0 block, so any series that drifts over those years will correlate with the target; and
the wage-floor calendar above.

## Verdict

**revise.** Single strongest reason: the positive sign is confined, by a regime gate drawn after the losing
episodes were known, to a single 1996 to 2021 block that lies wholly in development data, so no holdout can
falsify it, while a minimum detectable R-squared of 0.23 means the in-sample test can neither confirm nor
credibly reject it.

The card is the right skeleton for H1 and is unusually candid; nearly every attack above is acknowledged
somewhere in it. It should be frozen only as below.

## Registered test acceptable for freezing

- Predictor: W(t) (1 - C(t)), W exactly as defined in alternative_forecast (recursive standardization, 3 standard
  deviation winsorizing). C by the one rule quoted in this card (first-published 12-month core CPI above 3.0
  percent, or latest SEP median core PCE projection for the current year above 2.5 percent), with no alternates.
  Rule (5) is deleted. Rule (4) is inert for the confirmatory test.
- Target: rx12(t) = 2 y2(t) - y1(t+12m) - y1(t) from one source named in the freeze before yield data are loaded.
  The other source is not run.
- Horizon: 12 months; quarterly decision dates as in the card; sample 1990-01 to 2022-10.
- Sign: b above zero.
- Baseline: lagged non-overlapping rx12; slope; recursive forward-spread factor; first-published payroll growth,
  unemployment rate, 12-month headline and core CPI; four-quarter growth of median usual weekly earnings; C
  intercept. The SEP term and the transfer flow leave the confirmatory baseline because they do not span the
  sample (robustness only, counted as trials). A credit spread and a survey term are added if a usable source is
  cleared before the freeze; if not, the approval records the deviation from spec section 2 and the result is
  labelled "reduced baseline".
- Estimation and test: ordinary least squares, no ridge. Expanding walk-forward, with the first forecast origin
  set by rule as the first date whose training window holds ten non-overlapping C = 0 origins with realized
  targets. Out-of-sample R-squared against the nested baseline with the one-sided Clark-West test; b by the most
  conservative of Hodrick, Newey-West (at least 6 quarterly lags) and the non-overlapping January regression,
  with the card's Stambaugh and IVX provision.
- Threshold (pass needs all four): out-of-sample R-squared above zero and Clark-West p below 0.05; b above zero
  at one-sided 5 percent; point estimate of b above zero on the C = 0 dates of each of 1990 to 2007, 2008 to 2015
  and 2016 to 2022; the first two survive deletion of each policy cycle from a dated list frozen beforehand.
  Failure condition (5) is removed; the delinquency terms are exploratory.
- Preconditions: code confirms the decile series is unrevised and was published in real time; code computes the
  minimum detectable effect by simulation for the actual design and the freeze records it; the Wave 0 capture
  block is resolved.
- Reading of results, fixed in advance: a pass is level 3, "conditional predictability on a Treasury proxy,
  development sample". Level 4 needs, in addition, a survey-error or futures replication and at least eight
  non-overlapping C = 0 origins after the freeze date. The 2024 onward holdout is reported as "not informative
  for b: C = 1", never as a pass. A fail is reported as "not generalizing for this target" as spec section 3
  requires, with the interval for b and the minimum detectable effect printed beside it.

verdict: revise
