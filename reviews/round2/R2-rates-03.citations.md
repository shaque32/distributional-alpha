# Citation review: R2-rates-03

Reviewer: citation_verifier (Round 2). Sources opened with WebFetch on 2026-12-16 (some were served from the fetch tool's stored copy). I read only the card file. Quotes are short excerpts taken from the fetch tool's output, and places where the tool cut a sentence are marked.

## Evidence items

### E1. BLS Employment Situation Table B-8 (https://www.bls.gov/news.release/empsit.t24.htm)
1. Found. Table B-8, production and nonsupervisory AHE by industry sector, SA. In Nov. 2026 (preliminary), leisure and hospitality is 21.51, the lowest, and retail trade is 22.48, the second lowest.
2. **supports**.
3. Primary (BLS). Partly the same unit: the card's predictor is a wage bill, and this table gives hourly and weekly earnings rather than the bill itself.

### E2. Morisi, MLR June 2003 (https://www.bls.gov/opub/mlr/2003/06/art1full.pdf)
1. Found: "with the release of May 2003 preliminary data on June 6 of that year"; "NAICS series were produced from a weighted average of the SIC component series"; "Leisure and hospitality takes over eating and drinking places from retail trade".
2. **supports**. The final sentence of the claim ("not published in this form" before June 2003) is the card's own inference, and it is consistent with the source.
3. Primary (BLS documentation). Same survey and supersector.

### E3. Barnichon and Nekarda, Brookings Papers 2012 (https://www.brookings.edu/wp-content/uploads/2012/09/2012b_Barnichon.pdf)
1. Found. Table 2, "Comparing Unemployment Rate Forecasts: SSUR-2 Model versus Time-Series Models, 1976-2011": t+1 RMSE is 0.38 for the flows model, against 0.52** for the ARIMA and 0.47*** for the VAR. Forecasts were "made every month from January 1976 to December 2011". The abstract says: "a root-mean-squared error about 30 percent below that of the next-best forecast in the near term". The text also says: "At longer horizons the improvement over the SPF and the Greenbook disappears".
2. **partially**. The numbers and both quotes are present. However, the "disappears at longer horizons" sentence is about the comparison with the SPF and the Greenbook, not with the ARIMA and VAR that the card's numbers use. The justification says "the gain fades at longer horizons" as if it applied to the time-series comparison, and that link was not shown in what I read. The card also describes the result as "one to two quarters", but I only verified the one-quarter (t+1) column.
3. Primary. Same series (the US unemployment rate), but the predictor is labour-force flow data, not a wage bill. The justification's hand arithmetic checks out: 1 - (0.38/0.52)^2 = 0.47 and 1 - (0.38/0.47)^2 = 0.35.

### E4. Gargano, Pettenuzzo and Timmermann, Brandeis WP 75 (https://www.brandeis.edu/economics/RePEc/brd/doc/Brandeis_WP75.pdf)
1. Found. Panel A, 2-year: FB 0.09%* (OLS) and 0.81%* (LIN); CP -1.72% and 0.36%; LN -0.40% and 4.59%***. Evaluation runs 1990:01-2011:12 against the EH constant benchmark, with monthly returns and GSW yields.
2. **supports**, with one caveat: the OLS and LIN columns were mapped by position because the headers are garbled. The published version was not checked.
3. Primary. Same unit as Stage B.

### E5. FRBNY Staff Report 581 (https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr581.pdf)
1. Found. Table 6, 2-year: revised 0.95 / 0.87; real-time 1.01 / 0.98. Forecasts start in January 1995, with 12-month returns. Text: "there is at best weak out-of-sample evidence for predictive information in real-time macroeconomic data."
2. **supports**. Caveats: the tool flagged the row (1) column layout as unclear. The 2006 end date and the author names were not confirmed.
3. Primary. The 2-year Treasury at a 12-month horizon.

### E6. Piazzesi and Swanson, FRBSF WP 2006-23 (https://www.frbsf.org/research-and-insights/publications/working-papers/2006/09/futures-prices-as-risk-adjusted-forecasts-of-monetary-policy/)
1. Found (the tool cut the sentence short): "excess returns are surprisingly well predicted by macroeconomic indicators such as employment growth".
2. **supports**, at the "front-end" level of the claim.
3. Primary. Different instrument: fed funds and eurodollar futures.

### E7. Gurkaynak, Sack and Wright, FEDS 2006-28 (https://www.federalreserve.gov/PUBS/feds/2006/200628/200628pap.pdf)
1. Found: both exclusion sentences, and that yields are "continuously compounded".
2. **supports**.
3. Primary documentation of the curve used.

## plausible_oos_r2 verdict
- Stage A 0.03: partly supported. The Barnichon and Nekarda RMSEs and the hand arithmetic are confirmed, so the ceiling is grounded. The statement that "the gain fades at longer horizons" rests on a sentence about the SPF and Greenbook comparison, not the ARIMA/VAR comparison. The value 0.03 is a judgment and is labelled as one.
- Stage B 0.01: supported as a bound by E4 and E5, subject to the column-mapping caveats.

## Numbers attributed to a source but not found in it
None. Every cited number was located. Caveats: the E3 "one to two quarters" framing, where only t+1 was verified; the E4 OLS/LIN column mapping; and the E5 row (1) layout.
