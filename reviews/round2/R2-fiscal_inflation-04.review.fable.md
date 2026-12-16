# Card adversary review (Fable): R2-fiscal_inflation-04

**Verdict: reject.**

**Single strongest reason.** The card adds nothing the set does not already hold, and its one new claim has no support. Its Stage A target is identical to R2-fiscal_inflation-01. Its predictor is the same construct as R2-rates-03 (relative wage bill of leisure and hospitality against total private) with the orientation reversed and a 12-month window. The new claim is that the relative growth of one sector's payroll moves national rent inflation beyond the aggregate labour cycle. The only source for the labour-to-rent link is about the aggregate labour market, and the citation review finds that the card overstates it. The card's own open risks say that "the distributional increment may be nil" and that the author "would not freeze both" this card and card 01.

Inputs read: the card, `reviews/round2/R2-fiscal_inflation-04.citations.md`, SPEC.md sections 1 to 3, v4 sections 4 and 5, `round2/closed_hypotheses.yaml`. No data file was opened. Items marked [recall] are my recollection and were not fetched.

## 1. Is the target a genuine forecasting error?

Stage A only, claim level 3, same target as R2-fiscal_inflation-01. It inherits that card's construction flaw: the change in a 12-month rate over three months contains last year's same-window 3-month change, known at the decision date and absent from the baseline.

## 2. Does the baseline already contain the signal?

- The core baseline holds the 12-month unemployment change, so the aggregate cycle is controlled at the core level. That is correct design.
- The aggregate wage bill is only in the full baseline.
- Because the published evidence is for the aggregate channel, the baseline holds the part of the story that has support, and the predictor is left with the part that has none.

## 3. Stock versus flow

Flow. The relative wage bill has a secular drift, since the sector's share has risen over the decades [recall]. No trailing-mean adjustment is registered.

## 4. Construct validity of the distributional split

- "Leisure and hospitality is an industry, not an income group; some of its workers are not low-income renters" (card's open risk). The link from the sector to renters is the card's inference; the citation review says the same.
- Scale. The sector's production-worker wage bill is a small part of the total [recall]. For its growth relative to the total to move national rent inflation, its workers would have to be the marginal renters nationally. Nothing cited shows that.
- Hours are missing, and CES payroll excludes tips [recall, BLS Handbook of Methods].
- The mechanism text says rent "responds more to labour-market tightness than other core components". The citation review finds the source says rent pass-through is about equal to non-housing core services and larger only than core goods. The mechanism wording must be corrected whatever happens to the card.

## 5. Effective sample size and testability

Plausible 0.02 against a quoted 3-month minimum detectable effect near 0.08. The author expects a fail and gives the card's use as "the equivalence bound and the comparison with card 01".

## 6. Regime dependence and sign flips

- The card says the sign is "predicted positive in every regime". That sits badly with sector cyclicality. In a goods-led recession the relative low-wage payroll rises while rent inflation slows [recall], which is the opposite sign. R2-rates-03, by the same lab, lists this as its first flip condition for the same predictor.
- The 2020 collapse and 2021 rebound are the one episode that fits: the 12-month relative growth swings strongly positive on base effects just as rent inflation takes off [recall]. The card's flip 2 acknowledges that the rent surge had other causes.
- So the registered sign is supported by one confounded episode and contradicted by the ordinary recession pattern.

## 7. Look-ahead, vintage and timing

- Latest-vintage, benchmark-revised employment. Benchmark revisions are largest at turning points [recall], so the wage-bill legs hold information learned after the decision date. The card states the limitation.
- The sector series was reconstructed at the June 2003 NAICS conversion.
- Timing table: honest. Earlier than the CPI, no advantage over payrolls.

## 8. Licensing and feasibility

Store series only. No issue.

## 9. Competing explanations

The aggregate cycle, household formation and transfers in 2021, home-buying by renters in easy-credit periods (named by the card), and the secular drift.

## 10. Re-parameterisation of a closed test?

**No.** The card belongs to C1's low-wage income family and says so. The target is CPI rent inflation at three months with no Treasury leg at all, so neither the target nor the horizon matches a closed test.

Separate point for the code check: this card labels its concept `low_wage_sector_payroll_share_growth`, while R2-rates-03 labels the same construct `low_wage_earnings_growth_gap`. A label-based family check will not see them as one family. The labels must be unified whether or not this card survives.

## 11. Is plausible_oos_r2 honest?

- Not above 0.05, labelled a judgment, and the author predicts a fail.
- 0.02 is not supported. It is positioned "below this lab's vacancy card (0.03)", which is an internal anchor, not evidence. The one mechanism source is aggregate, prints no coefficients, and was overstated. The card's own argument (the aggregate cycle is in the baseline, so the increment is only the distributional part) points to a value near zero. I would put it at or below 0.01.

## Overlap

- Same Stage A target as R2-fiscal_inflation-01: keep **R2-fiscal_inflation-01**.
- Same predictor as R2-rates-03: keep **R2-rates-03**.
- Together with R2-rates-01 and R2-rates-03 this would be a third outcome tried against one predictor family (core CPI, unemployment, rent). That is a forking path the trial ledger would have to carry. The card itself asks the director to count the family as one.
- If the director wants the comparison the author describes, it fits as one pre-listed exploratory run under R2-fiscal_inflation-01 (swap the predictor, same re-specified target), not as a separate card.
