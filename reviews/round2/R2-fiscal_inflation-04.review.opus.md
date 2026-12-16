# Card adversary review: R2-fiscal_inflation-04 (Opus half of the panel)

Reviewer: card_adversary_opus, Round 2 Wave R3, 2026-12-16.

Read:
- round2/cards/R2-fiscal_inflation-04.yaml
- reviews/round2/R2-fiscal_inflation-04.citations.md
- SPEC.md sections 1 to 3
- revised_prompt_v4.md sections 4 and 5
- round2/closed_hypotheses.yaml

I read the other Round 2 cards only to rule on overlaps. I opened no data file, power result, research note, other review or director prose. Every number is quoted from the card or its citation review.

**Verdict: reject**

**Single strongest reason.** The card's distinctive claim has no support. Both systematic forces in its predictor push against the registered sign, and it duplicates tests the round already has.

1. **The citation does not support the mechanism.** The card's mechanism rests on the Kansas City Fed bulletin, quoted as saying that rent "responds more to labour-market tightness than other core components". The citation verifier finds the source says the opposite. Rent pass-through is "just as large as" pass-through to non-housing core services, and larger only than core goods.

2. **Both systematic forces in g work against the registered sign.** g is leisure-and-hospitality wage-bill growth minus total private wage-bill growth.
   - The aggregate leg enters with a coefficient of -1, so faster aggregate payroll growth, which raises shelter demand, lowers g.
   - Relative sector cyclicality also works against it. Leisure and hospitality is less cyclical than goods-producing jobs outside 2020, so g rises in downturns while rent inflation falls afterwards.
   - The core baseline holds the change in unemployment but not the aggregate wage bill.

3. **It duplicates other cards.** It has the same Stage A target as R2-fiscal_inflation-01, whose author says both should not be frozen. It uses R2-rates-03's predictor with the sign reversed and a 12-month window.

**Re-parameterisation of a closed test (v4 section 4): No.** The predictor belongs to C1's low-wage income family, and the card declares this. But the target, a 3-month change in CPI rent inflation, is not a Treasury return. There is no Treasury leg. The measure is a CES wage bill, not the CPS first decile. No C1 estimate is cited. The sign is not a reversal of C1's: it is a different outcome with its own mechanism.

**Is plausible_oos_r2 honest? Borderline.**
- The card claims 0.02, below 0.05. The numbers it cites are confirmed.
- But its scaling chain runs from Kishor's pandemic-window market-rent increment (0.07, author's arithmetic) through card 01's internal 0.03.
- The pre-pandemic counterpart of the Kishor figure is negative (-0.05).
- The mechanism citation is overstated (see above).
- An honest central value is about zero, and the card does not say that as plainly as its siblings do.

## Attacks
1. **Is the target a genuine forecasting error?** This is Stage A only, at claim level 3. The target has a design flaw: y = pi12(m+3) - pi12(m) contains a known base-year term, the 3-month change a year earlier, and the core baseline does not include it. The same flaw is in R2-fiscal_inflation-01. The target also uses CPI rent from 1965. The rent index left out turnover rent increases until 1977, and the bias was "substantial until 1985" (citation review, item 8). That affects the first two registered subperiods.
2. **Spanning.** The full baseline holds the aggregate wage bill W_P, payrolls and unemployment, so the gate may fire. The residualisation rule is pre-stated. The core baseline is the problem (see strongest reason).
3. **Stock vs flow.** It is a flow and is composition-robust, as a wage bill should be.
4. **Construct validity.** Leisure and hospitality is an industry, not a group of renters (the card says so). The step from low-wage payroll growth to rental demand rests on the overstated citation.
5. **Effective sample and testability.** Monthly origins run from 1965-03. The author expects a power-gate fail: the card quotes a three-month minimum detectable effect near 0.08 against its plausible 0.02. The card cannot be tested as confirmatory.
6. **Regime dependence.** The sign is "predicted positive in every regime", but there is no ex-ante argument that the low-wage leg outweighs the two opposing forces. In 2020 the relative payroll collapse was followed by a rent surge, which also opposes the sign (the card's flip reason 2).
7. **Look-ahead, vintage and timing table.** CES employment is latest vintage. Leisure and hospitality before 2003 is a NAICS back-cast from SIC components. The timing table is honest: the release precedes the CPI, and the claim rests on content.
8. **Licensing and feasibility.** Public BLS series, already in the store. No issue.
9. **Competing explanations.** The aggregate labour cycle. Credit-driven tenure switching, which the card raises as a flip reason. Household formation after 2020.
10. **Re-parameterisation.** No (see the ruling above).
11. **plausible_oos_r2.** Borderline (see the ruling above).

## Overlaps
- Against R2-fiscal_inflation-01 (same Stage A target): **keep R2-fiscal_inflation-01.**
- Against R2-rates-03 (same predictor, sign reversed, different target): **keep R2-rates-03 (after revision).** Count both in the leisure-and-hospitality family with R2-rates-01, R2-credit-01 and R2-credit-02.
- If the director wants the low-wage-income-to-rent link on record, it fits as one exploratory run under R2-fiscal_inflation-01, with the aggregate wage bill added to the baseline.
