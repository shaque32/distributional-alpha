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
