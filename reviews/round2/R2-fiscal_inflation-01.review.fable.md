# Card adversary review (Fable): R2-fiscal_inflation-01

**Verdict: revise.** This is the best-grounded card of the ten: a documented measurement lag, a real literature, an honest why-not-priced paragraph. It still has a design flaw that can produce a false pass.

**Single strongest reason.** The Stage A target and its core baseline are misaligned. The target is the change in 12-month rent inflation over the next three months. As the card says, that equals the coming 3-month log change minus the 3-month log change of the same calendar months a year earlier, "which is known at t". That known term enters the target with a coefficient of minus one and is in neither baseline. The three core terms also restrict the own-history of a very smooth series to one misaligned lag. A persistent predictor that correlates with rent momentum, which vacancy tightness does by the card's own mechanism, can then pass by recovering own-history information the baseline threw away. That would not show that vacancy adds anything.

Inputs read: the card, `reviews/round2/R2-fiscal_inflation-01.citations.md`, SPEC.md sections 1 to 3, v4 sections 4 and 5, `round2/closed_hypotheses.yaml`. No data file was opened. Items marked [recall] are my recollection and were not fetched.

## 1. Is the target a genuine forecasting error?

- Stage A is a genuine outcome, correctly described as not a consensus surprise. See the strongest reason for its construction.
- Rent of primary residence is one component. The Fed reacts to it through shelter (rent plus owners' equivalent rent, built from the same rent sample per the citation review) only after the 1983 move to rental equivalence. Before then its weight in the index was small [recall]. For 1961 to 1982 Stage A is not "the aggregate the Fed reacts to" in the v4 5.2 sense.
- Stage B (level 4, hawkish sign) is conceded: the card says the honest prior is that it is priced, cites the Fed Chair's statement, and expects a power-gate fail. Its untouched segment, 1961 to 1983, is exactly the period in which rent mattered least for policy and the rent index was most biased. A sign-match requirement there is close to a coin flip.
- The Stage B macro summary is the lagged change in rent inflation. That is not what the Fed responds to. If Stage B is kept, the macro summary should be core CPI.

## 2. Does the baseline already contain the signal?

- See the strongest reason. The fix is simple: make the target the forward 3-month log change of the rent index (rent has little seasonality; a one-sided seasonal term like the rates cards use would cover the rest), with the last two 3-month changes and the 12-month rate as the core baseline.
- Whether tightness is spanned by the labour cycle is for the gate. The card says so.
- Published index rounding. CPI indexes were published to one decimal before 2007 [recall]. On the low index base of the 1960s and 1970s this puts noise into 3-month changes of the rent index and into the lagged-target term, which induces negative serial correlation that a restricted baseline handles poorly.

## 3. Stock versus flow

The card labels the vacancy rate a flow. It is a stock ratio (vacant units over the rental stock) and a state variable. The label is wrong. In substance the spec's stock rule is aimed at wealth and income shares that are valuation-driven and revised; this is a non-revised survey rate, and taking it against its own trailing mean is the right treatment. Record it as a state variable and apply IVX, as the card already proposes.

## 4. Construct validity of the distributional split

- There is no distributional split. The predictor is a national housing-market slack measure. The distributional content lies in the incidence of the outcome (rent is bottom-weighted, which the citation review confirms). That is acceptable for a "bottom-weighted price pipeline" at level 3. A pass would not show that household distributional stress predicts anything, and the report must not say it does.
- A national vacancy rate averages very different local markets, and the survey has sampling error (0.143 point on 6.0 percent in 2022 Q3 per the card). The two citations for the vacancy-to-rent mechanism itself (Rosen and Smith; Gabriel and Nothaft) were not fetched by the verifier.

## 5. Effective sample size and testability

- A quarterly predictor held constant across three monthly origins, with an expected AR(1) above 0.9, over a handful of national vacancy cycles [recall]. The card flags the step-function problem and asks the power simulation to use the measured persistence. Agreed, and the gate must do that or it will overstate power.
- Plausible 0.03 against a quoted 3-month minimum detectable effect near 0.08. The author expects a fail.

## 6. Regime dependence and sign flips

- The card's flip 3 (the index omitted rent increases at tenant turnover before 1978) attacks the very channel being tested. The citation review adds that the source says "substantial bias remained until 1985", and that its figures are for the CPI-W tenant rent index. So the measurement problem covers the whole first subperiod and reaches into the second.
- Rent controls in 1971 to 1973 are recalled by the card, not sourced.
- The card treats a later start date as "not a permitted lever after the fact". This is before the fact. v4 5.2 asks for the longest history the predictor and target "honestly support". A start date chosen now on measurement grounds is legitimate, costs power, and should be decided by the director and logged as a design version. Leaving the early sample in and then failing the sign-stability clause for a measurement reason would be an uninformative fail.

## 7. Look-ahead, vintage and timing

- The vacancy series is as published and not revised. Good.
- Timing table: the predictor is published after the CPI for the quarter's last month. The card's explanation (six-month repricing and slow lease turnover give a lead longer than the release lag, and "if the lead is shorter than the release lag the card fails") meets v4 5.3. At the monthly origins the value is between about six weeks and four and a half months old.
- The 2020 collection problem is a recollection.

## 8. Licensing and feasibility

Store series only. No issue.

## 9. Competing explanations

Own momentum of the rent index (the strongest reason), the labour cycle, catch-up to general inflation (in the baseline), and supply from completions. The card names the last three.

## 10. Re-parameterisation of a closed test?

**No.** The predictor is a Census housing-unit rate with no wage or price component. The Stage A target is a CPI rent outcome. The Stage B target is a 3-month return on a different financing leg. None of the three coordinates matches C1, C2 or their variants.

## 11. Is plausible_oos_r2 honest?

- Stage A, 0.03. Not above 0.05, labelled a judgment, and the card says plainly that no out-of-sample test of the vacancy rate was found. The only direct analogue (a new-lease rent index) implies about 0.07 in 2018 to 2023 and about -0.05 before the pandemic; the citation review confirms the arithmetic and notes the target there differs. Two subsamples of opposite sign from one short evaluation window do not support "under half the upper bracket". I would call 0.03 the top of a defensible range and 0.01 to 0.02 the centre. The citation review rates it "partly supported".
- Stage B, 0.01 at three months. Moot, since the card expects a fail and drops to Stage A only. The "Management Science 2019" attribution was not confirmed.
- Unsourced statements in why_not_priced (San Francisco and Boston Fed forecasts; the Zillow index start) were flagged by the verifier and should be sourced or removed.

## Overlap

Same Stage A target as R2-fiscal_inflation-04. I would keep **this card**. Its predictor has a mechanism with its own literature, and its author ranks it above the other.

## Required changes before this card is registered

1. Re-specify the Stage A target and core baseline as in section 2, so that everything known at the decision date about the rent index's own path is in the baseline.
2. Decide now, on measurement grounds, whether the primary sample starts where the rent index captures turnover increases, and log the decision as a design version.
3. Correct the stock-or-flow label.
4. Either drop Stage B or change its macro summary to core CPI. If it is kept, state that its untouched segment is the weakest period for the mechanism.
5. Source or remove the unsourced statements in why_not_priced; fetch the two mechanism citations.
6. State in the card that a pass is evidence about a price pipeline, not about household stress.
