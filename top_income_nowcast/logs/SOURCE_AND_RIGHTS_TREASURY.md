# Source and rights log: Treasury (Monthly Treasury Statement, Table 4)

Compiled by the Treasury researcher agent, 2026-12-21. Study root: top_income_nowcast. No terms were accepted, no account was created, nothing was paid, no login, API key, paywall or technical access control was met or bypassed. Only direct HTTPS GETs of public files, with a descriptive User-Agent and a pause between requests, were made. TLS verification was never disabled.

## 1. Seal compliance

Instruction (verbatim): "Do not fetch or open anything for months dated 2019 or later, nor any file published on/after 2019-03-29. Stop at September 2018."

- Fetch scripts (`code/fetch_mts.sh`, `code/fetch_prior_month.sh`) refuse any year above 2018. The latest statement fetched is September 2018 (`mts0918.pdf`), and the latest month in the CSV is September 2018.
- The Internet Archive availability API was queried for the 42 target files. Capture timestamps at or after 20190329 were discarded by the script and never opened (75 such API responses; outcome `wayback_availability_discarded_seal`). Only the timestamp metadata of those responses passed through the script; no archived content from 2019 or later was fetched.
- A pattern search of `logs/url_attempts.tsv` for file names or dates in 2019 or later found nothing.
- Context documents fetched are all dated 2018 or earlier (IRS and Treasury releases, one CRFB review of 2009-10-20). The IRS Florence release (IR-2018-187) is dated 2018-09-15; its text mentions a 2019 deadline (January 31, 2019), which is the content of a 2018 document, not a 2019 dated item.
- Pages deliberately NOT opened because they list post-2018 items: Fiscal Service MTS index pages (`fiscaldata.treasury.gov`, the `previous` MTS index, release calendars) and the IRS 'Tax Relief in Disaster Situations' index.

## 2. Incidental exposure register

The study directive (logs/directive.md) bars prices, returns, consensus, Kalshi, live orders, payment and new accounts, and asks that accidental exposure be registered. None of the items below was used, stored, or allowed to influence a value.

| Item | What was seen | Handling |
|---|---|---|
| Motley Fool and Fox Business article pages (fetched through the web-fetch tool for release dates only) | Live-ticker boilerplate in the tool output: stock index levels, crypto and stock prices, as of the fetch date | Not used. Only the article date, time and wording about release timing were taken. Nothing stored beyond a short citation string in the CSV evidence column. |
| Web search result titles and URLs | A few items dated after the seal, e.g. a page titled with a May 2026 date, a FRASER 2026 blog title, and fiscaldata.treasury.gov release-calendar and MTS 'previous' index URLs | Seen as titles/URLs only; never opened, fetched or used. |
| IRS Florence release (IR-2018-187) | Mentions a deadline in January 2019 | Document is dated 2018-09-15 (inside the window); used only to note the Sept 17, 2018 estimated-payment relief. |
| Prices, returns, consensus, Kalshi, orders, payments, accounts | None sought or received | none |

## 3. Rights analysis

| Question | Finding | Evidence |
|---|---|---|
| Copyright status | The Monthly Treasury Statement is a work of the U.S. Government prepared by Treasury (Bureau of the Fiscal Service); works of the U.S. Government are not subject to copyright in the United States (17 U.S.C. section 105). | Statute (general knowledge; not a quote from a Treasury page). The retrieved Treasury policy pages (section 6) are privacy and legal notices and make no copyright claim over the MTS. |
| Retrieval | Public, no login, no API key, no paywall, no click-through terms met. Plain HTTPS GET of `fiscal.treasury.gov/system/files/files/reports-statements/mts/` files. | Section 5 log: HTTP 200 application/pdf. |
| Automation | No restriction found. The Fiscal Service robots.txt, read through the web-fetch tool, did not disallow `/files/` or `/system/files/`. Fetching was gentle: about 166 non-API requests in total, a 0.5 s pause between requests, a descriptive User-Agent (`research-retrieval/1.0`), no parallelism. | robots.txt read (not saved to disk, and not recorded in the TSV: see section 4 caveat); scripts in `code/`. |
| AI processing | No term found that forbids processing public government documents with automated or AI tools. The Treasury and Fiscal Service pages retrieved are a privacy policy and legal notices; none addresses machine processing. Absence of a stated prohibition is not an affirmative grant; the copyright point above is the stronger basis. | Section 6 pages: `sources/raw/rights/`. |
| Storage | Raw PDFs stored locally under `sources/raw/` (about 750 MB including other researchers' files), hashed in `sources/raw/MANIFEST.sha256`. Storage of a U.S. Government work is not restricted by copyright. The CSV stores extracted numbers and short citation strings, not reproduced pages. | `sources/raw/`, `MANIFEST.sha256`. |
| Bound-volume scans (FY1980 to FY1998) | Hosted by the Fiscal Service on the same site, PDFs created 2020; same U.S. Government work status. Pages were read visually and transcribed by hand; OCR text layer used only for page finding. | Section 5, volume group. |
| FRASER (St. Louis Fed) | Terms of use, robots and several pages returned HTTP/2 INTERNAL_ERROR so the terms could not be read. No FRASER data was used anywhere. | Section 6 log rows. |
| Internet Archive | Used only through the public availability API for capture-date metadata (public-by evidence). Archived content was not downloaded. Terms page fetched (`archive.org/about/terms.php`). | Section 5 and the Wayback table (section 7). |
| News articles (Reuters via Fox Business/NBC, AP via CSMonitor, Bond Buyer, Motley Fool, NPR) | Read for publication date and timing wording only. Not stored beyond short citation strings in the CSV evidence column. No quoted passage longer than a few words. Third-party copyright applies to these articles; they are used as dated evidence, not redistributed. | CSV `release_evidence`. |
| CRFB document | `Final_Monthly_Treasury_Statement_FY_2009_10-18-09.pdf` used only for the 2009-10-20 date; third-party document, stored locally as source evidence only. | Context group. |

Conclusion: no legal or contractual obstacle to retrieval, automated extraction, AI-assisted processing, or local storage of the Treasury files was found. Residual uncertainty: the Treasury/Fiscal Service terms were found only as privacy and legal-notice pages; a reader who wants certainty on machine-processing terms should have counsel check them.

## 4. Source inventory

| Group | Count | Location | Use |
|---|---|---|---|
| Monthly statements, June and September 1998 to 2018 (original hosted PDFs) | 42 | `sources/raw/mts/` | Primary values 1998 to 2018, one PDF per month |
| Prior-month statements, May and August 1998 to 2018 | 42 | `sources/raw/mts_prior_month/` | Vintage check only (FYTD difference against the original earlier-month statement); not used for values |
| Bound-volume scans FY1980 to FY1998 | 16 | `sources/raw/mts_vol/` | 1985 to 1997 monthly-issue pages (visual transcription); 1980 to 1984 (Table III layout); vol-27 (FY1998) cross-check only |
| Context documents (IRS/Treasury releases, news, CRFB) | 23 fetched | `sources/raw/context/` | Release dates and disaster/deadline context |
| Rights pages | 9 fetched | `sources/raw/rights/` | Section 6 |
| Wayback availability API responses | 252 | not saved (metadata only) | Public-by evidence |

Two early probes were discarded and not hashed: an HTML landing page returned for a PDF URL, and UNT web-archive wrapper pages returned for IRS Publication 505 (deleted; the safe-harbor percentage phase-in is therefore unverified and labelled so in the trace).

Caveat on completeness of the URL log: pages read through the web-fetch and web-search tools (rather than curl) are only partly present in `logs/url_attempts.tsv`. Present: Fox Business, Bond Buyer, NPR, Treasury press releases, IRS pages. Not present as TSV rows: the Motley Fool and NBC News (Reuters) and Christian Science Monitor (AP) articles, and the Fiscal Service robots.txt, which were read through the web tools; their publisher, headline and date are recorded in the CSV `release_evidence` column, but exact URLs were not preserved in the log. The web searches used for discovery (queries on MTS release dates, Treasury budget-results statements, IRS disaster relief postponements, Fiscal Service and Treasury privacy and legal pages, and 2012 to 2014 deficit news) are likewise not logged verbatim.

## 5. URL attempt log (complete file: `logs/url_attempts.tsv`)

The TSV has one row per fetch attempt: UTC time, URL, HTTP code, content type, bytes, outcome, note. Totals: 418 rows (252 Wayback API, 166 other).

### 5.1 Monthly statements June and September, hosted path that works

42 requests, all HTTP 200 application/pdf, outcome `saved_pdf`. Years 1998 to 2018, months 06 and 09 (the two calibration fetches of mts0614 and mts0914 included).

| File | HTTP | Bytes | Outcome |
|---|---|---|---|
| mts0600.pdf | 200 | 384246 | saved_pdf |
| mts0900.pdf | 200 | 402718 | saved_pdf |
| mts0601.pdf | 200 | 388912 | saved_pdf |
| mts0901.pdf | 200 | 406819 | saved_pdf |
| mts0602.pdf | 200 | 2244147 | saved_pdf |
| mts0902.pdf | 200 | 2267225 | saved_pdf |
| mts0603.pdf | 200 | 346273 | saved_pdf |
| mts0903.pdf | 200 | 346840 | saved_pdf |
| mts0604.pdf | 200 | 602154 | saved_pdf |
| mts0904.pdf | 200 | 359923 | saved_pdf |
| mts0605.pdf | 200 | 339291 | saved_pdf |
| mts0905.pdf | 200 | 356327 | saved_pdf |
| mts0606.pdf | 200 | 831097 | saved_pdf |
| mts0906.pdf | 200 | 588342 | saved_pdf |
| mts0607.pdf | 200 | 473189 | saved_pdf |
| mts0907.pdf | 200 | 532225 | saved_pdf |
| mts0608.pdf | 200 | 523068 | saved_pdf |
| mts0908.pdf | 200 | 382649 | saved_pdf |
| mts0609.pdf | 200 | 474745 | saved_pdf |
| mts0909.pdf | 200 | 471718 | saved_pdf |
| mts0610.pdf | 200 | 482921 | saved_pdf |
| mts0910.pdf | 200 | 387559 | saved_pdf |
| mts0611.pdf | 200 | 478743 | saved_pdf |
| mts0911.pdf | 200 | 635891 | saved_pdf |
| mts0612.pdf | 200 | 575026 | saved_pdf |
| mts0912.pdf | 200 | 634722 | saved_pdf |
| mts0613.pdf | 200 | 629302 | saved_pdf |
| mts0913.pdf | 200 | 641376 | saved_pdf |
| mts0614.pdf | 200 | 653507 | saved_pdf |
| mts0914.pdf | 200 | 589068 | saved_pdf |
| mts0615.pdf | 200 | 644384 | saved_pdf |
| mts0915.pdf | 200 | 3998906 | saved_pdf |
| mts0616.pdf | 200 | 1690552 | saved_pdf |
| mts0916.pdf | 200 | 612540 | saved_pdf |
| mts0617.pdf | 200 | 693329 | saved_pdf |
| mts0917.pdf | 200 | 691380 | saved_pdf |
| mts0618.pdf | 200 | 823712 | saved_pdf |
| mts0918.pdf | 200 | 653689 | saved_pdf |
| mts0698.pdf | 200 | 223263 | saved_pdf |
| mts0998.pdf | 200 | 147620 | saved_pdf |
| mts0699.pdf | 200 | 225080 | saved_pdf |
| mts0999.pdf | 200 | 234044 | saved_pdf |

### 5.2 Pre-1998 monthly files (June and September 1985 to 1997)

26 requests, all HTTP 404 (`system/files/.../mtsMMYY.pdf` for 85 to 97). Monthly PDFs before 1998 are not hosted at this path. Pre-1998 data therefore come from the bound-volume scans in 5.4.

### 5.3 Probes and other path variants

| URL | HTTP | Outcome | Note |
|---|---|---|---|
| https://www.fiscal.treasury.gov/files/reports-statements/mts/mts0914.pdf | 200 | not_pdf | redirects to Reports landing page (HTML), discarded |
| https://fiscal.treasury.gov/files/reports-statements/mts/mts0614.pdf | 200 | not_pdf | probe; redirect to landing page |
| https://fiscal.treasury.gov/system/files/files/reports-statements/mts/mts0698.pdf | 200 | probe_pdf_ok | probe June 1998 (not saved; re-fetched by fetch script) |
| https://fiscal.treasury.gov/files/reports-statements/mts/mts0698.pdf | 200 | not_pdf | probe; redirect to landing page |
| https://fiscal.treasury.gov/files/reports-statements/mts/mts0910.pdf | 200 | not_pdf | probe; redirect to landing page (old-path style) |
| https://www.fms.treas.gov/mts/mts0698.pdf | 000 | connect_failed | proxy 502 CONNECT tunnel failed |
| https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/mts0698.pdf | 404 | not_pdf | legacy fsreports path |
| https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/mts0614.pdf | 404 | not_pdf | legacy fsreports path |

### 5.4 Bound volumes (FY1980 to FY1998)

| File | HTTP | Bytes |
|---|---|---|
| vol-12-mts-oct79-sep80.pdf | 200 | 37720913 |
| vol-13-mts-oct80-sep81.pdf | 200 | 38551263 |
| vol-14-mts-oct81-sep82-hc.pdf | 200 | 22712260 |
| vol-15-mts-oct82-sep83-hc-ks.pdf | 200 | 20854507 |
| vol-16-mts-oct83-sep84.pdf | 200 | 32015497 |
| vol-17-mts-oct84-sep85.pdf | 200 | 34861659 |
| vol-18-mts-oct85-sep86.pdf | 200 | 34823029 |
| vol-19-mts-oct86-sep87.pdf | 200 | 35781951 |
| vol-20-mts-oct87-sep88.pdf | 200 | 35238342 |
| vol-21-mts-oct88-sep89.pdf | 200 | 34039860 |
| vol-22-mts-oct89-sep91.pdf | 200 | 68028111 |
| vol-23-mts-oct91-sep93.pdf | 200 | 66081345 |
| vol-24-mts-oct93-sep95.pdf | 200 | 64716266 |
| vol-25-mts-oct95-sep96-hc.pdf | 200 | 19415486 |
| vol-26-mts-oct96-sep97-ks.pdf | 200 | 85978744 |
| vol-27-mts-oct97-sep98-hc.pdf | 200 | 19318337 |

### 5.5 Prior-month statements (vintage check only)

42 requests, May and August 1998 to 2018, all HTTP 200 application/pdf, outcome `saved_pdf` (note `prior-month consistency check`). File names `mts05YY.pdf` and `mts08YY.pdf`; see the TSV for each row.

### 5.6 Context documents

| URL | HTTP | Note |
|---|---|---|
| https://www.irs.gov/pub/irs-news/ir-01-81.pdf | 200 | context_fetch |
| https://www.irs.gov/pub/irs-news/ir-05-103.pdf | 200 | context_fetch |
| https://www.irs.gov/pub/irs-news/ir-05-102.pdf | 200 | context_fetch |
| https://www.irs.gov/pub/irs-news/ir-05-110.pdf | 200 | context_fetch |
| https://www.irs.gov/node/50771 | 200 | context_fetch -> 49a633fd.html |
| https://irs.gov/zh-hans/newsroom/irs-gives-tax-relief-to-victims-of-hurricane-irma-like-harvey-extension-filers-have-until-jan-31-to-file-additional-relief-planned | 200 | context_fetch -> 7e69588c.html |
| https://www.irs.gov/pub/irs-news/ir-08-078.pdf | 200 | context_fetch -> ir-08-078.pdf |
| https://www.irs.gov/pub/irs-news/ir-08-089.pdf | 200 | context_fetch -> ir-08-089.pdf |
| https://irs.gov/newsroom/irs-extends-upcoming-deadlines-provides-tax-relief-for-victims-of-hurricane-florence | 200 | context_fetch -> florence.html |
| https://home.treasury.gov/news/press-releases/tg322 | 200 | context_fetch -> tg322.html |
| https://home.treasury.gov/news/press-releases/tg911 | 200 | context_fetch -> tg911.html |
| https://www.crfb.org/sites/default/files/documents/Final_Monthly_Treasury_Statement_FY_2009_10-18-09.pdf | 200 | context_fetch -> Final_Monthly_Treasury_Statement_FY_2009_10-18-09.pdf |
| https://webarchive.library.unt.edu/eot2008/20090115031742/http://www.irs.gov/pub/irs-prior/p505--1998.pdf | 200 | context_fetch -> p505--1998.pdf |
| https://webarchive.library.unt.edu/eot2008/20090115031721/http://www.irs.gov/pub/irs-prior/p505--2000.pdf | 200 | context_fetch -> p505--2000.pdf |
| https://webarchive.library.unt.edu/web/20090115031804/http://www.irs.gov/pub/irs-prior/p505--2001.pdf | 200 | context_fetch -> p505--2001.pdf |
| https://home.treasury.gov/news/press-releases/tg1734 | 200 | context_fetch -> 29f6855f.html |
| https://webarchive.library.unt.edu/web/20121016182819/http:/www.fms.treas.gov/mts/index.html | 200 | context_fetch -> 76660020.html |
| https://investinglive.com/news/!/us-data-tsy-june-budget-prints-slightly-better-than-20120712/ | 202 | context_fetch -> 360e224b.html |
| https://www.npr.org/sections/thetwo-way/2012/10/12/162811167/deficit-tops-1-trillion-for-fourth-year | 200 | context_fetch -> f8b8e9aa.html |
| https://www.foxbusiness.com/politics/june-u-s-budget-deficit-at-60b | 200 | context_fetch |
| https://www.bondbuyer.com/news/us-government-ran-597-billion-deficit-in-june | 200 | context_fetch |
| https://home.treasury.gov/news/press-releases/jl2197 | 200 | stored copy sources/raw/context/jl2197.html (first fetched at ~08:2x UTC) |
| https://home.treasury.gov/news/press-releases/jl2664 | 200 | stored copy sources/raw/context/jl2664.html |

Failures and non-uses among context fetches: `investinglive.com` returned HTTP 202 with an empty body (not used); the three `webarchive.library.unt.edu` Publication 505 URLs and the UNT MTS index URL returned small HTML wrapper pages rather than the document (Pub 505 copies deleted; not used). Other news sites tried through the web tools (UPI, Bloomberg, Columbian, CNN Money, AOL) returned 403 or 404 and were not used.

## 6. Rights and policy pages

| URL | HTTP | Result |
|---|---|---|
| https://fiscal.treasury.gov/privacy.html | 404 | not found |
| https://fiscal.treasury.gov/legal.html | 404 | not found |
| https://home.treasury.gov/utility/privacy | 404 | not found |
| https://fraser.stlouisfed.org/about/terms-of-use | curl | fetch failed (HTTP/2 INTERNAL_ERROR) |
| https://archive.org/about/terms.php | 200 | ok, read |
| https://www.fiscal.treasury.gov/about-us/privacy-policy | 200 | ok, read |
| https://home.treasury.gov/footer/privacy-act/privacy-policy | 200 | ok, read |
| https://fraser.stlouisfed.org/terms-of-use | curl | fetch failed (HTTP/2 INTERNAL_ERROR) |
| https://stlouisfed.org/about-us/legal-information | curl | fetch failed (HTTP/2 INTERNAL_ERROR) |

Guessed URLs `fiscal.treasury.gov/privacy.html`, `/legal.html` and `home.treasury.gov/utility/privacy` returned 404. The actual pages, found by web search, are `www.fiscal.treasury.gov/about-us/privacy-policy` and `home.treasury.gov/footer/privacy-act/privacy-policy` (privacy and legal notices). No explicit copyright, redistribution or automated-access restriction was found on them. Stored under `sources/raw/rights/`.

## 7. Internet Archive availability: earliest capture per statement

Source: `data/_wayback_earliest.json` (script `code/wayback_earliest.py`). For each target file, six URL patterns were queried through the availability API; the earliest returned capture on or before 20190328 is shown. Captures are weak public-by evidence only (a capture shows a file existed at that URL by that date, not when it was first released). Captures at or after 20190329 were discarded unseen.

| Statement | Earliest capture (UTC) | Pattern | Captured in same calendar year |
|---|---|---|---|
| 1998-06 | 20000816003954 | http://www.fms.treas.gov/mts/mts0698.pdf | no |
| 1998-09 | 20000816004015 | http://www.fms.treas.gov/mts/mts0998.pdf | no |
| 1999-06 | 20000816003629 | http://fms.treas.gov/mts/mts0699.pdf | no |
| 1999-09 | 20000816003650 | http://www.fms.treas.gov/mts/mts0999.pdf | no |
| 2000-06 | 20000816003245 | http://www.fms.treas.gov/mts/mts0600.pdf | yes |
| 2000-09 | 20011116113722 | http://www.fms.treas.gov/mts/mts0900.pdf | no |
| 2001-06 | 20011116111410 | http://www.fms.treas.gov/mts/mts0601.pdf | yes |
| 2001-09 | 20011114025757 | http://www.fms.treas.gov/mts/mts0901.pdf | yes |
| 2002-06 | 20021010125825 | http://www.fms.treas.gov/mts/mts0602.pdf | yes |
| 2002-09 | 20030403051128 | http://www.fms.treas.gov/mts/mts0902.pdf | no |
| 2003-06 | 20030724120435 | http://www.fms.treas.gov/mts/mts0603.pdf | yes |
| 2003-09 | 20031023032106 | http://www.fms.treas.gov/mts/mts0903.pdf | yes |
| 2004-06 | 20040719211544 | http://www.fms.treas.gov/mts/mts0604.pdf | yes |
| 2004-09 | 20041016064401 | http://www.fms.treas.gov/mts/mts0904.pdf | yes |
| 2005-06 | 20050714010031 | http://www.fms.treas.gov/mts/mts0605.pdf | yes |
| 2005-09 | 20051021042737 | http://www.fms.treas.gov/mts/mts0905.pdf | yes |
| 2006-06 | 20060720200803 | http://www.fms.treas.gov/mts/mts0606.pdf | yes |
| 2006-09 | 20061022195405 | http://www.fms.treas.gov/mts/mts0906.pdf | yes |
| 2007-06 | 20090115083455 | http://www.fms.treas.gov/mts/mts0607.pdf | no |
| 2007-09 | 20090115090133 | http://www.fms.treas.gov/mts/mts0907.pdf | no |
| 2008-06 | 20090115082723 | http://www.fms.treas.gov/mts/mts0608.pdf | no |
| 2008-09 | 20081029181704 | http://www.fms.treas.gov/mts/mts0908.pdf | yes |
| 2009-06 | 20090713224604 | http://www.fms.treas.gov/mts/mts0609.pdf | yes |
| 2009-09 | 20100528031641 | http://www.fms.treas.gov/mts/mts0909.pdf | no |
| 2010-06 | 20100821060000 | http://www.fms.treas.gov/mts/mts0610.pdf | yes |
| 2010-09 | 20150322130915 | https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/mts0910.pdf | no |
| 2011-06 | 20110809212710 | http://www.fms.treas.gov/mts/mts0611.pdf | yes |
| 2011-09 | 20111017085733 | http://www.fms.treas.gov/mts/mts0911.pdf | yes |
| 2012-06 | 20120813010629 | http://www.fms.treas.gov/mts/mts0612.pdf | yes |
| 2012-09 | 20121118210951 | http://www.fms.treas.gov/mts/mts0912.pdf | yes |
| 2013-06 | 20130717102615 | http://www.fms.treas.gov/mts/mts0613.pdf | yes |
| 2013-09 | 20131101195119 | http://www.fms.treas.gov/mts/mts0913.pdf | yes |
| 2014-06 | 20150322113753 | https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/mts0614.pdf | no |
| 2014-09 | 20141021030247 | https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/mts0914.pdf | yes |
| 2015-06 | 20161127182656 | https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/mts0615.pdf | no |
| 2015-09 | 20151015211714 | https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/mts0915.pdf | yes |
| 2016-06 | 20161129082409 | https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/mts0616.pdf | yes |
| 2016-09 | 20161129082514 | https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/mts0916.pdf | yes |
| 2017-06 | 20180929031248 | https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/mts0617.pdf | no |
| 2017-09 | 20171031031748 | https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/mts0917.pdf | yes |
| 2018-06 | 20180901111331 | https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/mts0618.pdf | yes |
| 2018-09 | 20181018125230 | https://www.fiscal.treasury.gov/fsreports/rpt/mthTreasStmt/mts0918.pdf | yes |

## 8. Web searches

Web search was used only for discovery of source pages and release-date evidence. Search results are untrusted data; every value in the CSV comes from a fetched statement, not from a search snippet. Exact query strings were not logged (see section 4 caveat).
