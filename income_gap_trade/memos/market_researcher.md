# Market researcher memo: comp-sales events × SCE debt-stress gap

Exploratory research only, not trading advice. Historical work uses only pre-2024 sources; no prices or returns were looked up. Every number below comes from a cited page or from arithmetic on cited numbers. Where nothing was verified, the entry says **unknown**.

## 1. Event families

| Family | Example issuer | Cadence | Comp sales | Traffic / ticket in release | Status 2013–2023 | Label |
|---|---|---|---|---|---|---|
| (a) Monthly sales release | Costco | Monthly, wire release after the close | Yes: Total, U.S., Canada, Other Intl, E-commerce; reported and ex-gas/FX | **No** (none in Dec 4 2019 release) | Monthly throughout 2019; a later stop date was not checked | verified (1 release) |
| (a) Monthly sales release | Buckle | Monthly | Yes: comparable store net sales % (month and YTD) | **No** (none in Sep-2023 release) | Still monthly in Oct 2023. A Jan 4 2024 Buckle release URL (Dec-2023 sales) appears in search results but was not opened, so it is not proof that monthly releases continued | verified (1 release) |
| (a) Monthly sales release | Cato | Monthly in 2019, 07:00 ET wire | Yes: same-store sales % | **No** | Monthly in Jul 2019. By Aug 2023 the 8-K is a quarterly "2Q results" release; when monthly releases stopped is **unknown** | verified (2 docs) |
| (b) Quarterly earnings with traffic/ticket | Walmart U.S. and Sam's Club | Quarterly, 8-K Item 2.02 before the open | Yes: "Comp sales (ex. fuel)" | **Yes**: "Transactions" and "Ticket" rows in the Segment results tables. A footnote says "traffic" was renamed "transactions" | Q1 FY20 verified only | verified (1 event) |
| (b) Other large retailers, restaurants, dollar stores | Target, Home Depot, Lowe's, Chipotle, dollar stores | Quarterly | Expected | **unknown**: not checked in this round | n/a | unknown |

Main finding: none of the monthly reporters I checked put traffic or ticket in the release. The traffic/ticket requirement therefore pushes the design to family (b), quarterly earnings, where the field set has to be verified issuer by issuer and quarter by quarter.

## 2. Dated examples

| # | Event | Public timestamp | Where fields appear | URL |
|---|---|---|---|---|
| E1 | Costco Nov 2019 and Q1 FY20 sales | GlobeNewswire 2019-12-04 16:15 ET (metadata 21:15Z), after the close | Body tables (4-wk / 12-wk / 13-wk comps) | https://www.globenewswire.com/de/news-release/2019/12/04/1956483/0/en/Costco-Wholesale-Corporation-Reports-November-and-First-Quarter-Fiscal-Year-2020-Sales-Results.html |
| E2 | Costco Q1 FY20 operating results (8-K EX-99.1) | Exhibit dated 2019-12-12; call at 2:00 p.m. PT; acceptance time not fetched | Comp sales repeated, no traffic/ticket. Shows that the 8-K repeats a comp number already public on Dec 4 | https://www.sec.gov/Archives/edgar/data/909832/000119312519312824/d826784dex991.htm |
| E3 | Buckle Sep 2023 net sales | Date 2023-10-05 taken from the URL; wire time not shown on the page | Comparable store net sales, 5-week period and YTD | https://www.businesswire.com/news/home/20231005096700/en |
| E4 | Cato Jun 2019 same-store sales | PR Newswire 2019-07-11 07:00 ET | Same-store sales %, 5 weeks ended Jul 6 2019 | https://www.prnewswire.com/news-releases/cato-reports-june-same-store-sales-up-8-300883096.html |
| E5 | Cato 2Q 2023 results (8-K EX-99) | Dated 2023-08-17; no time stated | Quarterly same-store sales, no traffic/ticket | https://www.sec.gov/Archives/edgar/data/18255/000156276223000342/exhibit99.htm |
| E6 | Walmart Q1 FY20 (8-K) | EDGAR Accepted **2019-05-16 07:00:41**; Items 2.02, 9.01; EX-99.1 press release, EX-99.2 presentation | Segment results tables: Comp sales (ex. fuel), Transactions, Ticket, eCommerce | https://www.sec.gov/Archives/edgar/data/104169/000010416919000021/0000104169-19-000021-index.htm |
| E6b | Walmart corporate web copy of E6 | Page metadata 2019-05-16T23:05:51, no time zone | Website copy only | https://corporate.walmart.com/news/2019/05/16/walmart-releases-q1-fy20-earnings |

## 3. Timestamp and deduplication rules

**What EDGAR offers.** The API documentation lists the submissions JSON (`data.sec.gov/submissions/CIK##########.json`), companyfacts, companyconcept, and frames endpoints, plus nightly bulk ZIPs republished at about 3:00 a.m. ET. The submissions data is a "compact columnar data array" with extra files for older history. The docs page itself does not name the field list: it does not mention acceptanceDateTime, items, or primaryDocument. The filing index page (E6) does show "Accepted" to the second, the Items, and the exhibit types. EDGAR accepts filings 6:00 a.m.–10:00 p.m. ET, and some filings submitted after 5:30 p.m. "will be disseminated the next business day."

**Rules proposed:**
1. **t_public = earliest verifiable public timestamp.** Use the wire timestamp (GlobeNewswire, Business Wire, PR Newswire) when the wire page shows it. Otherwise use the EDGAR acceptance time. Store both, plus the 8-K filing date, so the two can be compared.
2. **Never use website timestamps.** E6b shows 23:05 for a release that EDGAR accepted at 07:00:41.
3. **When the acceptance time is after 17:30 ET**, treat the filing-date field as potentially next-day. Use the acceptance time, or the wire time if that is earlier.
4. **Dedup key = (issuer CIK, fiscal period, metric period).** The wire release, website copy, 8-K EX-99.1 and any 8-K/A all collapse into one event with t_public = min(verified timestamps).
   - 8-K/A amendments never create a new event. Flag them as a revision.
   - A later document that restates an already-public comp, such as E2 repeating E1, is not a new event.
   - Costco's monthly releases sit inside quarterly periods, so the quarter-end comp is first public in the monthly release, not the 8-K.
5. **Item filter:** 8-K Item 2.02 with EX-99.1. Some monthly releases may not be filed on 8-K at all; this is **unknown** for Costco, Buckle and Cato monthly releases. Those need wire timestamps.

## 4. Universe rule and counts

**Rule.** Build the universe from EDGAR metadata as of each date, never from today's survivors:
- Take CIKs whose SIC code falls in retail ranges (5200–5999, which covers eating places 5812) or that file 8-K Item 2.02 with comp language.
- Use the submissions JSON, including the older-history files, and the nightly bulk ZIP. This keeps deregistered and delisted filers, because EDGAR keeps their filing histories.
- An issuer enters on its first qualifying comp-sales disclosure and leaves after its last filing.
- Caveat: the SIC code is current metadata. A firm reclassified later could be missed. Cross-check with full-text search on comp phrases.

**Counts:**

| Quantity | Value | Label |
|---|---|---|
| Issuers verified to disclose comp **with traffic/ticket in the release**, 2014–2023 | ≥1 (Walmart, incl. Sam's Club segment; 1 quarter checked) | verified (lower bound only) |
| Issuers verified to disclose comp **without** traffic/ticket | 3 (Costco, Buckle, Cato) | verified |
| Total US consumer-facing issuers with comp plus traffic or ticket, 2014–2023 | not established | **unknown**: needs the EDGAR enumeration above |
| Upper bound | not established; no SIC-range filer count was retrieved | **unknown** |
| Events per year, family (b) | 4 per issuer per year is structural for quarterly reporters; issuer count unknown | upper bound per issuer = 4; total **unknown** |
| Events per year, Costco monthly | about 12 per year in 2019 (structure) | verified for 2019 only |

## 5. Entry and exit proposal

**Entry.** Enter at the regular-session **open of the second trading day after t_public.**
- News at 07:00 ET on day D gives entry at the open of D+1.
- News after the close on D gives entry at the open of D+2.

This leaves at least one full regular session as the processing delay, which excludes the first announcement jump. The SCE reading used is **frozen at the last SCE release strictly before t_public**.

The event is **excluded** if:
- a new SCE release falls between t_public and the order time, or
- t_public cannot be verified to the minute.

**Exit.** Exit at the close of the 20th trading day after entry. This one fixed horizon is chosen before any data is seen and is not tuned.

**Failing example (dated).** Costco's Nov-2019 sales went out on GlobeNewswire on **Wed 2019-12-04 at 16:15 ET**, after the close. The NY Fed released the November-2019 SCE on **Mon 2019-12-09**; the release time of day is not stated on the page. Under the proposed rule, entry would be the open of Fri 2019-12-06, so that case passes. Under the commonly suggested variant "enter at the close three trading days later" (Mon 2019-12-09 close), the SCE reading changed between news and order. That case **fails** the timing test. Sources: E1 above and https://www.newyorkfed.org/newsevents/news/research/2019/20191209.

The SCE release time of day is **unknown** from that page. Until it is verified, any SCE release on the entry day itself should be treated as a conflict.

## 6. Costs and execution ($3,500 cash account)

| Item | Finding | Source / label |
|---|---|---|
| Commission | Schwab announced on 2019-10-01: "Beginning October 7, 2019 … reduce U.S. stock, ETF and options online trade commissions from $4.95 to zero" | verified: https://pressroom.aboutschwab.com/news-details/2019/In-Conjunction-With-Chuck-Schwabs-New-Book-Invested-Schwab-Removes-the-Final-Pricing-Barrier-to-Investing-Online-by-Eliminating-U-S--Stock-ETF-and-Options-Commissions/default.aspx. Peer brokers followed per Kiplinger's headline; their exact dates were not verified |
| Spreads | SEC DERA/T&M study (Collver, Sep 2014, 2013 sample, stocks under $5B). Median relative quoted spread for the $2–5B bin: 0.066%–0.237% across price bins. For the smallest (<$100M): 1.749%–2.641%. No large-cap (>$5B) figure is in this paper | verified: https://www.sec.gov/marketstructure/research/small_cap_liquidity.pdf. Large-cap spreads: **unknown** |
| Fractional shares | Not checked in this round | **unknown** |
| Settlement | T+2 until T+1 compliance on 2024-05-28 (SEC 2023-29 and investor.gov bulletin titles) | verified at the search-result level: https://www.sec.gov/news/press-release/2023-29 |
| Free-riding (cash account) | Reg T: selling a security bought with unsettled funds before paying for it can trigger a 90-day cash-up-front restriction | **not verified this round** (background knowledge) |
| SEC Section 31 fee | Applies to sales; the rate is reset by the SEC periodically | **rate unknown**, not looked up |
| Odd lots | Not checked | **unknown** |

**What 1.5× expected costs would look like** (commission = $0; one round trip crosses one full quoted spread; full $3,500 notional):

| Bin (SEC 2014 study) | Quoted spread | Round-trip cost | 1.5× (% / $) |
|---|---|---|---|
| $2–5B, low end | 0.066% | $2.31 | 0.099% / $3.46 |
| $2–5B, high end | 0.237% | $8.29 | 0.3555% / $12.44 |
| <$100M, low end | 1.749% | $61.22 | 2.6235% / $91.82 |
| <$100M, high end | 2.641% | $92.44 | 3.9615% / $138.65 |

Section 31 fees are excluded because the rate is unknown. The large retailers in family (b) are above $5B, so their costs are probably below the first row, but no source for that was checked.

## 7. Concentration

- **SCE readings.** About 12 per year. Each reading conditions every firm event until the next release, so the effective sample of independent signal values is about 12 per year, about 120 over 2014–2023, regardless of how many firm events there are. This is derived from monthly cadence; the release-date list was not pulled.
- **Clustering.** Quarterly retail reporters with Jan/Apr/Jul/Oct fiscal quarter-ends (Walmart's Q1 ended Apr 30 and was released May 16) bunch releases into Feb/Mar, May, Aug and Nov. Many events in one month will share one SCE reading, and their errors are likely correlated.
- **Exact clustering counts are unknown.** They need the EDGAR Item 2.02 enumeration.
- **Recommendation:** inference should cluster at the SCE-release level.

## 8. Route log (accessed 2026-12-21; some cached copies were retrieved 2026-04 to 2026-12)

| # | URL | Result |
|---|---|---|
| 1 | https://www.sec.gov/edgar/sec-api-documentation | OK: endpoints, bulk ZIPs, no CORS; no field list or rate limit |
| 2 | WebSearch "SEC accessing EDGAR data fair access…" | OK |
| 3 | https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data | OK: 10 req/s, declare User-Agent, hours |
| 4 | WebSearch Costco Nov 2019 | OK |
| 5 | GlobeNewswire Costco 2019-12-04 | OK: 16:15 ET |
| 6 | SEC Costco EX-99.1 2019-12-12 | OK |
| 7 | WebSearch Buckle monthly | OK |
| 8 | markets.financialcontent.com Buckle Jun 2021 | Failed: page held no release |
| 9 | WebSearch Buckle 2023 | OK |
| 10 | businesswire.com Buckle 20231005 | OK, no time shown |
| 11 | WebSearch Cato monthly | OK |
| 12 | SEC Cato EX-99 2023-08-17 | OK |
| 13 | PR Newswire Cato 2019-07-11 | OK: 07:00 ET |
| 14 | WebSearch Walmart traffic/ticket | OK |
| 15 | SEC Walmart EX-99.1 Q1 FY20 | OK |
| 16 | sec.gov/cgi-bin/browse-edgar (Walmart 8-K list) | Failed: robots_disallowed |
| 17 | SEC Walmart filing index 0000104169-19-000021 | OK: Accepted 07:00:41 |
| 18 | corporate.walmart.com news 2019-05-16 | OK: misleading metadata time |
| 19 | WebSearch NY Fed SCE Dec 2019 | OK |
| 20 | newyorkfed.org …/2019/20191209 | OK: date, no time |
| 21 | WebSearch Schwab zero commission | OK |
| 22 | pressroom.aboutschwab.com 2019 release | OK |
| 23 | WebSearch T+1 / free-riding | OK (titles only) |
| 24 | WebSearch spreads by cap | OK |
| 25 | SEC small_cap_liquidity.pdf | OK (first 100k chars read) |

No EDGAR API endpoint was called programmatically, so no User-Agent declaration was needed. No personal details were sent.

## 9. Rights and terms

| Source | Automation | AI processing | Storage | Reuse |
|---|---|---|---|---|
| SEC EDGAR | "Current max request rate: 10 requests/second"; "Please declare your user agent"; "does not allow botnets or automated tools to crawl the site"; browse-edgar is robots-disallowed | not stated | not stated | "Anyone can access and download this information for free"; no license stated |
| NY Fed press releases | not stated (terms page not checked) | not stated | not stated | not stated |
| GlobeNewswire / Business Wire / PR Newswire | not stated (terms not checked) | not stated | not stated | not stated |
| Issuer IR sites (Walmart, Cato gcs-web, Costco q4cdn) | not stated | not stated | not stated | not stated |

Rights risk: the wire services' terms were not read. Before any bulk collection of wire timestamps, a terms check is required. EDGAR acceptance times are the safer default source.

## 10. Lookups used

25 (15 WebFetch, 10 WebSearch, counting 2 failed fetches). This is over the ~20 budget by 5.
