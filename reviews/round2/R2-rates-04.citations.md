# Citation review: R2-rates-04

Reviewer: citation_verifier (Round 2). Sources opened with WebFetch on 2026-12-16 (some were served from the fetch tool's stored copy). I read only the card file. Quotes are short excerpts taken from the fetch tool's output, and places where the tool cut a sentence are marked.

## Evidence items

### E1. Klick and Stockburger, "Examining U.S. inflation across households grouped by equivalized income", MLR July 2024 (https://www.bls.gov/opub/mlr/2024/article/examining-us-inflation-across-households-grouped-by-equivalized-income.htm)
1. Found (the tool cut the sentence short): "the first-quintile budget share is more than 10.9 percentage points greater than the fifth-quintile budget share". It applies to rent of primary residence in Chart 3, using 2021 spending shares.
2. **supports**. The item, the size of the gap and the share year all match.
3. Primary (BLS research). Related unit: CPI rent of primary residence, which is the price leg of the card's squeeze. The source gives budget shares and makes no forecasting claim.

### E2. Stock and Watson, NBER w14322 (https://www.nber.org/papers/w14322.pdf)
1. Found (Section 4.2): "the relative RMSE of the mean-combined forecast using non-activity variables is at least 0.99 in each subsample". The tool noted that the sentence goes on to cover all five inflation series. The Table 2 (CPI-core) row "OtherADL Mean Combining . . 1.05 1.04 1.15 1.02" agrees with it. The horizon is four quarters ahead, against UC-SV.
2. **supports**. The quote is verbatim, and the card's own limitation applies: it is used for inflation only, not unemployment.
3. Primary. Different target: inflation, not the unemployment rate.

### E3. Barnichon and Nekarda, Brookings Papers 2012 (https://www.brookings.edu/wp-content/uploads/2012/09/2012b_Barnichon.pdf)
1. Found. Table 2 (1976-2011): t+1 RMSE is 0.38 for the flows model, against 0.52** for the ARIMA and 0.47*** for the VAR. Also found: "a root-mean-squared error about 30 percent below that of the next-best forecast in the near term" and "At longer horizons the improvement over the SPF and the Greenbook disappears".
2. **partially**. The numbers and quotes are present. However, the longer-horizon sentence concerns the SPF and Greenbook comparison, not the ARIMA/VAR comparison whose RMSEs are cited. The "one to two quarters" framing was verified only for t+1.
3. Primary. Same series (the unemployment rate). Different predictor: labour-force flows.

### E4. BLS Employment Situation Table B-8 (https://www.bls.gov/news.release/empsit.t24.htm)
1. Found. Table B-8, "Average hourly and weekly earnings of production and nonsupervisory employees on private nonfarm payrolls by industry sector, seasonally adjusted".
2. **supports**.
3. Primary (BLS). Same series as the pay leg.

## plausible_oos_r2 verdict
Stage A 0.01 (the only stage): supported as a bound. The ceiling from Barnichon and Nekarda (RMSE 0.52 to 0.38, 1976-2011) and the Stock and Watson statement that non-activity variables reach at least 0.99 for inflation are both confirmed in the sources. The 0.01 itself is a judgment, as the card says. The card's reference to the 0.03 on R2-rates-03 is a cross-card reference, not a source citation.

## Numbers attributed to a source but not found in it
None. Every cited number was located.
