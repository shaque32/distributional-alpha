# Critique 04: Inequality-measurement economist

## Verdict
The prompt treats "inequality" as one series you can watch like a high-frequency signal. It is really a set of slow, heavily modelled, retroactively revised stock estimates plus a few noisy flow proxies. Wealth and income concentration move over decades, so they cannot time a market error measured in quarters. Any edge would come from distributional *flows* (cash-flow stress, credit, sentiment and spending by income group), tested on the vintages that actually existed at each forecast date and against a baseline that already contains rates, spreads and earnings.

## Flaws and replacements

**1. Stock and flow are conflated.** The text says: "Where are financial markets systematically mispricing the economic consequences of wealth concentration…" Top-1% wealth share is a stock. It moves mostly with asset prices: equities are concentrated at the top. Used as a predictor, it is largely a lagged equity index. Without new information, it cannot forecast a 3-12 month pricing error.
> *Replace with:* "Classify every distributional variable as STOCK (wealth/income shares; slow, valuation-driven) or FLOW (income growth, delinquency transitions, spending, sentiment by group; fast). Use stocks only as conditioning/regime variables. Only flows may enter as predictors of market errors at horizons under 2 years. For any wealth-share predictor, report results after partialling out lagged equity and house-price returns."

**2. Interpolated and modelled series are treated as observations.** The text says: "Federal Reserve Distributional Financial Accounts". DFA is quarterly from 1989Q3, but its distribution comes from the triennial SCF. It is interpolated between surveys and forecast past the latest one. When a new SCF arrives, the whole history is revised (Fed FEDS Note, 2020). DFA has about 12 independent distributional observations, not about 140 quarters. Realtime Inequality (Blanchet-Saez-Zucman) and BEA's nowcast share the same problem: they are model allocations of aggregates.
> *Replace with:* "For each distributional series, document the benchmark source and how often it is benchmarked. Also document whether values between benchmarks are interpolated or modelled. Count effective independent observations, not periods, and use that count for degrees of freedom and inference."

**3. Vintage requirements are too vague.** The text says: "Point-in-time data ingestion; Historical data vintages". The only vintage source named is ALFRED. ALFRED holds DFA release vintages only from when FRED began carrying DFA (unverified start). BEA distribution, Realtime Inequality and WID keep no complete public vintage archive. A backtest that uses today's DFA in 2008 would use post-2019-SCF information.
> *Replace with:* "Build a vintage registry: series, vintage date, source of the vintage (ALFRED / archived PDF / Wayback / reconstructed). Where true vintages are unavailable, flag the series 'final-vintage only' and allow it only for descriptive work. It may enter a trading backtest only with an explicit lag of ≥ one full benchmark cycle, and with a sensitivity test against a crude real-time proxy."

**4. Publication lags and frequencies are mismatched.** The text says: "realistic publication lags". It gives no numbers, so agents will guess. Annual WID and BEA data paired with daily SOFR futures yields about 20 usable points.
> *Replace with:* "Each feature must have frequency, first-release lag, and revision schedule recorded in the data catalog before use (see table). Align targets to the slowest feature's frequency, or use mixed-frequency methods (MIDAS/bridge). Do not forward-fill annual data into monthly regressions without saying so."

**5. Construct validity: proxies are not validated.** The text says: "quantify each company's revenue exposure to different income and wealth groups"; "Retail spending by income group". Most "by income" splits are by **ZIP-code median income** (NY Fed CCP public tables, many card-panel datasets), not by household income. These measures suffer from ecological fallacy, and assignment by credit score is endogenous to stress.
> *Replace with:* "State the unit of each distributional split (household / ZIP / credit score / tercile of self-reported income). Do not describe ZIP-level or score-level splits as 'household income group' results. Validate any company-exposure measure against at least one independent source (e.g., 10-K segment disclosures, CE survey spending shares)."

**6. The baseline is too weak.** The text says: "relative to conventional macroeconomic models". The edge only exists if distributional data adds something beyond what markets already observe.
> *Replace with:* "The baseline must include market-implied paths, credit spreads, the term structure, consensus earnings revisions, and aggregate releases (payrolls, real PCE, delinquency aggregates). Report incremental out-of-sample R² and Clark-West/Diebold-Mariano tests versus that baseline only."

**7. Cross-country comparisons are not like-for-like.** Agent 5 asks for comparisons of inequality across countries. WID and LIS/OECD use different income concepts (pre-tax national, disposable household). Their latest years trail by 2-4 years and are often extrapolated.
> *Replace with:* "Cross-country inequality levels are annual, lagged 2+ years, and concept-specific. Use them only as cross-sectional conditioning variables, never as time-series timing signals."

## Sources that fit this work

| Source | Freq. | Approx. lag | Use | Status |
|---|---|---|---|---|
| Fed DFA (wealth by percentile) | Q, 1989Q3+ | ~11-12 wks (Q2-2026 posted 18 Sep 2026) | stock/regime only | verified (Fed site) |
| SCF | triennial | ~18-21 mo | benchmark | lag unverified |
| BEA Distribution of Personal Income | annual, 2000+; experimental nowcast for latest year | ~1-2 yr (2024 provisional in 2026) | stock | verified (BEA page) |
| Realtime Inequality (BSZ) | monthly/Q, 1976+ | ~1 month; quarterly ~1 mo after advance GDP | flow, model-based | verified (BSZ paper) |
| NY Fed Household Debt & Credit (CCP aggregates) | Q | ~5-6 wks | flow (ZIP-income splits) | unverified |
| Michigan sentiment by income tercile | M | prelim mid-month, final end-month | flow | tercile history start unverified |
| NY Fed SCE (by income) | M, 2013+ | ~1 wk after month | flow, expectations | unverified |
| Atlanta Fed Wage Growth Tracker by quartile | M | ~1-2 wks after CPS | flow | unverified |
| Census CPS ASEC / ACS 1-yr | annual | ~9 mo (Sept) | stock | unverified |
| WID | annual | 2-4 yr | cross-country stock | unverified |

Sources: [Fed DFA overview](https://www.federalreserve.gov/releases/z1/dataviz/dfa), [FEDS Note on DFA updating](https://www.federalreserve.gov/econres/notes/feds-notes/updating-the-distributional-financial-accounts-20201109.htm), [BEA Distribution of Personal Income](https://www.bea.gov/data/special-topics/distribution-of-personal-income), [Blanchet-Saez-Zucman real-time inequality paper](https://eml.berkeley.edu/~saez/BMSZjpube26realtimeinequality.pdf)
