# SOURCES: housing (Wave 2)

All fetches were made on 2026-12-15 (UTC date; the agent has no clock tool, so no time of day is recorded).
WebFetch passes pages through a summarizing model, caps quotes near 125 characters and often serves a stored
copy; where it reported one, the stored copy's own timestamp is given as `stored_copy`. Quotes below are the
exact fragments WebFetch returned inside quotation marks. Fragments marked (a)/(b) are consecutive pieces of one
sentence. Text the tool returned as paraphrase is listed under `paraphrase_only` and is NOT used as a card quote.
Every quote must be re-checked by code against raw page text. WebFetch calls used: 25 of 25 (24 returned
content, 1 failed).

Cards cite only sources 1 to 24. Quotes used in a card are marked [card].

1. url: https://www.fhfa.gov/data/national-mortgage-database-aggregate-statistics
   fetched_at: 2026-12-15
   stored_copy: 2026-12-14 21:26 UTC
   quotes:
   - "a nationally representative five percent sample of residential mortgages in the United States"
   - "Quarterly Data (2013 Q1 - 2026 Q2)" [card H-housing-01] (Outstanding Residential Mortgage Statistics)
   - "Quarterly Data (2002 Q1 - 2026 Q2)" (Residential Mortgage Performance Statistics)
   - "Page last updated: September 30, 2026."
   - "all CSV files are zipped."
   paraphrase_only: New Residential Mortgage Statistics are annual 1998 to 2025, quarterly 1998 Q1 to 2025 Q4,
     monthly January 1998 to December 2025. No statement on revisions, copyright or terms on the page.

2. url: https://www.fhfa.gov/research/papers/wp2403
   fetched_at: 2026-12-15
   stored_copy: 2026-12-14 13:28 UTC
   title: Working Paper 24-03, The Lock-In Effect of Rising Mortgage Rates (Batzer, Coste, Doerner, Seiler; 2024-03-18)
   quotes:
   - "nearly all 50 million active mortgages have fixed rates" [card H-housing-01]
   - "most have interest rates far below prevailing market rates"
   - "the probability of sale is decreased by 18.1%"
   - "prevented 1.33 million sales between 2022Q2 and 2023Q4"
   - "increased home prices by 5.7%"
   paraphrase_only: the 18.1 percent is per percentage point by which market rates exceed the origination rate;
     higher rates directly lowered prices by 3.3 percent.

3. url: https://www.nber.org/papers/w25157
   fetched_at: 2026-12-15
   stored_copy: 2026-11-12 16:06 UTC
   title: Mortgage Prepayment and Path-Dependent Effects of Monetary Policy (Berger, Milbradt, Tourre, Vavra; NBER WP 25157, October 2018, revised March 2020)
   quotes:
   - "depends not just on their current level but also on their previous path" [card H-housing-01]

4. url: https://www.bls.gov/cpi/research-series/r-cpi-ntr.htm
   fetched_at: 2026-12-15
   stored_copy: 2026-12-15 04:38 UTC
   quotes:
   - "are research index series that use data sourced from data collected for the Consumer Price Index (CPI)."
   - "The R-CPI-NTR and R-CPI-ATR are released quarterly - generally in January, April, July, and October."
   - "Data are released with a one-quarter lag."
   - "Perpetually revised, with recent periods being prone to large revisions"
   - "The R-CPI-NTR and R-CPI-ATR are currently calculated as prototype research indexes."
   - "These indexes are calculated outside of the official CPI production system."
   - "BLS paused publication of the R-CPI-NTR and R-CPI-ATR data in April 2026." [card H-housing-02]
   paraphrase_only: coverage "2005q1-present" (NTR) and "1999q4-present" (ATR); archived files
     r-cpi-ntr-and-r-cpi-atr-2023q3.xlsx through -2025q3.xlsx.

5. url: https://www.fhfa.gov/data/dashboard/nmdb-outstanding-residential-mortgage-statistics
   fetched_at: 2026-12-15
   stored_copy: 2026-12-15 06:29 UTC
   quotes:
   - "The NMDB is a de-identified loan-level database of closed-end first-lien residential mortgages"
   - "containing a nationally representative 5 percent sample of mortgages in the United States."
   note: the dashboard page shows no figures in text form; no value of the outstanding average rate was read.

6. url: https://www.clevelandfed.org/publications/working-paper/2023/wp-2238r-disentangling-rent-index-differences
   fetched_at: 2026-12-15
   title: Disentangling Rent Index Differences: Data, Methods, and Scope (Adams, Loewenstein, Montag, Verbrugge; WP 22-38R, 2023-09-28)
   quotes:
   - "Rent measurement determines 32 percent of the CPI." [card H-housing-02]
   - "New-tenant rent inflation provides information about future all-tenant rent inflation." [card H-housing-02]
   - "Nevertheless, policymakers should integrate new-tenant inflation into inflation forecasts and monetary policy decisions."
   note: the page read gives no number of quarters for the lead.

7. url: https://www.fhfa.gov/document/d/nmdb/nmdb-aggregate-statistics-data-dictionary-technical-notes-2026q1.pdf
   fetched_at: 2026-12-15
   quotes:
   - "Average interest rate at time of origination"
   - "Contract Interest rate at time of origination"
   - "may be revised in the future as the reporting gap closes"
   - "a statistically valid 1-in-20 random sample"
   - "is a 5% sample and not a census of the mortgage universe"
   paraphrase_only: outstanding statistics include AVE_INTRATE and rate-band shares (below 3, 3 to 4, 4 to 5,
     5 to 6, 6 and above), adjustable-rate and fixed-rate shares, credit-score bands, loan age and
     mark-to-market loan-to-value; the latest two quarters of performance statistics are preliminary;
     geography is national, regions, divisions and states (states and metros only for selected series).

8. url: https://www.federalreserve.gov/newsevents/speech/powell20221130a.htm
   fetched_at: 2026-12-15
   title: Chair Powell, Inflation and the Labor Market, 2022-11-30
   quotes:
   - (a) "Housing services inflation measures the rise in the price of all rents" (b) "the rise in the rental-equivalent cost of owner-occupied housing."
   - (a) "Housing inflation tends to lag other prices around inflation turning points, however," (b) "because of the slow rate at which the stock of rental leases turns over." [(b) card H-housing-02]
   - "The market rate on new leases is a timelier indicator of where overall housing inflation will go over the next year or so." [card H-housing-02]
   - (a) "But as long as new lease inflation keeps falling, we would expect housing services inflation" (b) "to begin falling sometime next year."

9. url: https://www.census.gov/housing/hvs/data/histtabs.html
   fetched_at: 2026-12-15
   stored_copy: 2026-12-14 06:49 UTC
   quotes:
   - "Table 1. Quarterly Rental Vacancy Rates: 1956 to Present" [card H-housing-02]
   - "Table 11A/B. Quarterly Median Asking Rent and Sales Price of the U.S. and Regions: 1988 to Present"
   - "Table 17. Quarterly Homeownership Rates by Family Income: 1994 to Present" [card H-housing-03]
   paraphrase_only: in Q2 2026 the inventory series was revised back to Q2 2020 using Vintage 2025 controls;
     the same procedure is to be repeated each year.

10. url: https://www.federalreserve.gov/econres/feds/inframarginal-borrowers-and-the-mortgage-payment-channel-of-monetary-policy.htm
    fetched_at: 2026-12-15
    title: Inframarginal Borrowers and the Mortgage Payment Channel of Monetary Policy (Daniel Ringo; FEDS 2024-069, August 2024)
    quotes:
    - "are the most important conduit, explaining over half of the pass-through." [card H-housing-01]
    paraphrase_only: pass-through to aggregate mortgage debt service is large despite fixed rates; adjustable-rate
      borrowers and marginal refinancers each explain about 20 percent; the effect builds over time.

11. url: https://www.federalreserve.gov/econres/feds/locked-in-rate-hikes-housing-markets-and-mobility.htm
    fetched_at: 2026-12-15
    stored_copy: 2026-12-14 20:02 UTC
    title (as returned): Locked In: Mobility, Market Tightness, and House Prices (Aladangady, Krimmel, Scharlemann; November 2024, revised May 2025). The URL slug reads "rate hikes, housing markets, and mobility".
    quotes:
    - "Rising interest rates in 2022 significantly increased moving costs for homeowners with low fixed-rate mortgages."
    - "the decline in moves due to the rising gap between market rates and homeowners' fixed rates."
    paraphrase_only: 44 percent of the 2021 to 2022 drop in mortgage-borrower mobility attributed to lock-in;
      the 2022 shock raised house prices by 8 percent given tight starting conditions and would have had
      little effect in a balanced market such as 2019. Not used as a card quote.

12. url: https://www.federalreserve.gov/newsevents/speech/jefferson20240520a.htm
    fetched_at: 2026-12-15
    title: Vice Chair Jefferson, speech of 2024-05-20
    quotes:
    - "the 30-year fixed mortgage rate is about 7 percent, while the average outstanding mortgage rate is about 4 percent." [cards H-housing-01, H-housing-03]
    - "This lower outstanding mortgage rate is due to households who locked in rates during lower-interest periods"
    - "It is often argued that this loan structure dampens the effect of monetary policy."
    - (a) "Fixed-rate mortgages do dampen the effect of monetary policy, but," (b) "not as much as previously thought." [(a) card H-housing-01]
    - "As such, it's an important channel of monetary policy transmission."
    - (not used in cards; contains dashes that may not match raw text) "changes in market rents—or what a new tenant pays to rent—take a long time to pass through to PCE housing services prices"

13. url: https://www.bls.gov/opub/mlr/2024/article/examining-us-inflation-across-households-grouped-by-equivalized-income.htm
    fetched_at: 2026-12-15
    note: page text is 120,000 characters; only the first 100,000 were read.
    quotes:
    - "The inflation gap between the two quintiles was 0.28 percentage point per year." [card H-housing-02]
    - "the inflation gap between the lowest and highest income households was 7.70 percentage points"
    - "the first-quintile budget share is more than 10.9 percentage points greater than the fifth-quintile budget share." [cards H-housing-02, H-housing-03] (rent of primary residence)
    - "the first-quintile budget share is 7.4 percentage points smaller than the fifth-quintile budget share." (owners' equivalent rent)
    paraphrase_only: chart values for 2021: rent 14.8 percent (first quintile) against 3.8 percent (fifth);
      owners' equivalent rent 20.5 against 27.9 percent; Table 3: 53 percent of first-quintile households rent
      against 17 percent of the fifth.

14. url: https://www.newyorkfed.org/medialibrary/interactives/householdcredit/data/pdf/hhdc_2026q3.pdf
    fetched_at: 2026-12-15
    title: Quarterly Report on Household Debt and Credit, 2026 Q3
    quotes:
    - "Balances on home equity lines of credit (HELOC) rose by $23 billion" [card H-housing-03]
    - "Home equity lines of credit (HELOC) limits rose by $31 billion (2.9%)"
    - "About 62,000 individuals had new foreclosures on their credit reports, an increase from the previous quarter."
    paraphrase_only: mortgage balances rose by 257 billion dollars to 13.4 trillion, about half from re-reporting
      after a reporting gap; HELOC rise was the 18th consecutive and the largest since 2005, balance 481 billion;
      595 billion of mortgage originations; mortgage transition into early delinquency "continued to tick up";
      chart titles include Mortgage Originations by Credit Score, Flow into Early Delinquency (30+) by Loan Type,
      Flow into Serious Delinquency (90+) by Loan Type, Quarterly Transition Rates for Current Mortgage Accounts,
      Number of Consumers with New Foreclosures and Bankruptcies, and state charts for select states; credit
      score changed to VantageScore 4.0 from 2026 Q1.

15. url: https://www.bls.gov/cpi/research-series/r-cpi-i.htm
    fetched_at: 2026-12-15
    stored_copy: 2026-12-14 03:18 UTC
    quotes:
    - "The research CPI by equivalized income quintiles (R-CPI-I)"
    - "Monthly indexes are available from December 2005 for the R-CPI-I and R-C-CPI-I."
    - "BLS plans for an annual release in March using data from the prior year."
    - "Release of indexes may be delayed due to resource availability and other constraints."
    - "BLS sometimes revises research indexes"
    - "These research series also may have larger measurement error than the official published indexes."
    - "Relative importance values for select aggregates are also available."

16. url: https://www.federalreserve.gov/releases/z1/dataviz/dfa/index.html
    fetched_at: 2026-12-15
    quotes:
    - "provide quarterly estimates of the distribution of a comprehensive measure of U.S. household wealth"
    - "the assets and liabilities for each sub-population on a quarterly basis between SCF surveys"
    - "these balance sheets for each quarter beyond the most recent survey year."
    - "Last Update: September 18, 2026"
    note: the page read does not name real estate or home mortgages as categories; that the accounts carry a
      real-estate line by wealth percentile is recollection and was not verified this wave.

17. url: https://www.fhfa.gov/faqs/hpi
    fetched_at: 2026-12-15
    stored_copy: 2026-12-14 19:59 UTC
    quotes:
    - "FHFA releases HPI reports and data monthly."
    - "Every three months, FHFA publishes a more comprehensive report."
    - "posted at 9:00 a.m. Eastern Time on the scheduled release dates."
    - "generally receives data on new originations with a lag of about two months."
    - "FHFA revises historical FHFA HPI estimates as additional transaction data become available."
    - "constructed from purchase transaction data received from Fannie Mae or Freddie Mac"
    - "The FHFA HPI data are freely available for download."
    - "back to 1975"
    paraphrase_only: FHFA says it intends to protect its branding and intellectual property and suggests the
      attribution "Source: FHFA HPI®"; no explicit public-domain statement; no statement on archived vintages.

18. url: https://www.imf.org/-/media/files/publications/weo/2024/april/english/ch2.pdf.md
    fetched_at: 2026-12-15
    stored_copy: 2026-12-13 22:45 UTC
    title: IMF World Economic Outlook, April 2024, Chapter 2, Feeling the Pinch? Tracing the Effects of Monetary Policy through Housing Markets
    quotes:
    - "A high share of FRMs significantly dampens the transmission of monetary policy to consumption" [card H-housing-01]
    - "Transmission is stronger where fixed-rate mortgages (FRMs) are less common."
    - "Transmission is stronger where household debt is high."
    - "Transmission is stronger where housing supply is more restricted."
    - "the prevalence of fixed-rate mortgages has increased, regulatory LTV limits have been tightened"

19. url: https://www.nber.org/papers/w25152
    fetched_at: 2026-12-15
    title: State Dependent Effects of Monetary Policy: the Refinancing Channel (Eichenbaum, Rebelo, Wong; NBER WP 25152; American Economic Review 2022)
    quotes:
    - (a) "We show that the efficacy of monetary policy is state dependent," (b) "varying in a systematic way with the pool of potential savings from refinancing." [(b) card H-housing-01]
    - (a) "We find that this potency is substantially reduced both during the period" (b) "and for a substantial amount of time after interest rates renormalize."

20. url: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/det_38_ind_port.html
    fetched_at: 2026-12-15
    quotes:
    - "We assign each NYSE, AMEX, and NASDAQ stock to an industry portfolio at the end of June of year t"
    - "based on its four-digit SIC code at that time."
    - "Download industry definitions"
    note: the page lists daily returns from 1 July 1926; the definitions of the construction and finance groups
      are in a zip file that was not read. Not cited in any card as evidence.

21. url: https://www.federalreserve.gov/monetarypolicy/fomcminutes20261028.htm
    fetched_at: 2026-12-15
    stored_copy: 2026-12-15 01:51 UTC
    quotes:
    - "and residential mortgage activity declined further amid the sharp rise in mortgage rates." [card H-housing-01]
    - "Mortgage credit availability continued to ease gradually, even as elevated interest rates kept origination activity subdued."
    - "Many observed that higher borrowing costs and more selective lending had weighed somewhat on residential investment,"
    - "A few noted that higher prices of necessities were straining the budgets of lower- and middle-income households," [card H-housing-03]
    - "citing higher mortgage interest rates as well as wider credit spreads for some higher-risk and AI-related borrowers"
    note: per the fetch, the minutes do not mention housing services inflation, shelter or rents.

22. url: https://www.census.gov/housing/hvs/files/qtr226/Q226press.pdf
    fetched_at: 2026-12-15
    stored_copy: 2026-12-12 15:22 UTC
    quotes:
    - "FOR RELEASE AT 10:00 AM EST, July 28, 2026"
    - "QUARTERLY RESIDENTIAL VACANCIES AND HOMEOWNERSHIP, SECOND QUARTER 2026"
    - "The rental vacancy rate was not statistically different from the rate in the second quarter 2025" [card H-housing-02]
    - "The homeownership rate of 65.0 percent was virtually the same as the rate in the second quarter 2025"
    - "the median asking rent for vacant for rent units was $1,531"
    - "Beginning in the second quarter 2026, the housing inventory estimates are based on vintage 2025 housing unit controls."
    - "Next release: October 28, 2026."
    paraphrase_only: rental vacancy 7.3 percent against 7.0 a year earlier; homeownership 77.9 percent at or above
      median family income (78.7 a year earlier) and 52.1 percent below (51.4); Q4 2025 estimates use November
      and December only because of a lapse in federal funding.

23. url: https://www.fhfa.gov/news/news-release/fhfa-house-price-index-up-0.3-percent-in-august-up-2.4-percent-from-last-year
    fetched_at: 2026-12-15
    quotes:
    - "U.S. house prices rose nationwide in August, up 0.3 percent from the previous month"
    - "House prices rose 2.4 percent from August 2025 to August 2026."
    - "The previously reported 0.3 percent price increase in July was revised down to 0.2 percent."
    - "The next HPI report will be released on November 24, 2026,"
    - "The flagship FHFA HPI uses seasonally adjusted, purchase-only data from Fannie Mae and Freddie Mac."
    paraphrase_only: publication date shown as 10/27/2026.

24. url: https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-housing.htm
    fetched_at: 2026-12-15
    stored_copy: 2026-12-15 02:55 UTC
    quotes:
    - (a) "Thirty-three percent of adults with less than $50,000 of income owned their home" (b) "compared with 86 percent of adults with an income of $100,000 or more." [(a) card H-housing-01, (b) card H-housing-03]
    - "Among renters, the median reported rent held steady at $1,200 but remained up from $1,100 in 2023."
    - (a) "Nearly one-third of renters with less than $50,000 in income reported being behind on rent" (b) "compared with 5 percent among renters with income of at least $100,000." [(a) card H-housing-03]
    - "Twenty-three percent of renters reported that they had been behind on their rent at some point in the past year."
    - "Although mortgage interest rates were down from their 2023 peak, they remained well above rates from 2010–21."
    - "Last Update: May 26, 2026"

25. url: https://www.census.gov/data/tables/2026/demo/hhp/2609.html
    fetched_at: 2026-12-15
    result: FAILED (client error at the site); nothing retrieved. No claim rests on this page. Search-result
      titles only (not evidence): "September 2026 HTOPS Household Pulse: September 9 – October 12".

Search queries (WebSearch, not counted as fetches) were used only to find the URLs above.
