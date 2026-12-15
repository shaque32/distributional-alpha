# SOURCES: data_licensing (Wave 1)

All fetches were made on 2026-12-15 (session date; this agent has no shell, so clock time is not recorded).
`content_as_of` is the stored-copy time that WebFetch reported, where it reported one; "live or unstated" means the
tool gave no stored-copy note. WebFetch passes pages through a summarising reader that caps quotes near 125
characters, so most quotes below are sentence fragments. They are copied exactly as the reader returned them and
must be checked against raw page text by code. Where the reader returned only a paraphrase, no quote is listed and
the entry says so. 25 WebFetch calls were used (two URLs were read twice with different prompts).

- url: https://fred.stlouisfed.org/docs/api/terms_of_use.html
  fetched_at: 2026-12-15
  content_as_of: 2026-12-15 05:45 UTC (stored copy)
  quotes:
    - "Data series available through the FRED® API, may be owned by third parties and subject to copyright restrictions."
    - "Before using data series owned by third parties for anything other than your own personal use,"
    - "may impose or adjust the limit on the amount of bandwidth you may use"
    - "In order to use the FRED® API, you must have register for an API Key."
    - "Your FRED® API implementation must use this key"
    - "This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis."

- url: https://fred.stlouisfed.org/legal/
  fetched_at: 2026-12-15 (read twice)
  content_as_of: 2026-12-14 19:03 UTC (stored copy)
  quotes:
    - "Everything you see on FRED® belongs either to the Federal Reserve Bank of St. Louis or a third party."
    - "you are free to use FRED for your own non-commercial, educational, and personal uses"
    - "your own personal, non-commercial use."
    - "Conduct research, and support your own policy positions"
    - "may be used for internal commercial uses,"
    - "Don't do any data mining, scraping or extraction of FRED data."
    - "Store, cache, or archive any portion of the FRED® Services or FRED® Content"
    - "incorporate any FRED® Content in any database, compilation, archive, cache, or other medium."
    - "Use the FRED® Services or FRED® Content in connection with the development or training of any software program"
    - "or system or machine learning, including, but not limited to, large language models."
    - "deep learning, generative artificial intelligence"
    - "any other program or process commonly known as artificial intelligence."
    - "Engage, or otherwise participate, in the use of any data mining, mirroring, robots, scraping"
    - "Use scripts, spiders, scrapers, bots, or any manual or automatic technology"
    - "Use the FRED® API to engage in the wholesale downloading or accessing of FRED® Services or FRED® Content."
    - "Use the FRED® API only for purposes"
    - "without the prior written permission of the Bank, is strictly prohibited."
    - "Except as expressly provided in these Terms of Use"
    - "Series with a copyright notice are owned by third parties and have special restrictions."
    - "you must contact the data owner to obtain permission."
    - "The Bank cannot give you such permission."
    - "include but are not limited to FRED®, ALFRED®, GeoFRED®,"
    - "You are free to access and use FRED at no cost, subject to the full terms and conditions of the service."

- url: https://fred.stlouisfed.org/docs/api/fred/errors.html
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "Our API has rate limiting which returns a status code if exceeded."
    - "Up to 120 requests per minute are allowed before being served a 429 error code."
    - "Not complying with the throttling can result in a temporary block."
    - "If you have a reason that you need to exceed our limit, please contact us."

- url: https://fred.stlouisfed.org/series/bamlh0a0hym2
  fetched_at: 2026-12-15
  content_as_of: 2026-12-14 08:11 UTC (stored copy)
  quotes:
    - "Copyright, 2023, ICE Data Indices"
    - "ICE BofA Indices"
  paraphrase_only: Reproduction needs prior written permission from ICE Data Indices; internal use only; starting in April 2026 the series includes only 3 years of observations; daily, percent, not seasonally adjusted.

- url: https://www.federalreserve.gov/disclaimer.htm
  fetched_at: 2026-12-15
  content_as_of: 2026-12-14 15:12 UTC (stored copy)
  quotes:
    - "Unless otherwise indicated, information on Board's website is in the public domain and may be copied"
    - "Please cite to the Board as the source of the information."
    - "permission to copy and distribute such photo, graphic, or material must be obtained from the non-Board source."
    - "Permission to use copyrighted materials must be obtained from the original source and cannot be obtained from the Board."
    - "This permission extends only to a hyperlink, however"
  paraphrase_only: The first sentence continues with permission to distribute without asking. No sentence on automated access.

- url: https://www.newyorkfed.org/privacy/termsofuse.html
  fetched_at: 2026-12-15
  content_as_of: 2026-10-25 19:49 UTC (stored copy)
  quotes:
    - "The New York Fed grants you a non-exclusive license, subject to the Terms, to use, copy, and distribute Content"
    - "If you distribute the Content, you must make the Content available with the same permissions, conditions,"
    - "When you copy or distribute any Content, you must include any copyright notice and other source identifiers"
    - "© [year] Federal Reserve Bank of New York. Content from the New York Fed subject to the Terms of Use at newyorkfed.org."
    - "If you use the Consumer Credit Panel data, the proper attribution format is “New York Fed Consumer Credit Panel / Equifax.”"
    - "Third-party content the New York Fed publishes on the Website is owned by another party, and the New York"
    - "The Quarterly Report on Household Debt and Credit is analysis based on New York Fed Consumer Credit Panel / Equifax data."
    - "are calculated using data provided under a license granted to the New York Fed by DTCC Solutions LLC"
    - "If you use or distribute reference rate data or related information posted to the website, you must include"
    - "You may not, however, claim or assert any exclusive or unique rights in the name or acronym"
    - "Access the Content, manually or through an automated process or device, provided your access does not have"
    - "such as an RSS feed, an API, or tools provided by third parties"
    - "Last Updated: 6/9/2023"

- url: https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates
  fetched_at: 2026-12-15
  content_as_of: 2026-10-26 12:52 UTC (stored copy)
  quotes: []
  paraphrase_only: EFFR and OBFR published about 9:00 a.m. ET; SOFR published one business day after its value date; same-day revision about 2:30 p.m. ET if the change exceeds one basis point; first SOFR value date April 2, 2018, first published April 3, 2018; Markets Data APIs at markets.newyorkfed.org; no rate limit stated.

- url: https://www.newyorkfed.org/research/data_indicators/term-premia-tabs
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "present Treasury term premia estimates for maturities from one to ten years from 1961 to the present."
    - "ACM further estimate fitted yields and the expected average short-term rates for the same set of maturities."
    - "Data are available at daily and monthly frequencies, the latter being end-of-month observations."
    - "is based on a five-factor, no-arbitrage term structure model, described in detail in the references below,"

- url: https://www.newyorkfed.org/microeconomics/hhdc
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "By continuing to use our site, you agree to our Terms of Use and Privacy Statement."
  note: Page shell only; report content sits in an embedded frame.

- url: https://www.newyorkfed.org/householdcredit/hhdc-iframe
  fetched_at: 2026-12-15
  content_as_of: 2026-10-25 19:47 UTC (stored copy)
  quotes:
    - "HOUSEHOLD DEBT AND CREDIT REPORT (Q2 2026)"
    - "Quarterly Report on Household Debt and Credit (August 2026)"
    - "Transition into early delinquency ticked up for auto loans and mortgages"
    - "Transition rates into serious delinquency unchanged."
  note: URL was given by the reader as the frame embedded in the page above.

- url: https://www.philadelphiafed.org/surveys-and-data/real-time-data-research
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "Copyright 2026. All rights reserved. Federal Reserve Bank of Philadelphia."
    - "The real-time data set consists of vintages, or snapshots, of time series of major macroeconomic variables."
    - "The data set may be used by macroeconomic researchers to verify empirical results, to analyze policy, or to forecast."
    - "All data are updated at the end of each month."

- url: https://www.bls.gov/bls/linksite.htm
  fetched_at: 2026-12-15
  content_as_of: 2026-12-13 18:21 UTC (stored copy)
  quotes:
    - "everything that we publish, both in hard copy and electronically, is in the public domain"
    - "except for previously copyrighted photographs and illustrations"
    - "You are free to use our public domain material without specific permission"
    - "we do ask that you cite the Bureau of Labor Statistics as the source."
    - "Unauthorized use of the emblem is prohibited."

- url: https://www.bls.gov/developers/termsOfService.htm
  fetched_at: 2026-12-15
  content_as_of: 2026-12-14 11:14 UTC (stored copy)
  quotes:
    - "Data accessed through BLS.gov do not, and should not, include controls over its end use."
    - "Users may not modify or falsely represent content accessed through BLS.gov and still cite the source as BLS.gov."
    - "should cite the date that data were accessed or retrieved using the API."
    - "may be subject to certain limitations on access, calls, or use."
    - "that user's access to the API may be permanently or temporarily blocked."
    - "Last Modified Date: August 30, 2023"

- url: https://www.bls.gov/developers/api_faqs.htm
  fetched_at: 2026-12-15
  content_as_of: 2026-12-14 13:25 UTC (stored copy)
  quotes:
    - "Registered users may request up to 500 queries daily. Unregistered users may request up to 25 queries daily."
    - "Registered users may request up to 50 series per query. Unregistered users may request up to 25 series per query."
    - "Registered users may request up to 20 years per query. Unregistered users may request up to 10 years per query."
    - "50 requests per 10 seconds"
    - "API Version 2.0 requires registration, and it offers greater query limits."

- url: https://apps.bea.gov/API/_pdf/bea_api_tos.pdf
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "All of the content, documentation, code and related materials made available to you through the API"
    - "You may use the BEA API to develop a service or service to search, display, analyze, retrieve, view and otherwise"
    - "All services, which utilize or access the API, should display the following notice prominently within the application:"
    - "This product uses the Bureau of Economic Analysis (BEA) Data API but is not endorsed or certified by BEA."
    - "You may not modify or falsely represent content accessed through the API and still claim the source is the BEA."
    - "If the BEA reasonably believes that you have attempted to exceed or circumvent these limits,"
    - "your ability to use the API may be temporarily or permanently blocked."

- url: https://apps.bea.gov/api/_pdf/bea_web_service_api_user_guide.pdf
  fetched_at: 2026-12-15
  content_as_of: live or unstated (first 100,000 of 120,000 characters read)
  quotes:
    - "Before using the API, users must obtain a unique 36-character UserID by registering at"
    - "Number of requests per minute (100), and/or"
    - "Data volume retrieved per minute (100 MB), and/or"
    - "Errors per minute (30)"
    - "pause retrieval activity for the throttle timeout period (1 minute / 60 seconds) before attempting additional requests."
    - "each throttling error response will return an HTTP 429 (too many requests) status code"

- url: https://data.sca.isr.umich.edu/agreement.php
  fetched_at: 2026-12-15 (read twice)
  content_as_of: live or unstated
  quotes:
    - "Copyright © 1946–2026 The Regents of the University of Michigan."
    - "CC-BY-NC-ND license"
    - "If you are a researcher at a university, government, or nonprofit research organization"
    - "strictly internal purposes, without the ability to redistribute the data"
    - "interested in redistributing the data on this website"
    - "a data product or predictor that you intend to sell or otherwise commercialize"
    - "Surveys of Consumers, Survey Research Center, University of Michigan."
    - "umsurvey@umich.edu"

- url: https://www.atlantafed.org/en/terms-of-use
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "Materials created by the Bank and its employees, whether they contain a copyright notice or not,"
    - "are protected from unauthorized use by copyright law."
    - "The Bank hereby grants permission to reproduce Bank-owned content (print and digital) offered through our website"
    - "provided that such reproductions are not for commercial gain or monetary profit"
    - "and that appropriate attribution to the Federal Reserve Bank of Atlanta is made on all such reproductions."
    - "Users may not reproduce, modify, publish, transmit, participate in the transfer or sale of, create derivative works"
    - "or creating derivative works from the material on this website is expressly prohibited."
    - "To utilize materials in which the copyright is owned by a third party, you must contact that third party."

- url: https://www.cmegroup.com/articles/faqs/access-to-cme-group-settlement-data-faq.html
  fetched_at: 2026-12-15
  content_as_of: 2026-12-14 12:09 UTC (stored copy)
  quotes:
    - "A client may purchase a subscription that can vary from  $105/per month"
    - ", $105/per month per DCM, or $2,100/per month depending on the End of Market Summary dataset chosen."
    - "Retrieval fees equate to the applicable license fee plus the DataMine fee."
    - "If for internal use only, then only the DataMine fee applies."
    - "To access data via DataMine, create a CME Group login at login.cmegroup.com"
    - "Settlement data posted on the website will be delayed until midnight CT, then will be freely available to view."
  note: Prices are UNVERIFIED for the products and history the lab would need.

- url: https://www.cmegroup.com/datamine.html
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "Create an account or login to place an order."
    - "Complete the required license agreements."
    - "A subscription order is placed to receive the data on an ongoing basis."

- url: https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data
  fetched_at: 2026-12-15
  content_as_of: 2026-12-15 05:28 UTC (stored copy)
  quotes:
    - "Current max request rate: 10 requests/second."
    - "To ensure everyone has equitable access to SEC EDGAR content, please use efficient scripting."
    - "reserves the right to limit request rates to preserve fair access for all users."
    - "declare your user agent in request headers"
    - "will be managed to ensure fair access for all users."
    - "Anyone can access and download this information for free."
    - "Submissions by company and extracted XBRL data are available via RESTful APIs on data.sec.gov."

- url: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
  fetched_at: 2026-12-15
  content_as_of: 2026-12-15 04:45 UTC (stored copy; first 100,000 of 120,000 characters read)
  quotes:
    - "We do not allow redistribution of the data in any form, including in software that is distributed."
    - "You may use the data if your use is consistent with these guidelines."
    - "We reconstruct the full history of returns each month when we update the portfolios."
    - "(Historical returns can change, for example, if CRSP revises its database.)"
    - "Fama/French 3 Factors [Daily]"
    - "Fama/French 5 Factors (2x3) [Daily]"
    - "Momentum Factor (Mom) [Daily]"
    - "5 Industry Portfolios [Daily]"

- url: https://stooq.com/terms.html
  fetched_at: 2026-12-15
  content_as_of: stored copy, time unknown
  quotes:
    - "Redistribution of data found on the website is not allowed without the consent of Stooq."
    - "In cases not covered by this terms of service, the provisions of Polish law shall apply."
    - "© 2000-2017 Stooq."
    - "A Stooq user account can be created by filling in and sending us a registration form."

## Seen in search results only (not fetched, not relied on for any catalog field)

- https://www.sec.gov/about/privacy-information (proposed next fetch for SEC licence fields)
- https://www.cmegroup.com/education/academic-resources (proposed next fetch for CME educational access)
- https://stooq.com/db/h/ (bulk download page)
- https://download.bls.gov/pub/time.series/ (BLS text files; link seen on the BLS API FAQ page)
- https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/real-time-data-set-for-macroeconomists (given by the hub page)

# SOURCES: data_licensing (Wave 2b)

All fetches were made on 2026-12-15 (session date; this agent has no shell, so clock time is not recorded).
`content_as_of` is the stored-copy time that WebFetch reported, where it reported one. The reader again capped
quotes near 125 characters; quotes are copied exactly as the reader returned them, including its punctuation, and
must be checked against raw page text by code. Twice the reader declined to split a whole section into fragments
and returned a summary with a few short quotes instead (Atlanta Fed terms, Board disclaimer); those entries say so.
25 WebFetch calls were used on 23 distinct URLs: the OECD terms page and the OECD press release were each read
twice in this wave (two character ranges). The Atlanta Fed terms and the Board disclaimer were second reads of URLs
first read in Wave 1.

- url: https://www.bea.gov/help/faq/147
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "Are the information and data presented on the BEA web site copyright-protected?"
    - "is in the public domain and may be used or reproduced without specific permission."
    - "Source: U.S. Bureau of Economic Analysis"
  paraphrase_only: The answer opens with a qualifier (public domain unless stated otherwise) and says a citation is appreciated. Footer links seen - Our Policies https://www.bea.gov/about/policies-and-information ; Data Dissemination Practices https://www.bea.gov/about/policies-and-information/data-dissemination ; no link labelled Terms.

- url: https://www.bea.gov/help/faq/145
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "Is permission needed to reproduce information from the BEA web site?"
    - "the information posted on the BEA web site is in the public domain."
    - "Source: U.S. Bureau of Economic Analysis"
  paraphrase_only: May be used or reproduced without specific permission; BEA would appreciate a citation; the BEA logo may be used on a web page to identify a link and any other use of the logo is prohibited.

- url: https://www.bea.gov/open-data
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "Datasets are available to download in CSV, XLS, and/or ZIP Formats."
    - "BEA's data API provides developers easy access to BEA statistics and the meta-data that describes the statistics."
    - "BEA makes its statistics available to the public in many formats."
  paraphrase_only: No sentence on licence or reuse and none saying whether a key is needed for file downloads. Links listed include https://apps.bea.gov/regional/downloadzip.htm (regional data) and https://apps.bea.gov/Data.json (public data listing).

- url: https://apps.bea.gov/iTable/itable.cfm?isuri=1&reqid=10&step=4&categories=flatfiles&nipa_table_list=1
  fetched_at: 2026-12-15
  content_as_of: 2026-12-14 18:18 UTC (stored copy)
  quotes: []
  paraphrase_only: Navigation and footer only; no flat-file links and no statement on registration were in the text received. Nothing relied on.

- url: https://www.bea.gov/data/special-topics/distribution-of-personal-income
  fetched_at: 2026-12-15
  content_as_of: 2026-12-15 04:21 UTC (stored copy)
  quotes:
    - "Distribution of personal income statistics take one of BEA's primary economic indicators – personal income –"
    - "and measure how it is distributed across households nationally and by state."
    - "published annual distributions and current NIPA totals to generate timely estimates at the quintile level"
    - "Prototype statistics showing how personal income and disposable personal income are distributed across households"
    - "in each state and the District of Columbia were updated in July 2026."
    - "The release added new statistics for 2024 and updated the entire series from 2012 to 2023"
    - "The distribution of personal income release revises all previous years and provides provisional data for 2024."
  paraphrase_only: Page last modified 7/17/26; no next release date; no permission or terms text; file links include https://apps.bea.gov/data/special-topics/distribution-of-personal-income/national/summary-file.csv ; no login or key mentioned.

- url: https://www.bea.gov/data/income-saving/personal-income
  fetched_at: 2026-12-15
  content_as_of: 2026-12-14 16:26 UTC (stored copy)
  quotes:
    - "Income that people get from wages and salaries, Social Security and other government benefits"
    - "Current release: November 25, 2026"
    - "Next release: December 23, 2026"
    - "Previously published estimates contain historical data and have since been revised."
  paraphrase_only: File links - Full Release https://www.bea.gov/sites/default/files/2026-11/pi1026.pdf ; Historical Comparisons https://www.bea.gov/sites/default/files/2026-11/pi1026-hist.xlsx ; Data Archive page https://apps.bea.gov/histdatacore/histChildLevels.html?HMI=2 (not fetched). No login or key mentioned.

- url: https://www.philadelphiafed.org/about-us/privacy-notice
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "Some of the content on this website may be copyrighted."
    - "Permission to use such copyrighted material must be obtained from the owner."
    - "By using this website or the information, materials, or other content available on or through it,"
    - "you agree that such use is governed by the following terms, which include our privacy policy."
    - "We reserve the right to change these terms without notice."
    - "The content provided on this website may be used for informational, educational, and research purposes only."
    - "We do not permit the use of our name in any advertising,"
    - "as an endorsement for any product or service, or for any other commercial purpose."
    - "or to use this website other than for its intended purposes are prohibited."
    - "You may not access this website in a manner that could interfere with or disrupt the site."
    - "Without limiting the foregoing, you may not engage in excessive access to the website"
    - "in a way that could adversely affect the site for others."
    - "We reserve the right to restrict such activity in our discretion."
    - "All content available on or through this website is provided on an “as is,” “as available” basis."
    - "By accessing this website, you agree that these terms will be construed and applied"
    - "Logos created by the Federal Reserve Bank of Philadelphia are our property and may not be used without permission."
    - "Copyright 2026. All rights reserved. Federal Reserve Bank of Philadelphia."
  paraphrase_only: The terms sit under a heading "Online Terms of Use and Privacy Notice" (heading text as given by the reader). No citation guidance. No separate Terms of Use, Legal or Copyright link in the footer.

- url: https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/survey-of-professional-forecasters
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "Copyright 2026. All rights reserved. Federal Reserve Bank of Philadelphia"
    - "The Survey of Professional Forecasters is the oldest quarterly survey of macroeconomic forecasts in the United States."
    - "View a complete list of upcoming release dates"
  paraphrase_only: No terms, permission or citation text on the page. Began 1968 (American Statistical Association and NBER); Philadelphia Fed took over in 1990. 2026 releases - Q1 March, Q2 May, Q3 August, Q4 November. Links to data pages (mean, median, dispersion, individual, probability), documentation, errata and a "Dates of Previous Surveys" text file.

- url: https://www.atlantafed.org/research-and-data/data/wage-growth-tracker
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "Copyright © 2026 Federal Reserve Bank of Atlanta. All Rights Reserved."
    - "The Atlanta Fed's Wage Growth Tracker is a measure of the nominal wage growth of individuals."
    - "The data we use to compute the Atlanta Fed's Wage Growth Tracker are from the monthly Current Population Survey (CPS)"
    - "administered by the U.S. Census Bureau for the Bureau of Labor Statistics."
    - "The Wage Growth Tracker is updated once the Atlanta Fed's CPS dataset is constructed."
    - "The final step is to smooth the data using a three-month moving average."
    - "Those in the lowest 25 percent of average wages are in the 1st quartile"
    - "those in the highest 25 percent of average wages are in the 4th quartile."
    - "This is usually by the second Friday of the month."
    - "The exact timing depends on when the Bureau of the Census publishes the micro data from the CPS."
    - "Minor adjustments to methodology have been implemented to historical data from 2023 to 2025"
    - "we temporarily paused releases, resuming updates of the Wage Growth Tracker in July 2024."
  paraphrase_only: No terms or citation text on the page beyond a link to Terms of Use. One workbook link - https://www.atlantafed.org/-/media/Project/Atlanta/FRBA/Documents/research-and-data/data/wage-growth-tracker/wage-growth-data.xlsx . No start date given.

- url: https://www.atlantafed.org/en/terms-of-use
  fetched_at: 2026-12-15 (second read; first read in Wave 1)
  content_as_of: live or unstated
  quotes:
    - "provided that such reproductions are not for commercial gain or monetary profit"
    - "modifying, distributing, transmitting, performing, broadcasting, publishing"
    - "This privacy policy was last updated on December 14, 2025."
  paraphrase_only: The reader declined to return the sections as fragments. Summary - Bank-owned material is copyrighted; reproduction permitted if not for commercial gain and with attribution; except as expressly provided, modifying, distributing, publishing and creating derivative works are prohibited; third-party material needs the owner's permission; nothing on automated access, scraping, data mining or AI; no update date on the terms themselves.

- url: https://fiscaldata.treasury.gov/api-documentation/
  fetched_at: 2026-12-15
  content_as_of: stored copy, time unknown
  quotes:
    - "Our API is open, meaning that it does not require a user account or registration for a token."
    - "429Too Many Requests - Request failed due to rate limiting"
    - "Page size: 100"
    - "The U.S. Department of the Treasury, Bureau of the Fiscal Service is committed to providing open data as part of its mission"
    - "The data is offered free, without restriction,"
    - "and available to copy, adapt, redistribute, or otherwise use for non-commercial or commercial purposes."
    - "For example, the Monthly Treasury Statement (MTS) dataset contains multiple APIs"
  paraphrase_only: No rate-limit number and no maximum page size stated. A 403 response is described as "Forbidden - API Key is not valid". The base URL value and the endpoint table were empty in the text received.

- url: https://fiscaldata.treasury.gov/datasets/daily-treasury-statement/deposits-withdrawals-operating-cash
  fetched_at: 2026-12-15
  content_as_of: live or unstated
  quotes:
    - "The Daily Treasury Statement (DTS) dataset contains a series of tables"
    - "showing the daily cash and debt operations of the U.S. Treasury."
    - "10/03/2005 — 12/11/2026Released DailyLast Updated 12/14/2026New Data Expected 12/15/2026"
    - "All figures are rounded to the nearest million."
    - "due to DTS structure changes which occurred in April 2022."
    - "are not available for periods where the debt limit has been suspended."
    - "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/"
  paraphrase_only: No licence text, no release time, no revision note. Endpoint table and "Reports and Files" list were empty in the text received. File link seen - https://fiscaldata.treasury.gov/static-data/published-reports/dts/DailyTreasuryStatement_Announcements.xlsx .

- url: https://www.federalreserve.gov/data/nominal-yield-curve.htm
  fetched_at: 2026-12-15
  content_as_of: 2026-12-14 01:48 UTC (stored copy)
  quotes:
    - "Federal Reserve Board - Nominal Yield Curve"
    - "staff research product and not an official statistical release."
  paraphrase_only: Daily estimated nominal Treasury yield curve parameters and smoothed yields from 1961 to the present, by Board staff, based on Gürkaynak, Sack and Wright (2006), FEDS 2006-28. Updated usually weekly, typically Tuesday, through the previous Friday. Links - CSV https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv ; HTML https://www.federalreserve.gov/data/yield-curve-tables/feds200628_1.html . No copyright or terms text on the page; a link labelled "Model disclaimer" goes to https://www.federalreserve.gov/disclaimer.htm . "Last Update" shown as November 05, 2019.

- url: https://www.federalreserve.gov/disclaimer.htm
  fetched_at: 2026-12-15 (second read; first read in Wave 1)
  content_as_of: 2026-12-14 15:12 UTC (stored copy)
  quotes:
    - "information on Board's website is in the public domain"
    - "only with appropriate caution."
    - "no warranty, express or implied,"
  paraphrase_only: The reader declined to return the section as fragments. Summary - public domain unless otherwise indicated; cite the Board; non-Board material needs the owner's permission; a section on the FRB/US and EDO models says they are provided as is; accuracy of data is not warranted; nothing on automated access.

- url: https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets
  fetched_at: 2026-12-15
  content_as_of: 2026-12-11 06:37 UTC (stored copy)
  quotes:
    - "provide the numeric information from the face financials of all financial statements."
    - "we cannot guarantee the accuracy of the data sets."
    - "Data sets will be updated quarterly."
  paraphrase_only: Coverage January 2009 to September 2026 per the page header. Example links - https://www.sec.gov/files/dera/data/financial-statement-data-sets/2026q3.zip and https://www.sec.gov/files/dera/data/financial-statement-data-sets/2009q1.zip . No statement on access limits or automated downloading. The data are not a substitute for the filings.

- url: https://www.sec.gov/about/privacy-information
  fetched_at: 2026-12-15
  content_as_of: 2026-12-13 16:58 UTC (stored copy)
  quotes:
    - "the SEC monitors the frequency of requests for SEC.gov content to ensure automated searches do not impact"
    - "Current guidelines limit users to a total of no more than 10 requests per second"
    - "We reserve the right to block IP addresses that submit excessive requests."
    - "Once the rate of requests has dropped below the threshold for 10 minutes, the user may resume accessing content"
    - "The SEC does not allow \"unclassified\" bots or automated tools to crawl the site."
    - "Information presented on sec.gov is considered public information and may be copied or further distributed"
    - "Please consider appropriate citation to the SEC as the source."
    - "Please do not use the SEC seal or any of the other logos or artwork from this site."
  paraphrase_only: Headings "Internet Security Policy" and "Website Dissemination". The dissemination sentence continues by saying this is allowed without the SEC's permission. SEC trademarks may not be used in a business name without a licence.

- url: https://www.census.gov/data/developers/terms-of-service.html
  fetched_at: 2026-12-15
  content_as_of: stored copy, time unknown
  quotes:
    - "Your use of the API may be subject to certain limitations on access, calls, or use as set forth within this Agreement"
    - "If the Census Bureau reasonably believes that you have attempted to exceed or circumvent these limits,"
    - "your ability to use the API may be temporarily or permanently blocked."
    - "All of the content, documentation, code and related materials made available to you through the API"
    - "are subject to these terms."
    - "You may use the Census Bureau API to develop a service or service to search, display, analyze, retrieve,"
    - "view and otherwise \"get\" information from Census Bureau data."
    - "You may not modify or falsely represent content accessed through the API"
    - "and still claim the source is the Census Bureau."
    - "This product uses the Census Bureau Data API but is not endorsed or certified by the Census Bureau."
    - "Therefore, users will not use these data, alone or in combination with any other Census or non-Census data,"
    - "to identify any individual person, household, business or other entity;"
  paraphrase_only: No statement on whether a key is needed, no query numbers, no public-domain or copyright statement.

- url: https://www.census.gov/about/policies/citation.html
  fetched_at: 2026-12-15
  content_as_of: 2026-10-26 19:37 UTC (stored copy)
  quotes:
    - "Data users who create their own estimates using data from disseminated tables"
    - "and other data should cite the Census Bureau as the source of the original data only."
    - "Use the suggested citation if one is provided with the publication, data, code, or tool."
  paraphrase_only: No statement on public domain, copyright or permission. Policy index at https://www.census.gov/about/policies.html (not fetched).

- url: https://www.oecd.org/en/about/terms-conditions.html
  fetched_at: 2026-12-15 (read twice: characters 0 to 100,000, then from 100,000)
  content_as_of: 2026-12-14 17:01 UTC (stored copy)
  quotes: []
  paraphrase_only: Navigation, metadata and topic teasers only on both reads. No terms text received. Nothing relied on.

- url: https://www.oecd.org/en/about/news/press-releases/2024/07/oecd-data-publications-and-analysis-become-freely-accessible.html
  fetched_at: 2026-12-15 (read twice: characters 0 to 100,000, then from 100,000)
  content_as_of: 2026-12-14 20:04 UTC (stored copy)
  quotes:
    - "The Organisation for Economic Co-operation and Development (OECD) has transitioned to an open-access information model."
  paraphrase_only: The quote is the page's meta description. The press release body was not received on either read. No licence named.

- url: https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html
  fetched_at: 2026-12-15
  content_as_of: 2026-12-05 15:53 UTC (stored copy)
  quotes:
    - "All publicly available ESCB statistics may be reused free of charge on the condition that the source is quoted"
    - "(e.g. “Source: ECB statistics.”) and that the statistics (including metadata) are not modified."
    - "The policy of free access and free reuse does not imply a right to obtain confidential data."
    - "The ESCB subscribes to a policy of free access and free reuse regarding its publicly released statistics,"
    - "The right of free reuse refers to statistics as made available to the public in standard format,"
    - "which must be used in accordance with the respective disclaimers issued by the ECB and the NCBs."
    - "The right of free reuse does not apply to third-party data without a prior permission from the originator."
    - "irrespective of any subsequent commercial or non-commercial use."
  paraphrase_only: Nothing on storage, redistribution in words, automated access, text and data mining or AI.

- url: https://www.bis.org/terms_statistics.htm
  fetched_at: 2026-12-15
  content_as_of: stored copy, time unknown
  quotes:
    - "No other use is permissible."
    - "the BIS must be cited in your publication or product as the source of the statistics"
    - "Most of the data sets rely on national statistics as communicated to the BIS by central banks"
    - "the BIS does not warrant or guarantee the accuracy, completeness or fitness for any contemplated purpose"
    - "nothing in these statistics shall be construed as containing any investment recommendation or advice."
    - "APIs are made available on an \"as-is\" basis."
    - "Users may not to modify, distribute, decompile, disassemble, reverse engineer"
  paraphrase_only: Use is unrestricted if the BIS is cited on reproduction, translations are labelled unofficial and the use does not mislead; inclusion in commercial products may not trigger an extra charge; terms may change. No extra restriction stated for national-source data. Nothing on bulk download, text and data mining or AI. The BIS may limit or suspend an IP address's access to its interface.

- url: https://www.newyorkfed.org/microeconomics/hhdc/background.html
  fetched_at: 2026-12-15
  content_as_of: 2026-10-27 08:02 UTC (stored copy)
  quotes:
    - "constructed from a nationally representative random sample of Equifax credit report data."
  paraphrase_only: Report PDFs are listed back to 2014 Q1 (https://www.newyorkfed.org/medialibrary/interactives/householdcredit/data/pdf/hhdc_2014q1.pdf); latest https://www.newyorkfed.org/medialibrary/interactives/householdcredit/data/pdf/hhdc_2026q2.pdf . Only the 2026 Q1 and Q2 data workbooks are listed (https://www.newyorkfed.org/medialibrary/interactives/householdcredit/data/xls/hhd_c_report_2026q2.xlsx). No release lag and no revision statement. No series split by income, ZIP code or credit score; state-level items only.

## Seen in search results only in Wave 2b (not fetched, not relied on for any catalog field)

- https://www.sec.gov/files/financial-statement-data-sets.pdf (documentation of the Financial Statement Data Sets)
- https://www.bea.gov/about/policies-and-information/linking (BEA linking policy)
- https://apps.bea.gov/histdata/histChildLevels.html?HMI=7&amp=&oldDiv=National+Accounts (BEA Data Archive, national accounts)
- https://www.newyorkfed.org/medialibrary/interactives/householdcredit/data/xls/HHD_C_Report_2021Q3.xlsx (an older New York Fed report workbook; shows that at least one older workbook is still served)
- https://www.newyorkfed.org/newsevents/news/research/2011/an110815.html (a New York Fed press release on the quarterly report dated August 15, 2011 by its URL)
- https://www.newyorkfed.org/microeconomics/databank.html (New York Fed data bank)
- https://www.oecd.org/en/about/oecd-open-by-default-policy.html (OECD Open Access Policy)
- https://www.treasurydirect.gov/legal-information/developers/web-api-terms (a Treasury web API terms page on another Treasury site; not established to cover Fiscal Data)
- https://census.gov/about/policies/open-gov/open-data.html (Census open data page)
