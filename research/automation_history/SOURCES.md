# SOURCES: automation_history (Wave 2)

All fetches were made on 2026-12-15 (UTC date of the session; the agent has no clock, so no time of day is
recorded). WebFetch returns a model summary and often a stored copy; where it reported the stored copy's
`retrieved_at`, that is given. Quotes are the fragments WebFetch returned as verbatim (capped near 125 characters).
They must be checked by code against raw page text before use. Where a fragment may have been trimmed at a clause
boundary, trailing punctuation has been dropped. WebFetch calls used: 25 of 25 (two returned no data, S07 and S08).

Legend: P = primary or official source; S = secondary (news); W = working paper or journal page.

## S01 (P) Federal Reserve Board, Monetary Policy Report of July 2013 (in Annual Report 2013)
- url: https://www.federalreserve.gov/publications/annual-report/2013-monetary-policy-report-of-July-2013.htm
- fetched_at: 2026-12-15
- quotes:
  - "yields on 5-, 10-, and 30-year nominal Treasury securities have increased between 65 and 85 basis points, on net"
  - "The rise in longer-term yields appears to have been amplified by a pullback from duration risk"
  - "most expecting the first increase to occur in 2015 or 2016"
  - "suggesting that investors may now expect the target funds rate to lift off from its current range significantly earlier"
  - "dealers' expectations of the date of liftoff have moved up one quarter since the end of last year"
  - "the unemployment rate, at 7-1/2 percent in June, was still well above levels prevailing prior to the recent recession"
  - "the fraction of the unemployed who had been out of work for more than six months remained greater than one-third"
  - "Increases in hourly compensation continue to be restrained by the weak condition of the labor market."
  - "mortgage credit remains limited for borrowers without excellent credit scores or the ability to make sizable down payments"
  - "tight credit conditions for some households are still likely restraining residential investment and consumer spending"
  - "Mortgage interest rates have increased significantly in the past couple of months"
  - "Yields on 30-year agency MBS increased more than those on Treasury securities, rising about 1-1/4 percentage points, on net"
- note: the fetch said the page gives no 2-year yield figure and has no separate discussion of lower-income households.

## S02 (P) FOMC Minutes, December 14-15, 2021
- url: https://www.federalreserve.gov/monetarypolicy/fomcminutes20211215.htm
- fetched_at: 2026-12-15
- quotes:
  - "Regarding the outlook for U.S. monetary policy, expectations for a reduction in policy accommodation shifted forward notably."
  - "The median respondent's projected timing for the first increase in the target range for the federal funds rate"
  - "also moved earlier from the first quarter of 2023 to June 2022"
  - "rising inflation and FOMC communications appeared to have put substantial upward pressure on shorter-dated Treasury yields"
  - "contributed to a notable rise in two- and five-year Treasury yields"
  - "the associated burden on U.S. households, particularly those who had limited scope to pay higher prices"
  - "depleted savings, particularly for lower-income households"
  - "the Committee decided to keep the target range for the federal funds rate at 0 to 1/4 percent"
- note: fragments; the second and third quotes are parts of one sentence about the Desk survey.

## S03 (P) BLS, Real Earnings news release for June 2022 (archived release of 2022-07-13)
- url: https://www.bls.gov/news.release/archives/realer_07132022.htm
- fetched_at: 2026-12-15
- quotes:
  - "Real average hourly earnings decreased 3.6 percent, seasonally adjusted, from June 2021 to June 2022."
  - "resulted in a 4.4-percent decrease in real average weekly earnings over this period"
  - "From June 2021 to June 2022, real average hourly earnings decreased 3.1 percent, seasonally adjusted."
  - "The Consumer Price Index for Urban Wage Earners and Clerical Workers (CPI-W) is used to deflate"
  - "Transmission of material in this release is embargoed until 8:30 a.m. (ET), Wednesday, July 13, 2022"
- note: the third quote (3.1 percent) is for production and nonsupervisory employees. The page
  is an archived first-print release, which shows BLS keeps point-in-time copies of this release.

## S04 (P) US Treasury, daily par yield curve rates archive 1990-2023 (CSV)
- url: https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rate-archives/par-yield-curve-rates-1990-2023.csv
- fetched_at: 2026-12-15 (stored copy retrieved_at 2026-12-14 14:58 UTC); fetched twice (2 calls)
- header: "date,1 mo,2 mo,3 mo,4 mo,6 mo,1 yr,2 yr,3 yr,5 yr,7 yr,10 yr,20 yr,30 yr"
- quotes (rows):
  - "12/31/1993,,,3.07,,3.3,3.63,4.25,4.58,5.21,5.53,5.83,6.48,6.35"
  - "01/03/1994,,,3.16,,3.39,3.67,4.3,4.66,5.29,5.66,5.92,6.54,6.41"
  - "02/03/1994,,,3.2,,3.37,3.73,4.28,4.6,5.17,5.48,5.81,6.38,6.31"
  - "02/04/1994,,,3.3,,3.49,3.84,4.42,4.75,5.32,5.62,5.94,6.49,6.37"
  - "11/07/1994,,,5.42,,5.93,6.42,7.06,7.39,7.73,7.89,8.05,8.3,8.16"
  - "12/30/1994,,,5.68,,6.51,7.2,7.69,7.8,7.83,7.84,7.84,8.02,7.89"
  - "12/29/1995,,,5.1,,5.17,5.18,5.18,5.25,5.38,5.49,5.58,6.01,5.96"
- note: WebFetch exposes only the first 120,000 characters of this file (1990 to mid-1996), so later years came
  from the per-year files S05, S06, S09. The fetch was unsure whether the 01/03/1995 row was complete; it is not used.

## S05 (P) US Treasury, daily par yield curve rates, 2013 (CSV)
- url: https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/2013/all?type=daily_treasury_yield_curve&field_tdr_date_value=2013&page&_format=csv
- fetched_at: 2026-12-15
- header: Date,"1 Mo","3 Mo","6 Mo","1 Yr","2 Yr","3 Yr","5 Yr","7 Yr","10 Yr","20 Yr","30 Yr"
- quotes (rows):
  - "01/02/2013,0.07,0.08,0.12,0.15,0.27,0.37,0.76,1.25,1.86,2.63,3.04"
  - "05/01/2013,0.03,0.06,0.08,0.11,0.20,0.30,0.65,1.07,1.66,2.44,2.83"
  - "05/02/2013,0.02,0.05,0.08,0.11,0.20,0.30,0.65,1.07,1.66,2.44,2.82"
  - "05/21/2013,0.04,0.04,0.09,0.12,0.26,0.39,0.84,1.31,1.94,2.75,3.14"
  - "05/22/2013,0.04,0.04,0.08,0.11,0.26,0.41,0.91,1.40,2.03,2.83,3.21"
  - "06/18/2013,0.04,0.05,0.08,0.13,0.27,0.48,1.07,1.58,2.20,3.00,3.34"
  - "06/25/2013,0.03,0.06,0.11,0.17,0.43,0.74,1.49,2.03,2.60,3.31,3.60"
  - "09/05/2013,0.03,0.02,0.06,0.16,0.52,0.97,1.85,2.45,2.98,3.64,3.88"
  - "09/17/2013,0.01,0.01,0.04,0.12,0.39,0.78,1.62,2.26,2.86,3.57,3.84"
  - "09/18/2013,0.01,0.01,0.04,0.11,0.34,0.67,1.43,2.05,2.69,3.46,3.75"
  - "12/31/2013,0.01,0.07,0.10,0.13,0.38,0.78,1.75,2.45,3.04,3.72,3.96"

## S06 (P) US Treasury, daily par yield curve rates, 2022 (CSV)
- url: https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/2022/all?type=daily_treasury_yield_curve&field_tdr_date_value=2022&page&_format=csv
- fetched_at: 2026-12-15 (stored copy retrieved_at 2026-12-14 22:07 UTC)
- header: Date,"1 Mo","2 Mo","3 Mo","4 Mo","6 Mo","1 Yr","2 Yr","3 Yr","5 Yr","7 Yr","10 Yr","20 Yr","30 Yr"
- quotes (rows):
  - "01/03/2022,0.05,0.06,0.08,,0.22,0.40,0.78,1.04,1.37,1.55,1.63,2.05,2.01"
  - "03/15/2022,0.22,0.31,0.46,,0.86,1.28,1.85,2.04,2.10,2.16,2.15,2.57,2.49"
  - "06/14/2022,1.19,1.55,1.83,,2.43,3.15,3.45,3.60,3.61,3.60,3.49,3.72,3.45"
  - "11/07/2022,3.78,4.04,4.29,4.39,4.62,4.80,4.72,4.63,4.39,4.31,4.22,4.55,4.34"
  - "12/30/2022,4.12,4.41,4.42,4.69,4.76,4.73,4.41,4.22,3.99,3.96,3.88,4.14,3.97"

## S07, S08 (P) US Treasury TextView pages for 2013 and 2022 (no data returned)
- urls: https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value=2013 and the same with 2022
- fetched_at: 2026-12-15
- result: page text contained only "Loading selected Treasury rates." No quote is used. Counted as two fetches.

## S09 (P) US Treasury, daily par yield curve rates, 2014 (CSV)
- url: https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/2014/all?type=daily_treasury_yield_curve&field_tdr_date_value=2014&page&_format=csv
- fetched_at: 2026-12-15 (stored copy retrieved_at 2026-12-13 00:57 UTC)
- quotes (rows):
  - "01/02/2014,0.01,0.07,0.09,0.13,0.39,0.76,1.72,2.41,3.00,3.68,3.92"
  - "05/01/2014,0.02,0.03,0.05,0.10,0.41,0.86,1.66,2.21,2.63,3.16,3.41"
  - "05/02/2014,0.01,0.02,0.05,0.10,0.42,0.89,1.67,2.20,2.60,3.12,3.37"
  - "09/05/2014,0.02,0.03,0.05,0.10,0.52,0.99,1.69,2.14,2.46,2.97,3.23"
  - "12/31/2014,0.03,0.04,0.12,0.25,0.67,1.10,1.65,1.97,2.17,2.47,2.75"

## S10 (P) FOMC projections table, December 15, 2021 (SEP)
- url: https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20211215.htm
- fetched_at: 2026-12-15 (stored copy retrieved_at 2026-12-15 06:25 UTC)
- values returned (table cells, not sentences; verify by code against the table): federal funds rate median
  2021 / 2022 / 2023 / 2024 / longer run = 0.1 / 0.9 / 1.6 / 2.1 / 2.5; September projection = 0.1 / 0.3 / 1.0 /
  1.8 / 2.5. PCE inflation median 5.3 / 2.6 / 2.3 / 2.1 / 2.0 (September 4.2 / 2.2 / 2.2 / 2.1 / 2.0). Core PCE
  4.4 / 2.7 / 2.3 / 2.1 (September 3.7 / 2.3 / 2.2 / 2.1). Unemployment 4.3 / 3.5 / 3.5 / 3.5 / 4.0.
- quote for the code check: "Federal funds rate"

## S11 (P) New York Fed press release, Household Debt and Credit, 2022 Q4 (released 2023-02-16)
- url: https://www.newyorkfed.org/newsevents/news/research/2023/20230216
- fetched_at: 2026-12-15
- quotes:
  - "The delinquency transition rate for credit cards and auto loans increased by 0.6 and 0.4 percentage points, respectively."
  - "stubbornly high prices and climbing interest rates may be testing some borrowers"
  - "increasing by $394 billion (2.4%) to $16.90 trillion"

## S12 (P, Federal Reserve Bank research) Kliesen, "Risk Management in Monetary Policymaking: The 1994-95 FOMC Tightening Episode", Federal Reserve Bank of St. Louis Review, Second Quarter 2025
- url: https://www.stlouisfed.org/publications/review/2025/apr/risk-management-monetary-policy-1994-95-fomc-tightening-episode
- fetched_at: 2026-12-15 (stored copy retrieved_at 2026-09-26 16:11 UTC)
- quotes:
  - "raised the policy rate by 300 basis points in a year"
  - "caught the Treasury market by surprise, triggering a sharp decline in long-term bond prices"
  - "The end result was the avoidance of a recession and an eventual slowing in inflation and inflation expectations."
  - "publicly signaled the FOMC's desire to normalize its policy rate"
- note: the fetch said the page text does not discuss unemployment, a jobless recovery or household conditions.

## S13 (P) Liberty Street Economics (New York Fed), "Just Released: Auto Loans in High Gear", 2019-02-12
- url: https://libertystreeteconomics.newyorkfed.org/2019/02/just-released-auto-loans-in-high-gear/
- fetched_at: 2026-12-15
- quotes:
  - "there were over 7 million Americans with auto loans that were 90 or more days delinquent at the end of 2018"
  - "crept up to 2.4 percent, substantially above the low of 1.5 percent seen in 2012"
  - "Borrowers with credit scores less than 620 saw their transitions into delinquency exceed 8 percent in the fourth quarter"
  - "a sharp worsening in the performance of the loans held by borrowers under 30 years old between 2014 and 2016"
  - "a development that is surprising during a strong economy and labor market"
  - "not all Americans have benefitted from the strong labor market"
- authors: Haughwout, Lee, Scally, van der Klaauw.

## S14 (S) Bloomberg News via BNN Bloomberg, Rokos fund losses, about early November 2021
- url: https://www.bnnbloomberg.ca/rokos-hedge-fund-on-track-for-worst-year-with-18-october-plunge-1.1677779
- fetched_at: 2026-12-15 (stored copy, retrieved_at unknown; page shows no exact publication date)
- quotes:
  - "hedge fund tumbled about 18% last month"
  - "now down more than 26% in 2021"
  - "had wagered that the difference between short- and long-term U.K. and U.S. government bond yields would widen"
- note: secondary source, a news report of fund performance, not an audited figure. The fetch said the page names
  Brevan Howard, Alphadyne and ExodusPoint as also losing in October 2021 but gives no positions for them.

## S15 (W) Jaimovich and Siu, "Job Polarization and Jobless Recoveries", NBER Working Paper 18334
- url: https://www.nber.org/papers/w18334
- fetched_at: 2026-12-15
- quotes:
  - "First, essentially all employment loss in routine occupations occurs in economic downturns."
  - "Job polarization refers to the shrinking share of employment in middle-skill, routine occupations"
- paraphrase returned (not verbatim): second finding, that aggregate jobless recoveries can be accounted for by
  jobless recoveries in routine occupations. Published in The Review of Economics and Statistics, 2020.

## S16 (W) Acemoglu and Restrepo, "Tasks, Automation, and the Rise in US Wage Inequality", NBER Working Paper 28920
- url: https://www.nber.org/papers/w28920
- fetched_at: 2026-12-15
- quotes: NONE. The fetch declined to return the abstract verbatim and gave a paraphrase only: 50 to 70 percent of
  changes in the US wage structure over four decades are attributed to relative wage declines of worker groups
  specialised in routine tasks in rapidly automating industries; task displacement explains much of the change in
  education wage gaps between 1980 and 2016. Use as paraphrase only; not eligible as an observed evidence quote.

## S17 (P) BLS, Productivity and Costs news release (archived release of 2026-08-06), structure only
- url: https://www.bls.gov/news.release/archives/prod2_08062026.htm
- fetched_at: 2026-12-15
- quotes (definitions and technical notes only; no data values were requested or recorded, because the release
  covers the sealed holdout period):
  - "The labor share, which is the percentage of output that accrues to workers in the form of compensation"
  - "Productivity and cost measures are revised on a regular schedule as more complete data become available."
  - "The first estimate is published within 40 days of the close of the reference quarter"
  - "The primary source of hours and employment data is the BLS Current Employment Statistics (CES) program."
  - "Wages and salaries of employees plus employers' contributions for social insurance and private benefit plans."
  - "The change for recent quarters is based on the Consumer Price Index for all urban consumers (CPI-U)."
- note: the fetch said no table has a row or column called labor share; tables give labor productivity, hourly
  compensation, unit labor costs and prices by sector, and the text refers to a rate "since the first quarter of 1947".

## S18 (P, Federal Reserve Board staff paper) Peneva and Rudd, "The Passthrough of Labor Costs to Price Inflation", FEDS 2015-042
- url: https://www.federalreserve.gov/econres/feds/the-passthrough-of-labor-costs-to-price-inflation.htm
- fetched_at: 2026-12-15 (stored copy retrieved_at 2026-12-14 06:07 UTC)
- quotes:
  - "We use a time-varying parameter/stochastic volatility VAR framework"
  - "We find little evidence that changes in labor costs have had a material effect on price inflation in recent years"
  - "Our results cast doubt on explanations of recent inflation behavior"

## S19 (P, Federal Reserve Board) Meade, Nozawa, Petrasek and Zickler, "The Effects of FOMC Communications before Policy Tightening in 1994 and 2004", FEDS Notes, 2015-09-24
- url: https://www.federalreserve.gov/econresdata/notes/feds-notes/2015/effects-of-fomc-communications-before-policy-tightening-in-1994-and-2004-20150924.html
- fetched_at: 2026-12-15 (stored copy retrieved_at 2026-12-11 08:13 UTC)
- quotes:
  - "market participants generally appeared to expect that the federal funds rate would remain unchanged in the near future"
  - "substantially underestimated the subsequent tightening"
  - "The tightening came sooner than investors had anticipated."
  - "111 basis points"
  - "300 basis points"
  - "the 10-year nominal Treasury yield increased 14 basis points on the day of the announcement"
  - "about 200 basis points over the next nine months"
  - "would be followed by similar increases at each of the remaining four meetings of the year"
  - "The 10-year Treasury yield in fact decreased 8 basis points on the day of the initial target rate increase"
  - "financial markets did not fully anticipate the Committee's decision"
- note: the fetch reported 111 basis points as the futures-implied tightening and 300 basis points as realised
  (1994); the horizon over which 111 was priced was not returned and must be read from the page. The fetch said
  the note does not compare the realised 2004 to 2006 path with futures.

## S20 (P) SEC EDGAR, Wasatch-Hoisington U.S. Treasury Fund summary prospectus (Form 497K) dated January 31, 2023
- url: https://www.sec.gov/Archives/edgar/data/806633/000119312523020294/d352640d497k.htm
- fetched_at: 2026-12-15 (stored copy retrieved_at 2026-04-01 21:26 UTC)
- quotes:
  - "Wasatch-Hoisington U.S. Treasury Fund"
  - "-34.14%"
  - "when HIMCo determines that economic conditions suggest lower inflation"
  - "vary from less than a year to a maximum of 25 years"
- values returned (table cells; verify by code): average annual total returns as of 12/31/22, Investor Class
  before taxes: 1 year -34.14%, 5 years -3.27%, 10 years 0.08%; Bloomberg US Aggregate Bond Index -13.01%, 0.02%,
  1.06%. Best quarter 26.16% (ended 3/31/2020), worst quarter -16.95% (ended 3/31/2021). Effective duration 19.50
  years as of September 30, 2022. Calendar-year bar chart values (including 2013) were not in the page text.

## S21 (P) FOMC Minutes, December 13-14, 2022 (PDF)
- url: https://www.federalreserve.gov/monetarypolicy/files/fomcminutes20221214.pdf
- fetched_at: 2026-12-15 (stored copy retrieved_at 2026-11-30 14:34 UTC)
- quotes:
  - "No participants anticipated that it would be appropriate to begin reducing the federal funds rate target in 2023."
  - "delinquency rates for credit cards and auto loans continued to rise over the third quarter"
  - "while those on auto loans surpassed their pre-pandemic peak"
  - "budgets were stretched for low-to-moderate-income households"
  - "especially for those already facing difficulty making ends meet"
  - "expectations for the Committee to maintain elevated policy rates through 2023"
  - "an unwarranted easing in financial conditions, especially if driven by a misperception by the public"
- quote with fraction characters (may not match raw text byte for byte): "raise the target range for the federal funds rate to 4¼ to 4½ percent"
- also returned: "the market-implied path of the federal funds rate in 2024 shifted down by as much as ¾ percentage point"

## S22 (primary for the practitioner's own view) Hoisington Investment Management, Quarterly Review and Outlook, Fourth Quarter 2021 (copy hosted by a newsletter publisher)
- url: https://ggc-mauldin-images.s3.amazonaws.com/uploads/pdf/20220125_OMS_Q1-Hoisington.pdf
- fetched_at: 2026-12-15
- quotes:
  - "the massive secular increase in debt levels relative to economic activity has undermined economic growth"
  - "extreme over-indebtedness reduces economic growth which, in turn, worsens demographics"
  - "The faster inflation shredded the budgets of about 75% of our households."
  - "the faster observed inflation of last year should unwind noticeably in 2022"
  - "as economic growth disappoints and inflation recedes in 2022"
  - "the level of real per capita disposable income equaled the year ago level"
- note: hosted copy, not the firm's own site; no individual author named on the page. The date in the file name
  (2022-01-25) is the host's, not confirmed as the letter's date.

## S23 (W) Brynjolfsson, Chandar and Chen, "Canaries in the Coal Mine? Six Facts about the Recent Employment Effects of Artificial Intelligence", Stanford Digital Economy Lab (page lists a revision of 2026-08-12)
- url: https://digitaleconomy.stanford.edu/publication/canaries-in-the-coal-mine-six-facts-about-the-recent-employment-effects-of-artificial-intelligence/
- fetched_at: 2026-12-15 (stored copy retrieved_at 2026-12-14 12:23 UTC)
- quotes:
  - "Adjustment is occurring through employment rather than base compensation."
  - "high-frequency administrative payroll data from ADP covering millions of U.S. workers through June 2026"
  - "Declines are concentrated in occupations where AI usage primarily substitutes for human tasks"
  - "where usage primarily complements workers, employment is flat or rising"
- quote with a dash character that may not match raw text: "employment of young workers (ages 22–25) in AI-exposed occupations now stands 19% below where it would be"
- note: the fetch said the page does not mention low-wage workers. The data are private payroll records, not a
  free public series, and the sample lies largely inside the lab's sealed holdout period (2024 onward).

## S24 (P) FOMC Minutes, December 18-19, 2018
- url: https://www.federalreserve.gov/monetarypolicy/fomcminutes20181219.htm
- fetched_at: 2026-12-15 (stored copy retrieved_at 2026-12-11 11:19 UTC)
- quotes:
  - "decided to raise the target range for the federal funds rate to 2-1/4 to 2-1/2 percent"
  - "shifted down markedly"
  - "only two additional quarter-point policy firmings next year"
  - "labor force participation had been improving for low-skilled workers and for prime-age workers"
  - "most measures of nominal wage growth had risen and were currently at levels that were broadly in line with trends"

## Search-only items (WebSearch result titles; not fetched, not used as evidence)
- Bloomberg headlines seen in search results: "A Wrong-Way Bet on Bond Yields Triggered Rokos, Alphadyne Losses"
  (2021-10-29) and "Hedge Fund Alphadyne Loses $1.5 Billion in Short Squeeze" (2021-08-03). The second headline
  describes a loss on a SHORT rates position, the opposite direction to a lower-for-longer trade. Neither page was
  read; they are leads only.
- Advisor Perspectives headline seen in search results: "Lacy Hunt Turns Bearish: Studying His Reversal"
  (2026-08-17). Not read; lead only.
