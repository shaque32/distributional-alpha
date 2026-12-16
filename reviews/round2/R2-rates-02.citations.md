# Citation review: R2-rates-02

Reviewer: citation_verifier (Round 2). Sources opened with WebFetch on 2026-12-16 (some were served from the fetch tool's stored copy). I read only the card file. Quotes are short excerpts taken from the fetch tool's output, and places where the tool cut a sentence are marked.

## Evidence items

### E1. Stock and Watson, "Phillips Curve Inflation Forecasts", NBER w14322 (https://www.nber.org/papers/w14322.pdf)
1. Found. Table 2 (CPI-core), columns 1977Q1-84Q4, 1985Q1-92Q4, 1993Q1-2000Q4, 2001Q1-07Q4:
   - "AHE(Dif)_AIC_rec . . 1.12 1.08 1.03 1.06"
   - "AHE(1sdBP)_AIC_rec . . 1.16 1.36 1.10 1.10"
   - "UR(Dif)_AIC_rec . . 0.95 0.91 1.43 1.01"
   - "Activity Mean Combining . . 0.86 0.89 1.02 1.02"

   The text gives the horizon: "four-quarter ahead inflation forecasts, relative to the UC-SV benchmark". The episodic line is also there: "the performance of Phillips curve forecasts is episodic".
2. **supports**. Every number matches. The four-quarter horizon comes from the Section 4.2 text that covers Tables 1-5, because the Table 2 caption was not visible in the extraction.
3. Primary. The source uses CPI-core at four quarters and aggregate AHE growth. The card's predictor is AHE growth measured against its own 60-month trend, and its target is three-month core CPI, so the unit is close but not the same. The justification also says the evaluation windows exclude 1970-1976. That is consistent with the table: its AHE cells for 1960-67 and 1968-76 are blank.

### E2. Knotek and Zaman, Cleveland Fed Economic Commentary 2014-14 (https://www.clevelandfed.org/publications/economic-commentary/2014/ec-201414-on-the-relationships-between-wages-prices-and-economic-activity)
1. Found: forecasts "for the period 1994-2013"; RMSE "0.7 percentage point at a four-quarter horizon"; "The RMSEs are essentially the same when we include AHE or CPH as the measure of wages"; "a 0.02 to 0.03 percentage point reduction" with the ECI. Footnote 13 says equal accuracy cannot be rejected. Also: "the ability of wages to help predict future inflation is limited".
2. **supports**.
3. Primary (the authors' own results). The target is core PCE, not core CPI.

### E3. Peneva and Rudd, FEDS 2015 (https://www.federalreserve.gov/econres/feds/the-passthrough-of-labor-costs-to-price-inflation.htm)
1. Found (the tool cut the sentence short): "We find little evidence that changes in labor costs have had a material effect on price inflation in recent years...". The method is a TVP/SV VAR.
2. **supports**.
3. Primary (the abstract page). It concerns aggregate labour costs, not this predictor.

### E4. Gargano, Pettenuzzo and Timmermann, Brandeis WP 75 (https://www.brandeis.edu/economics/RePEc/brd/doc/Brandeis_WP75.pdf)
1. Found. Caption: "Out-of-sample forecasting performance: R2 values". Panel A, 2-year: FB 0.09%* (OLS) and 0.81%* (LIN); CP -1.72% and 0.36%; LN -0.40% and 4.59%***. Evaluation runs 1990:01-2011:12 against the EH model (a constant). Returns are monthly holding-period returns over the one-month T-bill rate, and yields come from GSW (2007).
2. **supports**, with one caveat: the column headers are garbled in the PDF text, and the tool mapped OLS and LIN (Bayesian linear) by position. The published Management Science version was not checked.
3. Primary (working paper). Same unit as Stage B: one-month excess return of the 2-year Treasury from the GSW curve.

### E5. FRBNY Staff Report 581 (https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr581.pdf)
1. Found. "Table 6: Out-of-Sample Assessment of Bond Return Predictability", 2-year: final revised data 0.95 / 0.87; real-time data (row 3) 1.01 / 0.98, where each pair is the constant benchmark then the yield-spread benchmark. Forecasts start in January 1995, and returns are 12-month. Text: "Thus, there is at best weak out-of-sample evidence for predictive information in real-time macroeconomic data."
2. **supports**. Caveats: the tool flagged the column layout of row (1) as unclear. The 2006 end date and the author names were not confirmed in the fetched output.
3. Primary. It covers the 2-year Treasury, but with a 12-month horizon, not one month.

### E6. Piazzesi and Swanson, FRBSF WP 2006-23 (https://www.frbsf.org/research-and-insights/publications/working-papers/2006/09/futures-prices-as-risk-adjusted-forecasts-of-monetary-policy/)
1. Found (the tool cut the sentence short): "excess returns are surprisingly well predicted by macroeconomic indicators such as employment growth".
2. **supports**, at the "front-end" level of the claim.
3. Primary. Different instrument: fed funds and eurodollar futures.

### E7. Gurkaynak, Sack and Wright, FEDS 2006-28 (https://www.federalreserve.gov/PUBS/feds/2006/200628/200628pap.pdf)
1. Found: "We exclude all securities with less than three months to maturity,"; "We also exclude all Treasury bills out of concern about segmented markets."; yields are "continuously compounded".
2. **supports**.
3. Primary documentation of the curve used.

### E8. BLS Employment Situation Table B-8 (https://www.bls.gov/news.release/empsit.t24.htm)
1. Found. It is Table B-8, "Average hourly and weekly earnings of production and nonsupervisory employees on private nonfarm payrolls by industry sector, seasonally adjusted", and its first line is total private (32.86 in Nov. 2026, preliminary).
2. **supports**. "Headline line" is the card's own characterisation, but the total private row is the table's first line.
3. Primary (BLS). Same series as the predictor's input, CES_PRIVATE_PNS_AHE_SA.

## plausible_oos_r2 verdict
- Stage A 0.01: supported. The sources show AHE forecasts at or below the benchmark (relative RMSE of 1.03 or more) and wages adding essentially nothing in real time. The card itself says the verified point estimate is zero or below, and calls 0.01 a judgment.
- Stage B 0.01: supported as a bound by E4 and E5, subject to the column-mapping caveats.

## Numbers attributed to a source but not found in it
None. The E4 OLS/LIN mapping and the E5 row (1) layout are extraction caveats, not missing numbers.
