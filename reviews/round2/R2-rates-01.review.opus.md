# Card adversary review: R2-rates-01 (Opus half of the panel)

Reviewer: card_adversary_opus, Round 2 Wave R3, 2026-12-16.
Read: round2/cards/R2-rates-01.yaml, reviews/round2/R2-rates-01.citations.md, SPEC.md sections 1 to 3, revised_prompt_v4.md sections 4 and 5, round2/closed_hypotheses.yaml. The other nine Round 2 cards were read only to rule on overlaps. I opened no data file, power result, research note, other review or director prose. Every number below is quoted from the card or its citation review. None was computed here.

**Verdict: revise**

**Single strongest reason.** As registered, a Stage A pass would not show anything about the bottom of the wage distribution. S_wage has a cyclical component that comes from composition, and it enters through both legs. First, the total-private average is not fixed-weight, so it rises when low-paid jobs are lost. The card names this as its mechanism (2). Second, the leisure-and-hospitality average rises when that sector's lowest-paid workers are laid off. The net sign of this component is unknown, and core inflation falls in downturns. The Stage A core baseline, which promotion rests on, holds three inflation terms and no slack term. A recession proxy of either sign can therefore pass the core test. The full baseline does hold slack, but promotion only asks that the out-of-sample R-squared against it be not below zero, which is a weak guard.

**Re-parameterisation of a closed test (v4 section 4): No.** The predictor concept is in C1's family: `low_wage_wage_growth_gap` is listed under C1's `related_predictor_concepts`, so the code check will flag it. But the three-way identity in v4 section 4 does not hold:
- Target: Stage A is core CPI, and Stage B is the 2-year zero over the one-month rate, not the 2-year over the 1-year.
- Horizon: 3 months and 1 month, not 12.
- Measure: a CES fixed-industry series, not the CPS first decile of weekly earnings.
- Stage B is gated by a Stage A test that C1 never had.

The card does not cite C1's estimate and does not reverse C1's sign. One caveat for the Gate 1 record: Stage B on its own is the nearest thing in the round to C1's mechanism on the same bond, moved to a v4 horizon. It must never run unless Stage A passes.

**Is plausible_oos_r2 honest? Yes.** Stage A is 0.02 and Stage B is 0.01. Nothing above 0.05 is claimed. The citation review confirms every bounding number and notes two extraction caveats (the OLS and Bayesian column mapping in Gargano et al., and the Table 6 row layout). If anything, 0.02 is generous. The closest published analogue, aggregate average hourly earnings, has an out-of-sample R-squared at or below zero in every Stock and Watson sub-period. So 0.02 is the top of a range centred on zero. The card says this itself.

## Attacks

1. **Is the target a genuine forecasting error?**
   - Stage A is a macro outcome (level 3). The card says correctly that it is not a surprise relative to consensus.
   - Defect: before January 1983, CPI-U measured homeowner costs by the asset-price approach, which includes mortgage interest costs. This is BLS documentation (https://www.bls.gov/cpi/additional-resources/treatment-owner-occupied-housing.htm), cited in R2-fiscal_inflation-01 and confirmed by that card's citation verifier. Core CPI contains shelter, so from 1965 to 1982 the Stage A target (and its lag terms) is partly an interest-rate series that moves with the policy path. That is about a third of the Stage A sample. A predictor correlated with the policy cycle can pass or fail there for reasons that have nothing to do with wages.
   - Stage B is the excess holding-period return over the one-month rate. That nets out carry, but not roll-down. SPEC section 2 asks for the return net of carry and roll-down. Both are known at t: 2*y24(t) - (23/12)*y23(t) - (1/12)*y1(t). The core slope term (y24 - y3) only proxies for this.
   - Reporting the unconditional mean as premium, as the card does, is right.

2. **Spanning.**
   - The full baseline holds the aggregate counterpart (12-month AHE growth), unemployment, payrolls, headline, energy and slope. The spanning gate and the pre-stated residualisation rule are adequate.
   - The real hole is the core baseline: three inflation terms and no slack or cycle term. Yet the card's own competing explanations put "cycle proxy" first.

3. **Stock vs flow.** Correct: a 12-month growth gap is a flow. It is highly persistent at monthly frequency, so IVX and the conservative standard-error rule are binding, not optional.

4. **Construct validity and composition.**
   - Leisure and hospitality is an industry, not an income group. The card says so.
   - The total-private production and nonsupervisory leg covers about four-fifths of private payroll employment. I checked this in the footnote to BLS Table B-8, https://www.bls.gov/news.release/empsit.t24.htm, fetched 2026-12-16 from a stored copy. So S_wage is, in effect, the lowest-paid sector against nearly everyone. That reading is acceptable.
   - Composition effects of opposite sign sit in the two legs (see the strongest reason). The spec 5.3 composition check cannot separate them. The card admits it has no fixed-weight total to fall back on.
   - Statutory minimum-wage steps move the low-wage leg with no demand content. This is a confound of unknown sign for core CPI.

5. **Effective sample and testability.**
   - Monthly origins run from 1965-02 to 2023-10. Stage A overlaps at 3 months, and the non-overlapping regression uses every third origin.
   - The card quotes Round 1 minimum detectable effects of 0.035 (one-month design) and 0.092 (three-month design). Both are well above its plausible values, and the author expects the card to fail the power gate.
   - Stage B runs only if Stage A passes, so the joint chance of a Stage B confirmation is below either stage's power.
   - The card notes that 1979 to 1982 dominates the variance of both targets.
   - Conclusion: this is not testable as a confirmatory claim on the card's own numbers. Its value is the equivalence bound from a long sample.

6. **Regime dependence and sign flips.**
   - The card is registered unconditionally. The inflation-constraint flag is a reported subsample, which is correct under v4 5.3.
   - The listed flip reasons are honest.
   - One consequence the card does not draw: the Stevenson regime (zero lower bound, 2009 to 2015) is a period of low variance in 2-year returns. The Stage B estimate will therefore be dominated by high-variance years, mostly in the untouched segment, rather than by the regime that motivated the seed.

7. **Look-ahead, vintage and timing table.**
   - The timing table is honest: no timing advantage over payrolls, about ten days ahead of the CPI, and a claim to content only.
   - Vintage: CES values are latest-vintage. Leisure and hospitality in its NAICS form is a 2003 reconstruction from SIC components (citation review, E2). So the predictor before 2003, including the whole untouched segment, is a back-cast built with later industry definitions. It is not what a desk could have computed.
   - The one-sided seasonal rule for the NSA CPI is sound and uses no future data.
   - Holdout boundary: the last Stage A target month is 2023-12, which is published in January 2024. The fiscal and credit cards end where the target is published before 2024-01-01. Code must check this against the lock's definition, and the convention should be the same across cards.

8. **Licensing and feasibility.** BLS and Board series are public and already in the store. No issue.

9. **Competing explanations.**
   - The card lists the main ones: cycle proxy, industry mix, wage floors, term premium and revised data.
   - Add the pre-1983 mortgage-interest content of core CPI.
   - On the term premium: ACM is cleared, so any Stage B pass should come with a registered expected-path versus premium decomposition. ACM should be used only to decompose the result, not as a predictor. My understanding is that ACM estimates come from a model fitted to the whole history, so they are not point-in-time.

10. **Re-parameterisation.** No. See the ruling above.

11. **plausible_oos_r2.** Honest. See the ruling above.

## Overlaps
- R2-rates-02 has the same Stage A and Stage B targets. **Keep R2-rates-01.** Rates-02's predictor has no distributional split.
- R2-rates-03 is in the same leisure-and-hospitality family and has the same Stage B target. **Keep R2-rates-03 (after its revision) ahead of this card.** It uses the composition-robust wage bill that v4 5.3 prefers, and its main confound (sector cyclicality) pushes against its registered sign rather than toward a false pass. If the director wants a core-CPI leg as well, carry this card only after the revisions below.
- Family count: R2-rates-01, R2-rates-03, R2-fiscal_inflation-04, R2-credit-01 and R2-credit-02 all draw on the same CES leisure-and-hospitality series. They should be counted as one family.

## Required before any freeze
1. Put a slack term in the Stage A core baseline: for example, replace the second own lag with the 12-month change in the unemployment rate. Register it now.
2. Start Stage A where core CPI (target, lags and the 12-month term) is measured under rental equivalence, or use a core concept that stays the same across the sample if the store has one. Stage B can keep its 1965 start and untouched segment.
3. Register the Stage B target net of the roll-down known at t, which is -(23/12) times the change in y23. Alternatively, put the exact carry-and-roll-down term in the core baseline in place of the slope.
4. Pre-state the composition-check outcome rule: if the check flags a mechanical cycle effect, the card is withdrawn in favour of R2-rates-03.
5. Harmonise the holdout boundary convention with the other domains.
