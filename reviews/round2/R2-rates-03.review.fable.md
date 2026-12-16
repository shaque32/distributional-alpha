# Card adversary review (Fable): R2-rates-03

**Verdict: revise.** This is the card I would keep from the rates family, but not as written.

**Single strongest reason.** The registered Stage A sign is contradicted by the card's own flip conditions in every kind of recession it names, and the card names no episode in which the positive sign should hold. In a goods-led recession the relative low-wage flow rises as unemployment rises (the card's flip 1). In the one services-led collapse, 2020, the stress measure peaks just as unemployment peaks and unemployment then falls over the next three months [recall]. Both give a negative coefficient. Unless the author can say in advance where the positive sign is expected, the test is set up to fail on sign for a reason known before any target is loaded, and that fail would say nothing about the mechanism.

Inputs read: the card, `reviews/round2/R2-rates-03.citations.md`, SPEC.md sections 1 to 3, v4 sections 4 and 5, `round2/closed_hypotheses.yaml`. No data file was opened. Items marked [recall] are my recollection and were not fetched.

## 1. Is the target a genuine forecasting error?

- Stage A (3-month change in the unemployment rate) is the cleanest Stage A target in the rates set. It comes from the household survey while the predictor comes from the establishment survey, and it has no definition break of the kind core CPI has before 1983. It is correctly described as not a consensus surprise.
- The published rate is rounded to one decimal and carries sampling error [recall]. At three months this is tolerable. It would not be at one month, so the horizon lever is not free for this card.
- Stage B: the core baseline holds the 12-month change in unemployment, which is better than R2-rates-01 and R2-rates-02. The card still cannot separate a countercyclical premium from an expectation error, and says so.

## 2. Does the baseline already contain the signal?

- The Stage A core baseline is two own lags and an unemployment gap. It holds no payroll or wage-bill term. The predictor's first leg is the total private wage bill (jobs times hourly pay), which is close to aggregate payroll growth. The stress measure can beat the core through that aggregate leg alone. The aggregate counterpart sits only in the full baseline, where promotion needs just the sign and a non-negative R-squared.
- Strong aggregate payroll growth is followed by falling unemployment. Through the aggregate leg the coefficient is again pushed negative, against the registered sign.
- Initial claims, a standard leading indicator of unemployment, are in neither baseline. State this as missing.

## 3. Stock versus flow

Flow. No misuse. There is a level issue instead: the leisure and hospitality share of private employment has risen over the decades [recall], so the measure has a non-zero mean and a slow drift unrelated to stress. No trailing-mean adjustment is registered.

## 4. Construct validity of the distributional split

- With a 6-month window the wage-bill gap is dominated by relative employment growth, not relative pay. It is a sectoral employment-share shift. The card names the Abraham and Katz type objection itself ("recalled, not fetched"). It is not a household distribution measure, and "low-wage earnings flow" is an interpretation.
- Hours are missing. Leisure and hospitality has a short and variable workweek [recall], so jobs times hourly pay misses the margin on which low-wage earnings adjust first. CES payroll also excludes tips [recall, BLS Handbook of Methods].
- Composition in the spec 5.3 sense is handled correctly: a wage bill, not a per-worker level.

## 5. Effective sample size and testability

- Plausible 0.03 against a quoted 3-month minimum detectable effect of 0.092. The author expects a power-gate fail, so the card cannot be confirmatory under v4 5.1.
- Stage B runs only if Stage A passes, so the level-4 claim is almost never reached even if both effects are real at the stated sizes.
- April 2020 to 2021 gives values many standard deviations out (card's open risk). Winsorising at three expanding-window standard deviations still leaves those months at the cap, with the sign problem above.

## 6. Regime dependence and sign flips

Covered in the strongest reason. One more point: the card's flips 1 and 2 predict the opposite sign in identifiable states (goods-led downturn, sector-specific shock), but the sample cannot support an interaction under v4 5.3. The honest registered prediction is then "sign unknown", which is not a confirmatory hypothesis.

## 7. Look-ahead, vintage and timing

- This is the card's largest vintage problem. CES employment is benchmarked each year to unemployment-insurance tax records, and the largest revisions come at turning points [recall]. Latest-vintage employment for the sector and for total private therefore holds information learned up to a year or more after the decision date, and that information is about the labour market, which is the Stage A target. The look-ahead runs in the direction of the claim. The card lists "revised data" as a competing explanation but registers nothing to bound it.
- The leisure and hospitality series was reconstructed from SIC components at the June 2003 NAICS conversion (citation review, E2). Before then the measure could not be computed as defined.
- Timing table: honest. Same release as the unemployment rate, no timing advantage, the claim rests on content.

## 8. Licensing and feasibility

Store series only. No issue.

## 9. Competing explanations

The card lists sector cyclicality, coincident timing, premium and revisions. Add the secular share drift (section 3) and the aggregate leg acting as a payroll proxy (section 2).

## 10. Re-parameterisation of a closed test?

**No.** The card declares C1's concept family (`low_wage_earnings_growth_gap` is a related concept of C1) and the same sign orientation. It is not the same predictor, target and horizon with changed details. The measure counts lost low-wage jobs as stress, where C1's decile of the still-employed could rise when those jobs were lost; that is a difference of substance, not detail. Stage A is a non-market outcome C1 never tested. Stage B is a one-month return on a different financing leg and runs only behind Stage A.

Conditions: the 12-month robustness horizon allowed by v4 5.2 must not be run for Stage B; on 2001 to 2023 Stage B is author-known and not independent of C1; no Stage B result without a Stage A pass.

## 11. Is plausible_oos_r2 honest?

- Stage A, 0.03. The citation review rates the Barnichon and Nekarda item "partially": the numbers are right, but the "gain fades at longer horizons" sentence concerns the SPF and Greenbook comparison, and only the one-quarter column was verified. The step from that ceiling to "under a tenth of it" is arbitrary. The analogy is loose: labour-force flow data against an ARIMA is not a sector wage-bill gap against a baseline with two lags and a gap. I would put the supported range at 0.01 to 0.02. It is not above 0.05 and it is labelled a judgment.
- Stage B, 0.01. Same criticism as R2-rates-01: generous against the cited OLS single-predictor values. At or below 0.005 is what the sources support.
- The author predicts a power-gate fail instead of raising the values. Credit for that.

## Overlap

- Same Stage B target as R2-rates-01 and R2-rates-02; same Stage A target as R2-rates-04 and R2-fiscal_inflation-03. I would keep this card over all four.
- R2-fiscal_inflation-04 uses the same predictor with the opposite orientation and a 12-month window, under a different concept label (`low_wage_sector_payroll_share_growth` there, `low_wage_earnings_growth_gap` here). The labels must be unified so the code family check and the trial count treat them as one family.

## Required changes before this card is registered

1. State in advance the kind of episode in which the positive sign is expected, or withdraw the card. If the honest answer is that the sign depends on whether a downturn is goods-led or services-led, say so and register the card as exploratory.
2. Remove the secular drift by a rule fixed now (for example, the measure minus its own trailing mean).
3. Move the aggregate counterpart (total private wage-bill growth) into the core baseline as the macro summary, so that the relative term must add to the aggregate.
4. Register a bound on the benchmark-revision look-ahead. If a free first-print archive for the CES industry series is cleared, use it. If not, state that any Stage A pass is an upper bound.
5. Unify the concept label with R2-fiscal_inflation-04.
6. Bar the 12-month Stage B horizon.
