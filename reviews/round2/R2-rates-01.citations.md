# Citation review: R2-rates-01

Reviewer: citation_verifier (Round 2). Sources opened with WebFetch on 2026-12-16 (some were served from the fetch tool's stored copy; retrieval dates noted where given). I read only the card file. All quotes are short excerpts taken from the fetch tool's output. The tool sometimes paraphrased or cut long sentences, and those places are marked.

## Evidence items

### E1. BLS Employment Situation Table B-8 (https://www.bls.gov/news.release/empsit.t24.htm)
1. Found. Title: "Average hourly and weekly earnings of production and nonsupervisory employees on private nonfarm payrolls by industry sector, seasonally adjusted", Table B-8. In the latest month shown (Nov. 2026, preliminary), leisure and hospitality is 21.51 and retail trade is 22.48. These are the two lowest of the sectors listed. Total private is 32.86.
2. **supports**. The table is part of the Employment Situation release, and its ranking matches the claim.
3. Primary (BLS). Same unit and series as the predictor's two legs: production and nonsupervisory AHE for total private and for leisure and hospitality, SA.

### E2. Morisi, "Recent changes in the national Current Employment Statistics survey", MLR June 2003 (https://www.bls.gov/opub/mlr/2003/06/art1full.pdf)
1. Found: "with the release of May 2003 preliminary data on June 6 of that year"; "NAICS series were produced from a weighted average of the SIC component series"; "Leisure and hospitality takes over eating and drinking places from retail trade". The article also says the CES "used the March 2001 microdata from the LDB to reconstruct the national CES series under NAICS".
2. **supports**. Every quoted element is present. The last sentence of the claim (the series "was therefore not published in this form" before June 2003) is the card's own inference. It is consistent with the source but is not stated in it.
3. Primary (BLS program documentation). Same survey and supersector.

### E3. Autor, Dube and McGrew, "The Unexpected Compression: Competition at Work in the Low Wage Labor Market", NBER w31010, 2023 (https://www.nber.org/papers/w31010)
1. Found (the tool cut both sentences short): "led to an unexpected compression in the US wage distribution that reflects, in part,"; "Rapid relative wage growth at the bottom of the distribution reduced the college wage premium".
2. **supports**, at the modest level the card states. The card itself limits this item to one episode with no inflation-forecasting content. Note that the source sentence says the compression "reflects, in part," its causes, so it does not attribute the compression to tightness alone.
3. Published working paper, primary research. Different unit: the paper studies the wage distribution across workers, not CES industry average hourly earnings.

### E4. Stock and Watson, "Phillips Curve Inflation Forecasts", NBER w14322, 2008 (https://www.nber.org/papers/w14322.pdf)
1. Found. Table 2 (CPI-core), columns 1977Q1-84Q4, 1985Q1-92Q4, 1993Q1-2000Q4, 2001Q1-07Q4:
   - "AHE(Dif)_AIC_rec . . 1.12 1.08 1.03 1.06"
   - "AHE(1sdBP)_AIC_rec . . 1.16 1.36 1.10 1.10" (the RealAHE rows are identical)
   - "UR(Dif)_AIC_rec . . 0.95 0.91 1.43 1.01"
   - "Activity Mean Combining . . 0.86 0.89 1.02 1.02"

   The text gives the horizon: "relative RMSEs of four-quarter ahead inflation forecasts, relative to the UC-SV benchmark". The episodic line is also there: "the performance of Phillips curve forecasts is episodic".
2. **supports**. Every number on the card matches, and the lowest AHE entry is 1.03, so "no AHE row is below 1.03" holds. One caveat: the four-quarter horizon comes from the Section 4.2 text that covers Tables 1-5. The Table 2 caption itself was not visible in the extraction.
3. Primary. The series is close to the card's target but not the same: CPI-core inflation at four quarters, against a target of three-month core CPI with the card's own seasonal rule. The AHE predictor is aggregate, not relative.

### E5. Knotek and Zaman, Cleveland Fed Economic Commentary 2014-14 (https://www.clevelandfed.org/publications/economic-commentary/2014/ec-201414-on-the-relationships-between-wages-prices-and-economic-activity)
1. Found: "we produce quarterly out-of-sample forecasts for the period 1994-2013"; RMSEs "are 0.7 percentage point at a four-quarter horizon"; "The RMSEs are essentially the same when we include AHE or CPH as the measure of wages"; "a 0.02 to 0.03 percentage point reduction" with the ECI. Footnote 13: Diebold-Mariano tests "cannot reject the null of equal forecast accuracy". Also: "the ability of wages to help predict future inflation is limited".
2. **supports**. Every element matches, including that the ECI gain is not significant.
3. Primary (the authors' own results), in a policy-commentary format. Different unit: the target there is core PCE, not core CPI.

### E6. Peneva and Rudd, "The Passthrough of Labor Costs to Price Inflation", FEDS 2015 (https://www.federalreserve.gov/econres/feds/the-passthrough-of-labor-costs-to-price-inflation.htm)
1. Found (the tool cut the sentence short): "We find little evidence that changes in labor costs have had a material effect on price inflation in recent years...". The method is a time-varying parameter / stochastic volatility VAR.
2. **supports**. The quote and the method both match.
3. Primary (the abstract page of the working paper). It concerns aggregate labour costs and aggregate price inflation, not industry pay or a forecasting R2.

### E7. Gargano, Pettenuzzo and Timmermann, Brandeis WP 75 (https://www.brandeis.edu/economics/RePEc/brd/doc/Brandeis_WP75.pdf)
1. Found. Table caption: "Out-of-sample forecasting performance: R2 values". Panel A, 2-year maturity: FB 0.09%* (OLS) and 0.81%* (LIN); CP -1.72% and 0.36%; LN -0.40% and 4.59%***. Evaluation runs 1990:01-2011:12 with an expanding window. The benchmark is the EH model, "excess returns on a constant", and returns are monthly holding-period returns in excess of the one-month T-bill rate. Yields come from Gurkaynak, Sack and Wright (2007).
2. **supports**, with one caveat: the column headers in the PDF text are garbled. The tool assigned OLS and LIN (Bayesian linear) by column position, so the mapping of the second set of numbers to "Bayesian linear model" is likely but was not read directly. The published Management Science 2019 version was not checked, so the card's own flag still stands.
3. Primary (working paper). Same unit: one-month excess return of the 2-year Treasury from the GSW curve. One difference is that the paper's short rate is described as the one-month T-bill, while the card uses a GSW-extrapolated one-month yield.

### E8. Federal Reserve Bank of New York Staff Report 581 (https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr581.pdf)
1. Found. "Table 6: Out-of-Sample Assessment of Bond Return Predictability", 2-year bond, MSE ratios (constant benchmark / yield-spread benchmark): final revised data 0.95 / 0.87; real-time data (row 3) 1.01 / 0.98. A second real-time row (2) reads 1.01 / 0.97. Forecasts start in January 1995, and the horizon is 12-month holding-period returns. Text: "Thus, there is at best weak out-of-sample evidence for predictive information in real-time macroeconomic data."
2. **supports**. Every number on the card is present. Caveats: the tool reported that the page layout makes it "unclear which columns" the row (1) entries belong to, so the 0.95/0.87 assignment carries some extraction uncertainty. The 2006 end of the evaluation window was not confirmed in the fetched text. The author names (Ghysels, Horan, Moench) were not confirmed in the fetch output.
3. Primary. Partly the same unit: the 2-year Treasury, but 12-month returns rather than the card's one-month returns.

### E9. Piazzesi and Swanson, "Futures Prices as Risk-Adjusted Forecasts of Monetary Policy", FRBSF WP 2006-23 (https://www.frbsf.org/research-and-insights/publications/working-papers/2006/09/futures-prices-as-risk-adjusted-forecasts-of-monetary-policy/)
1. Found (the tool cut the sentence short): "excess returns are surprisingly well predicted by macroeconomic indicators such as employment growth".
2. **supports**, at the level of "front-end excess returns". The returns in the paper are on federal funds futures and eurodollar futures.
3. Primary. Different instrument: fed funds and eurodollar futures, not the 2-year Treasury zero.

### E10. Gurkaynak, Sack and Wright, "The U.S. Treasury Yield Curve: 1961 to the Present", FEDS 2006-28 (https://www.federalreserve.gov/PUBS/feds/2006/200628/200628pap.pdf)
1. Found: "We exclude all securities with less than three months to maturity," and "We also exclude all Treasury bills out of concern about segmented markets." Yields are continuously compounded: "The continuously compounded yield on this zero-coupon bond can be written as", and Table 1 reads "Continuously Comp.".
2. **supports**.
3. Primary documentation of the exact curve the card uses.

## Citations inside plausible_justification
- Stage A (0.02): the Stock and Watson figures (AHE at 1.03 or more in 1977-2007; activity mean-combined 0.86, 0.89, 1.02, 1.02) and the Knotek and Zaman "essentially unchanged" statement all match E4 and E5. The hand arithmetic checks out: 1 - 0.86^2 = 0.26 and 1 - 0.89^2 = 0.21.
- Stage B (0.01): the Gargano et al. and Table 6 figures match E7 and E8, subject to the column-mapping caveats above.

## plausible_oos_r2 verdict
Stage A 0.02 and Stage B 0.01: both justifications are supported by what I opened. The sources support the bounding evidence: wages add nothing out of sample, activity gains are episodic, and OLS single-predictor R2 for one-month 2-year returns is about zero. No source contains the values 0.02 or 0.01 themselves, and the card correctly labels them as judgments.

## Numbers attributed to a source but not found in it
None. Two numbers carry extraction caveats rather than absence: the E7 OLS/LIN column mapping (made by position) and the E8 row (1) column layout.
