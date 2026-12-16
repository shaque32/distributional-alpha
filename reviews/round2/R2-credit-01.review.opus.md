# Card adversary review: R2-credit-01 (Opus half of the panel)

Reviewer: card_adversary_opus, Round 2 Wave R3, 2026-12-16.

Read:
- round2/cards/R2-credit-01.yaml
- reviews/round2/R2-credit-01.citations.md
- SPEC.md sections 1 to 3
- revised_prompt_v4.md sections 4 and 5
- round2/closed_hypotheses.yaml

The other Round 2 cards were read only to rule on overlaps. No data file, power result, research note, other review or director prose was opened. Every number below is quoted from the card or from its citation review.

**Verdict: revise**

**Single strongest reason.** The horizon sits inside the charge-off clock, so the card's own mechanism has almost no room to work. The card registers a one-quarter-ahead change in the charge-off rate, and its mechanism uses the 180-day rule (FFIEC policy, confirmed). Accounts charged off in quarter q reach 180 days past due during q. At the end of q-1 they were therefore already past due, and they are counted in the Board's card delinquency rate for q-1. That rate is published in the same release as c(q-1) and is available at the decision date. So by the decision date, the squeeze's effect on c(q) has already passed into published data. The paths that do not go through that pipeline are minor ones: bankruptcy charge-offs, cure rates, recoveries and the denominator.

The delinquency rate appears only in the full baseline, from 1991. That causes two problems:
- A pass against the core baseline would mostly show that the squeeze proxies the published pipeline.
- The full-baseline clause, which requires an out-of-sample R-squared of at least zero, would then very likely remove that pass.

The design therefore tests the hypothesis where it is least able to show anything.

**Re-parameterisation of a closed test (v4 section 4): No.**
- The target is a bank loss rate that the lab has never loaded. Every closed test targeted Treasury returns.
- The horizon is one quarter, not 12 months.
- The pay leg belongs to C1's family of low-wage wage growth, and the card asks for a ruling on this. But here it is combined with rent and aimed at a different outcome, so the v4 identity fails.
- Nothing from C1 or C2 is cited.

**Is plausible_oos_r2 honest? Yes, at the generous end.** The card claims 0.03, with a stated range of 0.01 to 0.04 and a ceiling of 0.12. The citation review confirms every Kim and Son and Guerrieri and Welch number. Two of its caveats matter: Kim and Son's random-walk benchmark was not confirmed word for word, and neither source covers the card charge-off rate.

The step "a third of the macro panel's 0.09" is a stated assumption. It is generous. The core baseline already contains the unemployment change, which Guerrieri and Welch show carries most of the macro gain. In their sample ending in 2007, the best model does worse than the random walk.

## Attacks
1. **Is the target a genuine forecasting error?** It is a level-3 loss outcome, not a market error. The card says so plainly, and v4 5.2 caps credit at level 3. The consensus note is correct.
2. **Spanning.** The delinquency pipeline is the decisive spanning variable (see the strongest reason). The other full-baseline terms are reasonable: charge-off level, the change in the 1-year yield, core CPI and vacancy. The residualisation rule is stated in advance.
3. **Stock vs flow.** It is a flow. Correct.
4. **Construct validity and composition.**
   - Fixed 1984 industry weights over leisure and hospitality and retail answer the between-industry problem, as v4 5.3 asks.
   - Within-industry composition is still there: layoffs of the lowest-paid workers raise average hourly earnings. In downturns this lowers the squeeze while losses rise, which pushes against the registered sign. It can cause a false fail, never a false pass.
   - The card's rule to withdraw in favour of R2-credit-02 if the composition check fires is therefore stricter than it needs to be. I would replace it with "report the check; it does not withdraw the card".
5. **Effective sample and testability.**
   - There are 153 quarterly origins, and scoring starts at the 41st. Three subperiods of roughly 50 origins each.
   - Leave-one-cycle-out over about four cycles.
   - The author expects a power-gate fail. The card quotes a Round 1 minimum detectable effect of 0.109 for a design with more origins, against its own 0.03.
   - Two target breaks are noted by the author but not verified: the 2005 bankruptcy law and the 2010 accounting change for securitised receivables. In first differences, each produces a pair of large outliers of opposite sign, and the target is not winsorised. With about 113 scored origins, these quarters could drive the comparison of out-of-sample MSE.
   - Conclusion: it cannot be tested as a confirmatory claim.
6. **Regime dependence.** No interaction term, which is correct. The flip reasons are honest. CPI rent lags and peaks late in expansions (flip reason 1), which works against the sign around downturns. In 2020 to 2021, transfers and forbearance broke the link (flip reason 4).
7. **Look-ahead, vintage and timing table.**
   - The primary target is the Board's seasonally adjusted series at its latest vintage. Seasonal factors estimated on the full history put future information into the lagged-target term c(q-1) - c(q-2) at each decision date. The card already lists the non-seasonally-adjusted series with quarter-of-year intercepts as exploratory run 3. Make that the primary specification and use the adjusted series as the robustness check.
   - The 75-day conservative lag is sensible, but release dates before about 2000 are undocumented. Code should check them.
   - The 1984 weights come from latest-vintage, NAICS-reconstructed employment, so they could not have been computed in 1985. This is minor.
   - The author saw some charge-off values from the 2024-2026 holdout (stated). Any later holdout look at this card is author-informed.
   - The timing table is honest.
8. **Licensing and feasibility.** The Board charge-off release is public and cleared but not yet loaded. The label mapping must be checked. Feasible.
9. **Competing explanations.** Supply-side loosening (NY Fed and Board notes, confirmed). The bankruptcy and accounting rule changes. Borrowing to cope (the denominator). Forbearance. All are listed, and none is controlled in the core baseline.
10. **Re-parameterisation.** No (see the ruling above).
11. **plausible_oos_r2.** Honest but generous (see the ruling above).

## Decision-date rule
v4 5.2 allows quarterly decision dates "only when no monthly predictor exists". Here the predictor is monthly and the outcome is quarterly. The card's justification is the outcome frequency, which is a natural reading, but the rule does not literally cover this case. The director should rule on it in the Gate 1 record.

## Overlaps
- **Against R2-credit-02** (same target, horizon, baseline and sample): **keep R2-credit-01.**
  - Its predictor is less spanned by the core unemployment term.
  - Its known composition bias can only cause a false fail.
  - R2-credit-02's wage bill is mostly low-wage employment growth, which the core unemployment change already carries.
- **Against R2-rates-04 and R2-fiscal_inflation-03** (rent-squeeze family, different targets): these are not duplicates. This card has the best-built pay leg of the three.

## Required before any freeze
1. Fix the mechanism-horizon mismatch in one of two ways. Either:
   - make the primary target the one-quarter change in the Board card delinquency rate (from 1991 Q1; this is R2-credit-02's exploratory run 2) and keep charge-offs as exploratory, or
   - move the charge-off target to a horizon beyond the delinquency pipeline, with the published delinquency change in the core baseline.

   Either option shortens or weakens the sample. Accept that and record it.
2. Make the non-seasonally-adjusted target with quarter-of-year intercepts the primary specification.
3. Verify the 2005 and 2010 break dates without loading the target. Register now how those quarters are handled, using the same dummies in both nested models.
4. Replace the composition-withdrawal rule as described in attack 4.
