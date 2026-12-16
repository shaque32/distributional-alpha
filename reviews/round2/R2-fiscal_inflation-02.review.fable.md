# Card adversary review (Fable): R2-fiscal_inflation-02

**Verdict: reject.**

**Single strongest reason.** The card is untestable by construction, and its author says so. It has about 200 monthly origins from 2007. The card quotes a minimum detectable effect near 0.27 for a longer 3-month design, against a plausible effect of 0.01. The leave-one-cycle-out clause deletes 2019-07 to 2022-02, which is the only episode with large variation in the predictor and the one the seed forbids the card to lean on. The author writes that the seed's condition "cannot be met". A fail with an equivalence bound that wide says nothing about the hypothesis.

Inputs read: the card, `reviews/round2/R2-fiscal_inflation-02.citations.md`, SPEC.md sections 1 to 3, v4 sections 4 and 5, `round2/closed_hypotheses.yaml`. No data file was opened. Items marked [recall] are my recollection and were not fetched.

## 1. Is the target a genuine forecasting error?

- Stage A only, claim level 3. The change in 12-month core CPI inflation is a genuine outcome and is correctly described as not a consensus surprise.
- The target has the same construction problem as R2-fiscal_inflation-01: the change in a 12-month rate over three months contains last year's same-window 3-month change, which is known at the decision date and is not in the baseline.

## 2. Does the baseline already contain the signal?

- The card expects the spanning gate to matter and puts food-at-home inflation and the 12-month unemployment change in the core baseline for that reason.
- The unemployment control is too short. Programme caseloads lag the unemployment rate by years, not months [recall]. A 12-month change in unemployment does not span caseload-driven growth in benefits; the level of unemployment and longer lags would. So the registered control does not deliver "a rise that is not explained by rising unemployment".
- Benefit indexation resets once a year on past food costs [recall]. A 12-month growth rate then carries a step each year that the food-inflation term only partly matches.

## 3. Stock versus flow

Flow. No misuse.

## 4. Construct validity of the distributional split

- The split unit is programme eligibility, which is a fair proxy for the bottom of the income distribution.
- Two programmes only. The card says the measure "understates the transfer flow" and that TANF withdrawals are block-grant drawdowns by states, "lumpy and only loosely tied to cash reaching households".
- Scale. The mechanism needs two programmes to move national core inflation by an amount detectable at three months. The card's one macro citation is about all US income transfers in 2020 to 2021, which is far broader, and its micro citation is a one-off tax rebate (the citation review calls it an analogy). Nothing cited supports an effect of this flow at this scale.
- The card does not document what the SNAP withdrawal line records (benefits issued or retailer settlements). That decides whether the series leads or coincides with spending.

## 5. Effective sample size and testability

Covered in the strongest reason. The author also notes that with two subperiods and about 200 origins "the full threshold is very hard to reach at any effect".

## 6. Regime dependence and sign flips

- The card's flip 1 predicts a negative sign when transfers rise because unemployment is rising, and a positive sign otherwise. In a sample from 2007 there are, by the card's own account, too few episodes for an interaction. What is left is roughly one slack-driven expansion of benefits and one legislated expansion during the pandemic [recall], with opposite predicted signs. A single registered sign over those two is not a test of the mechanism.
- Legislated changes are public months before the cash moves (card's flip 3).

## 7. Look-ahead, vintage and timing

- This is the one card in the set with a real timing advantage: the statement is published the next business day, ahead of the Employment Situation and the CPI. The card makes no market claim, so the advantage is not used for anything.
- The deflator is one month older than the cash flow at the decision date. Minor.

## 8. Licensing and feasibility

- The dataset is cleared but not loaded.
- The citation review confirms the line names only for 2005-10-03. The later line names in the construction were not verified, and the layout changes listed on the dataset page do not concern these lines. The mapping across renamed categories is the whole predictor; it rests on the author's own API reads.

## 9. Competing explanations

Automatic stabilisers, indexation, announcement effects, and the much larger untargeted transfers of 2020 to 2021 that are not in the predictor but moved at the same time.

## 10. Re-parameterisation of a closed test?

**No.** The predictor is Treasury cash paid under two programmes. The target is a core CPI outcome at three months. Nothing matches C1, C2 or their variants, and H-fiscal_inflation-01 was never run.

## 11. Is plausible_oos_r2 honest?

Yes. 0.01 is labelled a judgment that "may be zero", and the author states before the gate that the card fails it by a wide margin. The citation review finds the value "not contradicted, but not derived from a source", and notes that the statement about small real growth outside 2020 to 2021 is unsourced. Nothing above 0.05 is claimed.

## Overlap

No direct overlap. Its exploratory target (3-month unemployment change) is the Stage A target of R2-rates-03, R2-rates-04 and R2-fiscal_inflation-03.

## Recommendation

Do not spend a trial. If the director wants the "untestable with free public data" label and the minimum detectable effect on record, the power gate alone provides them: it reads no targets and is not a trial. The card's open risk names the data that would make the hypothesis testable (a monthly means-tested transfer series back to the 1960s or 1970s). That sentence is the useful output of this card.
