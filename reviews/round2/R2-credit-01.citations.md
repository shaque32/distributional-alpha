# Citation verification: R2-credit-01

Verifier: citation_verifier (Round 2). Method: I opened each citation_url once with WebFetch on 2026-12-16 (15 fetches for both cards). WebFetch hands the page to a summarising reader, so the quotes below are exact strings that reader returned. Some long sentences came back cut at about 125 characters; where that happened, the cut is marked with "...". I did not open any Federal Reserve Board charge-off data table or download. I opened only the release landing page and the "about" documentation page, and asked the reader not to return any values.

Totals: supports 10 | partially 2 | does not support 0 | cannot tell 0 | not fetched 0

## Evidence items

### E1. Philadelphia Fed brief (Bhutta, Nov 2023): renters, rent growth and card delinquency
URL: https://www.philadelphiafed.org/-/media/frbp/assets/consumer-finance/briefs/cfiresearchbrief-bhutta-nov-2023.pdf
1. Found: "a 1 standard deviation increase in rent growth is associated with an additional increase in credit card delinquency" ... "of 0.2 percentage points among renters relative to homeowners." Also found: "credit card delinquency increased by 0.9 percentage points more for renters than for homeowners" (Table 1, 2021Q2 to 2023Q2).
2. Supports. The brief has the quoted effect for 2021 to 2023. The card states the claim at the right level: mechanism (level 2), one episode, not a forecast.
3. Primary (Philadelphia Fed research brief). The data are the NY Fed Consumer Credit Panel/Equifax, individual-level regressions with county-level rent growth from RealPage. The outcome is the share of individuals with a delinquent card, not the bank charge-off rate. The rent measure is market apartment rent, not CPI rent of primary residence. "Cross-county" on the card is loose: the unit is the individual, with county rent growth as the regressor.

### E2. Dettling and Hsu, FEDS (2017), minimum wages and consumer credit
URL: https://www.federalreserve.gov/econres/feds/minimum-wages-and-consumer-credit-impacts-on-access-to-credit-and-traditional-and-high-cost-borrowing.htm
1. Found: "Further, delinquency rates fall and credit scores rise in both the short run and one year later."
2. Partially. The quoted sentence is on the page. The card adds "among lower-income borrowers", but the sentence names no group; only the context (the preceding finding on lower-income adults) implies it.
3. Primary (Board working paper abstract page). The predictor is state minimum wages, not low-wage industry hourly earnings, and the outcome is credit-report delinquency, not bank card charge-offs. It supports the pay-side mechanism direction only.

### E3. Liberty Street Economics (NY Fed, Lee, Mangrum, Scally, Sinha, van der Klaauw, 10 Nov 2026)
URL: https://libertystreeteconomics.newyorkfed.org/2026/11/a-look-at-the-wider-divide-in-credit-card-delinquency-by-income/
1. Found: "namely high inflation and rising borrowing costs" ... "have squeezed consumers, with inflation outpacing wage growth for low-income brackets"; "when forbearances, stimulus payments, and reduced consumption led to improved payment behavior"; "an increasing share of new credit cards went to borrowers with lower incomes and credit scores"; "perhaps due to the relatively lower credit quality of this vintage".
2. Supports. Both the squeeze and the looser-issuance explanations are on the page, as is the 2020 to 2021 explanation. The post treats macro conditions as "likely the main contributing factor" and looser supply as secondary ("may have"). The card's "partly ... and partly" is a fair reading.
3. Primary (NY Fed staff). Income groups are zip-code AGI quartiles ("lower-income areas" on the card is accurate). The outcome is the flow of card balances into 90+ day delinquency (NY Fed CCP/Equifax), not the bank charge-off rate. The post does not mention renters or rent.

### E4. Kim and Son, MPRA 116880: charge-off rate forecasting with 237 macro series
URL: https://mpra.ub.uni-muenchen.de/116880/1/MPRA_paper_116880.pdf
1. Found. Abstract: "while enhancing predictive contents for consumer loan CORs is difficult especially at short horizons." "237 quarterly frequency predictors from the FRED-QD". The Table A4 (Consumer Loans COR) h=1 rows are below.
   - All Banks: PLSAR ranges from 0.948 to 0.972 (0.954 at #F=1) and PCAR from 0.937 to 1.004. AR is 1.012 in every row.
   - Top 10: PLSAR ranges from 0.979 to 1.003 (0.979 at #F=1) and PCAR from 0.971 to 1.006. AR is 1.036.
   - These match the card's 0.937 to 1.004, 0.971 to 1.006, 0.954, 0.979, 1.012 and 1.036. The card's ranges cover only the AR-augmented columns (PLSAR, PCAR). The random-walk-augmented columns (PLSRW, PCRW) are mostly above 1 and are correctly left out.
   - Sample: COR data "from 1986:III to 2021:I". The recursive split T0 is not given numerically, which matches the card's note.
2. Supports, for a bound on what a whole macro panel earns one quarter ahead. Two caveats:
   - The table header reads "RRMSPE". My fetch did not return an explicit sentence naming the random walk as the denominator. The card's reading is consistent with plain AR being 1.012 > 1, but I did not confirm it word for word.
   - The paper describes its target as the net charge-off rate of the top 10 U.S. bank holding companies, computed by loan category. The fetch did not confirm that "All Banks" means "all U.S. bank holding companies", as the card says.
3. Primary (working paper). The unit differs from the card's target: consumer-loan net charge-off rates of BHCs (all consumer loans, not credit cards), against the Board's all-commercial-bank credit card rate.

### E5. Guerrieri and Welch, FEDS 2012-49, figure data
URL: https://www.federalreserve.gov/pubs/feds/2012/201249/figure_data.html
1. Found. Figure 2A ("Total Net Chargeoffs", change in unemployment), 1-step RMSE: Random walk 0.0458738, Model -5 0.0420787, Model -6 0.0448381. Figure 10A (shortened sample ending 2007Q4): Random walk 0.0366087, Model -5 0.03816 (Model -6 0.0391574). All five numbers on the card are on the page.
2. Partially. The numbers are there, but the figure-data page does not state the Figure 2 sample period or the banks covered, and it does not define the models. Those come from the paper's text (E6): top 25 BHCs, assessment window 1996q1 to 2011Q4. One more point: the text describes model 6 once as "with the level of unemployment and GDP" (Figure 5 discussion) and elsewhere as dropping HPI from model 5. The card's "unemployment and GDP" is consistent with the second description, but whether Figure 2A's model 6 uses the change or the level is not stated on this page. The text gives two end dates for the window: Figure 13's caption says 2011q3.
3. Primary (Board working paper data). The unit is total net charge-offs (all loans) of the top 25 BHCs, not card charge-offs. The card says so.

### E6. Guerrieri and Welch, FEDS 2012-49, text
URL: https://www.federalreserve.gov/pubs/feds/2012/201249/index.html
1. Found: "Even the best forecast combination model - still model 5 - fails to beat a random walk"; "The relative gains in RMSE were most pronounced for chargeoffs and modest for NIM and tier-1 capital"; "The largest gains are for total chargeoffs on loans and leases"; "aggregates for the top 25 bank holding companies"; "using an assessment window which spans 1996q1 to 2011Q4"; "Model 5, with the change in unemployment, real GDP, and HPI has the lowest RMSE at all horizons".
2. Supports. Both the quote and the claim that macro variables help most for charge-offs are present.
3. Primary. The unit is all-loan net charge-offs of the top 25 BHCs.

### E7. Board charge-off release, "About"
URL: https://www.federalreserve.gov/releases/chargeoff/about.htm
1. Found: "Charge-off rates for any category of loan are defined as the flow of a bank's net charge-offs" ... (continues: divided by the average level of loans outstanding over the quarter); "Data for each calendar quarter become available approximately sixty days after the end of the quarter." Also: "As published, these ratios are multiplied by 400 to express them as annual percentage rates."
2. Supports.
3. Primary data documentation for the card's own target series. The page does not give a start date for the credit card or delinquency series, so the card's "starts in 1991 Q1" for delinquency is not checked here; the card does not attribute it to this page.

### E8. Board charge-off release landing page
URL: https://www.federalreserve.gov/releases/chargeoff/
1. Found: "Charge-off rates are annualized, net of recoveries." The page offers charge-off and delinquency tables for All, 100 largest and Other commercial banks, each SA and NSA.
2. Supports.
3. Primary documentation for the target series. No values were requested or read.

### E9. FFIEC Uniform Retail Credit Classification and Account Management Policy
URL: https://www.federalreserve.gov/frrs/guidance/uniform-retail-credit-classification-and-account-management-policy.htm
1. Found: "Closed-end retail loans that become past due 120 cumulative days and open-end retail loans that become past due 180" ... (continues: cumulative days from the contractual due date should be classified loss and charged off). FFIEC, June 12, 2000 (SR 00-8), effective for reporting from the December 31, 2000 call report.
2. Supports.
3. Primary (supervisory policy). One note for the builder, not attributed by the card: the policy dates from 2000, so the 180-day clock is not documented by this source for the 1985 to 2000 part of the sample.

### E10. BLS CPI fact sheet: owners' equivalent rent and rent
URL: https://www.bls.gov/cpi/factsheets/owners-equivalent-rent-and-rent.htm
1. Found: "The CPI program collects rent data from each sampled unit every 6 months." Also: "Rents are collected for the same housing units every 6 months."
2. Supports. The quote is confirmed on the page. (My reader also summarises, so this is a second summariser pass, not a raw-HTML check.)
3. Primary documentation for the card's rent input (CPI rent of primary residence).

### E11. Federal Reserve 2025 stress test scenarios
URL: https://www.federalreserve.gov/publications/2025-stress-test-scenarios.htm
1. Found: "Each scenario includes 28 variables." "Six measures of economic activity and prices:" ... "quarterly percent changes (at an annualized rate) in real and nominal gross domestic product (GDP)," "real and nominal disposable personal income, the Consumer Price Index for All Urban Consumers (CPI)," "and the unemployment rate of the civilian non-institutional population aged 16 years and over."
2. Supports. The card's quote leaves out the "quarterly percent changes (at an annualized rate) in" qualifier and the unemployment-rate population definition, which does not change the meaning. The reader found no rent or wage series among the variables. It read the first 100,000 of 120,000 characters, so the final part of the page was not checked.
3. Primary (Board publication). It shows which variables standard loss models use, not card charge-offs themselves.

### E12. FEDS Notes, Barnes, Bopst and Driscoll (28 Feb 2025): predicting card delinquency rates
URL: https://www.federalreserve.gov/econres/notes/feds-notes/predicting-credit-card-delinquency-rates-20250228.html
1. Found: "It uses the prime rate, the unemployment rate, revolving credit balances adjusted for inflation"; "the net fraction of banks reporting on the Senior Loan Officer Opinion Survey (SLOOS) that they had tightened"; "the share of nonprime credit card balances, lagged [four] quarters"; "doing so considerably reduces the difference between the predicted and actual delinquency rates".
2. Supports. The note uses no rent or low-wage earnings variable.
3. Primary (Board staff note). The outcome is the card delinquency rate, a neighbour of the card's target, not the charge-off rate.

## plausible_oos_r2 (0.03)
Partly supported, as a bound only. The inputs the justification takes from sources are all in them:
- Kim and Son: 0.954, 0.979, 0.937, 1.012 and 1.036.
- Guerrieri and Welch: 0.0421 (0.0420787), 0.0459 (0.0458738), 0.0448 (0.0448381), 0.0382 (0.03816) and 0.0366 (0.0366087).
The squared conversions are arithmetic on those numbers. Neither source is about the bank credit card charge-off rate: one covers consumer-loan BHC rates, the other all-loan top-25 BHC rates. Kim and Son's benchmark was not confirmed word for word as the random walk. The point value 0.03 (one third of 0.09) is the author's assumption, and the card labels it so; no source supports it directly.

## Numbers attributed to a source but not found in it
None found. The bank-coverage wording is not confirmed by these sources:
- "all U.S. bank holding companies" for Kim and Son's "All Banks" column was not confirmed.
- The "25 largest bank holding companies" and "1996 to 2011" in E5 are not on the figure-data page; they come from the paper's text (E6). The text gives the window as ending 2011Q4 in one place and 2011q3 in another.
