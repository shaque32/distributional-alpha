# Market-data gap (SPEC section 6)

Author: data_licensing agent, Wave 1, 2026-12-15. Draft for Gate 1. Evidence for every licence statement is in
`data/catalog_drafts/<series_id>.yaml` and `research/data_licensing/SOURCES.md`.

## How to read this file

- **free-and-licensed**: no payment, no login, and the source's own terms page was read and allows research use.
- **free-but-restricted**: no payment, but the terms limit use (non-commercial, no storage, no redistribution,
  third-party copyright), need a registered key, or could not be found. In this build these are excluded unless the
  human clears them.
- **paid**: sold under licence. The lab may not buy anything, so these are excluded. Any price is UNVERIFIED.
- All terms were read through WebFetch, which summarises pages, caps quotes near 125 characters and often serves a
  stored copy. Quotes are fragments and must be checked against raw page text by code before any entry is merged.
- "Not verified" means this agent did not fetch a source page for the point. It does not mean the answer is no.

## Headline findings

1. **H1's primary target is paid.** Historical fed funds and SOFR futures settlements are sold through CME DataMine,
   which needs a login and licence agreements. No free or educational route was found on the pages read. Under SPEC
   section 6, H1 as written stops until a purchase is approved. In this build it can run only on a labelled proxy.
2. **No free single-name equity price source with usable terms was found.** Stooq was the only one examined and its
   terms are unclear. H2 and H3 as written (single companies) have no licensed price input. The Kenneth French
   library gives daily factor and industry-portfolio returns that may be used but not redistributed.
3. **No free history of consumer-sector high-yield spreads was found.** The aggregate ICE BofA high-yield spread on
   FRED is third-party copyrighted, and the series notes (as paraphrased by the reader) say FRED carries only three
   years of it since April 2026. The spread half of H2 has no free input.
4. **The predictor side is also constrained.** FRED and ALFRED need a registered key, and the FRED legal page lists
   storing, caching or archiving content, and use in developing or training software including large language
   models, among prohibited acts. The Philadelphia Fed real-time data and SPF have no terms page that this agent
   could find. BEA's licence statement was not found and its API needs registration. Until the human clears one of
   them, the lab has no approved native-vintage source, and every predictor must enter in snapshot or reconstructed
   mode with the lag rule in SPEC section 6.
5. **Cleared for proposal at Gate 1 (status candidate):** Federal Reserve Board H.15, G.19, SEP and DFA (public
   domain unless otherwise indicated), New York Fed reference rates, ACM term premium and Household Debt and Credit
   Report (New York Fed terms of use, with notices), BLS (public domain, unregistered access), SEC EDGAR (free, fair
   access limit; licence fields still to fill), Kenneth French library (use yes, redistribution no).

## H1 (rates): market-implied series needed

| # | Series | Role | Class | Source and status | Best free proxy |
|---|---|---|---|---|---|
| 1 | Fed funds futures daily settlements, all contract months, 2009 onward | Target (excess return) and baseline (implied path) | paid | CME DataMine; login and licence agreements required. Price UNVERIFIED: CME's FAQ quotes subscriptions from $105 per month up to $2,100 per month depending on dataset; the dataset and months of history needed were not determined. Draft: CME_FF_SOFR_FUT, blocked | Holding-period excess returns of Treasury bills and short notes built from H.15 yields (row 6). Labelled proxy |
| 2 | SOFR futures daily settlements (one-month and three-month), 2018 onward | Target and baseline beyond the front | paid | Same as row 1 | Same as row 1 |
| 3 | OIS curve history | Alternative target and baseline | paid | Over-the-counter quotes; no free official source identified. Vendor and cost not researched (UNVERIFIED) | Same as row 1 |
| 4 | Eurodollar futures and LIBOR-OIS spread, before 2018 | Only if the path beyond the front is extended back | paid | CME for futures (as row 1); LIBOR licensing not researched (UNVERIFIED) | None proposed; SPEC section 6 forbids splicing without removing the spread |
| 5 | EFFR and SOFR daily fixings | Realised leg of the target; financing rate | free-and-licensed | New York Fed terms of use; reference-rate notice required when shown or distributed. Draft: NYFED_SOFR_EFFR, candidate | Not needed |
| 6 | Treasury bill and constant-maturity yields (H.15) | Proxy target; slope baseline | free-and-licensed | Federal Reserve Board, public domain unless otherwise indicated. Release timing not verified. Draft: FRB_H15, candidate | Not needed |
| 7 | Zero-coupon or forward-rate curve for a Cochrane-Piazzesi type factor | Baseline | not verified | A fitted curve published on the Board's website would fall under the Board disclaimer; the page was not fetched, so no draft entry exists | Coarse forward spreads from H.15 constant-maturity yields |
| 8 | FOMC SEP median path | Baseline (SEP against market path); survey-error target | free-and-licensed | Federal Reserve Board. Draft: FRB_SEP, candidate | Not needed |
| 9 | Survey of Professional Forecasters | Baseline; survey-error target | free-but-restricted | No Philadelphia Fed terms page found; site footer reads "All rights reserved". Draft: PHIL_SPF, blocked | SEP (row 8), which is the committee's view, not the market's |
| 10 | Blue Chip forecasts | Baseline; survey-error target | paid | Subscription product. Publisher terms and cost not researched (UNVERIFIED) | SEP; SPF if cleared |
| 11 | Term premium estimates | Baseline; channel (v) | ACM: free-and-licensed. Kim-Wright through FRED: free-but-restricted | ACM under New York Fed terms (draft NYFED_ACM_TP, candidate); revision behaviour not documented on the page read. Kim-Wright through FRED is blocked by FRED terms and key (draft FRED_THREEFYTP10) | ACM |
| 12 | Credit spreads | Baseline | free-but-restricted, with too little history | ICE BofA through FRED: third-party copyright; three years of history per the series notes. Draft: FRED_ICE_BOFA_HY_OAS, blocked | None verified. See H2 row 4 |
| 13 | Breakeven inflation | Regime variable | free-and-licensed if computed | FRED breakeven series fall under FRED terms. Computing nominal minus inflation-indexed yields from H.15 avoids FRED | H.15 arithmetic |

What the proxy does and does not test. A Treasury holding-period excess return is a tradable return with carry and
roll-down, so it fits the SPEC section 2 definition of a target. It is not the fed funds or SOFR futures return:
constant-maturity yields are interpolated par yields, so returns built from them are approximations; bills carry a
safety and liquidity premium and react to debt-limit episodes; and the result speaks to Treasury pricing, not to the
futures-implied policy path. Without rows 1 to 3 there is also no market-implied path to put in the baseline, so
"incremental to the market-implied path" cannot be shown. This agent's view is that a result on the proxy should be
reported as a proxy result and not as evidence about futures mispricing; the claim level is for the director and
Gate 1 to set.

## H2 (credit): market-implied series needed

| # | Series | Role | Class | Source and status | Best free proxy |
|---|---|---|---|---|---|
| 1 | Daily total returns of listed consumer lenders and subprime-exposed companies, including delisted ones | Target | paid, or free-but-restricted | Research-grade history with delistings is a licensed database product (the French library names CRSP as its source); cost not researched (UNVERIFIED). Stooq: terms forbid redistribution without consent and are silent on permitted and automated use; coverage of delisted names not verified. Draft: STOOQ_DAILY_EQ, blocked | Daily industry-portfolio returns from the French library. Coarse: broad industry groups, not consumer lenders; group definitions were not read |
| 2 | Factor returns (market, size, value, profitability, investment, momentum) and the risk-free rate, daily | Factor baseline | free-but-restricted (use allowed, redistribution not) | Kenneth French Data Library. History is rebuilt monthly, so snapshot mode. Draft: KFRENCH_FF_DAILY, candidate | Not needed |
| 3 | High-yield consumer-sector spread indices | Target (spread changes) | paid | Index vendors such as ICE Data Indices; sector-level series were not found on any free source. Cost not researched (UNVERIFIED) | None verified. Ideas not yet checked against any source: a Federal Reserve excess-bond-premium series, a New York Fed corporate bond distress index, prices of listed high-yield funds (which need a price source) |
| 4 | Aggregate investment-grade and high-yield spreads | Spread baseline | free-but-restricted, with too little history | As H1 row 12 | None verified |
| 5 | Consensus earnings revisions | Baseline | paid | Analyst-estimate databases; vendor and cost not researched (UNVERIFIED) | None. Reported earnings from EDGAR give realised changes, not consensus revisions |
| 6 | Treasury bill rate | Excess-return calculation | free-and-licensed | H.15, or the risk-free column in the French files | Not needed |

Consequence. The equity half of H2 can run in this build only at industry-portfolio level, labelled as a proxy and
with weak construct validity, because no licensed single-name prices exist. The spread half has no free input and
stops. Consumer asset-backed spreads are research-only under SPEC section 8 and were not examined.

## H3 (equities, K-shape): market-implied series needed

| # | Series | Role | Class | Source and status | Best free proxy |
|---|---|---|---|---|---|
| 1 | Daily total returns of single companies with validated low-income and high-income revenue exposure | Target (factor-adjusted relative returns) | paid, or free-but-restricted | As H2 row 1 | French industry portfolios. Weak: an industry group is not an exposure-validated basket |
| 2 | Factor returns, daily | Factor baseline | free-but-restricted (no redistribution) | KFRENCH_FF_DAILY, candidate | Not needed |
| 3 | Consensus earnings estimates before each announcement | Target (relative earnings surprise) | paid | Analyst-estimate databases; vendor and cost not researched (UNVERIFIED) | Surprise against a seasonal random walk of reported figures taken from EDGAR. This measures surprise against a mechanical forecast, not against the market's expectation |
| 4 | Earnings announcement dates and times | Event timing | free; licence fields pending | SEC EDGAR filing acceptance records. Draft: SEC_EDGAR_10K, candidate with license and redistribution fields blank | Not needed |
| 5 | Reported revenue, earnings and segment data | Realised earnings; exposure validation | free; licence fields pending | SEC EDGAR, 10 requests per second, declared User-Agent. Segment coverage in structured data not verified | Not needed |
| 6 | Consumer Expenditure Survey spending shares | Exposure validation (second independent source) | free-and-licensed in principle | BLS material is public domain per the BLS copyright page; the survey's own pages, tables and lags were not fetched and no draft entry exists | Not needed |

Consequence. H3's earnings-surprise leg can be approximated from EDGAR alone, as a proxy. Its return leg has the same
single-name price gap as H2.

## Predictor-side blocks that stop or weaken H1 to H3

These are not market-implied series, but each hypothesis depends on them.

| Input | Hypotheses | Status | Why |
|---|---|---|---|
| Native vintages (ALFRED) | H1, H2, H3 | blocked | Registered key; FRED terms list storing and archiving content as prohibited and restrict AI-related use |
| Philadelphia Fed real-time data set | H1 baseline (macro factors) | blocked | No terms page found |
| BEA distribution of personal income; personal income and outlays | H1 | blocked | Licence statement not found; API needs registration. Frequency and lag of the distributional product not verified, and it may be too slow to be a flow predictor |
| New York Fed delinquency transitions | H1, H2 | candidate | Terms allow use with attribution. The report page shows transitions by loan type; no income or ZIP split was seen, so this is not a lower-income measure as it stands. Release lag not verified |
| Michigan sentiment by income tercile | H3 | blocked | Non-commercial, no-derivatives licence; separate licence for commercial predictors |
| Atlanta Fed wage growth by quartile | H1, H3 | blocked | Reproduction only if not for commercial gain; derivative works prohibited |
| CPI | Baseline | candidate | Public domain; unregistered API limits or text files |

## What the human could clear at no cost, in order of value

1. Read the full FRED legal page and decide whether the lab's storage and agent use fit, or ask the St. Louis Fed
   for written permission. This decides whether any native-vintage work is possible.
2. Find or request the Philadelphia Fed's reuse terms (real-time data set and SPF).
3. Confirm the BEA licence statement from a BEA policy page and say whether an existing BEA key may be used.
4. Fill the SEC licence fields from the SEC website policy page and choose the User-Agent contact value.
5. Read the full French library guidelines (the reader saw only part of the page).
6. Decide whether the lab's purpose fits the Michigan and Atlanta Fed non-commercial terms, or write to them.
7. Decide whether to confirm the New York Fed reading for the Equifax-based report.

Buying CME history or any equity or index database is outside this build.

## Not verified this wave (fetch budget of 25 used in full)

H.15, G.19, DFA, SEP and CPI release schedules and lags; the Board's fitted yield curve and term-premium pages; the
Treasury Department's own yield-curve data and terms; the New York Fed report spreadsheet contents; CME's data terms
of use and academic resources page; the Stooq bulk download page; the Consumer Expenditure Survey; any API-key
price service. Reference-rate publication times were returned only as a paraphrase and are recorded as such.

## Wave 2b follow-up

Author: data_licensing agent, Wave 2b, 2026-12-15. This section updates the tables above; where the two differ,
this section is the later reading. Earlier text is kept unchanged. Evidence is in the drafts named below and in the
"Wave 2b" part of `research/data_licensing/SOURCES.md`. Answers to the other agents' questions are in
`research/data_licensing/ANSWERS.md`. The same reader limits apply: quotes are fragments from a summarising reader
and must be checked against raw page text by code before any merge. 25 fetches were used.

### Terms settled in this pass

| Source | Finding from the source's own pages | Recommended status | Draft |
|---|---|---|---|
| BEA (personal income and outlays; distribution of personal income) | Two BEA help pages say website information is in the public domain and may be used or reproduced without specific permission; a citation is requested. Files are listed at plain URLs with no login or key mentioned. The API still needs registration and is not used | candidate, direct file download only | BEA_PCE, BEA_DIST_PI |
| Philadelphia Fed (SPF; Real-Time Data Set) | Terms exist inside the Privacy Notice page: content "may be used for informational, educational, and research purposes only"; excessive access prohibited; footer reserves all rights | candidate with conditions: research use only, never redistributed or committed, low request volume | PHIL_SPF, PHIL_RTDSM |
| Atlanta Fed Wage Growth Tracker | The data page has no terms of its own; the site terms allow reproduction only when not for commercial gain and prohibit derivative works except as provided | BLOCKED-PENDING-HUMAN (derivative-works clause; non-commercial condition undefined) | ATLFED_WGT_QUARTILE |
| Treasury Fiscal Data (Daily and Monthly Treasury Statement) | "The data is offered free, without restriction," and may be copied, adapted and redistributed for any purpose; no account or token; no rate-limit number published (HTTP 429 exists) | candidate | TREAS_FISCALDATA_DTS, TREAS_FISCALDATA_MTS |
| Federal Reserve Board nominal zero-coupon curve | Hosted on the Board's site with no separate terms; the Board's public-domain statement applies because nothing on the page indicates otherwise. CSV: https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv | candidate, snapshot mode | FRB_GSW_NOMINAL_CURVE |
| SEC EDGAR and Financial Statement Data Sets | Information on sec.gov "is considered public information and may be copied or further distributed"; limit of 10 requests per second in total; unclassified bots not allowed, so a declared User-Agent is needed | candidate | SEC_EDGAR_10K (licence fields filled), SEC_FSDS |
| Census Bureau | API terms allow search, display, analysis and retrieval; no re-identification; no public-domain sentence found on the two pages read | candidate, with that gap stated | CENSUS_DATA |
| OECD | Terms page and press release returned navigation only on four fetches; nothing readable | BLOCKED-PENDING-HUMAN (terms unread, not known to be restrictive) | OECD_DATA |
| ECB and ESCB statistics | Free reuse if the source is quoted and statistics are not modified; third-party data excluded | candidate for ESCB-owned series; ownership of each series still to check | ECB_STATS |
| BIS statistics | Conditions returned mostly as paraphrase (cite the BIS, do not mislead); ends "No other use is permissible." | BLOCKED-PENDING-HUMAN until checked against raw text; probably permissive | BIS_STATS |

### Changes to the tables above

- H1 row 7 (zero-coupon or forward-rate curve): now verified and proposed as candidate (FRB_GSW_NOMINAL_CURVE). It
  is a fitted model that the Board re-estimates and replaces at each update, with no archive of past files on the
  page, so it enters in snapshot mode; history can change and fitted yields are not quoted prices.
- H1 row 9 (Survey of Professional Forecasters): terms found; moves from blocked to candidate for research use only.
  The survey-error target named in SPEC section 2 becomes available if the director accepts the conditions.
- H3 rows 4 and 5 (SEC EDGAR): licence fields filled; no longer pending.
- Predictor-side table: the Philadelphia Fed real-time data set moves from blocked to candidate (research use only);
  it is the only native-vintage macro source open to the lab while ALFRED stays excluded, and it covers aggregate
  variables only. BEA moves from blocked to candidate on licence grounds, but BEA's distribution of personal income
  is annual, published with a lag of more than a year (the July 2026 release added 2024 as provisional) and revised
  in full at each release, so as read it cannot serve as a flow predictor at 6- and 12-month horizons (SPEC section
  2 treats such series as conditioning variables). One fragment on the BEA page mentions "timely estimates at the
  quintile level"; whether a regular higher-frequency product exists was not verified. The Atlanta Fed wage series
  stays blocked. Michigan stays blocked (not re-examined).
- New usable inputs: Treasury Fiscal Data cash and budget statements, for the fiscal_inflation cards.

### Still paid or missing (unchanged, not re-examined in this pass)

- Fed funds and SOFR futures settlement history: paid (CME). The rates cards run on the Treasury proxy: H.15 bill
  and constant-maturity yields plus the Board's fitted zero-coupon curve, both under the Board's public-domain
  statement. This is a proxy for the futures return and must be labelled as one.
- Single-name daily equity returns, including delisted and acquired companies: no free source with usable terms was
  found. Cards that need returns of individual consumer lenders are survivorship-limited at best and should stay at
  portfolio-level proxies (French library, local use only) or at accounting targets from SEC data.
- Exchange-traded fund price histories for a high-yield minus Treasury proxy: same gap, no licensed free price
  source.
- Consumer-sector high-yield spreads, aggregate spread history before the last three years, consensus earnings
  estimates and revisions: no free source found.

### Blocks that are about access, not licence

- This agent has no shell and tested no download. Wave 0 recorded bea.gov, federalreserve.gov and treasury.gov as
  blocked for code in this container. Whether api.fiscaldata.treasury.gov, apps.bea.gov and philadelphiafed.org are
  reachable by code is unknown. A cleared licence does not help until the builder confirms reachability.
- SEC asks for a User-Agent with a contact address. The human must choose that value; agents must not put the
  user's personal details in a header on their own.
- No BEA, Census or other API key may be created by an agent. Entries above are written for keyless file access.

### Not verified in this pass

Treasury Monthly Treasury Statement dataset page and both archives of dated PDF issues; Treasury's own yield-curve
CSV terms (home.treasury.gov); the Board's inflation-indexed curve page; first dates of H.15 series; Michigan table
dates and embargo; the New York Fed report's first issue and release dates (the background page lists report PDFs
back to 2014 Q1 only); FHFA, CFPB, Freddie Mac, Bank of England, IMF and Eurostat terms; BLS release archives; the
French library industry definitions; CME academic access.
