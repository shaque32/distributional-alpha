# Card adversary review: R2-rates-04 (Opus half of the panel)

Reviewer: card_adversary_opus, Round 2 Wave R3, 2026-12-16.

Read:
- round2/cards/R2-rates-04.yaml
- reviews/round2/R2-rates-04.citations.md
- SPEC.md sections 1 to 3
- revised_prompt_v4.md sections 4 and 5
- round2/closed_hypotheses.yaml

The other Round 2 cards were read only to rule on overlaps. No data file, power result, research note, other review or director prose was opened. Every number is quoted from the card or its citation review.

**Verdict: reject**

**Single strongest reason.** This card asks a weaker version of the question in R2-fiscal_inflation-03. Both cards register the same test: a rent-led price squeeze on lower-income households predicts a rise in the unemployment rate over the next 3 months, with a positive sign and no Stage B. This card's version is weaker in three ways.
1. **The pay leg is not a low-wage measure.** Production and nonsupervisory workers make up about four-fifths of private payroll employment (BLS Table B-8 footnote, https://www.bls.gov/news.release/empsit.t24.htm, fetched 2026-12-16 from a stored copy). The pay leg is also not fixed-weight. Q_rent is therefore rent inflation minus aggregate wage growth.
2. **The core baseline holds only unemployment terms.** A pass against it could come from the policy-stance channel the card itself names: high rent inflation, Fed tightening, then rising unemployment. The only control for that channel is the slope term in the full baseline.
3. **It has no rates leg.** It is a rates-domain card with no market claim.

R2-fiscal_inflation-03 already holds energy relative inflation and payroll growth in its core baseline, and it defines its squeeze relative to core prices.

**Re-parameterisation of a closed test (v4 section 4): No.**
- Against C1: the predictor is a price-minus-pay squeeze, not a pay gap between the bottom and the middle.
- Against C2: there are no expenditure weights and no quintile split.
- The target is a 3-month change in the unemployment rate, not a 12-month Treasury return.
- Neither closed result is cited.

**Is plausible_oos_r2 honest? Yes.** The card claims 0.01 and calls it "a token for 'small if real'". The citation review supports it as a bound. One caveat, which the review flags: the Barnichon and Nekarda remark about "longer horizons" concerns the SPF and Greenbook comparison.

## Attacks
1. **Is the target a genuine forecasting error?** Stage A only, claim level 3. CPS unemployment is a clean macro outcome. The consensus note is correct.
2. **Spanning.** The full baseline holds all-items real pay growth, core and headline inflation, and payrolls. Q_rent differs from all-items real pay growth only by rent's deviation from all-items inflation. The spanning gate decides, and the residualisation rule is stated in advance. The core baseline does not hold any of these terms.
3. **Stock vs flow.** It is a flow, correctly labelled.
4. **Construct validity.**
   - The distributional content sits only in the mechanism: rent's larger budget share at the bottom (BLS, confirmed). The pay leg is aggregate.
   - The CPI rent index left out rent increases at tenant turnover until the end of 1977, and the bias was "substantial until 1985". The citation reviews of R2-fiscal_inflation-01 and -03 record this from the Philadelphia Fed source. The rent leg is therefore biased in the first two registered subperiods.
5. **Effective sample and testability.**
   - Monthly origins from 1965-02, with overlapping 3-month windows.
   - The author expects the card to fail the power gate. It quotes a Round 1 minimum detectable effect of 0.092 for the three-month design, against a plausible effect of 0.01.
   - The card cannot be tested as confirmatory.
6. **Regime dependence.**
   - CPI rent lags the cycle and peaks late in expansions. The card's own first flip reason says this would give the opposite sign.
   - Before 1984, high rent inflation coincides with the Volcker tightening (the card's open risk).
   - The registered positive sign has no ex-ante argument for why it should beat these effects.
7. **Look-ahead, vintage and timing table.**
   - The timing table is honest. Rent is published about ten days after the Employment Situation. The card claims a lead on content only.
   - The last target (unemployment for 2023-12) is published in January 2024. This should be harmonised with the other domains.
8. **Licensing and feasibility.** Public series already in the store. No issue.
9. **Competing explanations.** The card lists the policy-stance channel and the restatement of real wages. Both are live, and the core baseline does not control for either.
10. **Re-parameterisation.** No (ruled above).
11. **plausible_oos_r2.** Honest (ruled above).

## Overlaps
- **Against R2-fiscal_inflation-03** (same target concept, horizon, sign and squeeze idea): **keep R2-fiscal_inflation-03, after its revision.** That card has its own pre-1983 core-CPI problem, which must be fixed. Once fixed, its baseline and its relative-price construction make it the better test.
- **Against R2-credit-01** (rent minus low-wage pay against charge-offs): the targets differ, so this is not a duplicate. But R2-credit-01's pay leg is fixed-weight and low-wage, so it is the better-built rent-squeeze predictor.
- If a rent-versus-pay version is wanted on the unemployment target, run it as one exploratory run under R2-fiscal_inflation-03. Its first exploratory run, rent only, is already close.
