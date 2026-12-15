# Adversarial review: H-rates_front_end-03

- Card: hypotheses/H-rates_front_end-03.yaml, version 2, claim level 3
- Reviewer: card adversary (templates/card_adversary.md v1), model fable (claude-fable-5-2)
- Date: 2026-12-15
- Read for this card: the card, reviews/H-rates_front_end-03.citations.md, SPEC.md sections 1 to 3. No research
  notes, no other reviews, no director prose. Cards 02 and 04, on which this card depends, were not read. No data
  were loaded and no page was fetched.
- Citation caveat: the citation review passed all seven quotes through a summarizing fetch limited to short
  quotations, not raw page text. Item 2's quote is cut mid-sentence and the words "survey data" in the card's
  gloss are not in the quoted text. Item 7 has unit_match: no and is context only. The one source that speaks
  directly to premium against error in money markets is an unquoted speculation item.
- Statements marked "recollection" are the referee's memory of the ACM method and of H.15 conventions. They are
  unverified here, nothing in the card or its citation review confirms them, and they should be checked against
  the documentation before anyone relies on them. The main finding (attack 2) depends on one of them.
- Cross-card note: the same referee session was assigned H-rates_front_end-01. One inconsistency between the two
  cards is reported under attack 1 and labelled as such.

## Attacks

**1. Is the target a market forecasting error net of premia and carry?**
The card splits rxs = y1 minus the realized average bill rate into TP_acm and ERR_acm = rxs - TP_acm and calls
the identity exact. It is exact only because ERR is defined as the residual. The labels do not follow:
- rxs is built from H.15 series (a constant-maturity par yield and a bill rate). TP_acm is built from the ACM
  model's own fitted yield and its own short rate. The residual therefore also holds the gap between the H.15
  1-year yield and the ACM fitted 1-year yield, and the gap between the bill rate and the model's short rate,
  including the bill-specific safety premium. The card concedes the convenience-yield point under tracking error
  and then ignores it in the classification. These gaps widen in funding stress and near debt-limit dates, which
  is when a stress predictor is supposed to move.
- H.15 bill rates are quoted on a discount basis (recollection) and the 1-year constant-maturity yield is on a
  bond-equivalent basis. Subtracting one from the other leaves a wedge that grows with the level of rates, and
  it all lands in ERR. The "average bill rate over the following 12 months" is also not the return on rolling
  bills.
- Cross-card: card 01, reviewed in the same session, tests the return on a 2-year against a 1-year zero (the path
  12 to 24 months ahead). This card decomposes the return on a 1-year against bills (the first 12 months). The
  classification would be applied to a different return from the one that passed.

**2. Does the baseline already contain the signal?**
This is the main finding. In the ACM model the term premium at any date is an affine function of that date's
yield-curve factors (recollection of the method, to be confirmed against the model documentation). Two
consequences follow if that is right:
- Regression A asks whether W explains a linear function of the current yield curve after the baseline has
  already taken out slope and a forward-spread factor. Little is left for W to explain. A will "reject the
  premium channel" nearly by construction.
- Any return predictability from information outside the yield curve, which is the only kind a household
  variable can add, cannot be assigned to TP_acm by the model. It goes to ERR_acm whether it is truly an
  expectation error or a premium that the yield curve does not span.
Algebraically, with a common regressor set the coefficient of W on rxs equals its coefficient in A plus its
coefficient in B. With A near zero by construction, B is card 01's predictability test run again on a
neighbouring return. The outcome "B passes and A is rejected, therefore expectation error" is what the scheme
returns for any predictor that works at all. It is a rubber stamp, and it stamps in the direction of alpha.

**3. Stock vs flow.**
W and D are flows. TP_acm is a model-estimated level used on the target side. No objection under the spec's
rule.

**4. Construct validity of the distributional split.**
W is inherited from card 01 with its problems (first decile of full-time weekly earnings; composition, wage
floors, sampling noise; a wage decile, not a household income group). Nothing in this card adds or tests a
split.

**5. Effective sample size and testability.**
n_eff 26 with a minimum detectable R-squared of 0.23, borrowed from card 01. The rule for A converts a failure to
reject zero, under the most conservative of three inference methods, into "the premium channel is REJECTED". The
card's own open_risks says this "is weak evidence that no premium exists". A rule that the author describes as
weak evidence should not fix a classification in advance. Two regressions, two functional forms and three
expectation measures are at least six trials for a sample of 26.

**6. Regime dependence and unpredicted sign flips.**
The ACM model is linear and Gaussian with no lower bound (recollection). Its expected short-rate path and
short-maturity premium are least reliable when the policy rate is at the bound, 2009 to 2015, which is the
Stevenson regime and a large share of the C = 0 sample. The premium response is two-sided "by declaration", so A
cannot be wrong in sign. The gradient test of another card overrides B "whatever B shows"; that test's validity
is outside this card and cannot be assumed.

**7. Look-ahead and vintage.**
TP_acm is final-vintage and estimated on the full sample; the card says so and caps itself at level 3 ("cannot
promote any claim above level 3"). The same card then fixes in advance that a card 01 pass "is an expectation
error under the ACM measure", and card-01-type claims are level 4. The cap and the classification rule
contradict each other. A decomposition that cannot promote a claim cannot be the gate that promotes one.

**8. Licensing and feasibility.**
ACM is a candidate source with unrecorded revision behaviour. That a 1-year ACM premium exists in the file is
inferred from a page description. The measures that would do the job properly are blocked (SPF) or paid
(futures, OIS). The SEP version has about ten year-end observations and measures the Committee, not the market.

**9. Competing explanations.**
The card's four are sound, and the first ("its error is not the error of any investor") is the objection that
defeats the registered test. Add: premia not spanned by the yield curve; the bill safety premium and quote-basis
wedge of attack 1; model misspecification at the lower bound.

## Verdict

**reject** (as a registered classification test; resubmit if a survey measure is cleared). Single strongest
reason: the ACM term premium is a function of the yield curve that the baseline already contains, so regression A
is null by construction and every piece of predictability from outside the yield curve is booked to "expectation
error" whether or not it is one. The classification cannot do the one job the card exists for, and it errs toward
labelling a premium as alpha, which is what spec section 2 forbids.

This reason rests on the referee's recollection of how the ACM premium is constructed. If the documentation shows
the published premium uses information beyond contemporaneous yields, the verdict softens to revise; attacks 1, 5,
6 and 7 would still bar the classification rule as written.

The accounting itself (premium known at t, error known later) is correct and worth keeping as a descriptive
table in the report of whichever H1 card is frozen.

## Registered test acceptable for freezing

None on currently usable data. The ACM split and the SEP split may be reported descriptively, on a common quote
basis, with the sentence "this changes no classification". Neither may decide whether a card 01 result is called
an expectation error.

If, and only if, the Philadelphia Fed SPF is cleared by data licensing and by Arsh, I would accept the following
as the survey-error co-target that spec section 2 already requires for H1 (it is part of H1's test family, not a
fourth hypothesis):

- Predictor: W(t) (1 - C(t)), the frozen card 01 definition.
- Target: ERR_spf(t) = the mean of the SPF median forecasts of the 3-month Treasury bill rate for the next four
  quarters, taken from the survey released before the decision date, minus the realized average of the same
  bill-rate series over those four quarters. Same series and quote basis on both sides.
- Horizon: four quarters, decision dates set at the SPF release dates.
- Sign: coefficient above zero (forecasters' path too high after bottom-end nominal stress, C = 0).
- Baseline: lagged ERR_spf; the SPF forecast minus the current bill rate; slope and forward-spread factor;
  first-published payroll growth, unemployment rate, headline and core CPI; four-quarter growth of median usual
  weekly earnings; C intercept.
- Test: expanding walk-forward against the nested baseline with the one-sided Clark-West test; coefficient by the
  most conservative of Hodrick, Newey-West and a non-overlapping annual regression.
- Threshold: out-of-sample R-squared above zero, Clark-West p below 0.05, coefficient above zero at one-sided
  5 percent, and survival of leave-one-policy-cycle-out on a dated list frozen beforehand.
- Reading, fixed in advance: a pass shows that professional forecasters erred in the predicted direction. It
  supports, and does not by itself establish, an error by the marginal investor. A fail leaves any card 01 pass
  at level 3.

verdict: reject
