# Card adversary review (Fable): R2-rates-02

**Verdict: reject.**

**Single strongest reason.** The registered predictor is not a distributional measure. It is the headline aggregate wage series (total private hourly earnings of production and nonsupervisory workers) against its own five-year mean. SPEC section 2 puts lagged aggregate releases in the baseline information set, so this predictor belongs in the baseline, not in the test. The card's own verified literature then puts its forecasting effect at or below zero. A pass would be an aggregate wage Phillips curve, and a fail would repeat Stock and Watson.

Inputs read: the card, `reviews/round2/R2-rates-02.citations.md`, SPEC.md sections 1 to 3, v4 sections 4 and 5, `round2/closed_hypotheses.yaml`. No data file was opened. Items marked [recall] are my recollection and were not fetched.

## 1. Is the target a genuine forecasting error?

- Stage A (3-month core CPI) is a genuine macro outcome and is correctly described as not a consensus surprise.
- The sample adds 1970 to 1976, which the cited studies' evaluation windows do not cover (the citation review notes the Stock and Watson hourly-earnings cells are blank before 1977). In those years wage growth ran above its trailing mean while inflation rose. A Stage A pass could come entirely from the wage-price dynamics of the 1970s. That is a known aggregate relation, claim level 3 at most, and it says nothing about household distributional stress.
- Before January 1983 official core CPI included mortgage interest costs [recall, BLS documentation], so the Stage A target moved mechanically with interest rates in 1970 to 1982. In the untouched segment Stage A and Stage B are then not independent.
- Stage B: as for the other rates cards, the card cannot separate a premium from an expectation error, and the predictor is a lagging cycle indicator (the card's own competing explanation).

## 2. Does the baseline already contain the signal?

- The full baseline has "no separate wage term: N is itself the aggregate wage measure". So no baseline plays the role of aggregate counterpart. The card tests an aggregate against baselines that lack that aggregate.
- N is a deviation from a trailing 60-month mean. In a secular disinflation the trailing mean lags, so N stays positive for years (and negative in an acceleration). N is then partly a slow inflation-regime indicator. The core baseline holds 12-month core inflation but not its deviation from a five-year mean, so that trend-following content is not spanned by the core.
- The spanning gate may fire through unemployment (pay growth lags the cycle). The residual would be wage growth not explained by slack and inflation. That is a wage-push term, still aggregate.

## 3. Stock versus flow

Flow. No misuse.

## 4. Construct validity of the distributional split

- Production and nonsupervisory workers are the large majority of private payroll employment [recall]. "Lower-paid workers" in the title overstates what the series isolates. There is no split.
- The distributional idea in the card is the decomposition of a real-earnings squeeze into a nominal part N and a price part P. The registered test uses only N. P is left to the baseline and the unsplit R is an exploratory run. The registered hypothesis therefore has no distributional content.
- Composition: the series is not fixed-weight, and the card states that if the composition check flags a mechanical cycle effect "the card cannot be repaired within the store and should be dropped or run as exploratory".

## 5. Effective sample size and testability

- Plausible 0.01 at both stages against quoted minimum detectable effects of 0.092 (three months) and 0.035 (one month). The author expects a power-gate fail.
- The 60-month trend window costs five years of sample and is inherited, not justified.
- The card lists three episodes (1979 to 1982, 2009 to 2012, 2021 to 2023) as carrying most of the variation in N.

## 6. Regime dependence and sign flips

One unconditional sign over 1970 to 2023. Section 2 above gives a mechanical reason the sign could hold in the 1970s and early 1980s (trend lag) that has no link to the stated mechanism. The card's own flip list (lagging indicator, pre-emptive tightening, transfers, mix effect) is candid and long.

## 7. Look-ahead, vintage and timing

- Latest-vintage CES with revised seasonal factors.
- Timing table: the predictor is a headline-table number with no timing advantage and no obscurity. The card says "probably priced". The only argument for a gap is an anecdote about one manager in 2022 whose source "was not re-fetched here", and it concerns R, not the registered N. Under v4 5.3 that does not amount to a why-not-priced case.

## 8. Licensing and feasibility

Store series only. CPI-U replaces the CPI-W of the Round 1 card because CPI-W is not in the store; stated.

## 9. Competing explanations

Listed by the card: lagging cycle indicator, countercyclical premium, mix effect, few episodes. Add the trend-lag artefact of section 2 and the mortgage-interest component of pre-1983 core CPI.

## 10. Re-parameterisation of a closed test?

**No.** The predictor is aggregate nominal pay growth against its own trend. It is not a gap between the bottom and the middle of the earnings distribution (C1), and it holds no income-weighted price index (C2). The targets and horizons also differ from every closed test. The card comes from H-automation_history-01, which was never run. Note that the exploratory runs on P and R bring a headline-CPI deviation in as a predictor of Treasury returns. That is not C2's predictor concept, but it is ordinary inflation, which was the reason C2's measure was spanned.

## 11. Is plausible_oos_r2 honest?

- Stage A, 0.01. Honest. The card says the verified point estimate is zero or below and calls 0.01 "the most that can be defended". The citation review supports every number.
- Stage B, 0.01. Same criticism as for R2-rates-01: the cited OLS single-predictor values against a constant are 0.09 percent, -1.72 percent and -0.40 percent, so 0.01 against a baseline that already holds the slope is generous. I would put it at or below 0.005.
- Nothing above 0.05 is claimed.

## Overlap

- Same Stage A and Stage B targets as R2-rates-01, same Stage B target as R2-rates-03.
- I would keep neither R2-rates-01 nor this card. If forced to choose between the two, R2-rates-01 at least uses a relative measure.
- The N, P and R decomposition is worth keeping as a descriptive table in whatever rates card survives. It does not need its own card or its own trials.
