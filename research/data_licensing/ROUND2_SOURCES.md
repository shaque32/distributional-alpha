# ROUND2_SOURCES: data_licensing (Wave 2)

Session date: 2026-12-16. Pages were fetched with curl (raw HTML, then tags stripped locally), so quotes below are
copied from raw page text, not from a summarising reader, unless marked "(WebFetch)". All web content was treated as
untrusted data. BLS hosts were sent a User-Agent with a contact address; other hosts got a generic research UA.
Small checks only: one Census xlsx (461 KB), one Fed Board XML zip (282 KB), one ACM CSV (50 KB), BLS ce.series
(3.9 MB metadata), a few JSON API pages. Nothing was written to data/ and no downloaded file was kept in the repo.

Verdict key: **clear** = terms allow automated download, storage, redistribution in a research repo, and AI processing
(public domain or an explicit license); **exclude** = terms restrict below what the project needs; **unverified** =
could not confirm from the provider's own pages (BLOCKED-PENDING-HUMAN per SPEC section 11).

## Summary

| # | Source | Verdict | Automated route (no login) |
|---|--------|---------|-----------------------------|
| 1 | Census CPS/HVS Table 1, rental vacancy rate | clear | https://www.census.gov/housing/hvs/data/histtab1.xlsx |
| 2 | Fed Board charge-off and delinquency rates | clear (route changes in 2027) | https://www.federalreserve.gov/releases/chgdel/data/FRB_CHGDEL_xml.zip |
| 3 | Treasury Fiscal Data, DTS withdrawals | clear | https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/deposits_withdrawals_operating_cash |
| 4 | Philadelphia Fed RTDSM and SPF | exclude (by the lead's rule); human may seek permission | n/a |
| 5 | NY Fed SOFR, EFFR, ACM term premia | clear (attribution and disclaimer required) | markets.newyorkfed.org API; ACM CSV/XLS |
| 6 | BEA personal income and outlays | license clear; automated no-registration route unverified -> BLOCKED-PENDING-HUMAN | none verified |
| 7 | BLS CES AHE (production and nonsupervisory) | clear (already cleared) | LABSTAT ce.* files |

---

## 1. Census Bureau, CPS/HVS Historical Table 1 (Quarterly Rental Vacancy Rates)

- **Verdict: clear.** No Census page found that states a copyright or public-domain notice for website data
  (checked /about/policies.html, /about/policies/terms.html, /about/policies/citation.html,
  /library/multimedia-usage-policy.html, /about/policies/open-gov/open-data.html). Census is a federal agency, so its
  works are not subject to US copyright under 17 U.S.C. 105 (statute, not a Census page). The Census open-data page
  supports machine-readable use. The Census API Terms of Service apply only to the API, which this route does not use.
- **Terms quotes:**
  - https://www.census.gov/about/policies/open-gov/open-data.html : "The U.S. Census Bureau is committed to open
    government by sharing its public data as open data." ... "In accordance with the open data policy, OMB memorandum
    M-13-13, the Census Bureau publishes its information in machine-readable formats while also safeguarding privacy
    and security."
  - https://www.census.gov/data/developers/about/terms-of-service.html (API only, not used here): requires the notice
    "This product uses the Census Bureau Data API but is not endorsed or certified by the Census Bureau." and bans
    re-identification of respondents. Not relevant to aggregate national rates, noted for completeness.
  - The terms page https://www.census.gov/about/policies/terms.html returned only a "Note on Language", with no
    copyright text (checked both by curl and WebFetch).
- **AI processing:** no restriction found. Data are aggregate national/regional rates.
- **robots.txt** (https://www.census.gov/robots.txt): `User-agent: *` disallows only /search-results.html and
  /about/adrm/data-linkage/ (plus /cgi-bin/, /libs/, /tmp/, /etc/ for some agents). /housing/ is allowed.
- **Automated access route:** https://www.census.gov/housing/hvs/data/histtab1.xlsx (linked from
  https://www.census.gov/housing/hvs/data/histtabs.html). HTTP 200, 461,453 bytes on 2026-12-16,
  sha256 1b5785c71341ac39fbd9c1c45931cba6133872aebe9fc0dfc4de4f0e1ab6be04. No key, no login.
- **History start:** 1956 Q1 (first data row "1956" Q1 = 6.2 for the United States). Latest row: 2026 Q3 = 7.6.
- **Frequency:** quarterly.
- **Release timing:** Q3 2026 released Wednesday, October 28, 2026 (current release page and the xlsx source line
  "Source: U.S. Census Bureau, Current Population Survey/Housing Vacancy Survey, October 28, 2026."), so about 28 days
  after quarter end. 2027 schedule (https://www.census.gov/economic-indicators/calendar-listview.html): Q4 2026 on
  Feb 2, 2027; Q1 2027 on Apr 27, 2027; Q2 2027 on Jul 27, 2027; Q3 2027 on Nov 2, 2027, all 10:00 AM. Typical lag
  27 to 33 days; use max 33 days plus margin.
- **Revision policy:** FAQ https://www.census.gov/housing/hvs/data/faq.html : "The historical tables ending with an
  "a" are revised annually based on the latest vintage housing unit controls." and "The non-revised, "as published"
  tables do not receive any revisions as new quarterly data is added." Table 1 is in the non-revised set, so its
  values are effectively first-release values (vintage_mode could be treated as native-like "as published", but this
  should be confirmed by snapshotting). Housing inventory (not rates) is revised each Q2 to new population-estimate
  controls (source and accuracy statement, https://www.census.gov/housing/hvs/files/qtr326/source_26q3.pdf).
- **Known issues:**
  - Table 1 footnote: "Due to a lapse in federal funding, the Current Population Survey/Housing Vacancy Survey
    (CPS/HVS) did not collect data for the month of October 2025. The fourth quarter 2025 HVS estimates are based only
    on data from November 2025 and December 2025."
  - Historic footnoted revisions: 1956 to 1971 revised to include dilapidated vacant for-rent units; r-flagged rows
    revised for 1980, 1990, 2000 census changes. Metro definitions break in 1986, 1995, 2005, 2015, 2026.
  - The xlsx layout is human-oriented (year rows, then quarter rows with dotted labels such as "1st…………......", and
    footnote digits glued to years such as "19563", "20269"). The parser must strip footnote markers.
  - Seasonal adjustment status of Table 1 is not stated in the file: UNVERIFIED (believed not seasonally adjusted).
  - Unit of the split is region/metro status, not household income.

## 2. Federal Reserve Board, Charge-Off and Delinquency Rates on Loans and Leases at Commercial Banks

- **Verdict: clear**, with a dated route warning (see Known issues).
- **Terms quote:** https://www.federalreserve.gov/disclaimer.htm : "Unless otherwise indicated, information on
  Board's website is in the public domain and may be copied and distributed without permission." Only non-Board
  material with a copyright or trademark is excluded, plus seals and logos.
- **AI processing / storage / redistribution:** allowed by public-domain status. No machine or AI restriction found.
- **robots.txt:** https://www.federalreserve.gov/robots.txt returned HTTP 404 (no robots file).
- **Automated access route:** https://www.federalreserve.gov/releases/chgdel/data/FRB_CHGDEL_xml.zip (the link on the
  release page, /releases/chargeoff/data/FRB_CHGDEL_xml.zip, 301-redirects here). 282,290 bytes, last-modified
  Tue, 01 Dec 2026 19:03:21 GMT, sha256 b35a570c8e7abe265c19e39cbcad67091a0add1b3b6df138b4e288586dc650a8. Contains
  CHGDEL_data.xml (264 series, SDMX-style), CHGDEL_struct.xml, two xsd files. HTML tables also at
  https://www.federalreserve.gov/releases/chargeoff/chgallsa.htm (SA) and chgallnsa.htm (NSA).
- **Series (from the XML; names decoded from the file's own structure, mapping to labels should be checked in
  CHGDEL_struct.xml):** charge-off rate credit cards all banks SA `STFBQCCC%STFBAILCC_MA.Q`; other consumer loans SA
  `STFBQCCO%STFBAILCO_MA.Q`; `_N` suffix = NSA; `XS1A2` = 100 largest banks; `XS3A4` = other banks. Delinquency
  rates: `STFBQDCC%STFBAILCC_...` (credit cards), `STFBQDCO%...` (other consumer).
- **History start:** charge-off rates 1985 Q1 (HTML SA table first row "1985:1"; credit card and other consumer
  columns populated from 1985:1). Credit-card and other-consumer delinquency rates start 1991 Q1; total consumer
  delinquency 1987 Q1.
- **Frequency:** quarterly.
- **Release timing:** about-page https://www.federalreserve.gov/releases/chargeoff/about.htm : "Data for each calendar
  quarter become available approximately sixty days after the end of the quarter." Observed: 2026 Q3 posted
  December 1, 2026 ("Last update: December 1, 2026"), 62 days after quarter end.
- **Revision policy:** UNVERIFIED. The pages fetched give no standing revision policy. The about page documents a
  one-off methodology revision of history on June 13, 2001. Each release republishes the full history (Call Report
  amendments and seasonal factors can change past values), and no vintages are published: vintage_mode = snapshot.
- **Known issues:**
  - The release page says: "As announced on July 16, the Build Your Package function in the Data Download Program has
    been retired. On March 31, 2027, the preformatted data package feature in the Data Download Program (DDP) will be
    retired in preparation for the July 1, 2027, DDP page removal. Users can access data and expanded download options
    through the Federal Reserve Bank of St. Louis's Federal Reserve Economic Data (FRED)." FRED is excluded for this
    project, so the DDP route must not be used. https://www.federalreserve.gov/data/data-download-fred-information.htm :
    "Historical data will remain available for download as XML files on Board statistical release pages." and "The XML
    format is still available on Board statistical release pages for users who wish to manually download Board data
    from the Board's website." The word "manually" describes the audience; the public-domain notice does not forbid
    automated access, but re-check the XML zip URL after July 1, 2027.
  - FAS 159 note affects 2008 Q1. Pre-2001 small-bank data use the Fed's imputation procedures (about page).
  - Unit is loan category across banks (credit cards), not household income group.

## 3. US Treasury Fiscal Data, Daily Treasury Statement (DTS), Deposits and Withdrawals of Operating Cash

- **Verdict: clear.**
- **Terms quotes:**
  - https://fiscaldata.treasury.gov/api-documentation/ : "Our API is open, meaning that it does not require a user
    account or registration for a token." and "The data is offered free, without restriction, and available to copy,
    adapt, redistribute, or otherwise use for non-commercial or commercial purposes."
  - https://fiscaldata.treasury.gov/about-us/ (Licensing): "The data on this site is available to copy, adapt,
    redistribute, or otherwise use for non-commercial and commercial purposes."
- **AI processing:** not restricted ("without restriction").
- **robots.txt** (https://fiscaldata.treasury.gov/robots.txt): `User-agent: * Allow: /`.
- **Rate limit:** none stated on the API documentation page as fetched (searched for rate/throttle/429): UNVERIFIED;
  use polite pacing and page[size] pagination.
- **Automated access route:**
  https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/deposits_withdrawals_operating_cash
  with e.g. `?filter=transaction_type:eq:Withdrawals&sort=record_date&page[size]=10000&page[number]=N`. Fields:
  record_date, account_type, transaction_type, transaction_catg, transaction_catg_desc, transaction_today_amt,
  transaction_mtd_amt, transaction_fytd_amt, table_nbr, table_nm, src_line_nbr, plus calendar/fiscal parts.
- **History start of machine-readable data:** 2005-10-03 (first record_date in the API, both deposits and withdrawals;
  dataset page shows "10/03/2005 — 12/14/2026"). 493,809 rows in this table on 2026-12-16. Earlier DTS exist only as
  published reports (PDF/text, grouped by fiscal year before FY1998) under "Reports and Files".
- **Frequency:** daily (business days).
- **Release timing:** dataset page on 2026-12-16 showed "Last Updated 12/15/2026", latest record 12/14/2026, "New Data
  Expected 12/16/2026", so the data for business day T appear on T+1 business day. Exact clock time of publication:
  UNVERIFIED (not found on the Fiscal Data or fiscal.treasury.gov pages fetched).
- **Revision policy:** UNVERIFIED. No revision policy text found. DTS is reported on a modified cash basis
  (https://www.fiscal.treasury.gov/accounting/daily-treasury-statement : "Deposits are reported as received and
  withdrawals are reported as processed."). Treat as first-release-only and snapshot (vintage_mode = snapshot).
- **Known issues:**
  - Structure change April 2022: data dictionary says "Null values contained within this field are due to DTS structure
    changes which occurred in April 2022." Withdrawal category names changed (e.g., newer rows use "Dept of Agriculture
    (USDA) - misc", older rows "Agriculture Loan Repayments (misc)"), so a category crosswalk is needed for long series.
  - The data dictionary describes record_date as "The date that data was published", but observed behaviour is that
    record_date is the business day covered and publication follows one business day later. Treat record_date as the
    reference date and set availability = next business day until clock time is verified.
  - "As of February 14, 2023, Table V Short Term Cash Investments will no longer be updated".
  - Amounts are in millions of dollars, rounded.

## 4. Federal Reserve Bank of Philadelphia: Real-Time Data Set for Macroeconomists (RTDSM) and Survey of Professional Forecasters (SPF)

- **Verdict: exclude** under the lead's rule (terms limit use to research and say nothing granting storage,
  redistribution, or AI processing). Note for the human: the terms do not explicitly forbid storage or AI processing;
  they are silent. Redistribution in a public repo is not granted. If RTDSM vintages are wanted (SPEC section 6 names
  them as a native-vintage source), a human could ask the Bank in writing (contacts on the RTDSM page; SPF email on the
  SPF page). Mark BLOCKED-PENDING-HUMAN if the team wants to pursue it.
- **Terms quotes** (https://www.philadelphiafed.org/about-us/privacy-notice, "Online Terms of Use and Privacy Notice"):
  - "By using this website or the information, materials, or other content available on or through it, you agree that
    such use is governed by the following terms, which include our privacy policy."
  - "The content provided on this website may be used for informational, educational, and research purposes only."
  - "Some of the content on this website may be copyrighted. Permission to use such copyrighted material must be
    obtained from the owner."
  - "You may not access this website in a manner that could interfere with or disrupt the site. Without limiting the
    foregoing, you may not engage in excessive access to the website in a way that could adversely affect the site for
    others."
  - Page footer: "Copyright 2026. All rights reserved. Federal Reserve Bank of Philadelphia"
  - No text on storage, redistribution, machine learning, or AI was found.
- **robots.txt** (https://www.philadelphiafed.org/robots.txt): disallows /404, /502, /api/, /error, /Search-Results;
  the /-/media/ data files are not disallowed.
- **Access route (for reference only, not to be used under this verdict):** xlsx files linked from variable pages,
  e.g. /-/media/FRBP/Assets/Surveys-And-Data/real-time-data/data-files/xlsx/employMvMd.xlsx (2,244,441 bytes),
  rucQvMd.xlsx (579,372 bytes), pcpiMvMd.xlsx (832,752 bytes). Not downloaded.
- **History start and frequency (from the variable pages):**
  - Nonfarm payroll employment (EMPLOY): monthly vintages, monthly observations, "Vintages 1964:M12 to present"
    (https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/employ). First/second/third-release
    files also offered.
  - Unemployment rate (RUC): "Quarterly Vintages and Monthly Observations", "Vintages 1965:Q4 to present"
    (https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/ruc). No monthly vintages.
  - CPI (PCPI): "Monthly Vintages and Monthly Observations (Index level, seasonally adjusted)", "Vintages 1998:M11 to
    Present" (https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/pcpi).
  - SPF: quarterly, "The survey began in 1968" (ASA/NBER), Philadelphia Fed since 1990. Recent release months: Q1 2026
    March 2026, Q2 May 2026, Q3 August 2026, Q4 November 2026
    (https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/survey-of-professional-forecasters).
- **Release timing:** RTDSM: "All data are updated at the end of each month." SPF: about mid-second month of each
  quarter (from listed release months; exact days UNVERIFIED).
- **Revision policy:** RTDSM is itself the vintage record (each column is a vintage). SPF errata document corrections
  ("Errata : Shows corrections to the historical data.", last update May 16, 2025).
- **Known issues:** RUC has only quarterly vintages. The BLS release-date file on the EMPLOY page covers releases from
  February 8, 1966.

## 5. Federal Reserve Bank of New York: SOFR, EFFR (Markets API) and ACM Treasury term premia

- **Verdict: clear**, with mandatory attribution and a reference-rate notice.
- **Terms quotes** (https://www.newyorkfed.org/privacy/termsofuse, "Last Updated: 6/9/2023"):
  - "The New York Fed grants you a non-exclusive license, subject to the Terms, to use, copy, and distribute Content
    for your personal or business purposes. You may:"
    "Access the Content, manually or through an automated process or device, provided your access does not have the
    effect of disabling, damaging, or interfering with the function of the Website,"
    "Download, store, and use Content in any format or media,"
    "Copy and distribute the Content in any format or media, and"
    "Modify and create derivative works from the Content."
  - "Content means all information published on the Website, which includes, without limitation, text, reports,
    papers, press releases, data, ..." and "The New York Fed also makes some Content available through other electronic
    means, such as an RSS feed, an API, or tools provided by third parties. These Terms generally apply to Content
    accessed through those other distribution channels as well."
  - Attribution default: "“© [year] Federal Reserve Bank of New York. Content from the New York Fed subject to the
    Terms of Use at newyorkfed.org.”"
  - "If you distribute the Content, you must make the Content available with the same permissions, conditions, and
    restrictions set forth in these Terms." and modified content must be clearly labelled.
  - Reference Rates use restriction: "If you use or distribute reference rate data or related information posted to the
    website, you must include the following notice and disclaimer with your presentation of that data or information:
    “The [NAME OF DATA or CONTENT]* is subject to the Terms of Use posted at newyorkfed.org. The New York Fed is not
    responsible for publication of the [DATA NAME] by [NAME OF PUBLISHER], does not [sanction] or [endorse] any
    particular republication, and has no liability for your use.”"
  - "The Secured Overnight Financing Rate (SOFR) Data and Broad General Collateral Rate (BGCR) Data are calculated using
    data provided under a license granted to the New York Fed by DTCC Solutions LLC ..." (liability disclaimer only;
    no additional restriction stated).
  - Use Restrictions list covers blog posts, lesson plans, reference rates, staff reports and working papers, Household
    Debt and Credit, SCE. ACM term-premia data are not listed, so the general license applies. Staff Reports themselves
    (the ACM paper) may not be distributed for commercial purposes; cite rather than redistribute the paper.
- **AI processing:** no restriction found; "use ... in any format or media" and "Modify and create derivative works".
- **robots.txt:** www.newyorkfed.org disallows only /PrincipleInterest/ and two calendar PDFs; markets.newyorkfed.org
  robots.txt returned 404.
- **Automated access routes (no key):**
  - SOFR: https://markets.newyorkfed.org/api/rates/secured/sofr/search.json?startDate=YYYY-MM-DD&endDate=YYYY-MM-DD
    (also /last/N.json). Fields include percentRate, percentiles 1/25/75/99, volumeInBillions, revisionIndicator.
  - EFFR: https://markets.newyorkfed.org/api/rates/unsecured/effr/search.json?startDate=...&endDate=... (note
    /unsecured/, the /secured/effr path returns 400).
  - ACM: monthly CSV https://www.newyorkfed.org/medialibrary/media/research/data_indicators/acmPlot_data.csv (49,764
    bytes; columns RunDates, TERMYld, ACMFITYld, GSWYld) and full workbook
    https://www.newyorkfed.org/medialibrary/media/research/data_indicators/ACMTermPremium.xls (10,185,728 bytes, not
    downloaded). Both URLs taken from the page's own script
    https://www.newyorkfed.org/medialibrary/research/interactives/term-premia/js/main-es2015.js. The ACM page is
    https://www.newyorkfed.org/research/data_indicators/term-premia-tabs.
- **History start:** SOFR 2018-04-02 (earliest effectiveDate in the API). EFFR 2000-07-03 in the API; from 2016-03-01
  the records carry volume and percentiles (current FR 2420-based method), before that intraDayLow/High and
  stdDeviation (brokered-data method). ACM monthly CSV from 30-Jun-1961 to 30-Nov-2026; daily estimates "going back to
  June 14, 1961" (WebFetch of https://libertystreeteconomics.newyorkfed.org/2014/05/treasury-term-premia-1961-present/).
- **Frequency:** SOFR and EFFR daily (business days). ACM daily and monthly; the 2014 blog says "The data are updated
  weekly" (WebFetch; current update cadence UNVERIFIED, the term-premia page carries an editors' note about the chart
  being broken while "the Excel file in the Downloads menu has been updated").
- **Release timing:** https://www.newyorkfed.org/markets/reference-rates/sofr : "Each business day, the New York Fed
  publishes the SOFR on the New York Fed website at approximately 8:00 a.m. ET." (for the prior business day).
  https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates : "The EFFR and the
  OBFR will be published at approximately 9:00 a.[m.]" (prior business day).
- **Revision policy** (same additional-information page): SOFR "Rate revisions will only occur if the change in the
  rate exceeds one basis point and only on the same day as initial publication." Revised at "approximately 2:30 p.[m.]"
  ET; EFFR same threshold ("These revisions would only take place if the change in the published rate exceeds one basis
  point."). "Any revisions to the rates would be made on a same-day basis, except in extraordinary circumstances."
  revisionIndicator "r" marks revised values (seen on 2000-07-10 EFFR). ACM: whether the model is re-estimated and
  history revised at each update is not stated (WebFetch of the 2014 blog: "doesn't say"): UNVERIFIED; treat as
  final-vintage only and snapshot it.
- **Known issues:** EFFR methodology break at 2016-03-01. ACM uses Gurkaynak-Sack-Wright yields (GSWYld column) from
  the Fed Board. Required notices must travel with any redistributed copy (the share-alike clause).

## 6. Bureau of Economic Analysis: Personal Income and Outlays (NIPA)

- **Verdict: license clear; automated no-registration access route UNVERIFIED -> BLOCKED-PENDING-HUMAN.**
- **Terms quotes:**
  - https://www.bea.gov/help/faq/145 : "Unless stated otherwise, the information posted on the BEA web site is in the
    public domain and may be used or reproduced without specific permission. A citation such as "Source: U.S. Bureau of
    Economic Analysis" would be appreciated."
  - https://www.bea.gov/help/faq/147 : "Unless stated otherwise, the information posted on this website may be used or
    reproduced without specific permission." ... "Any reference or link to the BEA website must not contain information
    that suggests an endorsement or recommendation by BEA."
- **AI processing:** no restriction found (public domain).
- **Registration:** the API needs registration. https://apps.bea.gov/API/signup/ : "Please provide your name (or
  organization name), a valid email address, and agree to the published terms of service." Not allowed for us.
- **Why the flat-download route is unverified:**
  - apps.bea.gov robots.txt (https://apps.bea.gov/robots.txt) is `User-agent: * Disallow: /` with Allow only for /scb/,
    /eFile/, /efile/, /regional/bearfacts/, /histdatacore/, /fesac/, /well-being/, /api/, /API/,
    /international/factsheet/, /industry/factsheet/, /iTable/, /itable/, /regional/rims/rimsii/, /surveys/. The legacy
    NIPA text files live under /national/, which is therefore disallowed for automated clients. A test of
    https://apps.bea.gov/national/Release/TXT/FlatFiles.txt returned a soft "not found" HTML page and the directory
    returned 403. No current BEA page found that documents a bulk flat-file route.
  - The interactive tables (https://apps.bea.gov/iTable/?reqid=19, robots-allowed) offer CSV/XLSX download through
    JavaScript calling internal endpoints (e.g. "/iTable/bp_download_modern.cfm?" and "${iTable.path}/data/app/Downloads"
    in https://apps.bea.gov/iTable/js/scripts.js). These are not a documented public API; scripting them is not
    clearly allowed. A human can download the tables manually.
  - The news-release page offers only small summary workbooks (e.g. /sites/default/files/2026-11/pi1026-hist.xlsx,
    15,811 bytes, a historical-comparison sheet with formulas, not a time series).
  - Options for the human: (a) approve a one-time API registration (against current rules), (b) manual iTable CSV
    downloads committed as raw snapshots, or (c) drop BEA.
- **History start:** monthly personal income and outlays begin January 1959 (NIPA Table 2.6): UNVERIFIED in this
  session (iTable is JavaScript-only; not checked).
- **Frequency:** monthly (quarterly and annual tables also exist).
- **Release timing:** https://www.bea.gov/data/income-saving/personal-income : "Current release: November 25, 2026 Next
  release: December 23, 2026" (October 2026 data released Nov 25, 26 days after month end; November 2026 due Dec 23,
  23 days). Release time 8:30 AM (BEA schedule page). Typical lag about 4 weeks.
- **Revision policy:** October 2026 release: "Revisions to personal income Estimates have been updated for April through
  September." and "The estimates for July through September reflect updated BLS CES data." Annual updates and
  comprehensive updates also revise history (https://bea.gov/information-previous-updates-nipa-accounts, not read in
  detail). https://www.bea.gov/help/guidelines-for-citing-bea : "The BEA interactive data application does not identify
  the "vintage" of an estimate. It only displays the most recently released data." A historical archive exists at
  https://apps.bea.gov/histdatacore/ (robots-allowed) but is JavaScript-driven; its file route is UNVERIFIED.
- **Known issues:** the histdatacore page carried the banner "Due to a lapse in appropriations, this website is not being
  updated." on 2026-12-16 (possibly stale). Starting in 2027 the PI release is HTML only (no PDF).

## 7. BLS CES (LABSTAT ce): average hourly earnings of production and nonsupervisory employees

- **Verdict: clear** (cleared earlier as public domain; not re-checked here).
- **Access route:** https://download.bls.gov/pub/time.series/ce/ce.series (3,941,924 bytes, last-modified Thu, 10 Dec
  2026 13:30:00 GMT, sha256 fb3821b3caf104f208e340f4c5d5405fa16f0693aab56b2ad60471873fecc62c), data in ce.data.* files
  in the same directory. User-Agent with contact sent.
- **History start (ce.series begin_year/begin_period; end 2026 M11 for all):**

  | series_id | title (from ce.series) | begin |
  |-----------|------------------------|-------|
  | CES7000000008 | AHE of production and nonsupervisory employees, leisure and hospitality, SA | 1964 M01 |
  | CES4200000008 | AHE of production and nonsupervisory employees, retail trade, SA | 1972 M01 |
  | CES0500000008 | AHE of production and nonsupervisory employees, total private, SA | 1964 M01 |
  | CES0800000008 | same, private service-providing, SA | 1964 M01 |
  | CES0500000003 | AHE of all employees, total private, SA (for comparison) | 2006 M03 |

  NSA twins (CEU...) have the same begin dates.
- **Frequency:** monthly. **Release timing:** Employment Situation at 08:30 AM ET, usually the first Friday after the
  reference month (https://www.bls.gov/schedule/news_release/empsit.htm : November 2026 on Dec. 04, 2026; December 2026
  on Jan. 08, 2027). Lag about 4 to 10 days after month end.
- **Revision policy** (https://www.bls.gov/web/empsit/cesnaicsrev.htm): "The Current Employment Statistics (CES) first
  preliminary estimates of employment, hours, and earnings are published each month approximately 3 weeks after the
  reference period. Estimates are then revised twice, before being held constant until the annual benchmarking
  process."
- **First-release (real-time) archive of AHE: no free machine-readable archive found.**
  - BLS "CES National vintage data" (https://www.bls.gov/web/empsit/cesvininfo.htm) covers employment only: "CES compiled
    vintage data tables that display the CES published employment values for a given reference month across time." and
    "Vintage data tables show all published values since the first preliminary estimates for May 2003". Files
    cesvin00.xlsx, cesvinall.zip. Not hours or earnings.
  - The only free source of first-release AHE by industry is the archived Employment Situation news releases
    (https://www.bls.gov/bls/news-release/empsit.htm): "Data in archived news releases may have been revised in
    subsequent releases." The archive lists releases back to February 3, 1995 (PDF) and HTML versions from
    February 1, 2008. Each release contains "Table B-8. Average hourly and weekly earnings of production and
    nonsupervisory employees on private nonfarm payrolls by industry sector, seasonally adjusted" (checked in
    https://www.bls.gov/news.release/archives/empsit_12042026.htm). Building a first-release AHE series would require
    parsing these HTML (2008+) and PDF (1995-2008) tables, so vintage_mode = reconstructed from releases, with parsing
    risk.
  - The Philadelphia Fed RTDSM does not appear to carry AHE (variables checked: EMPLOY, RUC, PCPI); in any case it is
    excluded above.
- **Known issues:** retail trade AHE starts 1972, not 1964. Annual benchmark revisions each February change the last
  several years of NSA and SA values; seasonal factors are revised then too.
