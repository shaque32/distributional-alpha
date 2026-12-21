# Independent referee memo

Written 2026-12-21 by Claude Opus 5.6, one agent, no subagents. I had not seen a director's recommendation and did not look for one. "Opened" means I retrieved the page or filing myself. Script: `code/referee_check.py`; output: `out/referee_output.txt`. It imports nothing from the other scripts.

## 1. The leading case

**The leading case is L1: expiring in-the-money equity options.** The protocol ranks first by evidence that a household cash constraint moves the price. L1 has a written broker rule that can lead to a sale when an account cannot fund exercise. L2 (listed subscription rights) has no equivalent rule. L2 has a better record of events, but event count ranks second.

This is a weak lead over a weak rival:
- Neither shows a household constraint, and nobody has shown that either constraint moves a price.
- L1 passes inclusion test (f), the loss cap, only on a lenient reading (objection 5).
- If the director reads (f) strictly, L1 is ineligible, L2 leads, and L2 fails on ranking test 1.

## 2. Decisive sources, reopened

### L1
| Source | Exact words | What the memos did with it |
|---|---|---|
| [Robinhood](https://robinhood.com/us/en/support/articles/expiration-exercise-and-assignment) (opened) | "If you don't have enough buying power or underlying shares to exercise your option, we **may attempt** to sell the contract in the market for you within the last 30 minutes before the market closes" | Quoted correctly. The heading "Lack of cash triggers the sale **by rule**" overstates "may attempt" |
| Same page | Robinhood exercises unless "the exercise would cause a short stock position, except when the Shorting shares from options events setting is enabled" | **Missed.** A put holder without shares can opt in to exercise, so the put-side constraint can be switched off |
| [E*TRADE](https://us.etrade.com/l/h/options/expiration-process-risk) (opened) | May "liquidate or cover expiring option positions which would result in **undue risk and/or margin deficit**"; starts "two hours prior to the market close" | The scout's bottom line attributes the "lacks the buying power or shares" test to "brokers". E*TRADE's trigger is risk or margin |
| [IBKR 1767](https://ibkb.interactivebrokers.com/article/1767) (tool summary; direct fetch failed) | Liquidates, lets lapse, or allows delivery where there is margin deficit or excessive exposure | Same overstatement. The economist read it correctly |
| [CBOE RG13-037](https://cdn.cboe.com/resources/regulation/circulars/regulatory/RG13-037.pdf) (opened) | "Each mini-option contract delivers ten (10) shares"; trading begins March 18, 2013; increments $.01 or $.05 | Correct |
| [BATS release](https://cdn.cboe.com/resources/press_releases/BATS_Mini_Options_031213_FINAL.pdf) (opened) | "will maintain the same expiration dates and strike prices as the Standard, Weekly and Quarterly Options Series" | Correct, but it is a pre-launch statement, not proof that a series existed |
| [Battalio, Figlewski, Neal](https://scholarworks.iupui.edu/bitstream/1805/18640/1/EBV%20Aug%2016%2C%202017.pdf) (extract) | "We also **exclude all observations on the day of expiration**"; "Our data cannot distinguish between these two motives" | **The scout used it in an expiry-day argument without this limit.** The economist caught it |

### L2
| Source | Exact words | Check |
|---|---|---|
| Gabelli Equity 2001 (0000950123-01-000413) | "trading in the Rights on the NYSE will begin three Business Days prior to the Record Date and may be conducted until the close of trading on the last NYSE trading day prior to the Expiration Date" | Correct |
| Same, holders abroad | "If the Subscription Agent has received no instruction by such date, the Subscription Agent will attempt to sell all Rights" | A dated forced sale caused by residence and silence, not cash |
| Bay View 2001 (0000898430-01-500136) | "we cannot assure you that a market for the rights will develop" | Listing was expected, not shown |
| DNP 2012 | "authorized to buy and exercise Rights (for delivery of Common Shares prior to the expiration of the Offer)" | Correct |
| Franklin 2018 | The dealer manager "may exercise those Rights at its option on one or more dates, which are expected to be prior to the Expiration Date" | Correct |
| [Rantapuska 2006](https://efmaefm.org/0EFMSYMPOSIUM/2006/papers/76-EFM06%20-Rantapuska-Irrationality_in_Rights_Issues.pdf) (extract) | Offered only as a possible reason for later exercise: "some households with less financial wealth are liquidity constrained" | Correctly treated as conjecture |

**The "non-comparable terms" ground is too broad.** The Gabelli 2001, Bay View and Harris & Harris filings never mention a dealer manager. The scout's own rough flags leave 25 of 81 fund offers without one.

## 3. Timelines rebuilt from the original records

| Clock | Gabelli Equity Trust rights, 2001 | SPY7 weekly option, expiry Fri 2013-03-22 |
|---|---|---|
| Public | Offer announced 2000-08-31; prospectus filed 2001-01-18, confirmed in EDGAR's daily index for that date | Class terms 2013-03-05; launch 03-18 |
| First order | 2001-01-05 (computed), 13 days before the prospectus was filed | When the series was listed: **not documented** |
| Seller's pressure | None on cash. Uninstructed foreign holders' rights sold from three business days before expiry | Broker clock: current pages only; no 2013 wording opened |
| Last market sale | 2001-02-06 close | Close on 2013-03-22 |
| Last action | 2001-02-07, 5:00 p.m. New York | Holder's decision by 5:30 p.m. ET ([FINRA 10-36](https://www.finra.org/sites/default/files/NoticeDocument/p121980.pdf), opened) |
| Cash out | Right: trade date + 3 business days. Subscription: by expiry, or 02-12 under guaranteed delivery | Premium next day (assumed); stock 2013-03-27 |
| Title and cash back | Confirmation 02-21, 14 days after expiry; then sale plus three business days | Strike 2013-03-27, if exercise followed T+3 (assumed) |

- Harris & Harris 2002 also reproduces: expiry 07-26, last sale 07-25, confirmation 08-05.
- [OCC's 2013 filing](https://www.sec.gov/files/rules/sro/occ/2013/34-69480.pdf) (opened) confirms that standard contracts then expired on Saturday.
- Some EDGAR headers carry a later stamp than the filing date (16 of 148). I checked the daily indexes for seven of those rows and they support the filing dates, so I raise no error there.

## 4. Counts and hurdles recomputed

**The main numbers reproduce:** 138 rows, 7.7 a year, 130 years; 92 under the strict cap, 5.1 a year, 196 years; REIT 161 filings, 79 names, 106 issuer-years in 2010-18. I also re-read the listing language in 30 prospectuses (22 random, 8 chosen). All 30 support inclusion, though some, such as LGL 2017, say only "if admitted to trading".

| L2 stress | Events | Per year | Years to 1,000 |
|---|---|---|---|
| Strict cap | 92 | 5.1 | 196 |
| Gabelli removed first, ledger rerun | 80 | 4.4 | 225 |
| Cash back 30 / 45 days after expiry | 73 / 63 | 4.1 / 3.5 | 247 / 286 |
| Clusters: overlap, or same family and year | 77 | 4.3 | 234 |
| Clusters: calendar quarter | 59 | 3.3 | 305 |
| 25% fills on 4.4 a year | n/a | 1.1 | 900 |

| Hurdle (illustrative prices) | Break-even | Discount needed for $100 a year |
|---|---|---|
| L1, strike 10, 52 lots | $3.95 (0.40%) | 0.59%, 5.9 cents a share |
| L1, 13 lots | same | 1.16%, 11.6 cents |
| L1, 13 lots, slower cash, 2 cents slippage, 2% missed exercise with a 40% gap | $12.89 (1.29%) | 2.06%, 20.6 cents |
| L2, $250, 4.33 a year | $2.47 (0.99%) | 10.2% |
| L2, wide spreads, 45 days, 1% adverse loss | $11.25 (4.5%) | 13.7% |
| L2 with a $38 broker fee | $59.47 (23.8%) | 33.0% |

L1 ceiling: 52 Fridays, 19 years; 77 years at 25% of Fridays. These are not counts of observed opportunities.

### Errors found
1. **The L2 loss ledger assumes no trade ever loses.** Every position closes at zero loss. A fixed $250 stake is refused for the rest of the year after any booked loss. If 30% of bets lose something, funded bets fall from 5.1 to 2.7 a year (366 years); at 50%, 1.9 (523 years).
2. **Entry date.** The analyst buys three business days before expiry and says this settles before the broker's election deadline. Under T+3 it settles on expiry day, after IBKR's noon-the-day-before cut-off. A five-day entry gives 89 events, so the count barely moves.
3. **Foreign offers.** United Breweries 2013 (row 106, a Chilean ADS) was left in the US-eligible set. No effect on the serial count.
4. **Dropping the largest cluster.** The analyst drops Gabelli after scheduling, not before. Correct order: 80, not 78.
5. **"Without a short sale the buyer is simply long the stock" is too strong.** IBKR lets cash accounts buy puts, which is the scout's own L1 trade. Where a rights issuer has listed options, a put can cap the loss. It costs premium, comes in 100-share lots, and will not exist for many funds. Nobody examined it.
6. The execution memo's tables are superseded by its output file, as its banner says.

## 5. Why would this be left to a small trader?

**It has not been left.**
- **L1.** A stock-plus-put package that can be bought below the strike is an arbitrage. Market makers can do it with lower costs and immediate hedges. The CBOE circular itself describes an auction (AIM) that matches orders at or inside the best quote.
- **The entry problem.** A forced seller receives the **bid**. This buyer pays the **ask** on both legs. To face the seller, the account must rest a bid, be filled ahead of dealers, then buy stock before it moves. No memo shows a rule that gives it that place. The execution hurdle quietly assumes a discount at the ask.
- **L2.** Dealer managers, standby buyers and over-subscribers are named in many of the documents.
- **Private information and quality.** In L1 a resting bid fills most readily when the stock has just moved, so an apparent discount can be a stale price. In L2 low take-up can reflect bad news about the issuer; Bay View's own prospectus describes large losses and declining capital ratios.

## 6. Did anyone find an actual transaction?

**No.** The closest chains are:

| Link | L1 | L2 (Gabelli 2001) | REIT tender (Comrit 2018) |
|---|---|---|---|
| Asset, venue | Class only; no series record | Yes | Yes |
| Seller | Missing | Missing | Missing |
| Seller short of cash | Missing | Missing | Asserted by bidder |
| Deadline | Yes | Yes | Yes |
| Buyer | Missing | Missing | The bidder, not this account |
| Entry and fill | Missing | Mechanism only | Not open on comparable terms |
| Settlement | Rule | Prospectus | Offer document |
| Source of cash | Strike | Resale at an unknown price | Undated |

## 7. Other candidates

| Candidate | Is the kill sound? |
|---|---|
| Brokered CDs | **Right result, one wrong ground.** Both scouts say the buyer only sees a dealer's offer, and the credit scout found no page letting retail bid. [Fidelity](https://fidelity.com/fixed-income-bonds/faqs-trading-bonds) (opened) accepts secondary-market limit orders at "the highest price ... at which you are willing to buy", good for the day. Whether the bid reaches a selling customer is not stated. The kill rests on no dated signal, no seller evidence and no permitted history. It has no count or cost row in the execution output |
| Tax certificates | Sound: the county is not short of cash. The 181 auctions a year remain unsourced |
| Closed-end fund rights | Sound on lack of cash evidence; weak on "non-comparable terms" for offers without a dealer manager |
| Called warrants | Provisional. Eleven calls from an admittedly narrow search is not a denominator. No cash evidence either way |
| Called bonds, preferreds, and shares awaiting a cash merger or tender payment | **Not examined** beyond odd-lot tenders. One search of mine found nothing useful. Likely a general liquidity trade with no dated seller decision, but it needs a written line |
| Non-traded REITs, structured settlements, notes, goods, tickets | Sound for this account |

**A distinct route was missed: shares of blank-check companies before a redemption deadline.**
- **Access.** A holder can turn shares into cash from a trust on a known date. [Electrum's January 2018 proxy](https://www.sec.gov/Archives/edgar/data/1639669/000114420418002090/tv482380-def14a.htm) (0001144204-18-002090, opened) lets "any holder of public shares" redeem for the pro rata trust amount however they vote, by tendering "at least two business days prior to the special meeting". [Investor.gov](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/what-you) indicates that open-market buyers share this right.
- **Why it matters.** Small lots, no short sale, and a cash source better defined than L2's.
- **Count.** My keyword list gives roughly 9 to 13 company-years a year for 2005-2018, or 78 to 114 years to 1,000. It is not reviewed row by row.
- **Why it probably fails.** The seller holds the same redemption right and could wait days, and I found no evidence that sellers are cash-poor households. Professional funds are the obvious rivals (not verified). It would be a general liquidity trade.

## 8. Seal, closed list and unverified facts

- **Seal.** All search code stops at 2019-03-28 or earlier. I scanned every data file and found no post-seal event dates, no dollar amounts in the candidate files, and no contact string. Scouts logged their own exposures.
- **Borderline.** The protocol allows *published* papers. The economist used Lopez Avila, an unpublished working paper covering 2014-2022, for who trades. It did not affect the ranking.
- **My exposures, none used.** An unredacted extract showed the Gabelli 2001 subscription price, net asset values and share prices. A sentence in the Electrum proxy showed whether its shares were above or below trust value. I redacted later extracts. I skipped one search result whose title suggested a post-seal broker episode.
- **Closed list.** No candidate relies on a closed theme. "Mandatory tax sales" is ambiguous for tax certificates; the director should rule on it.
- **Unverified and material.** Broker expiry policy wording before March 2019; same-day purchase and exercise in a cash account; OCC settlement page (403 for me and the auditor, cited as verified by the analyst); any fill rate; whether any listed right actually traded; the recall of the 138.
- **Trace rule.** The L1 traces are not the earliest eligible events, as the auditor says, and no series record or $3,500 fit was confirmed.

## 9. The two arguments

**For stopping.** The brief needs four things together: a seller shown to be short of cash, a sale the account can face, a dated signal and enough repetitions. No candidate has the first two. L1's rule tests one account against one contract; it says nothing about household wealth, and the record that would (broker files) is private. L1's bargain, if visible at the ask, belongs to dealers. L2's holders already own a listed asset they can sell. Even with every bet filled, validation takes about 19 years for L1 and 130 for L2. More free data cannot repair the missing seller.

**Against stopping.** L1's constraint is real, written, dated and recurring every week. A paper using 2019-2021 data finds retail-type trades lean to selling late on expiry day. Battalio and co-authors say competition "ought to force the bids up, but it does not", so bids below exercise value can persist, at least away from expiry day. **No one has tested the expiry-day price effect**, so absence of evidence is not evidence of absence. Fees are now close to zero, and a five-cent edge would cover base costs at a $10 strike. The mini-option period lies entirely before the seal. A licensed quote file could settle the narrow liquidity question. It could not settle the household question.

## 10. Objections the director must answer in writing

1. **Fatal.** No evidence links a *household's* lack of cash to the price in L1 or L2. The L1 rule is an account-and-contract test, the seller's cash is never observable, and the put trade's constraint is mainly missing shares.
2. **Fatal.** L1's entry is not shown. The forced seller gets the bid; this account pays the ask. Show a rule or record that lets a small resting bid meet that seller, or drop L1.
3. **Fatal.** No actual transaction was found. Seller, buyer and fill are missing in every lead.
4. **Fatal for validation.** There is no verified count of feasible filled bets. Ceilings imply about 19 years (L1) and 130 years (L2) to 1,000.
5. **Serious (fatal if the cap is read strictly).** A missed L1 exercise can lose about $997 at a $10 strike, above both the $250 and $500 limits. Rule on whether modelled or whole-package loss governs, and apply the same rule to every lead.
6. **Serious.** L2's 5.1 a year assumes no losing trade. Restate it.
7. **Serious.** Blank-check share redemptions were never considered. Record a disposition.
8. **Serious.** Correct the brokered CD ground, and give it the count and hurdle the other candidates received, or say why none is possible.
9. **Serious.** The L1 traces break the trace selection rule and rest on no series-level record. Do not present them as two real events.
10. **Minor.** Called and tendered securities awaiting cash need a written disposition.
11. **Minor.** Soften "brokers sell when cash is lacking": one broker says "may attempt"; the others cite risk or margin. State that all wording is current, not pre-2019.
12. **Minor.** Soften "long-only means unhedged" and "professionals have better terms" for L2; neither holds for every offer.
13. **Minor.** Fix the L2 entry date, row 106 and the order of the cluster drop. None changes the conclusion.
14. **Minor.** Source or drop the 181 tax-sale count, and rule on whether the closed list covers it.

## Files and rerun
`python3 -I /mnt/project-files/patient-buyer/code/referee_check.py > /mnt/project-files/patient-buyer/out/referee_output.txt`. The blank-check list comes from `code/referee_spac_count.py` (needs SEC_UA) and is saved in `data/referee_spac_filings.csv`.

The repository's own instructions ask for `uv run lab status` first. I ran it on a temporary copy, so the repository was not changed. In that copy every approval file showed as "not passed" because the approved commits were not in its history. I did not investigate further, and nothing here depends on it.
