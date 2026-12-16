# Card adversary review: R2-rates-02 (Opus half of the panel)

Reviewer: card_adversary_opus, Round 2 Wave R3, 2026-12-16.
Read: round2/cards/R2-rates-02.yaml, reviews/round2/R2-rates-02.citations.md, SPEC.md sections 1 to 3, revised_prompt_v4.md sections 4 and 5, round2/closed_hypotheses.yaml. I read the other Round 2 cards only to rule on overlaps. I opened no data file, power result, research note, other review or director prose. Every number here is quoted from the card or its citation review.

**Verdict: reject**

**Single strongest reason.** The predictor does not measure distributional stress. N is the 12-month growth of total-private average hourly earnings for production and nonsupervisory workers, minus its own 60-month mean. That group is about four-fifths of private payroll employment (footnote to BLS Table B-8, https://www.bls.gov/news.release/empsit.t24.htm, fetched 2026-12-16 from a stored copy). The title's "lower-paid workers" is therefore wrong, and N is aggregate wage growth measured against its trend. The card's own verified evidence says aggregate AHE does not improve inflation forecasts out of sample:
- Stock and Watson: relative RMSE of 1.03 or more in every sub-period.
- Knotek and Zaman: RMSEs "essentially the same".

The full baseline even drops its wage term "because N is itself the aggregate wage measure". A pass or a fail would tell us nothing about SPEC section 1's central question, and the run would use up a trial. The card's one distributional-looking idea is the error of reading a fall in real income as dovish in a price-squeeze regime. That idea lives only in the unsplit exploratory run R = N + P. Testing it properly needs a regime contrast with enough episodes, which v4 5.3 does not allow as a test term.

**Re-parameterisation of a closed test (v4 section 4): No.** The predictor concept (`nominal_earnings_growth_shortfall_vs_trend`) has no bottom-versus-middle gap, so it is not C1's concept. It has no income-weighted price index, so it is not C2's. The targets are also different: core CPI at 3 months, and the 2-year zero over the one-month rate at 1 month. The closed tests used the 2-year over the 1-year at 12 months. The card cites neither closed result.

**Is plausible_oos_r2 honest? Yes, and still generous.** Stage A is 0.01 and Stage B is 0.01, and nothing above 0.05 is claimed. The citation review confirms that the verified point estimate for AHE in inflation forecasting is zero or below. The card says so and labels 0.01 as a judgement.

## Attacks

1. **Is the target a genuine forecasting error?**
   - Stage A is a macro outcome. The consensus note is correct.
   - Before January 1983, CPI-U measured homeowner costs by the asset-price approach, which includes mortgage interest (BLS, https://www.bls.gov/cpi/additional-resources/treatment-owner-occupied-housing.htm, cited in R2-fiscal_inflation-01 and confirmed by its verifier). So 1970 to 1982 core CPI is partly an interest-rate series.
   - Stage B nets out carry but not roll-down. SPEC section 2 asks for both to be netted. The roll-down part, 2*y24(t) - (23/12)*y23(t) - (1/12)*y1(t), is known at t.

2. **Spanning.**
   - Wage growth against its trend is a lagging cycle indicator. The card's own first competing explanation says it restates lagged unemployment.
   - The Stage A full baseline holds unemployment and payrolls. The core baseline holds no slack term, so a cycle proxy can pass the core test.

3. **Stock vs flow.** A flow. Correct.

4. **Construct validity.**
   - There is no distributional split. The nominal-versus-price split is a decomposition of aggregate real wage growth, not a split by income group. See the strongest reason above.
   - The composition problem is acknowledged: the measure is not fixed-weight and rises when low-paid jobs are lost. The card says it "cannot be repaired within the store and should be dropped or run as exploratory". I agree with the author.

5. **Effective sample and testability.**
   - The design has monthly origins from 1970-02. The 60-month trend window costs five years of sample.
   - The author expects the card to fail the power gate, given the Round 1 minimum detectable effects the card quotes (0.035 and 0.092). With a plausible effect of 0.01 against those, it is untestable as a confirmatory claim.

6. **Regime dependence.** It is registered unconditionally, which is correct under v4 5.3. The card's own mechanism says the sign of the real-income signal depends on regime. That is why only N, with no regime term, is registered, and it is also why the registered test cannot tell us anything about the regime-dependent claim.

7. **Look-ahead and vintage.**
   - CES values are latest vintage, with benchmark revisions. The timing table is honest: there is no advantage of any kind.
   - Holdout boundary: the last Stage A target month, 2023-12, is published in January 2024. Harmonise this with the other domains and have code verify it.

8. **Licensing and feasibility.** Public BLS and Board series that are already in the store. No issue.

9. **Competing explanations.** The lagging cycle, a countercyclical term premium, industry mix, and a few dominant episodes (1979 to 1982, 2009 to 2012, 2021 to 2023). All are listed by the card, and together they make an uninformative outcome the most likely one.

10. **Re-parameterisation.** No. See the ruling above.

11. **plausible_oos_r2.** Honest. See the ruling above.

## Overlaps
- R2-rates-01 has the same Stage A target (3-month core CPI) and the same Stage B target. **Keep R2-rates-01.** Its predictor at least sets the lowest-paid sector against the aggregate.
- R2-rates-03 has the same Stage B target. **Keep R2-rates-03.**
- If the director wants the seed-2 idea on record, the unsplit R belongs in one exploratory slot of another card, not in a card of its own.
