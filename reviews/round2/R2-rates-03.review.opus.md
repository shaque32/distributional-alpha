# Card adversary review: R2-rates-03 (Opus half of the panel)

Reviewer: card_adversary_opus, Round 2 Wave R3, 2026-12-16.
Read: round2/cards/R2-rates-03.yaml, reviews/round2/R2-rates-03.citations.md, SPEC.md sections 1 to 3, revised_prompt_v4.md sections 4 and 5, round2/closed_hypotheses.yaml. I read the other Round 2 cards only to rule on overlaps. I opened no data file, power result, research note, other review or director prose. Every number below is quoted from the card or its citation review.

**Verdict: revise**

**Single strongest reason.** The test as registered does not isolate the distributional leg, and both of its other components push toward the opposite of the registered sign. S_flow is aggregate private wage-bill growth minus leisure-and-hospitality wage-bill growth, and it predicts unemployment through three components:
1. **The aggregate leg.** Aggregate private wage-bill growth enters with a coefficient of +1. Faster aggregate wage-bill growth goes with falling unemployment, so this leg gives a negative coefficient.
2. **Relative sector cyclicality.** The card lists this as its first flip reason. When goods-producing jobs fall faster than consumer-service jobs, S_flow falls while unemployment rises, which also gives a negative coefficient.
3. **The leisure-and-hospitality leg.** Only this leg can deliver the registered positive sign.

The Stage A core baseline holds only unemployment terms. It contains neither the aggregate wage bill nor payroll growth. So the core test mostly measures the aggregate payroll cycle, whose sign the card did not register. A positive coefficient could then be carried by 2020 to 2021, the one episode in which the low-wage sector led, and that is the episode the winsorising rule is meant to neutralise.

**Re-parameterisation of a closed test (v4 section 4): No, but this is the closest card in the round.** The predictor concept label `low_wage_earnings_growth_gap` appears verbatim in C1's `related_predictor_concepts`, so the code check will flag it. The test still differs from C1 in every respect that matters:
- Target and horizon: a 3-month unemployment change in Stage A, and the 2-year zero over the one-month rate at 1 month in Stage B, against the 2-year over the 1-year at 12 months in C1. The v4 three-way identity (same concept, same target, same horizon) therefore fails.
- Measure: a CES wage bill, which falls when low-paid jobs are lost. C1 used the CPS first decile of employed full-time workers, which can rise when those jobs are lost.

The card cites no C1 estimate, and its sign orientation is the same as C1's. The Gate 1 record should say that Stage B runs only if Stage A passes, because Stage B on its own would be C1's mechanism on the same bond at a v4 horizon.

**Is plausible_oos_r2 honest? Mostly yes.** Stage A is 0.03 and Stage B is 0.01, and nothing above 0.05 is claimed. The citation review rates the Stage A anchor as partly supported:
- The Barnichon and Nekarda root mean squared errors are confirmed.
- "The gain fades at longer horizons" rests on a sentence about the SPF and Greenbook comparison, not the ARIMA and VAR comparison.
- Only the t+1 column was verified, not "one to two quarters".

Two further points weaken the anchor. Barnichon and Nekarda measure the gain against time-series benchmarks, while this card's core baseline already holds the unemployment gap and two lags. Their predictor is direct labour-flow data, which is not in the store. So 0.03 is at the generous end. It is labelled as a judgement, though, and that is acceptable.

## Attacks

1. **Is the target a genuine forecasting error?**
   - Stage A is a macro outcome (CPS unemployment). It is not a re-aggregation of the CES inputs, and the card is right to stress that. The consensus note is correct.
   - Stage B nets out carry but not roll-down. SPEC section 2 asks for both. The roll-down part, 2*y24(t) - (23/12)*y23(t) - (1/12)*y1(t), is known at t. Net it out of the target, or put it in the core baseline in place of the slope.

2. **Spanning.**
   - The full baseline holds the aggregate wage bill and payroll growth, so the gate may fire. The residualisation rule is stated in advance, which is good.
   - The core-baseline hole is described above.

3. **Stock vs flow.** The measure is a flow, and the card correctly calls it the composition-robust form that v4 5.3 asks for.

4. **Construct validity.**
   - Both legs are wage bills, so there is no per-worker composition bias. That is the best construction of the leisure-and-hospitality family in the round.
   - Leisure and hospitality is still an industry, not an income group.
   - Leaving out weekly hours misses cuts in hours. The card states this.

5. **Effective sample and testability.**
   - Monthly origins from 1964-08. Stage A uses overlapping 3-month windows.
   - The author expects the card to fail the power gate. The card quotes Round 1 minimum detectable effects of 0.092 for the three-month design and 0.035 for the one-month design, against plausible values of 0.03 and 0.01.
   - There are about nine post-war recessions, so leave-one-cycle-out removes a large share of the variance each time.
   - Conclusion: not testable as a confirmatory claim. A fail would still give an equivalence bound on the distributional leg, but only if that leg is isolated (see the revisions below).

6. **Regime dependence and sign flips.**
   - The flip reasons are honest, but the card gives no ex-ante argument for why the demand-from-the-bottom channel should beat sector cyclicality outside 2020.
   - SPEC section 1 treats a sign that flips without an ex-ante reason as a failure to generalise. The author should either state that reason now or expect a fail with the wrong sign.

7. **Look-ahead, vintage and timing table.**
   - The timing table is honest. The data come in the same release as the Stage A outcome, so there is no timing advantage, and the claim rests on content alone.
   - Vintage: CES employment is the latest vintage after benchmark revisions. Leisure and hospitality is a 2003 NAICS back-cast from SIC components (citation review, E2), so the untouched-segment predictor is not what a desk could have computed at the time.
   - Holdout boundary: the last Stage A target (unemployment for 2023-12) is published in January 2024. Harmonise this with the other domains.

8. **Licensing and feasibility.** Public BLS, Census CPS and Board series, all already in the store. No issue.

9. **Competing explanations.**
   - The card lists the main ones: sector cyclicality, coincidence with payrolls, the term premium and revised data.
   - Add one: in Stage B, unemployment-driven front-end returns are what Piazzesi and Swanson already document (cited by the card). A Stage B pass therefore has to beat the aggregate employment channel, not only the slope.

10. **Re-parameterisation.** No. See the ruling above.

11. **plausible_oos_r2.** Honest. See the ruling above.

## Overlaps
- **Against R2-rates-01** (same leisure-and-hospitality family, same Stage B target): **keep R2-rates-03 after revision.** It is composition-robust, and its main confounds push against the registered sign, so it is less prone to a false pass.
- **Against R2-rates-02** (same Stage B target): keep R2-rates-03.
- **Against R2-rates-04 and R2-fiscal_inflation-03** (same Stage A target, a 3-month unemployment change): the predictor concepts differ, so these are not duplicates. All three Stage A tests on this outcome should still sit in one Holm family.
- **Against R2-fiscal_inflation-04:** that card uses the same predictor with its sign flipped and a 12-month window, against a rent target. Count both in one family.

## Required before any freeze
1. Put the aggregate wage-bill growth B_priv (or total payroll growth) in the Stage A core baseline, replacing the second own lag. The coefficient on S_flow is then identified from the leisure-and-hospitality leg given the aggregate, which is the distributional claim. Do the same for the Stage B macro summary, or state why not.
2. Add a written ex-ante statement explaining why the low-wage leg should dominate sector cyclicality outside 2020. If the author cannot give one, register the expectation that the card will fail with the wrong sign.
3. Register the Stage B target net of roll-down, as described in attack 1.
4. Pre-register how 2020-03 to 2021-06 is reported, as a leave-one-out subsample alongside leave-one-cycle-out, since the sign may rest on it.
5. Harmonise the holdout boundary.
