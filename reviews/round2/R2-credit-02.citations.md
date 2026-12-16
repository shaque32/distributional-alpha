# Citation verification: R2-credit-02

Verifier: citation_verifier (Round 2). Method: I opened each citation_url once with WebFetch on 2026-12-16, sharing fetches with R2-credit-01 because the URLs overlap; there were 15 fetches across both cards. WebFetch hands the page to a summarising reader, so the quotes below are exact strings that reader returned. Some long sentences came back cut at about 125 characters; where that happened, the cut is marked with "...". I did not open any Federal Reserve Board charge-off data table or download.

Totals: supports 8 | partially 2 | does not support 0 | cannot tell 0 | not fetched 0

## Evidence items

### E1. Dettling and Hsu, FEDS (2017), minimum wages and consumer credit
URL: https://www.federalreserve.gov/econres/feds/minimum-wages-and-consumer-credit-impacts-on-access-to-credit-and-traditional-and-high-cost-borrowing.htm
1. Found: "Further, delinquency rates fall and credit scores rise in both the short run and one year later."
2. Partially. The quote is on the page, but the sentence names no borrower group. "Among lower-income borrowers" comes only from context, the preceding finding on lower-income adults.
3. Primary (Board working paper). The predictor is state minimum wages, not a low-wage wage bill, and the outcome is credit-report delinquency, not bank card charge-offs.

### E2. Philadelphia Fed brief (Bhutta, Nov 2023)
URL: https://www.philadelphiafed.org/-/media/frbp/assets/consumer-finance/briefs/cfiresearchbrief-bhutta-nov-2023.pdf
1. Found: "a 1 standard deviation increase in rent growth is associated with an additional increase in credit card delinquency" ... "of 0.2 percentage points among renters relative to homeowners."
2. Supports. The card states it at the right level: mechanism, one episode, not a forecast.
3. Primary. The data are NY Fed CCP/Equifax, individual-level regressions with county rent growth (RealPage), balanced panel 2019Q1 to 2023Q2. The outcome is the individual card delinquency rate, not bank charge-offs. The rent measure is market apartment rent, not CPI rent.

### E3. Liberty Street Economics (NY Fed, 10 Nov 2026)
URL: https://libertystreeteconomics.newyorkfed.org/2026/11/a-look-at-the-wider-divide-in-credit-card-delinquency-by-income/
1. Found: "have squeezed consumers, with inflation outpacing wage growth for low-income brackets" (preceded by "namely high inflation and rising borrowing costs"); "when forbearances, stimulus payments, and reduced consumption led to improved payment behavior"; "an increasing share of new credit cards went to borrowers with lower incomes and credit scores".
2. Supports. The widening gap between low- and high-income areas, the squeeze, issuance to lower-score borrowers and the 2020 to 2021 explanation are all on the page. The post treats macro conditions as the main factor and looser supply as secondary.
3. Primary (NY Fed staff). Income groups are zip-code AGI quartiles. The outcome is the flow of card balances into 90+ day delinquency, not the bank charge-off rate. The post does not mention rent or renters.

### E4. Kim and Son, MPRA 116880
URL: https://mpra.ub.uni-muenchen.de/116880/1/MPRA_paper_116880.pdf
1. Found. Abstract: "while enhancing predictive contents for consumer loan CORs is difficult especially at short horizons." Table A4, Consumer Loans COR, h=1:
   - All Banks, AR-augmented columns: PLSAR 0.948 to 0.972 (0.954 at one factor), PCAR 0.937 to 1.004, AR 1.012.
   - Top 10, AR-augmented columns: PLSAR 0.979 to 1.003 (0.979 at one factor), PCAR 0.971 to 1.006, AR 1.036.
   - 237 FRED-QD predictors. Sample 1986:III to 2021:I.
2. Supports, as an outside bound. My fetch did not return an explicit statement that "RRMSPE" is relative to the random walk, though plain AR at 1.012 > 1 is consistent with that reading. "All Banks" was not confirmed to mean all U.S. BHCs.
3. Primary. The unit is consumer-loan net charge-off rates of BHCs (all consumer loans), not the all-commercial-bank credit card rate.

### E5. Guerrieri and Welch, FEDS 2012-49, figure data
URL: https://www.federalreserve.gov/pubs/feds/2012/201249/figure_data.html
1. Found. Figure 2A, 1-step: Random walk 0.0458738, Model -6 0.0448381, Model -5 0.0420787. Figure 10A (sample ending 2007Q4): Random walk 0.0366087, Model -5 0.03816. All are on the page.
2. Partially. The numbers are present, but the page does not define the models or give the sample or banks. The paper's text (not cited by this card) gives top 25 BHCs and a 1996q1 to 2011Q4 window.
   - The card's "model 6 = unemployment and GDP" matches the text's "Models 6 and 7, both include unemployment, but drop HPI and GDP in turn". However, the text also describes model 6 as "with the level of unemployment and GDP". Whether Figure 2A's model 6 uses the change in unemployment is not stated on the page.
   - The card's wording "the combination with unemployment and GDP (model 6), ... with house prices added (model 5)" is accurate in content.
3. Primary. The unit is total all-loan net charge-offs of the top 25 BHCs.

### E6. Board charge-off release, "About"
URL: https://www.federalreserve.gov/releases/chargeoff/about.htm
1. Found: "Charge-off rates for any category of loan are defined as the flow of a bank's net charge-offs" ... ; "Data for each calendar quarter become available approximately sixty days after the end of the quarter."
2. Supports.
3. Primary documentation for the target series.

### E7. FFIEC Uniform Retail Credit Classification policy
URL: https://www.federalreserve.gov/frrs/guidance/uniform-retail-credit-classification-and-account-management-policy.htm
1. Found: "Closed-end retail loans that become past due 120 cumulative days and open-end retail loans that become past due 180" ... (continues: from the contractual due date ... classified loss and charged off). FFIEC, June 12, 2000.
2. Supports.
3. Primary. Note: this is a 2000 policy, so it does not by itself document the clock for 1985 to 2000.

### E8. Federal Reserve 2025 stress test scenarios
URL: https://www.federalreserve.gov/publications/2025-stress-test-scenarios.htm
1. Found: "Each scenario includes 28 variables." "Six measures of economic activity and prices:" ... "real and nominal disposable personal income, the Consumer Price Index for All Urban Consumers (CPI)," "and the unemployment rate of the civilian non-institutional population aged 16 years and over." GDP is in the preceding fragment.
2. Supports. No rent or wage series was found, but only the first 100,000 of 120,000 characters were read.
3. Primary.

### E9. FEDS Notes, Barnes, Bopst and Driscoll (28 Feb 2025)
URL: https://www.federalreserve.gov/econres/notes/feds-notes/predicting-credit-card-delinquency-rates-20250228.html
1. Found: "It uses the prime rate, the unemployment rate, revolving credit balances adjusted for inflation"; SLOOS tightening measure; "the share of nonprime credit card balances, lagged [four] quarters".
2. Supports.
3. Primary. The outcome is the card delinquency rate, not the charge-off rate.

### E10. BLS CPI fact sheet: OER and rent
URL: https://www.bls.gov/cpi/factsheets/owners-equivalent-rent-and-rent.htm
1. Found: "The CPI program collects rent data from each sampled unit every 6 months."
2. Supports. The quote is confirmed on the page, through a second summariser pass rather than a raw-HTML check.
3. Primary documentation for the rent input.

## plausible_oos_r2 (0.02)
Partly supported, as a bound only. The Kim and Son figures (0.954, 0.979, 0.937, 1.012, 1.036) and the Guerrieri and Welch RMSEs (0.0448 against 0.0459, i.e. 0.0448381 against 0.0458738) are in the sources.

The step "labour-market information of the kind this predictor carries is thus worth about 0.04 in total" is the author's inference from an all-loan, top-25-BHC result, 1 - (0.0448381/0.0458738)^2, which is about 0.045. That result's model 6 is described in the paper once as using the level of unemployment, which this page does not resolve. "Half of that: 0.02" is an assumption, labelled as such. Neither source studies the credit card charge-off rate or any distributional labour measure.

## Numbers attributed to a source but not found in it
None found. "All U.S. bank holding companies" for Kim and Son's "All Banks" column is not confirmed by my fetch.
