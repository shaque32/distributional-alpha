# Adversarial review: H-consumer_credit-05 (version 1)

- Reviewer: card adversary, model fable (claude-fable-5-2)
- Date: 2026-12-15
- Read: hypotheses/H-consumer_credit-05.yaml, reviews/H-consumer_credit-05.citations.md, SPEC.md sections 1 to 3. Nothing else.
- Independence: the card's author is the same model as this reviewer. Treat agreement between us as weak evidence.
- Items marked "recollection" are my memory of the historical record. I ran no code and loaded no data. They are leads for the code to confirm, not findings.

## Attacks

### 1. Is the target a market forecasting error net of premia and carry?
No, and the card says so. The target is the four-quarter change in the bank credit card charge-off rate, measured against a statistical baseline. There is no price, spread, return, factor model or consensus forecast. Spec section 2 allows only levels 4 to 6 as alpha claims, and spec H2 is about excess returns of lender equities and consumer-sector spreads. The card records that every market input it would need (lender returns, consumer asset-backed or high-yield spreads, consensus loss forecasts) is paid or unlicensed. So a pass cannot be promoted and the gap cannot be closed by revision. Lenders and their analysts forecast losses from account-level roll rates; beating a public-data regression says nothing about whether they are surprised.

### 2. Does the baseline already contain the signal?
The baseline is reasonable for a public-data exercise but is weaker than what a lender knows.
- Senior loan officer survey standards are left out because they are not in the catalog, not because they are unavailable. They are the standard leading indicator for consumer losses and they are free. A baseline without them is not the spec baseline.
- No household debt service or card interest rate term. The first evidence quote names rising borrowing costs alongside inflation; the baseline has only the change in the 2-year yield.
- CPI rent trails market rents by many months (the card's own competing explanation 4). By the time s rises, the squeeze it measures is about a year old and the 30-day delinquency rate in the baseline has had time to register it. The lag works against any increment.
- The decision date falls at about the time the quarter-q rate is published and the card uses rates only through q-1. That is honest, but it means the target c(q+4) - c(q) has an unobserved starting point, and part of any measured "forecast" is a nowcast of c(q). The registered test should use c(q+4) - c(q-1), the change from the last observed value.

### 3. Stock vs flow
No misuse. s and m are flows. The target is a ratio with loans outstanding in the denominator, so fast balance growth lowers it mechanically; the credit-growth terms in the baseline cover that only partly.

### 4. Construct validity of the distributional split
There is no split, by the card's own field (split_unit aggregate for s).
- s is national CPI rent growth minus pay growth for a group the card describes elsewhere as most private employees. Nothing in it is measured for renters or for lower-income households. The distributional content is narrative only.
- The populations do not match. The target is dollar-weighted charge-offs at all commercial banks. Lower-income renters hold a small share of bank card balances, so a real effect on them could be invisible in the target, and a visible movement in the target need not come from them.
- m does not measure what the mechanism describes. The mechanism says transfers and tax refunds are the cash used to stay current or cure. m is SNAP, WIC, TANF and SSI withdrawals. It leaves out refunds and refundable credits, includes in-kind benefits, and includes a programme whose recipients have little card credit.
- K marks an era, as the card concedes, and inside the registered sample (from 1991) it is on for only the early 1990s and 2021 onward.

### 5. Effective sample and testability
- About four loss cycles (card's own count). After a walk-forward burn-in the out-of-sample window holds about two, 2008 to 2010 and 2022 to 2023, and the author knew both.
- Minimum detectable out-of-sample R-squared of 0.20 on 31 annual observations before burn-in. A fail is weak evidence of absence and a pass rests on two episodes.
- The interaction term is close to unidentified. The fail condition "negative coefficient in either K state" needs observations with s clearly positive while K = 1. Recollection: in the early 1990s rent and pay grew at similar rates, and in 2021 through most of 2022 pay growth exceeded CPI rent growth because CPI rent lagged, so s was negative while charge-offs had already turned up from their 2021 low. The registered origins stop at 2022 Q3. If that is right, the K = 1 state contains almost no positive-s origins, the 2022 to 2023 "fit" that motivates the card lies mostly after the registered sample, and the origins inside it are wrong-signed.
- Recollection: charge-offs rose through the mid-1990s with unemployment falling and rent growth at or below pay growth. That would be a second cycle with the wrong sign, attributed to supply.
- The m trial has about 16 observations, one dominant episode and a strike the card concedes (2013). The card labels it exploratory; I agree and would not run it as a registered trial at all.

### 6. Regime dependence and unpredicted flips
- The card predicts no flip for losses, which is clear. But the forbearance and stimulus period distorts the s test as well as the m test: charge-offs were pushed to a low in 2021 and then normalised, and that normalisation coincides with the rent catch-up. The card offers results "with and without" origins 2020 Q1 to 2021 Q4 without saying which is the registered result. That is a forking path.
- "Borrowing to cope" (sign-flip condition 4) pushes losses beyond the horizon. Together with the 180-day charge-off clock it leaves the four-quarter horizon little room: the squeeze has to lead first missed payments by about two quarters.

### 7. Look-ahead and vintage
- The charge-off release is revised and has no vintage archive; the card uses final-vintage data with the lag rule. The start date (1991 Q1) is unverified.
- Structural breaks in the target that the card does not mention, both by recollection and both to be confirmed from the release notes. (a) The 2005 bankruptcy law change pulled filings forward, which spiked card charge-offs in late 2005 and depressed them through 2006; a four-quarter change straddles both. (b) For most of the sample a large share of card receivables was securitised off balance sheet and so outside Call Report charge-offs; the 2010 accounting change brought them back on, a level break inside the 2008 to 2010 cycle that the leave-one-cycle-out test leans on.
- The first two evidence items are from a November 2026 post describing 2022 onward. The author formed the hypothesis after reading an account of the period that follows the development sample. The card admits knowledge of the 2022 to 2026 path; this is the concrete instance.
- The regime reading (core CPI 2.9 percent) is marked "not raw-verified" by the card itself.

### 8. Licensing and feasibility
All inputs are free federal data. The charge-off release has no catalog entry yet. The test is feasible. The market side is not: no licensed source for any level 4 object.

### 9. Competing explanations
The card's list is good. Add: the 2005 bankruptcy reform and the 2010 consolidation as non-economic drivers of the target; lender underwriting standards (the omitted survey); and the first-stage problem that CPI rent is itself a lagging cyclical series, so s may be unemployment with a delay.

## Citations
All seven items pass, but through a summarizing reader that does not return raw page text and sometimes serves a stored copy; the card's own last open risk says the quotes still need the code check. Item 4 is "partially": the source's adjustment is about score migration, and "credit supply and mix" is the card's reading. More important, the card states in its last evidence entry that no source read shows that either predictor forecasts charge-offs. The evidence supports the definitions and the timing, not the claim.

## Registered test I would accept for freezing
None. Reasons: (1) there is no market-implied expectation and no licensed way to obtain one, so the test cannot bear on a market error; (2) the predictor is an aggregate, so the test cannot bear on distributional stress; (3) with about four cycles and breaks in the target series, neither a pass nor a fail would be decisive. Freezing is for at most three confirmatory hypotheses and this cannot be one of them.

What would change that: a licensed market target for H2 (factor-adjusted lender equity returns or consumer-sector spreads), plus a predictor measured for renters or lower-income borrowers and not for the nation.

If the director keeps the idea as an exploratory first-stage check, the minimum I would ask before it touches target data is: s only, with the interaction dropped; target c(q+4) - c(q-1), credit card charge-off rate, not seasonally adjusted; horizon 12 months from the last observed quarter; sign positive; the card's baseline plus loan officer survey standards once catalogued and pre-declared indicators for the 2005 to 2006 and 2010 breaks; one stated primary sample (I would take all origins through 2022 Q3 including 2020 to 2021, with the exclusion as a robustness line); walk-forward out-of-sample R-squared, one-sided Clark-West, the more conservative of non-overlapping and Hodrick-corrected estimates, IVX; pass only if out-of-sample R-squared is above zero, p is below 0.05 after the family correction, and the result survives leaving out each loss cycle. The m trial is not run. Any result is labelled level 3 and exploratory.

## Verdict
Single strongest reason: the target is not a market price and cannot be made one with the lab's licensed data, and the predictor is not a distributional measure, so no outcome of the registered test bears on the central question.

verdict: reject
