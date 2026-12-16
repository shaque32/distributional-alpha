# Card adversary review: R2-fiscal_inflation-03 (Opus half of the panel)

Reviewer: card_adversary_opus, Round 2 Wave R3, 2026-12-16.
Read: round2/cards/R2-fiscal_inflation-03.yaml, reviews/round2/R2-fiscal_inflation-03.citations.md, SPEC.md sections 1 to 3, revised_prompt_v4.md sections 4 and 5, and round2/closed_hypotheses.yaml. I read the other Round 2 cards only to rule on overlaps. I opened no data file, power result, research note, other review or director prose. Every number below is quoted from the card or its citation review.

**Verdict: revise**

**Single strongest reason: before 1983 the subtracted core-CPI leg is partly an interest-rate series.**
- Until January 1983, CPI-U priced homeowner costs by the asset-price approach, which includes mortgage interest. The source is the BLS page cited in R2-fiscal_inflation-01 (https://www.bls.gov/cpi/additional-resources/treatment-owner-occupied-housing.htm), confirmed by that card's citation verifier.
- Core CPI contains shelter. So from 1958 to 1982, about a third of the registered sample, the core leg of s(t) rises when mortgage rates rise, and s(t) falls mechanically.
- In those years mortgage rates rise when the Fed tightens, and unemployment then rises. That builds in a policy-driven relation with the opposite sign to the registered one.
- The first registered subperiod (1958 to 1979) must match the sign, and it is the one most affected.

On top of this, the citation verifier records that the CPI rent bias at tenant turnover was "substantial until 1985". That affects the rent half of the predictor in the first two subperiods. No target has been loaded yet, so the fix can still be registered honestly now.

**Re-parameterisation of a closed test (v4 section 4): No. The card is in C2's family, and the director should record that.**
- The predictor is a bottom-weighted relative price. The card says it is close to the non-energy part of C2's baseline control. It belongs to the same idea as C2's `income_weighted_inflation_gap`, even though the concept strings do not match in code.
- The target is the 3-month change in unemployment, not the 12-month 2-year-over-1-year Treasury return, and the horizon is 3 months, not 12. So the three-way identity in v4 section 4 fails.
- No C2 estimate is cited.
- The card says its sign comes from the demand mechanism and not from C2's wrong-sign result. That cannot be verified, but nothing in the card contradicts it.

**Is plausible_oos_r2 honest? Yes.**
- The card claims 0.01 and calls it "generous", noting that zero is a live possibility.
- Its anchor, the oil-price-to-GDP literature, is confirmed by the citation review. That review notes the source is a VoxEU column, and the "JBES 2013" attribution was not confirmed.
- The step from oil to rent and food is the author's own reasoning, and the card labels it that way.

## Attacks
1. **Is the target a genuine forecasting error?** Stage A only, claim level 3. CPS unemployment is a clean macro outcome, and the consensus note is correct.
2. **Spanning.**
   - The card is candid. Headline, core and energy inflation together largely span the food half: headline minus core minus the energy contribution is roughly food.
   - So once the full baseline is in, what remains is mostly the rent half, rent relative to core. That is close to the card's own first exploratory run.
   - The spanning gate and the pre-stated residualisation rule are adequate.
3. **Stock vs flow.** The predictor is a flow. Correct.
4. **Construct validity.**
   - The split is by item, not by household. The distributional content comes from the budget shares (BLS, confirmed): rent is more than 10.9 points higher in the first quintile than in the fifth, and food at home is 11.1 against 7.1.
   - The equal weights were fixed without looking at data, which is acceptable.
   - Measurement problems on both legs before 1983 and 1985 (see above).
5. **Effective sample and testability.**
   - The card cites close to 790 overlapping monthly origins.
   - The author expects a power-gate fail. The card quotes a Round 1 minimum detectable effect near 0.08 against its plausible 0.01.
   - Moving the start to 1984 or 1986 roughly halves the origins and pushes the minimum detectable effect higher.
   - It is not testable as a confirmatory claim. Its value is an equivalence bound for the disinflationary squeeze channel. That bound is worth having only if the sample measures the construct.
6. **Regime dependence.**
   - The card registers one sign and treats the opposite sign as a fail. That is the right discipline.
   - The card notes that the reverse case pushes against its sign: rent bid up by a strong low-wage labour market, with Stock and Watson's cyclical sensitivity of housing confirmed.
   - So the likely outcome is a fail, and a wrong-sign fail would be uninformative about the demand channel.
7. **Look-ahead, vintage and timing table.**
   - The NSA CPI indexes are not revised.
   - Unemployment and payrolls are latest vintage, as stated.
   - The timing table is honest: the inputs are published after the Employment Situation, and the claim is a lead of several months, not speed.
   - The last origin is defined by publication before 2024-01-01, which is consistent with the lock.
8. **Licensing and feasibility.** Public BLS and Census CPS series, in the store. No issue.
9. **Competing explanations.**
   - The 1973 to 1975 and 1979 to 1981 food and rent moves coincide with oil shocks. Energy is in the core baseline, which is good.
   - Add the mortgage-interest channel described above. It is a policy-stance proxy hidden inside the predictor.
10. **Re-parameterisation.** No (see the ruling above).
11. **plausible_oos_r2.** Honest (see the ruling above).

## Overlaps
- **Against R2-rates-04** (same target concept, horizon, sign and rent-squeeze idea): **keep R2-fiscal_inflation-03 after revision.** Its core baseline already holds the energy shock and payroll growth, and its predictor is defined relative to core prices. R2-rates-04's pay leg is aggregate wages (about four-fifths of private payrolls) and its core baseline holds only unemployment terms.
- **Against R2-rates-03** (same target, different concept): not a duplicate. Count all Stage A unemployment tests in one family.
- **Against R2-credit-01** (rent squeeze, different target): not a duplicate.

## Required before any freeze
1. Fix the pre-1983 core problem. Either start the sample where both ends of the 12-month core change are measured under rental equivalence (1984-01 or later, and 1986 if the rent-bias end date of 1985 is adopted), or replace the core leg and the core baseline terms with a constant-concept series if the store has one. Code should verify which.
2. Report the pre-start years as a non-test subsample, not as a sign-match clause.
3. Correct the evidence item that cites Kilian and Vigfusson as "JBES 2013". The opened page names CEPR DP 8980 (2012).
