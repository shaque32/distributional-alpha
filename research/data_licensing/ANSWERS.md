# ANSWERS: data_licensing (Wave 2b, 2026-12-15)

Answers to every question addressed to data_licensing in research/*/ASKS_OUT.md as read on 2026-12-15. Sources are
the pages listed in research/data_licensing/SOURCES.md (Wave 1 and Wave 2b parts); quotes are reader fragments and
must be checked against raw text by code. "Not verified" means this agent did not fetch a source page for the
point within its budget of 25 fetches. It does not mean the answer is no. Nothing below was tested by code: this
agent has no shell.

Status words: candidate means the terms read allow research use and local storage; BLOCKED-PENDING-HUMAN means the
terms are unclear, restrictive or unread.

## Part A. Terms settled in Wave 2b (task list from the director)

1. BEA. candidate, direct file download only.
   - Terms: "is in the public domain and may be used or reproduced without specific permission."
     (https://www.bea.gov/help/faq/147) and "the information posted on the BEA web site is in the public domain."
     (https://www.bea.gov/help/faq/145). BEA asks for a citation such as "Source: U.S. Bureau of Economic Analysis".
     The reader said the statement carries an "unless stated otherwise" qualifier.
   - Bulk files without a key: the release and data pages list files at plain URLs (CSV, XLSX, ZIP, PDF) and
     mention no login, registration or key; https://www.bea.gov/open-data says "Datasets are available to download
     in CSV, XLS, and/or ZIP Formats." No page read says in words that no key is needed, and the national flat-file
     page returned navigation only. So: very probably yes, to be confirmed by one code download. The API needs a
     registered UserID and stays out of scope (agents may not register).
   - Why candidate: explicit public-domain statement from the agency's own site.
2. Philadelphia Fed (SPF and Real-Time Data Set). candidate with conditions.
   - Terms are inside the Privacy Notice page under the heading "Online Terms of Use and Privacy Notice":
     "The content provided on this website may be used for informational, educational, and research purposes only."
     and "Without limiting the foregoing, you may not engage in excessive access to the website"
     (https://www.philadelphiafed.org/about-us/privacy-notice). Footer: "Copyright 2026. All rights reserved.
     Federal Reserve Bank of Philadelphia."
   - Why candidate: research use is allowed in words and the lab makes no trades. Conditions: research use only;
     no redistribution (files never committed); low request volume. Weak point, stated for the director: the terms
     say "used", not "copied" or "stored". If the director wants an express storage grant, keep both entries
     blocked.
3. Atlanta Fed Wage Growth Tracker. BLOCKED-PENDING-HUMAN.
   - The data page has no terms of its own (https://www.atlantafed.org/research-and-data/data/wage-growth-tracker).
     The site terms allow reproduction "provided that such reproductions are not for commercial gain or monetary
     profit" and list "modifying, distributing, transmitting, performing, broadcasting, publishing" and creating
     derivative works as prohibited except as provided (https://www.atlantafed.org/en/terms-of-use).
   - Why blocked: the lab would compute derived features, and the terms do not say that is allowed.
4. US Treasury Fiscal Data. candidate.
   - "The data is offered free, without restriction," "and available to copy, adapt, redistribute, or otherwise use
     for non-commercial or commercial purposes." and "Our API is open, meaning that it does not require a user
     account or registration for a token." (https://fiscaldata.treasury.gov/api-documentation/).
   - Rate limit: no number is published. The documentation lists "429Too Many Requests - Request failed due to
     rate limiting" and a default "Page size: 100".
5. Federal Reserve Board nominal zero-coupon curve. candidate, snapshot mode.
   - The page https://www.federalreserve.gov/data/nominal-yield-curve.htm is on the Board's site, has no copyright
     notice or separate terms, links the Board disclaimer, and calls the data a "staff research product and not an
     official statistical release." The disclaimer says "Unless otherwise indicated, information on Board's website
     is in the public domain and may be copied" (https://www.federalreserve.gov/disclaimer.htm). Nothing on the
     data page indicates otherwise, so the public-domain statement applies. No sentence names this file.
   - Download URL shown on the page: https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv
6. SEC. candidate.
   - "Information presented on sec.gov is considered public information and may be copied or further distributed"
     and "Please consider appropriate citation to the SEC as the source."
     (https://www.sec.gov/about/privacy-information, heading "Website Dissemination").
   - Fair access: "Current guidelines limit users to a total of no more than 10 requests per second", "We reserve
     the right to block IP addresses that submit excessive requests.", and "The SEC does not allow "unclassified"
     bots or automated tools to crawl the site." (same page, heading "Internet Security Policy").
   - Financial Statement Data Sets: "Data sets will be updated quarterly." and "we cannot guarantee the accuracy of
     the data sets." (https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets). No terms
     of their own; the site policy applies.
7. OECD. BLOCKED-PENDING-HUMAN: four fetches returned navigation only; no terms text was read.
   Census. candidate, with a gap: the API terms allow use "to search, display, analyze, retrieve," Census data
   (https://www.census.gov/data/developers/terms-of-service.html) and forbid re-identification; no public-domain
   sentence was found on the two pages read.

## Part B. Questions from rates_front_end

B1. Question: Are historical daily settlements for 30-day fed funds futures and 3-month SOFR futures free under a
research licence? If not, confirm the Treasury proxy and record the terms for H.15 and the Board's zero-coupon
curve.
- Answer: No free route was found. Wave 1 read two CME pages: history is sold through DataMine with a login and
  licence agreements. CME's academic resources page was not fetched in either wave, so an education programme is
  not ruled out; it is not verified. Under the no-purchase rule, H-rates_front_end-01 to -04 run on the Treasury
  proxy and must be labelled as proxy results.
- Terms for the two proxy sources: both are on the Board's website and fall under the Board's statement "Unless
  otherwise indicated, information on Board's website is in the public domain and may be copied", with "Please cite
  to the Board as the source of the information." The zero-coupon curve is a fitted staff model, replaced at each
  update, so it is snapshot mode: archive each download, and do not treat fitted yields as quoted prices. H.15
  release timing was not verified.
- Sources: https://www.cmegroup.com/articles/faqs/access-to-cme-group-settlement-data-faq.html (Wave 1);
  https://www.federalreserve.gov/disclaimer.htm ; https://www.federalreserve.gov/data/nominal-yield-curve.htm .
  Drafts: FRB_H15, FRB_GSW_NOMINAL_CURVE, CME_FF_SOFR_FUT.

B2. Question: University of Michigan Table 2n: first month, publication timing, revisions, and what the usage
agreement allows.
- Answer: Terms (Wave 1 read of the agreement page): the data are copyrighted and offered under a "CC-BY-NC-ND
  license"; a passage addresses researchers at a university, government or nonprofit research organisation;
  another refers to "strictly internal purposes, without the ability to redistribute the data"; and a separate
  licence is needed for "a data product or predictor that you intend to sell or otherwise commercialize". The
  fragments read do not mention storage or AI processing. Status stays BLOCKED-PENDING-HUMAN: non-commercial and
  no-derivatives terms, and nothing establishes that the lab is a university, government or nonprofit research
  organisation. First month of Table 2n,
  release timing and preliminary-to-final revisions: not verified (the tables page was not fetched). Keep
  history_start null in H-rates_front_end-02 and treat the predictor as unavailable.
- Source: https://data.sca.isr.umich.edu/agreement.php (Wave 1). Draft: UMICH_SOC_TERCILE.

B3. Question: New York Fed Household Debt and Credit report: are all past report files still public, what was the
first report, and what are the terms for Consumer Credit Panel aggregates?
- Answer: The background page lists report PDFs back to 2014 Q1 only, and data workbooks for 2026 Q1 and Q2 only.
  So a complete public run back to the first report is NOT confirmed. Older files may still be served at
  unlisted URLs (a search result showed a 2021 Q3 workbook), but an archive that is not listed cannot be relied on
  for complete vintages. Realistic plan: rebuild vintages from the listed PDFs for 2014 Q1 onward (PDF charts and
  tables, an engineering cost), and use snapshot mode for anything else. First report and its release date: not
  verified. A search result showed a New York Fed press release on the quarterly report dated 15 August 2011 by
  its URL; that neither confirms nor refutes August 2010. The page gives no release lag and no revision statement.
- Terms (Wave 1): the New York Fed grants "a non-exclusive license, subject to the Terms, to use, copy, and
  distribute Content", with notices kept, and "If you use the Consumer Credit Panel data, the proper attribution
  format is “New York Fed Consumer Credit Panel / Equifax.”" The data are described as "constructed from a
  nationally representative random sample of Equifax credit report data."
- Sources: https://www.newyorkfed.org/microeconomics/hhdc/background.html ;
  https://www.newyorkfed.org/privacy/termsofuse.html (Wave 1). Draft: NYFED_HHDC.

B4. Question: Does ALFRED hold vintages for six named series from 2009, and can they be ingested? Can the Atlanta
Fed wage tracker by quartile be downloaded with full history, and is rebuilding it from CPS microdata permitted and
practical?
- Answer: ALFRED was not examined for those series, because it is excluded on terms whatever it holds: the FRED
  legal page lists storing or archiving content and AI-related use as prohibited (Wave 1), and Wave 0 found the
  site blocked for code. Use first-print values from archived BLS news releases if they can be rebuilt (see H1),
  or the Philadelphia Fed real-time data set if the director accepts its terms; which of the six series that data
  set covers was not verified, and the BEA series (PCEPILFE) would need BEA's own archive.
- Atlanta Fed: one workbook is offered for download with no login mentioned
  (https://www.atlantafed.org/-/media/Project/Atlanta/FRBA/Documents/research-and-data/data/wage-growth-tracker/wage-growth-data.xlsx).
  It was not opened, so quartile coverage and the first month are not verified. The terms keep it blocked (Part A,
  item 3). The series is a three-month moving average, updated "usually by the second Friday of the month", and
  the page reports methodology adjustments to 2023 to 2025 history, so it has no native vintages.
- Rebuilding from CPS public-use microdata: the tracker page says its input is the monthly Current Population
  Survey, a Census and BLS product, so the route avoids the Bank's terms. The terms attached to the microdata
  files and the practical work (matching individuals twelve months apart, wage imputation flags) were not
  examined. Not verified; treat as an option to scope, not as available.
- Sources: https://fred.stlouisfed.org/legal/ (Wave 1);
  https://www.atlantafed.org/research-and-data/data/wage-growth-tracker ; https://www.atlantafed.org/en/terms-of-use .

B5. Question: Is there a free credit-spread series from 2009 usable as a baseline, and free point-in-time vintages
of a large macro panel?
- Answer: No free credit-spread series with usable terms and history from 2009 was verified in either wave. The
  ICE BofA series on FRED are third-party copyright and FRED is excluded. Ideas listed in the gap file (a Board
  excess-bond-premium series, a New York Fed distress index) remain unchecked. For the macro panel: the
  Philadelphia Fed real-time data set has native vintages of "major macroeconomic variables" and is now proposed
  as candidate for research use; the number of variables was not verified and should not be assumed large enough
  for a Ludvigson-Ng type panel. Monthly macro panels hosted by the St. Louis Fed fall under the FRED exclusion as
  far as this agent knows; not verified. Cards should state that the macro-factor baseline is limited to what can
  be rebuilt point-in-time, as SPEC section 2 already allows.
- Sources: https://www.philadelphiafed.org/surveys-and-data/real-time-data-research (Wave 1);
  https://www.philadelphiafed.org/about-us/privacy-notice .

## Part C. Questions from consumer_credit

C1. Question: Is there a free, licence-clear source of single-stock total returns including delisted and acquired
names back to 2003?
- Answer: None was found in either wave, and the question was not re-searched in Wave 2b. Stooq is blocked (terms
  forbid redistribution without consent and are silent on permitted use; delisted coverage unverified). SEC data
  contain no prices. The research-grade source named by the French library (CRSP) is a licensed product. The gap
  file now says so. The consumer_credit cards should be marked stopped at single-name level, or run on French
  industry portfolios as a weak, labelled proxy, or use accounting targets from SEC filings (charge-offs,
  provisions), which do cover failed and acquired lenders through their past filings.
- Sources: https://stooq.com/terms.html and
  https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html (Wave 1).

C2. Question: ICE BofA indexes on FRED: (a) is any consumer-sector high-yield index free, (b) does ALFRED or any
archive legally retain the longer history, (c) are high-yield and Treasury ETF total-return histories free to use?
- Answer: (a) None found; not re-searched. (b) Not verified. It would not help: the series is ICE's copyright with
  an internal-use restriction, and FRED and ALFRED are excluded on their own terms. A copy held elsewhere would
  still be ICE's data. (c) No. ETF prices are exchange data and the lab has no licensed free price source; the gap
  is the same as for single stocks. The spread leg stays stopped.
- Sources: https://fred.stlouisfed.org/series/bamlh0a0hym2 and https://fred.stlouisfed.org/legal/ (Wave 1).

C3. Question: Terms and vintage status for the New York Fed report files, Philadelphia Fed Large Bank Credit Card
data, CFPB Consumer Credit Trends, and SEC 8-K and 10-D bulk limits.
- New York Fed: see B3. Report PDFs are listed from 2014 Q1; workbooks only for the latest two quarters; first
  quarter of the transition-into-delinquency series not verified.
- Philadelphia Fed Large Bank Credit Card data: the site-wide terms found in Wave 2b apply (research use only, no
  redistribution grant, excessive access prohibited); the data page itself was not fetched by this agent. If its
  history "will periodically change", as the asker reports, it has no native vintages: snapshot mode from the
  first download. The FRED mirror is excluded with FRED; whether ALFRED holds vintages was not verified.
- CFPB Consumer Credit Trends: not fetched. Start date, calendar and licence not verified.
- SEC: one limit covers all sec.gov content, "a total of no more than 10 requests per second"; excessive requests
  can lead to an IP block that lifts once the rate has stayed below the threshold for 10 minutes; a declared
  User-Agent is required; content "may be copied or further distributed". No separate bulk rule for 8-K exhibits
  or Form 10-D was seen. Stay well under the limit and cache locally.
- Sources: https://www.newyorkfed.org/microeconomics/hhdc/background.html ;
  https://www.philadelphiafed.org/about-us/privacy-notice ; https://www.sec.gov/about/privacy-information .

C4. Question: Are consensus earnings revisions or analyst provision forecasts for consumer lenders free anywhere?
- Answer: None found; not re-searched in Wave 2b. Analyst-estimate databases are paid products. The baseline stays
  missing, and cards should say that their result is not shown to be incremental to consensus revisions. The free
  substitute is a mechanical forecast from reported figures in SEC data, which is not the market's expectation.
- Sources: none fetched for this point (Wave 1 gap file, H2 row 5).

## Part D. Questions from equities_kshape

D1. Question: Is there a free source of daily adjusted prices for US large caps with terms that allow research use
and storage, without an account?
- Answer: None was found. The return targets of H-equities_kshape-01 and -04 stay blocked; the cards stay at
  revenue and margin targets from SEC data, claim level 3 at most, as the asker proposes.
- Sources: as C1.

D2. Question: Does the Michigan agreement allow download, storage and AI processing of the tercile tables, and is
the four-week embargo confirmed?
- Answer: See B2. The fragments read describe a non-commercial, no-derivatives licence with internal use for
  academic, government and nonprofit researchers and no redistribution; storage and AI processing are not
  mentioned in the fragments read. Blocked. The embargo and any change in it over time were not verified;
  release_lag_days of 35 remains an assumption and should be labelled so.
- Source: https://data.sca.isr.umich.edu/agreement.php (Wave 1).

D3. Question: Record the French daily factor files as local-use only; confirm terms and limits for SEC Financial
Statement Data Sets and EDGAR full-text access; is there a free licensed source of analyst consensus?
- Answer: French library: already recorded in the draft as local use only, kept in data/raw (gitignored), never
  committed, each clone downloading its own copy; status candidate on that basis ("We do not allow redistribution
  of the data in any form, including in software that is distributed."). SEC Financial Statement Data Sets: Part
  A, item 6; new draft SEC_FSDS; quarterly zip files, coverage from 2009 per the reader's paraphrase, site-wide
  limit of 10 requests per second. EDGAR full-text search: the same site-wide policy applies; terms specific to the
  search service and its date coverage were not read. Analyst consensus: none free (C4).
- Sources: https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets ;
  https://www.sec.gov/about/privacy-information ;
  https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html (Wave 1).

## Part E. Questions from housing

E1. Question: Add drafts with terms for (a) FHFA National Mortgage Database aggregate statistics and FHFA House
Price Index, (b) Census Housing Vacancies and Homeownership tables and past press releases, (c) BLS R-CPI-NTR
archived quarterly files.
- Answer: Not done for (a): no FHFA page was fetched, so no FHFA draft exists and nothing is verified. FHFA is a
  federal agency, but the asker's note that FHFA protects its branding and intellectual property means a terms
  page must be read first. (b) A general Census draft exists (CENSUS_DATA, candidate with a stated gap); whether
  the full run of past press-release files is still public was not verified. (c) BLS material is public domain per
  the BLS page read in Wave 1 ("everything that we publish, both in hard copy and electronically, is in the public
  domain"); the archived R-CPI-NTR files themselves were not looked at.
- Sources: https://www.census.gov/data/developers/terms-of-service.html ;
  https://www.census.gov/about/policies/citation.html ; https://www.bls.gov/bls/linksite.htm (Wave 1).

E2. Question: Is there a weekly or monthly market mortgage rate from a federal source, or one with terms that
allow storage and research use?
- Answer: Not verified. No mortgage-rate source was examined in either wave, including the Freddie Mac survey. The
  construction in H-housing-01 from the H.15 10-year yield is the only route with verified terms today.
- Sources: none.

E3. Question: French library industry definitions: which group holds homebuilders, real estate investment trusts
and mortgage lenders, at 38 or 49 groups?
- Answer: Not answered from the source. The definitions are in a zip file, which this agent cannot open (no shell,
  and the reader does not unpack archives). Unverified recollection only, not to be cited: in the 49-industry
  scheme, homebuilders sit in a construction group together with other contractors, real estate investment trusts
  sit in a broad financial trading group and not in the real-estate group, and mortgage lenders sit with banks. If
  that is right, none of the three is a pure group. The builder can read the definitions file with code under the
  library's local-use terms.
- Sources: none fetched.

## Part F. Questions from international

F1. Question: Confirm terms for ECB, BIS, OECD, Bank of England, IMF and Eurostat.
- (1) ECB: "All publicly available ESCB statistics may be reused free of charge on the condition that the source is
  quoted" "(e.g. “Source: ECB statistics.”) and that the statistics (including metadata) are not modified." and
  "The right of free reuse does not apply to third-party data without a prior permission from the originator." The
  policy does not mention storage or AI processing; free reuse "irrespective of any subsequent commercial or
  non-commercial use" covers research use. Whether the RAI series, MIR rates and Distributional Wealth Accounts
  are ESCB-owned, and the RAI series' update status, first observation and country list: not verified. Draft
  ECB_STATS, candidate for ESCB-owned series.
- (2) BIS: the conditions were returned mostly as a paraphrase: use is unrestricted if the BIS is cited, a
  translation is labelled unofficial and the use does not mislead; then "No other use is permissible." Local
  storage is not addressed. The reader reported no extra restriction on national-source series, while the page
  notes "Most of the data sets rely on national statistics as communicated to the BIS by central banks". Draft
  BIS_STATS, blocked until the permission sentence is checked against raw text; probably permissive.
- (3) OECD: not readable by this agent either (four fetches, navigation only). Licence unknown to the lab. Draft
  OECD_DATA, blocked.
- (4) Bank of England: not checked.
- (5) IMF: not checked by this agent. If the IMF terms say what the asker reports (no automated bulk download
  without permission, no use for training large language models), treating IMF data as excluded, like FRED, is the
  consistent choice. Agreed on that condition.
- (6) Eurostat: not checked.
- Sources: https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html ;
  https://www.bis.org/terms_statistics.htm ; https://www.oecd.org/en/about/terms-conditions.html (no text received).

## Part G. Questions from fiscal_inflation

G1. Question: Treasury Fiscal Data: terms, key, rate limits and redistribution for the Daily Treasury Statement
table "Deposits and Withdrawals of Operating Cash" and the Monthly Treasury Statement tables; can code reach the
API; are the archived PDF issues complete back to 2005 and 1998?
- Answer: Terms, key and redistribution: Part A, item 4. Free, no restriction, redistribution allowed, no key.
  Rate limit: no number published; back off on HTTP 429. Daily statement dataset: coverage shown as 10/03/2005 to
  12/11/2026, "Released Daily" (header text as returned by the reader); figures rounded to the nearest million;
  closing-balance fields are null "due to DTS structure changes which occurred in April 2022." API base URL:
  https://api.fiscaldata.treasury.gov/services/api/fiscal_service/ ; the table's endpoint path was not in the text
  received.
- Not verified: whether code in this container can reach api.fiscaldata.treasury.gov (no shell; Wave 0 recorded
  treasury.gov as blocked for code); the Monthly Treasury Statement dataset page (not fetched); completeness of
  the archived daily and monthly PDF issues (the list of files on the dataset page was empty in the text
  received). Until the PDF archives are checked, the API tables are snapshot sources, and the cards should not
  claim native vintages. The API data begin in October 2005, which fits the 2005 start the asker expects for the
  daily series.
- Sources: https://fiscaldata.treasury.gov/api-documentation/ ;
  https://fiscaldata.treasury.gov/datasets/daily-treasury-statement/deposits-withdrawals-operating-cash .
  Drafts: TREAS_FISCALDATA_DTS, TREAS_FISCALDATA_MTS.

G2. Question: First date of H.15 inflation-indexed constant-maturity yields; are the Board's fitted nominal and
inflation-indexed curve files public domain and how far back do they go; are CPI item-level indexes available
without registration; does BLS revise past R-CPI-I values?
- Answer: H.15 inflation-indexed first dates: not verified. Fitted nominal curve: public domain under the Board's
  statement (Part A, item 5); the reader's paraphrase of the page says 1961 to the present. The inflation-indexed
  curve page was not fetched; if it is hosted on the Board's site in the same way, the same statement would apply,
  but that and its start date are not verified. BLS: Wave 1 found that the BLS API can be used without
  registration at lower limits ("Unregistered users may request up to 25 queries daily.") and that BLS material is
  public domain; whether the four named item-level indexes are served that way, and the R-CPI-I revision practice,
  were not verified. history_start values in H-fiscal_inflation-02 and -03 stay unverified.
- Sources: https://www.federalreserve.gov/data/nominal-yield-curve.htm ; https://www.federalreserve.gov/disclaimer.htm ;
  https://www.bls.gov/developers/api_faqs.htm (Wave 1).

## Part H. Questions from automation_history

H1. Question: (a) Are Treasury's daily par yield curve CSV files an acceptable federal source, and is H.15
preferred? (b) First dates of H.15 constant-maturity yields at 1, 2, 3, 5, 7 and 10 years. (c) How far back do BLS
archived news releases go for Real Earnings, the Employment Situation and Productivity and Costs? (d) Does BLS
publish, with archived releases, monthly unemployment by education and occupation and quarterly usual weekly
earnings by decile?
- (a) The terms of home.treasury.gov were not read, so those files have no verified terms and no draft. Prefer
  H.15: its terms are verified (Board public-domain statement) and a draft exists (FRB_H15). The Treasury files
  are a reasonable second source once their terms page is read; they should be the same par yields in substance,
  which is this agent's understanding and not a verified fact.
- (b) Not verified. Keep 1976-06 for the 2-year labelled as recollection until the H.15 page is read.
- (c) and (d) Not verified; no BLS archive page was fetched in either wave. On terms there is no obstacle: BLS
  material is public domain and a citation is requested, so archived releases may be stored and used if they
  exist. Their depth and the listed breakdowns must be checked on the BLS site before any card relies on them.
- Sources: https://www.federalreserve.gov/disclaimer.htm ; https://www.bls.gov/bls/linksite.htm (Wave 1).
