# Card adversary review (Fable): R2-credit-01

**Verdict: revise.** Of the two credit cards this is the one I would keep.

**Single strongest reason.** The core baseline leaves out the delinquency pipeline. Under the 180-day charge-off clock the card cites, accounts charged off this quarter were mostly already past due one or two quarters ago, and the Board publishes the card delinquency rate in the same release as the lagged target. The card says this rate "mechanically leads charge-offs", then places it only in the full baseline, where promotion needs just the registered sign and a non-negative out-of-sample R-squared. Against the core, any slow variable that correlates with the level of delinquency can "add". A pass over the core would not show that the squeeze adds to what a loss forecaster already has for free.

Inputs read: the card, `reviews/round2/R2-credit-01.citations.md`, SPEC.md sections 1 to 3, v4 sections 4 and 5, `round2/closed_hypotheses.yaml`. No data file was opened. Items marked [recall] are my recollection and were not fetched.

## 1. Is the target a genuine forecasting error?

- Claim level 3, a loss outcome against a statistical baseline. The card is clear that nothing here is a claim about mispricing. That matches the v4 5.2 cap on credit hypotheses.
- The target is "partly a nowcast": the target quarter ends about 11 days after the decision date. Monthly card-trust performance data exist but are paid or uncleared (the card says so). So "predictable beyond the baseline" is not "predictable beyond what lenders and loss forecasters know". The report must keep that distinction.
- Seasonal adjustment. The registered target is the Board's seasonally adjusted series. If the Board re-estimates its seasonal factors on the full history [recall, not verified], the target and the lagged target hold a two-sided filter. The not-seasonally-adjusted series with quarter-of-year intercepts is listed as an exploratory run. It should be the primary.
- Rule changes. The card recalls the 2005 bankruptcy law and the 2010 accounting change that brought securitised receivables onto bank balance sheets, and asks the builder to confirm the dates. These produce the largest one-quarter changes in the target for reasons unrelated to household cash flow. With the first scored origin being the 41st of 153, about 113 origins are scored (my arithmetic from the card's counts). Two or three such quarters can dominate the squared-error comparison. A rule for them must be registered before the target is loaded.

## 2. Does the baseline already contain the signal?

- See the strongest reason.
- The card lists what is missing from both baselines: revolving credit growth, lending standards, the nonprime share of balances, consensus loss forecasts. The Board staff model the card cites uses exactly the first three. The supply-side drivers of card losses are therefore uncontrolled.
- The delinquency series starts in 1991 by the card's account. The citation review could not check that date.

## 3. Stock versus flow

Flow. The fixed weights are a constant. No misuse.

## 4. Construct validity of the distributional split

- Population mismatch. The charge-off rate is balance-weighted across all bank card loans. Low-wage renters hold a minority of those balances [recall, qualitative]. A squeeze on that group maps weakly onto the aggregate rate.
- The level-2 evidence does not match the target. The citation review notes that the Philadelphia Fed result concerns the share of individuals with a delinquent card, uses market apartment rents and not CPI rent, and covers one episode; the minimum-wage paper's quoted sentence names no borrower group; the New York Fed post does not mention rent or renters.
- Pay leg. Fixed industry weights follow the spec 5.3 example. The card states that within-industry composition remains and that it withdraws in favour of R2-credit-02 if the code check flags it. CES payroll also excludes tips [recall, BLS Handbook of Methods], so the leisure-and-hospitality leg moves with statutory wage floors. The federal steps of 2007 to 2009 [recall] raised low-wage hourly pay growth, and so lowered the measured squeeze, while card losses were climbing. That is against the registered sign.

## 5. Effective sample size and testability

- 153 quarterly origins. The author expects the minimum detectable effect to exceed 0.109, against a plausible 0.03, and expects the card to be labelled untestable with free public data.
- Rule point for the director. v4 5.2 allows quarterly decision dates "only when no monthly predictor exists". Here the predictor is monthly and the outcome is quarterly. The card's reason (no monthly outcome in a cleared free source) is sensible but is not the exception the spec wrote. This needs an explicit ruling in the Gate 1 record.

## 6. Regime dependence and sign flips

The card lists six ways the sign could flip and registers that a negative sign in any subperiod fails the card. With six stated flip routes and three subperiods of about 51 origins each, the sign-stability clause is likely to fail whether or not the mechanism is real. The subperiod break at 2010-12 sits next to the 2010 accounting change.

## 7. Look-ahead, vintage and timing

- Holdout exposure. The author states that "while checking the Board release page it saw a few published charge-off values for 2024 to 2026 (holdout period), which were not used for any design choice". This is disclosed and I take the statement at face value. It is still an exposure of holdout target values by the designing agent. It must be logged against the holdout lock, and it weakens any later holdout look at this target.
- The charge-off series is snapshot vintage with a conservative 75-day lag and no archive of release dates. Bank restatements are in the series.
- CES inputs are latest vintage. The two industry series were reconstructed at the June 2003 NAICS conversion, when eating and drinking places moved from retail trade to leisure and hospitality [recall]; both legs of the pay measure are affected before then.
- Timing table: honest. No timing advantage over the aggregates; the lead is over the outcome only.

## 8. Licensing and feasibility

The target is cleared but not loaded. The ingestor must assign ids and check the label mapping in the Board's package. The citation verifier did not open any data table, which is correct.

## 9. Competing explanations

Underwriting and seasoning of earlier lending, borrower mix, lender forbearance and transfers in 2020 to 2021, and the two rule changes. The card names all of them. The denominator effect (borrowing to cope raises balances and lowers the rate) is also named.

## 10. Re-parameterisation of a closed test?

**No.** The target is a bank loss rate that no closed test used, at one quarterly step. The pay leg belongs to the family of C1's related concepts, as the card says, but with a different outcome there is no test to re-parameterise.

## 11. Is plausible_oos_r2 honest?

- Not above 0.05, labelled an assumption, with a stated range of 0.01 to 0.04, and the author predicts a power-gate fail.
- The citation review rates it "partly supported, as a bound only". Neither source concerns the bank credit card rate: one covers consumer-loan rates of bank holding companies, the other all-loan charge-offs of the largest 25. The benchmark in the first was not confirmed word for word as the random walk.
- "About a third of the panel's 0.09" is arbitrary. The 0.09 is a whole 237-series panel against a no-change forecast. This card's baseline already holds an own-lag term, the unemployment change and real pay growth, and the second source shows that the gain there is mostly unemployment and one crisis. I would put the supported value at 0.01 to 0.02.

## Overlap

- Same target, dates and baseline as R2-credit-02. I would keep **this card**. Its predictor is a distinct concept that is not employment growth by construction, and the rent leg has some level-2 support.
- If the code composition check flags this card and the author's withdrawal rule takes effect, R2-credit-02 should be run in its low-wage share form, not as registered. See that review.
- Same squeeze concept as R2-rates-04 (which uses total private pay and an unemployment target). This card is the better home for the concept.

## Required changes before this card is registered

1. Put the delinquency pipeline in the core baseline (for example, the last published one-quarter change in the card delinquency rate in place of aggregate real pay growth), and accept the shorter sample that follows.
2. Make the not-seasonally-adjusted target with quarter-of-year intercepts the primary.
3. Register now, before any target load, the treatment of the 2005 and 2010 rule-change quarters, with dates confirmed from primary sources.
4. Obtain and record the director's ruling on quarterly decision dates under v4 5.2.
5. Log the holdout exposure.
6. State in the card that the outcome population is balance-weighted and that the split maps onto a minority of it.
