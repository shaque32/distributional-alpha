# Adversarial review: H-automation_history-02

- Card: hypotheses/H-automation_history-02.yaml, version 1, claim level 3
- Reviewer: card adversary (templates/card_adversary.md v1), model fable (claude-fable-5-2)
- Date: 2026-12-15
- Read for this card: the card, reviews/H-automation_history-02.citations.md, SPEC.md sections 1 to 3. No research
  notes (including EPISODES.md, which the card leans on), no other reviews, no director prose. No data were loaded
  and no page was fetched.
- Citation caveat: the citation review passed all seven quotes through a summarizing fetch, not raw page text,
  and notes that several fetches came from a stored copy, so independence from the author's fetches is not
  guaranteed. Item 7 is "partially" supported: that the fund's loss was "mainly a duration loss" is the author's
  inference. The word "peak" in item 2 was not checked. The hand arithmetic was not recomputed by the verifier. My
  own arithmetic on the quoted rows agrees with the card's two proxy returns to the rounding shown; that is a
  consistency check on the card, not a code result.
- Statements marked "recollection" are the referee's memory and are unverified.

## Attacks

**1. Is the target a market forecasting error net of premia and carry?**
The card does not claim one. It is a classifier for other cards' results. The attack is therefore on whether the
classifier can tell an expectation error from a premium. It cannot. The card sets "policy path" (gradient falls
with maturity) against "term premium" (gradient flat or rising). Two pure-expectations cases produce a flat or
slowly falling gradient with no premium at all:
- A persistent short-rate shock. If a shock to the short rate decays at rate phi a year, the response of the
  n-year yield is (1 - phi^n) / (n (1 - phi)) times the response of the short rate. For phi = 0.8 (an
  illustration from algebra, not an estimate) that is about 0.74 at n = 4 against 1 at n = 1. The predicted gap
  between g(2) and g(5) is then about a quarter of g(2), which is small against the sampling error of either.
- A level shift in the neutral rate or in long-run inflation expectations. This is channel (iii) of spec
  section 2, r-star through top-decile saving. It is an expectations channel and it predicts g roughly flat
  across maturities. The card would label it "duration or premium exposure".
The card lists the first case among its competing explanations and then ignores it in the falsification rule.

**2. Does the baseline already contain the signal?**
N is the 12-month change in average hourly earnings of production and nonsupervisory employees, sign reversed.
That group is roughly four-fifths of private payroll employment and its earnings were the headline wage series
of the Employment Situation release until an all-employee series began in the 2000s (recollection). N is
aggregate nominal wage growth. The baseline lists payrolls, unemployment and CPI but no aggregate wage measure,
so N is credited with whatever headline wage growth already tells the market and the Committee, through an
ordinary wage-inflation channel. A test of a "household-stress flow" must show it adds to aggregate wage growth.

**3. Stock vs flow.**
N is a flow. No stock is used as a predictor. The ACM term premium level in the baseline is a model-estimated,
revised level; see attack 7.

**4. Construct validity of the distributional split.**
There is none (split_unit: other). N has no comparison group, is nominal, and is measured against its own
trailing 60-month mean, so in a secular disinflation it is positive for years. A fall in nominal wage growth is
as much a disinflation signal as a stress signal. The transmission_channel field says term_premium while the
card's positive prediction is the policy-path channel; the field describes the alternative, not the claim.

**5. Effective sample size and testability.**
n_eff 47 is for one maturity. The object tested is a difference between coefficients on highly correlated
returns, for which the card admits "no power calculation exists" and "likely to be poorly powered". The rule then
takes the most conservative of two inference methods. The card is void if b(2) is not distinguishable from zero,
which against a baseline with a forward-spread factor is the likely outcome for any single predictor. The card
also offers itself for "the Wave 1 stress predictors on their shorter samples", where power is lower still.

**6. Regime dependence and unpredicted sign flips.**
This is where the falsification rule fails, and it is the main finding. The rule rejects the policy-path
reading whenever g(5) or g(10) is "at least as large as g(2) with the difference not distinguishable from zero
in the predicted direction". Failure to reject equality, in a test the card expects to be weak, is converted
into a positive finding: "every front-end result that uses the same predictor is reported as duration or premium
exposure". Absence of evidence becomes a label. An underpowered test with that rule is a near-automatic veto on
any front-end result, and by attack 1 the label it issues is not even identified.
Further regime problems: the sample 1976 to 2023 is dominated by the 1980s and 1990s fall in the level of the
whole curve, a level-factor regime in which g is flat by construction of the era, and the rule has no subsample
or leave-one-regime-out condition. The lower-bound alternative is stated two ways (peak at "2 to 3 years" in
regime_conditions, at m = 3 in alternative_forecast, where m = 3 means the 2-year yield a year ahead), and the
rule does not say how lower-bound years enter the pooled test. Periods when balance-sheet policy was the active
instrument are a policy reaction that works through long yields; the card books them as term premium, which is
defensible under spec channel (v) but should be said.

**7. Look-ahead and vintage.**
The ACM term premium is estimated on the full sample and its revision behaviour is undocumented (the card says
so). In the baseline it is a predictor-side variable, so a final-vintage series is look-ahead; it should be out
unless real-time vintages exist, not in "if cleared". First-print earnings back to 1976 are "reconstructed";
BLS's online release archive does not reach that far (recollection) and vintage databases are excluded, so the
early sample will use revised data under a lag rule. Par yields are used as zero-coupon yields and the 4- and
9-year points are interpolated, with error that grows with maturity, which is the dimension the test compares.

**8. Licensing and feasibility.**
H.15 and BLS are free; catalog approval is pending. The proxy is feasible. The better input, the Board fitted
zero-coupon curve, has unrecorded terms. history_start is a recollection.

**9. Competing explanations.**
The card's four are fair. Add the two expectations cases of attack 1, and the plain reading of N as a
Phillips-curve wage signal. On the motivating evidence: the 2013 window starts on the eve of the move, no stress
predictor is measured anywhere in the episode, and the 1994 and fund items concern duration losses in general.
None of the seven evidence items bears on whether any predictor has a maturity gradient.

## Verdict

**revise.** Single strongest reason: the falsification rule turns a low-power failure to find g(2) above g(5)
into a positive label of "duration or premium exposure", while the gradient cannot separate premium from
expectations in the first place, because persistent path shocks and r-star shifts give a flat gradient with no
premium.

## Registered test acceptable for freezing

Not as one of the three confirmatory hypotheses: the card makes no directional or alpha claim. I would accept it
frozen as a diagnostic attached to H1, in this form:

- Predictor: the single frozen H1 predictor, with that card's definition and regime gate. Not N, unless N is
  first shown to add to an aggregate wage measure.
- Target: e(m) = rx12(m) / (m - 1) for m = 2 and m = 5 only, which is the forward rate minus the realized
  (m - 1)-year yield one year ahead, from one zero-coupon source named before any data are loaded. No m = 3 or
  m = 10, and no par-yield version beyond m = 2.
- Horizon: 12 months, the H1 card's decision dates.
- Sign: g(2) above zero and g(2) minus g(5) above zero.
- Baseline: the frozen H1 baseline at each maturity. No ACM series unless real-time vintages exist.
- Test: the two equations estimated jointly, with a moving-block bootstrap over time (blocks of at least eight
  quarters) for the difference. Two one-sided tests: g(2) minus g(5) above zero, and g(5) minus g(2) above zero.
  Lower-bound dates, defined by the target range in real time, are dropped from the primary test; the declared
  m = 3 alternative is removed to save a trial.
- Threshold and outcomes, three-way: "front-concentrated" if the first test has p below 0.05; "level or duration
  pattern" if the second has p below 0.05; otherwise "indeterminate", in which case the H1 result is neither
  promoted nor relabelled and the report says the diagnostic lacked power.
- Precondition: code simulates the power of the difference test for the actual design before the test is run,
  and the figure is recorded in the freeze. If power against a gap of one quarter of g(2) is below one half, the
  diagnostic is reported as uninformative and carries no veto.
- Wording: "front-concentrated" is never reported as proof of an expectation error, and "level or duration
  pattern" is never reported as proof of a premium.

verdict: revise
