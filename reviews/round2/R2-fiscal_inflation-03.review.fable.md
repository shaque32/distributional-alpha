# Card adversary review (Fable): R2-fiscal_inflation-03

**Verdict: revise, and run only as exploratory.** If the defect below is not fixed, reject.

**Single strongest reason.** The predictor subtracts official core CPI, and before January 1983 official core CPI contained mortgage interest costs [recall, BLS documentation of the asset-price approach]. For the first 25 years of the sample the predictor therefore moves inversely with the policy rate for a mechanical reason: when rates rise, measured core inflation rises, and "necessity relative inflation" falls. Rising rates are followed by rising unemployment. In the largest episode of the sample (1979 to 1982) this pushes the coefficient against the registered sign whatever households did. The card discusses the pre-1978 rent-index bias but not this, and its first two subperiods both contain contaminated years.

Inputs read: the card, `reviews/round2/R2-fiscal_inflation-03.citations.md`, SPEC.md sections 1 to 3, v4 sections 4 and 5, `round2/closed_hypotheses.yaml`. No data file was opened. Items marked [recall] are my recollection and were not fetched.

## 1. Is the target a genuine forecasting error?

Stage A only, claim level 3. The 3-month change in the unemployment rate is a genuine outcome and is correctly described as not a consensus surprise. The card registers no rates leg, so it cannot reach level 4 in Round 2. The card is clear about that.

## 2. Does the baseline already contain the signal?

- The core baseline is the best-built of the three unemployment-target cards: lagged target, energy relative inflation, and payroll growth. The predictor must add to the ordinary energy shock.
- The card's two caveats are right: headline minus core contains food, so the full baseline can span the food half, and core contains shelter. The spanning gate decides. The author did not compute it.
- The card discloses that the predictor is close to the non-energy part of a control that sat in C2's baseline. See section 10.

## 3. Stock versus flow

Flow. No misuse.

## 4. Construct validity of the distributional split

- No income weights and no split. The distributional content is that rent and food at home take larger budget shares at the bottom, which the citation review confirms. Equal weights are a convention, as the card says.
- Before the mid-1980s the rent half is biased down. The citation review notes the source says "substantial bias remained until 1985", so the bias reaches into the second subperiod, not only the first as the card states.
- The food half is dominated by supply shocks in the 1970s that coincide with oil shocks (the card's open risk). The energy term is the control. Whether it is enough is an empirical question the card cannot answer in advance.

## 5. Effective sample size and testability

- Plausible 0.01 against a quoted 3-month minimum detectable effect near 0.08. The author expects a fail.
- The card argues the value of running the gate is the equivalence bound from close to 790 origins. That argument only holds if the predictor means the same thing across the sample. With the pre-1983 contamination it does not.

## 6. Regime dependence and sign flips

- The card states that the sign flips when necessity prices rise because bottom-end demand is strong, that the two cases "cannot be separated by a registered regime variable with enough episodes", and that it therefore registers one sign and treats the opposite as a fail. That is honest and it is the right way to register it.
- The consequence is that the test measures a net of two opposing mechanisms. A fail does not rule out the disinflationary squeeze; it says the net was not positive. The equivalence bound is a bound on the net. The report must say that.

## 7. Look-ahead, vintage and timing

- Timing table: honest. Every input is in the CPI release, published after the Employment Situation for the same month. The claim is a multi-month lead, not speed.
- The unemployment rate is latest vintage (stated).
- CPI indexes are not revised, which is why the pre-1983 definition is still in the series.

## 8. Licensing and feasibility

Store series only. No issue.

## 9. Competing explanations

Reverse causation through cyclical rent (named by the card), oil shocks (named), monetary policy inside the subtracted term (not named, see the strongest reason), and food supply shocks.

## 10. Re-parameterisation of a closed test?

**No**, but this is the card closest to C2. It is the same family of idea (a price squeeze at the bottom). The predictor is not C2's income-weighted first-minus-fifth quintile basket: it has no income weights, excludes energy and is defined relative to core. The target is the unemployment change at three months, not a 12-month Treasury return, so neither the target nor the horizon matches.

Conditions:
1. No Treasury-return target may be attached to this predictor in Round 2. With a return target it would be C2's concept at a new horizon, and the disclosed closeness to C2's baseline control would make that a re-parameterisation in substance.
2. C2's wrong-sign result must stay uncited. The card says it was not used to choose the sign. The sign here does coincide with what a reader of C2 might try next, so label the card author-informed.

## 11. Is plausible_oos_r2 honest?

Yes. 0.01 is called "generous", with zero "a live possibility". The citation review supports the anchor (the Kilian and Vigfusson summary column) and notes two things: the "JBES 2013" attribution was not confirmed, and the step from energy to rent and food is the author's reasoning. The source is a secondary summary and concerns oil and GDP. Nothing above 0.05 is claimed.

## Overlap

- Same Stage A target as R2-rates-03 and R2-rates-04.
- Against R2-rates-04, I would keep **this card**: better core baseline, longer sample, no wage-composition problem.
- Against R2-rates-03, I would keep R2-rates-03 for the confirmatory shortlist. It tests a flow, and it has a rates leg.

## Required changes before any run

1. Remove the pre-1983 contamination by a rule fixed now. Either start the sample when core CPI is on rental equivalence, or replace the subtracted term with a series whose definition is constant over the sample. Log the choice as a design version.
2. Correct the statement of the rent-index bias to match the source (until 1985).
3. State in the card that the test is of a net effect and that the equivalence bound applies to the net.
4. Register it as exploratory. It has no rates leg and, by the author's expectation, no power.
5. Add the condition in section 10 on Treasury-return targets.
