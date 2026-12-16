# Card adversary review (Fable): R2-rates-01

**Verdict: reject.**

**Single strongest reason.** Stage A cannot discriminate, and the only plausible route to a pass is not distributional. The card's own verified evidence puts the wage-to-inflation forecasting effect at or below zero. Its plausible effect (0.02) is far below the 3-month minimum detectable effect the card itself quotes (0.092). The Stage A core baseline is three inflation terms with no slack term, while the predictor's total-private leg is admitted to be "partly a recession indicator" with no repair available in the store. A pass would be a slack and industry-mix proxy beating a baseline that holds no slack. A fail would rule out nothing that anyone believes.

Inputs read: the card, `reviews/round2/R2-rates-01.citations.md`, SPEC.md sections 1 to 3, v4 sections 4 and 5, `round2/closed_hypotheses.yaml`. No data file was opened. Items marked [recall] are my recollection and were not fetched; the builder must verify them before relying on them.

## 1. Is the target a genuine forecasting error?

- Stage A (3-month core CPI, NSA with a one-sided seasonal term) is a genuine macro outcome, and the card says correctly that it is not a surprise relative to consensus.
- Definition break the card does not mention. Before January 1983 the official CPI-U measured homeowner costs by the asset-price approach, which included mortgage interest costs [recall, BLS documentation]. All items less food and energy therefore moved mechanically with interest rates in 1965 to 1982. In the untouched segment the Stage A target is partly the policy rate itself. Anything that predicts tightening then "predicts core CPI" and negative bond returns at once, so Stage A and Stage B are not independent tests in exactly the segment that is supposed to be clean.
- Published index rounding. CPI indexes were published to one decimal before 2007 [recall]. On the low index base of the 1960s and 1970s this adds noise to 3-month log changes, and the seasonal term adds more. It lowers the achievable R-squared in the early sample.
- Stage B is conditional predictability after a baseline, which the spec counts. But the card concedes it cannot separate a time-varying premium from an expectation error (ACM is cleared but not loaded). Return predictability by a cycle proxy is what a countercyclical premium looks like. The spec's survey-based expectation error test is absent (paid data); the card should say so.

## 2. Does the baseline already contain the signal?

- Stage A core baseline: two own lags and 12-month core inflation. No slack term. The card's own Stock and Watson rows show activity variables helping in 1977 to 1992 (0.86, 0.89), a large part of this sample. Unemployment, payroll growth and aggregate hourly earnings sit only in the full baseline, where promotion needs just the registered sign and a non-negative out-of-sample R-squared.
- Stage B core baseline: lagged return, slope, 12-month core CPI. No real-activity term, although the card cites Piazzesi and Swanson that employment growth predicts front-end excess returns. Same hole.
- The card follows the v4 5.4 default, so this is compliant. It is still the weakness that decides how any pass must be read.

## 3. Stock versus flow

Flow. No misuse. The 12-month window makes it highly persistent, which IVX handles.

## 4. Construct validity of the distributional split

- One industry stands for "the bottom". CES payroll excludes tips [recall, BLS Handbook of Methods]. For the tipped part of leisure and hospitality the measured hourly wage sits close to the statutory floor, so the low-wage leg is to a large extent a minimum-wage-step indicator. Those steps are legislated and scheduled months ahead. They are not news.
- The total-private leg is not fixed-weight. The card admits the mix effect and that it has no fixed-weight total to fall back on.
- The low-wage leg is free of between-industry shifts but not of within-sector shifts (2020).
- The mechanism speaks of "nominal income growth of workers who spend most of what they earn". An hourly rate is not income: it leaves out jobs and hours. R2-rates-03 measures the thing the mechanism describes.

## 5. Effective sample size and testability

- By the card's own note the design is expected to fail the power gate (plausible 0.02 and 0.01 against quoted minimum detectable effects of 0.092 at three months and 0.035 at one month). Under v4 5.1 it then cannot be confirmatory.
- Two-stage arithmetic. Stage B runs only if Stage A passes. With low Stage A power even if the effect is real at 0.02, the level-4 claim is almost never reached.
- The equivalence bound from a fail will sit above every effect in the cited literature, so the null is uninformative too.
- The card flags that 1979 to 1982 dominates the variance of both targets while the simulation assumes homoskedastic shocks. True power is lower than the gate will report.

## 6. Regime dependence and sign flips

- One sign is registered across three monetary regimes.
- The federal minimum-wage steps of 1967 to 1968, 1974 to 1976 and 1978 to 1981 [recall] fall inside the untouched segment and coincide with the high-inflation years. Congress raised the floor in response to past inflation, so the predictor is low while inflation is high for a reason that runs from inflation to the predictor. That fits the registered sign without the mechanism.
- The author-known 2021 to 2023 episode also fits (the card says so under open risks).
- For 1984 to 2019 the card cites nothing that suggests an effect. Sign stability across the three subperiods therefore rests on two confounded episodes and one empty period.

## 7. Look-ahead, vintage and timing

- The leisure and hospitality series did not exist before the June 2003 NAICS conversion. The citation review confirms the history was reconstructed from SIC components and that BLS "used the March 2001 microdata" to do it. For most of the sample no desk could have computed the predictor at the decision date. A reconstructed availability date cures the release lag, not the reconstruction. The card uses this as an argument that the signal is not priced. It cuts the other way: a Stage B pass before 2003 cannot be a market error on information that did not exist.
- CES values are latest vintage with revised seasonal factors.
- Timing table: honest. No timing advantage is claimed, only "content", and the content is a line of Table B-8.

## 8. Licensing and feasibility

Store series only. No licensing issue. The one-month yield is an extrapolation of the GSW coupon curve (stated). Before 1980 the fit has no second hump, so short-end returns carry fitting noise.

## 9. Competing explanations

The card lists cycle proxy, mix effect, wage floors, term premium and revised data. Add two: reverse causation from past inflation to minimum-wage steps (section 6), and the mortgage-interest component in pre-1983 core CPI (section 1).

## 10. Re-parameterisation of a closed test?

**No.** The card declares C1's predictor concept family (`low_wage_wage_growth_gap` is listed as a related concept of C1) and the same sign orientation, so it is the closest card in the set to C1. It is not the same predictor, target and horizon with changed details: the Stage A target (core CPI) is a non-market outcome C1 never tested; the Stage B target is the 2-year zero over the one-month rate at one month, not the 2-year over the 1-year at 12 months; the measure is an establishment-survey industry series, not a CPS decile of the employed; and Stage B runs only behind Stage A.

Conditions I would attach if the director overrides the reject:
1. On the 2001 to 2023 segment, Stage B is in substance C1's hypothesis at a higher frequency. It must be reported as author-known and not as independent of C1.
2. The 12-month robustness horizon that v4 5.2 allows must not be run for this card's Stage B. It would rebuild C1's test on C1's sample.
3. No Stage B result may be reported unless Stage A passed.

## 11. Is plausible_oos_r2 honest?

- Nothing above 0.05 is claimed. Both values are labelled as judgments, and the author predicts a power-gate fail instead of raising them. That is to the card's credit.
- Stage A, 0.02. The citation review supports the bracketing numbers. The upper end of the bracket borrows from activity-variable gains, which is cycle information. The mechanism claims distributional content beyond the cycle. Against a baseline that holds slack, the supported value is zero to 0.01.
- Stage B, 0.01. The cited OLS single-predictor values against a constant are 0.09 percent, -1.72 percent and -0.40 percent. The card's 0.01 is an order of magnitude above the best of them, and it is measured against a harder baseline that already holds the slope. Placing 0.01 "between" the OLS values and the Bayesian large-panel factor borrows from an estimator and a predictor this card does not use. I would put it at or below 0.005. The citation review also notes that the OLS and Bayesian column mapping was read by position.

## Overlap

- Same Stage B target as R2-rates-02 and R2-rates-03. Same Stage A target as R2-rates-02. Same leisure-and-hospitality series as R2-rates-03, R2-fiscal_inflation-04, R2-credit-01 and R2-credit-02.
- I would keep **R2-rates-03** over this card: it is composition-robust in the spec 5.3 sense, its Stage A target comes from a different survey, and its core baseline holds the cycle.
- If the director wants the hourly-pay form tested at all, run it as one pre-listed exploratory run under R2-rates-03, not as its own card.
