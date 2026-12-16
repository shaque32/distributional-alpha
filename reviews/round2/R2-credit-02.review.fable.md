# Card adversary review (Fable): R2-credit-02

**Verdict: reject** as registered. It is the alternate of R2-credit-01, and I would keep that card.

**Single strongest reason.** The predictor is low-wage employment growth by construction, and the author expects it to be spanned. The card says the cost of the wage-bill form is "a strong correlation with employment and unemployment by construction", that the spanning gate "may" fire, and that "what is left after residualising may be noise or may carry the opposite sign". The registered sign would then attach to a residual with no stated meaning. The baseline already holds the unemployment change, and the card's own reading of the forecasting literature is that if unemployment carries the labour-market information "the increment is zero".

Inputs read: the card, `reviews/round2/R2-credit-02.citations.md`, SPEC.md sections 1 to 3, v4 sections 4 and 5, `round2/closed_hypotheses.yaml`. No data file was opened. Items marked [recall] are my recollection and were not fetched.

## 1. Is the target a genuine forecasting error?

Same target as R2-credit-01, and the same points apply: claim level 3 only; partly a nowcast; the seasonally adjusted series may hold a two-sided filter [recall, not verified]; the 2005 and 2010 rule changes produce the largest one-quarter moves and need a rule registered before any load.

## 2. Does the baseline already contain the signal?

- See the strongest reason.
- As on R2-credit-01, the delinquency rate that mechanically leads charge-offs is only in the full baseline. The supply-side variables used by the Board staff model the card cites are in neither baseline.
- The residualisation rule regresses the predictor on the unemployment change, real pay growth, the change in the 1-year yield, core inflation and the rental vacancy rate. What survives is the sector mix of job losses plus rent. That could be a hypothesis, but it is not the one the card states.

## 3. Stock versus flow

Flow. No misuse.

## 4. Construct validity of the distributional split

- Composition in the spec 5.3 sense is handled: a wage bill, not a per-worker level.
- The registered measure is the absolute growth of the low-wage wage bill in rent units. It is not relative to the total. It therefore carries the whole aggregate cycle, which is why it is spanned.
- The exploratory "low-wage share form" (low-wage wage bill growth minus total private wage bill growth, no rent term) removes the aggregate cycle and is the cleaner distributional object. It is the same construct as the predictor of R2-rates-03 and R2-fiscal_inflation-04, with retail added.
- Hours are missing (stated). CES payroll excludes tips [recall, BLS Handbook of Methods].
- Population mismatch as on R2-credit-01: the charge-off rate is balance-weighted, and low-wage renters hold a minority of bank card balances [recall, qualitative].
- The citation review rates the minimum-wage evidence "partially": the quoted sentence names no borrower group.

## 5. Effective sample size and testability

153 quarterly origins; the author expects the minimum detectable effect to be far above the plausible 0.02 and expects the "untestable with free public data" label. The v4 5.2 question about quarterly decision dates with a monthly predictor applies here as on R2-credit-01.

## 6. Regime dependence and sign flips

- The card's flip 2: in goods-led recessions "losses can rise while the low-wage flow holds up".
- The card's flip 3: April 2020 "argues against the registered sign". Winsorising limits it and leave-one-cycle-out removes it.
- A positive sign in any subperiod fails the card. With two named episodes running against the sign, that clause is likely to bind whatever the truth.

## 7. Look-ahead, vintage and timing

- Vintage is worse here than on R2-credit-01, because employment enters the predictor directly. CES employment is benchmarked each year to unemployment-insurance tax records and the largest revisions come at turning points [recall]. The card states that "benchmark revisions to employment are therefore in the predictor". Turning points are when card losses move.
- The two industry series were reconstructed at the June 2003 NAICS conversion [recall].
- Holdout exposure. As on R2-credit-01, the author states that it saw "a few published charge-off values for 2024 to 2026 (holdout period)" on the Board release page and did not use them. This must be logged against the holdout lock.
- Timing table: honest. No timing advantage.

## 8. Licensing and feasibility

Target cleared, not loaded. Same ingest checks as R2-credit-01.

## 9. Competing explanations

The aggregate labour cycle (the main one), underwriting and seasoning, forbearance and transfers in 2020 to 2021, the rule changes. The card names them.

## 10. Re-parameterisation of a closed test?

**No.** The predictor is related to C1's concept family (low-wage earnings growth), as the card says. The target is a bank loss rate at one quarterly step, which no closed test used.

## 11. Is plausible_oos_r2 honest?

- Not above 0.05, labelled an assumption with a stated range of 0.00 to 0.03, and the author predicts a power-gate fail.
- The citation review rates it "partly supported, as a bound only". The step "labour-market information of this kind is worth about 0.04 in total" comes from an all-loan result for the largest 25 bank holding companies, and the review notes the paper describes the relevant model once as using the level of unemployment. "Half of that" is arbitrary.
- Since the core baseline already holds the unemployment change and the author expects spanning, the supported value is zero to 0.01.

## Overlap

- Same target, dates and baseline as R2-credit-01; the card says the two "must not both be confirmatory". I would keep **R2-credit-01**.
- If R2-credit-01 is withdrawn under its own composition rule, this card should take its place only with the low-wage share form as the registered predictor, with the rent term dropped or left to the baseline. That change must be made and logged before any target load, and the concept label must then be unified with R2-rates-03 and R2-fiscal_inflation-04.
- The exploratory target (one-quarter change in the card delinquency rate, the earlier link of the chain) is a better outcome for the mechanism than the charge-off rate. If a credit exploratory run is spent anywhere, that is a good place.
