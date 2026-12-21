# Secondary market scout memo

Run date 2026-12-21. Read-only. No accounts, orders or messages. Protocol: logs/PROTOCOL.md. This memo was written without reading any other scout's memo, code or data.

## Bottom line

**No verified count of distinct, feasible retail bets.** No candidate in this scout's scope passes all of inclusion tests (a) to (f). I located no retail-side transaction.

- **Best candidate:** buying non-traded REIT shares from holders who cannot use a redemption program. The dated, public events are real. A buyer with $3,500 cannot take them on comparable terms.
- **Signal count (a search result, neither a bet count nor a proven ceiling):** my search found 161 original third-party tender filings (form SC TO-T) between 2001-01-01 and 2019-03-28, of which 140 fall in 2010 to 2018: about 15.6 filings a year, or 11.8 issuer-years a year. Even if every one were a retail-feasible independent bet, 1,000 bets would take about 64 to 85 years. The search can miss offers and does not cover auction lots. The filings are not independent (one sector, repeat issuers, affiliated bidders).
- **Household cash constraint:** no evidence found that it moves the price. Bidders assert that holders "may have a more immediate need" for cash. That is the buyer's sales language, not a measurement. On current evidence this is at most a general liquidity trade.
- **Best alternative:** secondary-market brokered CDs. It passes the money tests and fails the signal and seller tests.

## Candidate table

"Opened" sources unless marked (snippet). Inclusion letters refer to PROTOCOL.md.

| # | Candidate | Seller / constraint / information source | Instrument and exit | Who captures discount | First decisive blocker (source) | Status |
|---|---|---|---|---|---|---|
| 1 | Non-traded REIT shares: secondary auction, or alongside third-party tenders | Holder with no exchange market and a limited or closed redemption program. Offer expiry and program suspension are public on EDGAR. Seller's cash need not observed | Common shares, same class is comparable. Distributions, later listing or liquidation, undated | Registered bidders (Comrit, MacKenzie, CMG and others); auction buyers; auction platform fees | Shares transferred for value lose redemption eligibility (verified for one issuer), transferee must meet suitability and minimum lot ([ARC New York City REIT prospectus](https://www.sec.gov/Archives/edgar/data/1595527/000114420414027712/v377448_424b3.htm)) | **fails** (f, conditional on lot price; a, conditional on buyer finances; d weak) |
| 2 | Brokered CDs bought in the secondary market | Holder who needs cash before maturity; early withdrawal generally only on death or incompetence. No public event, no seller identity | FDIC-insured CD, $1,000 units. Cash at maturity | Dealer (mark-up on both sides); buyer gets the rest | No dated seller decision and no advance signal: (b), (c) ([Fidelity CD disclosure](https://www.fidelity.com/bin-public/060_www_fidelity_com/documents/fixed-income/cddisclosure.pdf)) | **fails** (b, c); passes a, d, e, f |
| 3 | Reg A collectible series trading windows (Rally) | Holders after a lock-up of at least 90 days; no cash deadline | Series interests; next window or sale of the asset at manager discretion | Platform/broker; other traders | As of 2019-02-25 windows were only intended, with no assurance they would occur; no seller deadline ([RSE 1-A amendment](https://www.sec.gov/Archives/edgar/data/1688804/000168880419000002/rse1apos.htm)) | **fails** (c, d; no history) |
| 4 | Reg CF securities | Holder locked for one year | Heterogeneous private securities | n/a | No resale for one year except to issuer, accredited investor, registered offering, family and similar ([17 CFR 227.501](https://www.law.cornell.edu/cfr/text/17/227.501)). Later venues have no pre-2019 history (unverified) | **fails** |
| 5 | Private-share platforms | Employees and early holders; need not observed | Private company shares; exit uncertain | Platform, accredited buyers | Standard direct minimum $100,000 (some fund products from $5,000), both above $3,500 ([Forge FAQ](https://forgeglobal.com/faqs/)). Related to the closed employee-share-plan theme | **fails** (e); any accreditation requirement unverified |
| 6 | Interval fund repurchase windows | Holder wanting cash between windows | Fund shares | No secondary buyer exists | Holders sell only to the fund in periodic offers; there is no side for a patient buyer to take ([investor.gov](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/investor-bulletin-interval-funds)) | **fails** (a) |
| 7 | Retail-run mini-tender (under 5%) | As row 1 | As row 1 | Bidder | Needs holder lists, offer documents, direct solicitation and capital: negotiation business, outside mandate. No SEC filing or withdrawal rights ([investor.gov](https://www.investor.gov/introduction-investing/investing-basics/glossary/mini-tender-offers)) | **fails** (mandate) |
| 8 | Event ticket resale | Holder before an event date; need not observed | Seat-specific ticket; resale or attendance | Resale platform fees; professional resellers | Units not comparable and cash exit means running a resale business. Seller is paid after the event, about 7 business days ([Ticketmaster help](https://help.ticketmaster.com/hc/en-us/articles/9612708273425-How-and-when-do-I-get-paid-for-tickets-I-sell)) | **fails** (mandate) |
| 9 | Discounted gift cards | Card holder; no deadline | Closed-loop balance. Exit is spending or resale | Exchange (spread, fees) | Exit is store value, not cash. Buyer guarantee lapses if resold elsewhere and terms bar commercial use without approval ([GCX terms](https://gcx.app/terms)). Balance can be drained by the seller or by prior fraud ([CardCash guarantee](https://www.cardcash.com/guarantee/)) | **fails** (d) |
| 10 | Expired domain auctions | Registrar sells a lapsed name; the registrant is not a cash-short seller | Unique names; exit is finding a buyer | Registrar/auction | No comparable units and no holder cash decision. Registrant may still renew while bids exist in part of the window ([GoDaddy timeline](https://www.godaddy.com/en/help/timeline-for-godaddy-auctions-expired-domains-42743), [ICANN ERRP](https://www.icann.org/en/contracted-parties/consensus-policies/expired-registration-recovery-policy/expired-registration-recovery-policy-21-02-2024-en)) | **fails** (c, mandate) |
| 11 | Storage-unit lien auctions | Tenant who did not pay rent: the clearest cash constraint in this list | Mixed contents, one lot; resale after clearing | Winning bidder, facility | Warehousing, clearing and resale; lots not comparable ([Public Storage](https://www.publicstorage.com/ca/en/blog/storage-tips/storage-auctions-explained-how-they-work-and-what-to-expect.html)) | **fails** (mandate) |
| 12 | Pawn forfeitures | Borrower who did not redeem: constraint present | Used goods | Pawnbroker | In Texas the forfeited pledge becomes the pawnshop's property, which then sells it at retail; the buyer never faces the borrower ([7 TAC 85.414](https://www.law.cornell.edu/regulations/texas/7-Tex-Admin-Code-SS-85-414)). Other states unverified | **fails** (c, mandate) |
| 13 | Police and government surplus auctions | Government agency; not cash-short | Used goods | Agency, auctioneer premium | No constrained seller (c); goods need resale ([PropertyRoom premium](https://help.propertyroom.com/support/solutions/articles/44001805140-buyer-s-premium); GSA and GovDeals terms pages did not render) | **fails** (c) |
| 14 | Resold hotel bookings, timeshares | Holder before a travel or fee date | Consumption right; timeshare adds future fees | Platform | Exit is use, not cash; timeshare adds funding calls (e). Roomer's current site is a creator booking product ([page](https://www.roomertravel.com/trust-and-safety)). Rules otherwise **unverified** | **fails** (d, e), lightly checked |
| 15 | Tokenised or matched-book savings products | Not identified | n/a | n/a | No venue with opened rules. A RealT source page returned 404. Consumer-loan note markets fall under the closed consumer-lender theme | **unresolved**, low priority |

No candidate needs a rejected theme to work. None of DR01 to DR27 is a transaction-level resale market, so rows 1 and 2 are new mechanisms. Rows 1 and 2 overlap the securities and credit scouts' ground; the director should merge duplicates.

## 1. Best candidate: non-traded REIT liquidity gap

### The transaction chain

| Link | What is documented |
|---|---|
| Asset | Common shares of a non-listed REIT |
| Seller | Holder of record with no exchange market. Unnamed; wealth and cash need unknown |
| Deadline | Expiry of a third-party offer (about 3 to 8 weeks in the offers opened); suspension or closure of the redemption program |
| Buyer | The registered bidder. Alternative route: a bidder in a share auction |
| Entry | Holder mails an assignment form to the bidder or its agent. Auction: seller sets a reserve, listing runs three business days ([Blue Vault, 2016-10-04](https://bluevaultpartners.com/nontraded-reit-share-online-auctions-update-on-july-2016-article/), secondary source) |
| Settlement | Bidder pays after transfer-agent confirmation. Auction buyer funds escrow until title transfers; typically two to four weeks (same source) |
| Cash source | Distributions; issuer liquidation or listing, both undated or amendable |

A current-structure example inside the window: [Comrit's 2018-01-29 offer for American Realty Capital New York City REIT](https://www.sec.gov/Archives/edgar/data/1595527/000110465918004598/a18-2195_1ex99da1.htm), expiry 2018-03-06, settlement facilitated by Central Trade & Transfer (CTT). The offer states that the issuer's redemption program had been narrowed in June 2017 to death or disability requests from original purchasers. Completion of the offer was not checked (outcome).

### Can a $3,500 account stand on the paid side?

1. **As the bidder:** no. It would be a solicitation business (row 7).
2. **As an auction buyer:** venues exist (American Partnership Board is cited as an auction service in a 2002 offer; CTT, auctioning since early 2011, acquired it). CTT's current bidding rules sit behind a login; its [public terms](https://www.cttauctions.com/Terms-Conditions) say nothing about buyer eligibility, fees or minimums. **Unverified:** whether CTT accepts an individual with no other qualification.
3. **Issuer-level limits** (verified for ARC New York City REIT, [2014 prospectus](https://www.sec.gov/Archives/edgar/data/1595527/000114420414027712/v377448_424b3.htm)):
   - transferee must meet suitability: in general $70,000 income and $70,000 net worth, or $250,000 net worth, with stricter state rules;
   - no transfer below the minimum purchase ($2,500, described as 100 shares);
   - once transferred for value, the shares and all later holders are excluded from the redemption program.
4. G REIT used a $45,000/$45,000 or $150,000 standard that its [2002 registration statement](https://www.sec.gov/Archives/edgar/data/1164246/000101706202000763/ds11a.txt) applies to subsequent transferees, with a 100-share minimum.

**Blocker, and how exact it is.** (i) Buying forfeits the only recurring dated exit, the redemption program, so (d) rests on undated or discretionary events. Issuers can run self-tenders that any holder may join (ARC New York City REIT filed SC TO-I offers in February and June 2018), but the buyer cannot count on one. (ii) Loss on an illiquid share can equal the whole price, so (f) requires the minimum 100-share lot to cost $250 or less, that is $2.50 a share or less; for the ARC issuer that is one tenth of the $25 primary offering basis. Whether any lot ever cleared that low is a price and was not looked at. (iii) Suitability depends on the user's income and net worth, which are unknown; a $3,500 account does not show it. Items (i) and (iii) are verified for named issuers only, not the whole market.

**$100 illustration.** With strategy exposure capped at $250, earning $100 a year needs a 40% net annual return on that exposure, on capital locked for an unknown number of years, before auction commission and transfer fee (both exist, amounts unverified). Break-even gross discount = 1.5 x (fees) / lot cost plus delay and loss allowances; with fees unknown they cannot be set to zero, so no break-even number is offered.

### Event traces

**Selection rule** (mechanism events; none passes retail inclusion): E1 registered third-party offer (SC TO-T) filed on EDGAR; E2 subject is a REIT whose shares are not listed or quoted on a public market; E3 no operating ordinary redemption facility on the offer date; E4 dated expiry. Earliest on each of the first two distinct dates, from EDGAR full-text search, which starts in 2001. E2's "or quoted" wording was settled after reading the first records; disclosed for that reason. The search may have missed earlier or intervening offers.

| Field | Event A | Event B | Near miss |
|---|---|---|---|
| Issuer (CIK) | CNL American Properties Fund (922981) | G REIT (1164246) | Capital Alliance Income Trust (1021422) |
| Bidder | Sutter Capital group | MacKenzie Patterson Fuller group | Sutter Capital |
| Record (accession) | [0001011723-02-000152](https://www.sec.gov/Archives/edgar/data/922981/000101172302000152/suttercnlamtottender.txt) | [0001011723-05-000207](https://www.sec.gov/Archives/edgar/data/1164246/000101172305000207/mpfigreittotexa1.txt) | [0001011723-01-500009](https://www.sec.gov/Archives/edgar/data/1021422/000101172301500009/caitender.txt) |
| Signal public (EDGAR date; time of day not retrieved) | 2002-09-23 | 2005-11-01 | 2001-04-09 |
| Last action (cover page) | 2002-11-15, 12:00 midnight Pacific, extendable | 2005-12-12, 12:00 midnight Pacific, extendable | 2001-05-04, 12:00 midnight Pacific, extendable |
| Constraint fact | Not publicly traded; redemption plan terminated during 1999 | No established market; repurchase program terminated 2004-04-30 | Fails E2 only: the offer cites recent trading |
| Stated cash source | Issuer intended to list by 2005-12-31 (conditional) | Liquidation discussed; timing may be indefinite | n/a |
| First retail order | Not established. An auction service is cited in the offer | Not established | n/a |
| Further funding call | None found for fully paid shares (unverified) | same | n/a |

Also excluded: Healthcare Investors of America, 2001-07-09 (fails E2, OTC bulletin board quote); USA Real Estate Investment Trust, 2001-09-04 (fails E3, trust still repurchasing per its mid-2001 10-Q); Wells REIT, 2004-11-15 (fails E3, redemption plan operating). A later eligible case with a dated program suspension is [Madison's 2007-02-27 offer for Wells REIT](https://www.sec.gov/Archives/edgar/data/1042776/000119312507040536/dex99a1.htm) (program suspended until at least March 2007; expiry 2007-04-13). T REIT had an offer from the same bidder on the same date as Event B (its E3 status and any shared sponsor are unverified); treat the two as one cluster.

### Count

| Step | Result |
|---|---|
| Raw records | 161 original SC TO-T filings found by bidder-name search, 2001 to 2019-03-28; a few are non-qualifying (see exclusions). Not audited one by one. Separately 25 issuer 8-K or 14D9 filings mentioning mini-tenders and redemption programs |
| Unique decisions | 79 issuer names overall; 106 issuer-years in 2010 to 2018 |
| Observable signals | 161 at most |
| Retail-eligible | **Unverified** (suitability, venue rules) |
| Feasible cash commitments | **Unverified** (lot price sealed) |
| Plausible fills | **Unknown** |
| Clusters | One sector. Largest issuers by filings: Piedmont (10), Inland American (8), Whitestone (5). Dropping the sector cluster leaves zero |
| Live pace | Unknown under the seal |

### Information, records, rights

- **Identification:** CIK and accession number; expiry on the offer cover page. No CUSIP was retrieved.
- **Earliest usable vintage:** EDGAR full-text from 2001 (indexes from 1994Q3). Amendments are separate filings, so originals are preserved. Holes: mini-tenders are not filed; extensions and withdrawals need the amendment chain.
- **Rights:** SEC data is free to access; automated access is limited to 10 requests a second with a declared agent, and unclassified bots are restricted ([access page](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data), [privacy page](https://www.sec.gov/about/privacy-information)). No statement on AI processing was found (unverified).
- **Outcome data (not retrieved):** auction results would come from the venue. Blue Vault says CTT supplies auction history per REIT on request. Coverage, fields, unsuccessful listings and licence terms are **unverified**, and requesting it would be a message, which was not authorised. This is the main data gap.
- **Inequality hypothesis (not testable now):** "Under the same program suspension, holders from lower liquid-net-worth states or cohorts tender or list a larger share of their holdings and accept worse terms than others." No seller-level financial variable is observable before entry, suitability rules screen out the thinnest buffers at purchase, and state of residence would be a geography proxy, which is closed. Placebo: the same issuers in periods with an open redemption program.

### What would change the verdict

All of: CTT or another venue's rules showing an individual without suitability can buy; an issuer set whose transfers keep redemption rights or have a dated liquidation; a lot costing $250 or less; a licensed auction history including unsold lots; and a pre-entry variable for seller cash. The first two are unlikely to be fixable. I would not fund further work on this route.

## 2. Best alternative: secondary brokered CDs

- **Why it is the alternative:** units are comparable ($1,000 increments), the exit is a contractual maturity, FDIC insurance bounds credit loss on principal within limits (a premium over par is not insured), and there is no funding call. A holder needing cash cannot normally redeem, so must sell into a dealer's bid. Sources: [Fidelity disclosure](https://www.fidelity.com/bin-public/060_www_fidelity_com/documents/fixed-income/cddisclosure.pdf), [investor.gov bulletin, 2023-11-30](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/brokered-cds-investor-bulletin).
- **First decisive blocker:** nothing announces a sale in advance, no seller has a public deadline, and the sellers cannot be identified or split by cash pressure. The buyer sees a dealer's offer, not the constrained seller's bid.
- **Records and rights:** I located no public transaction tape for brokered CDs, so a historical denominator looks unavailable (**unverified**; broker site terms on automation not checked).
- **Classification:** general liquidity trade. Any edge must be measured against a new-issue CD of the same maturity and insurer limit. $1,000 units mean at most $3,000 is deployed; $100 a year then needs about 3.3 percentage points a year above that rival, net of mark-up. That is a required number, not an observed one.
- **What would reopen it:** a licensed quote and fill history with time stamps, plus a dated public event that forces holders to sell.

## 3. Search log

All on 2026-12-21.

**Searches.** Web: CTT buyer rules; non-traded REIT mini-tenders and redemption suspensions; Rally trading windows; secondary marketplaces; CardCash and gift card terms; StubHub and Ticketmaster terms and payout; GoDaddy auctions; ICANN expiry policy; StorageTreasures; PropertyRoom; GSA and GovDeals; Texas pawn forfeiture; brokered CDs; TRACE coverage of CDs; who sells LP or REIT units (titles only, papers not opened); tokenised products; Roomer; timeshare resale; interval funds; Forge and EquityZen; LendingClub note trading. EDGAR full-text, always with end date 2019-03-28 or earlier: mini-tender and Central Trade; SC TO-T by phrases and bidder names; 8-K and 14D9 redemption phrases; Rally; issuer suitability; G REIT and USA REIT program status.

**Failures.** web.archive.org blocked by egress policy (not retried by another route). HTTP 403: GoDaddy auction agreement, PropertyRoom user agreement, StorageTreasures help, FindLaw, EquityZen FAQ. 404: several guessed or moved pages (CardCash terms, Arrived terms, FTC timeshare pages, StubHub help article, RealT page, one USA REIT 10-K path). Pages that did not render: StubHub legal, GSA and GovDeals terms, Texas statutes. CTT rules are login-gated. EDGAR full-text returned intermittent server errors; the script retries. The American Partnership Board and CFX rules were not retrieved.

**Exclusions.** Consumer-loan note resale (closed theme, and LendingClub retail notes ended 2020, snippet). Mandatory tax-sale certificates (closed). Odd-lot and rights offers (securities scout ground). Tax, bankruptcy and structured-payment claims (credit scout ground). No claim is made about them.

**Accidental exposure to protected information.** None of the following was used to rank or select.
- Redemption counts or cash amounts appeared in excerpts while checking whether a program was operating: USA REIT (2000 and 2001 financial statements), G REIT (2003 and 2004 share counts), Wells REIT (one 2004 quarter). Only the operating or terminated status was used.
- Search result titles showed current gift card discount percentages (post-2019 market observations). The pages were not opened.
- EDGAR full-text results print current ticker symbols next to some REIT names, which hints that those issuers later listed. Not followed or used.
- One search title showed a 2025 StubHub corporate interest-income figure; not a candidate event.
- Offer prices, net asset values and percentages in filings were redacted by the fetch script before display. Primary-offering minimums in prospectuses and fee or rule amounts were deliberately shown.

**Rerun.** `code/secondary_tpto_count.py` rebuilds `data/secondary_tpto_nonlisted_reit.csv` (needs SEC_UA; uses `code/secondary_efts.py`, which refuses end dates after 2019-03-28). `code/secondary_fetch.py` redacts money and percentages by default. `data/secondary_minitender_responses.csv` holds the 25 issuer-response records. The count script filters subjects by name and was not checked document by document.

**Models.** Run as Claude Sonnet 5.6, one sequential agent, no subagents.
