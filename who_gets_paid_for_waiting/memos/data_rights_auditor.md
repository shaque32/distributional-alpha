# Data and rights audit: L2 (listed subscription rights) and L1 (expiring equity options)

Written 2026-12-21. "Opened" means I read the page or filing text. "Snippet/title" means search result only. "WebFetch summary" means a tool summarised the page; treat wording as paraphrase unless quoted. No prices, returns, offer results or market data were retrieved. No verdict is given here.

## Findings

1. **The 148-row list is wrong in places.** A screen of all 148 prospectuses, then reading each flag, found **10 rows that are not US-listed transferable rights** and **5 more with a wrong date**.
2. **Corrected count: 138 listed offerings, 2001-2018 (7.7 a year).** 73 funds, 65 operating companies. Without the Gabelli family (22): 116 (6.4 a year). One position at a time: 92. Years to 1,000: 130, 155, 196. These are raw offerings, not fills.
3. **Recall is unknown.** Two offerings are known to be missing.
4. **L1 has no traceable seller.** No record gives seller identity, a forced-sale flag or the seller's cash. No customer-type dataset has an account-size field.
5. **L1 broker-policy vintage is thin.** The only dated pre-March-2019 record found is a secondary reproduction of a broker handbook (2012).

## A. L2 count audit

### Random sample
`random.Random(20261221).sample(range(148), 20)`; 0-based data rows 4, 12, 13, 17, 18, 27, 33, 38, 49, 55, 59, 60, 67, 100, 111, 114, 128, 130, 133, 143.

| Check | Correct | Errors |
|---|---|---|
| Transferable | 20/20 | none |
| US listing expected | 19/20 | row 17 V I Technologies 2003: "the rights will not be listed for trading on any stock exchange" |
| Filing date (EDGAR header) | 20/20 | none |
| Record date | 20/20 | none |
| Expiry (as originally scheduled) | 19/20 | row 128 Sibanye 2017: CSV 06-09 is the Johannesburg offer; ADS rights exercise ends 06-06, NYSE trading 05-31 |

| Measure | Rate | 95% exact interval (Clopper-Pearson) | Bad rows in 148 (hypergeometric 95%) |
|---|---|---|---|
| Inclusion error | 1/20 = 5% | 0.1% to 25% | 1 to 34 |
| Any error | 2/20 = 10% | 1.2% to 32% | 3 to 44 |

Sample-only corrected estimate: 141 valid rows (114 to 147). The full screen below supersedes it.

### Full screen of all 148

| Rows | Problem |
|---|---|
| 86, 105, 122, 138 (Dividend & Income Fund 2011, 2013, 2015, 2017) | Rights "are not transferable". `securities_count.py` forces these in: `if d["transf"]<1 and p not in("DIVIDEND",)` |
| 48, 116 (Herzfeld Caribbean Basin 2007, 2014) | Non-transferable, not listed |
| 139 (GDL Fund 2018) | "The Rights will be non-transferable" |
| 30 (Global Income Fund 2004) | "will not be listed for trading on the AMEX or any other exchange" |
| 17 (V I Technologies 2003) | Not listed |
| 75 (Grifols 2011) | A Talecris merger proxy. Not a rights offering at all |
| 85 (First BanCorp 2011) | Record date is 2011-09-06, not 11-29 |
| 106 (United Breweries 2013) | ADS rights expire 10-04, not 10-12 |
| 119 (Tata Motors 2015) | ADS rights expire 04-27, not 05-02 |
| 128 (Sibanye 2017) | 06-06, not 06-09 |
| 147 (Oi 2018) | ADS rights expire 12-17 (later extended), not 11-22 |

The screen is pattern based. It can miss errors it has no pattern for, so 138 is not certified row by row. Audited list: `data/auditor_rights_events_audited.csv`.

### Recall
Test years drawn before retrieval with the same seed from 2007-2018: **2007 and 2017** (list has 4 and 11 valid rows).

| Route | Result |
|---|---|
| Form 25-NSE, "rights" (113 documents) | Only one subscription right (Icahn 2017). Too little coverage to measure recall |
| Form 8-A12B, "subscription rights" / "rights to purchase" (231 filings) | Only Icahn 2017. Likely reason: [Rule 12a-4(b)](https://codes.findlaw.com/cfr/title-17-commodity-and-securities-exchanges/cfr-sect-17-240-12a-4/) exempts listed rights expiring within 90 days (WebFetch summary) |
| Issuer announcements (8-K, 6-K, FWP, 497AD), "rights will trade" phrases | 36 filers, 6 already listed (all 2017). The rest reviewed or excluded by name: poison pills, SPAC unit rights, foreign-only listings. Following up a foreign filer found **Deutsche Bank 2017**: rights admitted on NYSE 03-21 to 03-31 ([424B2 0001193125-17-088537](https://www.sec.gov/Archives/edgar/data/1159508/000119312517088537/0001193125-17-088537.txt)). Missing from the 148 |

Known misses: Deutsche Bank 2017; ArcelorMittal 2016 (scout). Both foreign issuers. No recall rate is defensible.

### Withdrawn, cancelled, extended

| Item | What I found | What is unknown |
|---|---|---|
| Extended | At least **11 of 138**: rows 7, 8, 28, 37, 47, 49, 57, 67, 82, 131, 147 (2 of the 20 sampled). CSV dates are the original ones | Extensions worded differently or announced outside EDGAR |
| Cancelled after final prospectus | None matched a narrow phrase search of later filings (filing date to expiry+30 days, never past 2018-12-31) | This is not evidence of zero |
| Withdrawn before a final prospectus | 29 Form RW filings mentioning "rights offering", 2001-2018 (25 filer-years) | Not matched to listed or transferable offers. Offers announced and dropped without a filing are invisible |
| Lapsed listing application | Several prospectuses only say "applied" or "expect to list" | Whether trading actually began, for any row |

## B. L2 traces rechecked

Time zone: offer times are "New York time" (US Lime: "Eastern Standard Time"). EDGAR acceptance stamps are US Eastern by EDGAR convention; the header does not say. The 2001 headers have no `ACCEPTANCE-DATETIME`, only `FILED AS OF DATE`. Page numbers below count `<PAGE>` markers in the EDGAR text, not printed pages. Weekday-derived dates are marked (computed).

| | Gabelli Equity 2001 | Bay View 2001 | Gabelli Utility 2002 | Harris & Harris 2002 | US Lime 2001 (near miss) |
|---|---|---|---|---|---|
| Record | [497 0000950123-01-000413](https://www.sec.gov/Archives/edgar/data/794685/000095012301000413/0000950123-01-000413.txt) | [424B5 0000898430-01-500136](https://www.sec.gov/Archives/edgar/data/840387/000089843001500136/0000898430-01-500136.txt) | [497 0000950172-02-001176](https://www.sec.gov/Archives/edgar/data/1080720/000095017202001176/0000950172-02-001176.txt) | [497 0001133884-02-000736](https://www.sec.gov/Archives/edgar/data/893739/000113388402000736/0001133884-02-000736.txt) | [424B3 0000950134-01-000022](https://www.sec.gov/Archives/edgar/data/82020/000095013401000022/0000950134-01-000022.txt) |
| Filed / accepted | 01-18, no time | 04-16, no time | 06-03 09:22:37 | 07-08 14:01:10 | 01-03, no time (prospectus dated 2000-12-27) |
| Earlier public | Announced 2000-08-31 ("THE SUBSCRIPTION PRICE", p13) | Base prospectus dated 04-12 (cover) | Announced 2002-01-10 ("THE SUBSCRIPTION PRICE") | Not traced | Not traced |
| Record date | 01-10 (cover) | 04-23 (cover) | 05-22 (cover) | 06-28 (cover) | 2000-12-26 (p2) |
| First retail order | 01-05 (computed: "three Business Days prior to the Record Date", "SALE OF RIGHTS", p4). Clock time not stated | **Not stated** | 05-17 (computed, same wording) | "anticipate ... will begin trading on July 1, 2002" (cover summary, p2) | None: "may not be sold or transferred" (p2) |
| Last market sale | 02-06 close ("SALE OF RIGHTS", p4) | 05-11 close ("PROSPECTUS SUPPLEMENT SUMMARY", p8) | 06-18 close | 07-25 close (computed: day before expiry) | n/a |
| Last agent-sale instruction | 02-06 ("SALES BY SUBSCRIPTION AGENT", p13) | 05-09 **11:00 a.m.** (p9; "RIGHTS OFFERING", p31) | 06-18 (same heading) | 07-23 **5:00 p.m.**, three business days early ("SALE OF RIGHTS", p5) | n/a |
| Last exercise | 02-07 5:00 p.m.; extendable to 02-21 ("TERMS OF THE OFFER", p10) | 05-14 5:00 p.m.; not past 06-29 (p3) | 06-19 5:00 p.m.; to 06-28 | 07-26 5:00 p.m.; extendable | 02-05 5:00 p.m. (p6) |
| Shares / confirmation | Guarantee payment 02-12, confirmation 02-21 (date table, p5) | "As soon as practicable" after expiry ("Delivery of Share Certificates", p32) | 06-24, 06-28 (date table) | 07-31, 08-05 (date table, p7) | n/a |

**Title and cash.** When-issued until subscription certificates are mailed, then regular way (both Gabelli filings, "SALE OF RIGHTS"). Bay View: transferable "through the facilities of" DTC (p32). Regular-way settlement was three business days until 2017-09-05 (release titles only). The when-issued settlement date is not in the prospectuses, so the title date for an early buyer is **unknown**. Sale proceeds in a cash account can buy something else at once, but selling that purchase before the first sale settles is freeriding ([Investor.gov bulletin](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/updated-9), current text, WebFetch summary). Exercise commits cash by expiry; shares are resaleable only on delivery. Broker deadlines in 2001-2002 are unknown and were probably earlier than the agent's.

Both 2002 final prospectuses were accepted after trading was due to start.

## C. L1: original records

| Record | Source opened | Content |
|---|---|---|
| Mini contract specs | [CBOE RG13-037](https://cdn.cboe.com/resources/regulation/circulars/regulatory/RG13-037.pdf) (2013-03-05), [RG13-036](https://cdn.cboe.com/resources/regulation/circulars/regulatory/RG13-036.pdf) (03-04), [BOX IC-2013-008](https://boxexchange.com/assets/IC-2013-008-Mini-Options.pdf) (03-14) | Start 2013-03-18; SPY7, AAPL7, GLD7, GOOG7, AMZN7; 10 shares |
| Same expiries as other series | [BATS release](https://cdn.cboe.com/resources/press_releases/BATS_Mini_Options_031213_FINAL.pdf) (2013-03-12) | "same expiration dates and strike prices as the Standard, Weekly and Quarterly Options Series" |
| Position rule | RG13-036 | Ten minis count as one standard contract |
| Weeklys | [SEC 34-51172](https://www.sec.gov/files/rules/sro/cboe/34-51172.pdf) (2005-02-09); [FR 2010-14965](https://www.govinfo.gov/content/pkg/FR-2010-06-21/pdf/2010-14965.pdf) | Short Term Option Series rules. Class-by-class listing circulars not collected |
| Exercise cut-off | [FINRA Notice 10-36](https://www.finra.org/sites/default/files/NoticeDocument/p121980.pdf) (Aug 2010) | Holder decides by 5:30 p.m. ET on the last business day; from 2010-09-07 firms file contrary advice by 7:30 p.m. |
| Automatic exercise | [Phlx memo 1107-08](https://www.nasdaqtrader.com/content/phlxmemos/2008/Jun/1107-08.pdf) (2008-06-09) | Exercise-by-exception threshold $0.01 from 2008-06-21. Earlier value not verified |
| Expiry day | [SEC 34-69480](https://www.sec.gov/files/rules/sro/occ/2013/34-69480.pdf) (2013) | Standard contracts expired Saturday after third Friday until 2015-02 |
| Mini delisting | [MIAX alert](https://miaxglobal.com/alert/2014/12/18/miax-delisting-alert-mini-options-amzn7-gld7-golg8-and-spy7) (2014-12-18) | AMZN7, GLD7, GOLG8, SPY7 off MIAX before 12-19. Other venues' notices not found |
| OCC memos | Not opened (theocc.com returned 403) | Unknown |

### Broker liquidation policy vintage

| Document | Date | Usable as pre-2019 vintage? |
|---|---|---|
| TD Ameritrade Margin Handbook as quoted in FINRA arbitration 11-02896 ([Forbes](https://www.forbes.com/sites/billsinger/2012/03/01/td-ameritrade-sued-by-customer-over-failure-to-exercise-in-the-money-options/), WebFetch summary) | Article 2012-03-01; award 2012-02-24 | Yes, secondary. "It is the responsibility of the investor to have sufficient buying power in the account"; firm may close out risky positions. Award PDF not opened |
| [IBKR article 1767](https://ibkb.interactivebrokers.com/article/1767) | No date shown | No |
| [Fidelity options agreement](https://www.fidelity.com/bin-public/060_www_fidelity_com/documents/option-agreement.pdf) | Revision 04/24 | No (after seal; rules only) |
| Robinhood, E*TRADE pages (scout) | Current | No |

First public date of expiry liquidation as a practice is **not established**. EDGAR text search of broker 10-K/S-1 phrasing found nothing relevant.

### Traces (no prices, no strikes)

| | Event 1 | Event 2 | Near miss |
|---|---|---|---|
| Instrument | SPY7 mini options class | SPY7 | Cash-settled SPX weekly option |
| Expiry | Fri 2013-03-22 (weekly) | Thu 2013-03-28 (week of Good Friday) | Fri 2013-03-22 |
| Record | RG13-037 (class, start date) + BATS release (weekly expiries) | Same | 34-51172 (series rules) |
| Signal public | Terms from 2013-03-05; broker policy from 2012 | Same | Same |
| Last action | Close of last trading day; exercise by 5:30 p.m. ET or broker's earlier time | Same | n/a |
| Cash | Put-plus-stock costs about 10 x the price of the underlying; exercise delivers 10 shares for 10 x strike | Same | Premium only |
| Why | Cash account can buy stock and put | Same | Fails test (c): holder faces no exercise cash decision (cash settlement not separately verified) |

Limits on these traces:
- **No series list was opened**, so the existence of a particular SPY7 weekly series on these dates rests on a pre-launch statement.
- **Test (e) is conditional**: a 10-share contract fits $3,500 only if the strike is at most $350. Not checked, because strikes reveal price levels.
- They are **not strictly the earliest eligible events**. Standard or weekly expiries after the 2012 policy record (for example 2012-03-02 and 03-09) come first, but I opened no instrument-specific record showing one within $3,500.
- **Untraceable:** seller identity; whether a sale was forced; the seller's cash or buying power; whether any liquidation order was sent.

## D. Outcome data

### Fields and coverage (documentation only)

| Source | Fields | Coverage | Customer type / account size |
|---|---|---|---|
| Cboe DataShop [EOD summary](https://datashop.cboe.com/option-quotes), [quote intervals](https://datashop.cboe.com/option-quote-intervals), [trades](https://datashop.cboe.com/option-trades) | NBBO bid/ask and size; trade price, size, exchange, condition | Each page: **January 2012** to present (the scout said 2010) | None |
| [Cboe Open-Close](https://datashop.cboe.com/open-close-cboe-c2-exchange) | Origin (customer, professional customer, broker-dealer, market maker), buy/sell, open/close; customer size buckets under 100, 100-199, over 199 contracts | Cboe venues only. C1 end-of-day 2005-01-03; C1 10-minute 2011; BZX/C2/EDGX end-of-day 2018; other intraday is 2019-03-01 or later | Customer type yes; **account size no**. Order-size buckets do not measure cash |
| OPRA | Live consolidated options feed; historical comes through vendors | No OPRA historical product found | None |
| [NYSE Daily TAQ](https://www.nyse.com/publicdocs/nyse/data/Daily_TAQ_Fact_Sheet.pdf) (for rights) | All consolidated trades and quotes, NBBO, timestamps | 1993 to present | None |
| OCC volume and exercise reports | Not opened | Unknown | Unknown |

No source records **unfilled orders, declined exercise instructions or broker liquidations**. Entry and exit would have to be inferred from quotes and size, which does not show that an order would have filled.

### Source and rights table
A = allowed, F = forbidden, C = conditional, U = unknown (not addressed or not opened).

| Source and terms opened | Effective date | Retrieve | Automate | AI process | Retain | Derive | Share | Quote |
|---|---|---|---|---|---|---|---|---|
| [SEC EDGAR access page](https://www.sec.gov/os/accessing-edgar-data) (WebFetch) and [privacy page](https://www.sec.gov/privacy) | Reviewed 2026-11-20 | A | C: declared user agent, up to 10/s, no unclassified bots | U | U (no limit stated) | U (no limit stated) | U (no limit stated) | "Anyone can access and download this information for free" |
| [DataShop Historical Market Data Subscriber Agreement](https://datashop.cboe.com/documents/Historical_Market_Data_Subscriber_Agreement.pdf) | v.20220527 | C: purchase | A (SFTP delivery per product page) | U; see note | U (no limit found) | C: internal; not an index or product; not reverse-engineerable | F for data | "solely for ... own personal or internal business purposes"; "prohibited from selling, distributing, transferring, or otherwise disseminating Data" |
| Cboe Open-Close product page | Current | C | A | U | U | C | F raw; derived only with fee and approval | "licensed for internal use only" |
| [Cboe website terms](https://www.cboe.com/terms) (free pages) | 2022-11-16 | C: one personal copy | U | U | F beyond that copy | F | F | "may not otherwise copy, reproduce, alter, store ... in an electronic retrieval system" |
| [Cboe Market Data Policies](https://cdn.cboe.com/resources/membership/Market_Data_Policies.pdf); [Global Data Agreement](https://cdn.cboe.com/resources/membership/Data_Agreement.pdf) | 2026-09-01; 2026-08-01 | C | C (non-display definition) | U (no AI clause found) | C (records duty) | C | F unless approved derived data | "may use the Historical Data internally" |
| [OPRA fee schedule filing](https://www.sec.gov/files/rules/sro/nms/2025/34-104267-ex1.pdf), [FAQ](https://opraplan.com/faqs) | OPRA-2025-02 | C via vendor | U | U | U | U | C: redistribution licensed | non-professionals: "personal non-business use" |
| [NYSE Market Data Policy Package](https://www.nyse.com/publicdocs/nyse/data/NYSE_Market_Data_Complete_Policy_Package.pdf) (real-time recipients; **not** the TAQ purchase licence) | PDF created 2019-02; effective date not found | U for TAQ | U | U | C: internal storage | U | F externally without licence | "may store and use at a later time ... for internal purposes" |
| [OCC website terms](https://www.theocc.com/specialpages/legal/terms-and-conditions), data subscriber terms | n/a | U | U | U | U | U | U | Not opened: HTTP 403, not retried another way |
| [Yahoo terms](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html) | Last updated 2026-12-11 | C: manual use | F without permission | U | U | U | U | "using any automated means ... for any purpose without our express, prior permission" |
| Stooq terms | n/a | U | U | U | U | U | U | Connection reset; not opened |

AI note: the DataShop agreement has no AI clause. Sending licensed data to a third-party model service could count as "transferring" it to another entity. That is my reading, not Cboe's statement; get written confirmation before any purchase is used that way.

## Unknowns that matter
- L2: recall; whether listed rights actually traded; cancellations; when-issued settlement dates; historical broker cut-offs; TAQ licence terms.
- L1: broker-policy first public date; series-level existence and $3,500 fit; OCC memos and terms; any measure of seller cash.

## Dated log (all 2026-12-21)

| Step | Action and outcome |
|---|---|
| 1 | Read PROTOCOL.md, directive.md sections 1 and 3, securities scout memo and its code |
| 2 | Drew the sample; fetched 20 full submissions; all non-date numbers masked before display or saving. Hand checks |
| 3 | Screens of all 148 (listing, transferability, offering type, dates); hand review of flags |
| 4 | Later-filing search for extensions and terminations; Form RW search |
| 5 | Recall routes on 2007 and 2017 |
| 6 | Re-read five trace filings |
| 7 | L1 records, broker vintage, data terms. No data sample opened |

- **Access failures:** theocc.com 403 (two pages); stooq.com connection reset; nyse.com/terms-of-use and datashop terms-and-conditions 404. web.archive.org not used.
- **Exposure:** none of prices or outcomes. Seen but unused: a hypothetical strike and quote in the Cboe mini FAQ example; a court summary and a 2021 article that mention matters from 2020, with no figures; reasons given in two extension notices.
- **EDGAR:** `SEC_UA` used for sec.gov only, under 4 requests a second, never printed or saved (checked by search of the folder).
- **Files:** `code/auditor_*.py`, `data/auditor_*`. Rerun counts: `python3 -I code/auditor_count.py` (seed 20261221). The exclusions and date fixes in that script are hand-reviewed constants.
