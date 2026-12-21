# Securities scout memo: transferable rights and dated cash calls

Written 2026-12-21. Working independently; no other memo read. "Opened" means I read the page or filing text. "Snippet" means search result only.

## Bottom line

No securities candidate survives. One is unresolved, and it is not the one the brief expected.

- **Best traced, fails: US exchange-listed subscription rights.** A retail cash account can buy them, the calendar is public and the record is countable. Three things break it: the unhedged buyer ends up holding the stock for about one to two weeks after expiry; professional dealer managers can hold contractual terms the retail buyer lacks; and no opened study shows that lack of cash, rather than inattention, sophistication or small stakes, moves the rights price.
- **Best on constraint evidence, unresolved: expiring in-the-money equity options.** Brokers say in writing that they may sell a customer's expiring option when the account lacks the buying power or shares to exercise. A cash account can take the other side without shorting (buy the stock, buy the in-the-money put, exercise). No discount has been observed. The quote history found is sold, not free. Market makers do the same trade faster and cheaper.
- **Count:** 148 listed transferable-rights offerings found, 2001-2018, or 8.2 a year. That is a raw supply count, not filled bets. No verified count of feasible bets exists for any mechanism here.

## 1. All candidates

| # | Seller | Constraint | Information source | Instrument | Exit without shorting | Who captures the discount | First decisive blocker | Status |
|---|---|---|---|---|---|---|---|---|
| 1 | Shareholder issued rights in an operating company | Must pay the subscription price by expiry, sell, or lapse | 424B prospectus | NYSE/Nasdaq/Amex-listed right | Resell the right before the last trading day, or exercise and sell delivered stock. The second leaves open equity risk | Rights buyers, over-subscribers, standby purchasers | Unhedged equity exposure; no cash-constraint price evidence. [Westcorp 424B5](https://www.sec.gov/Archives/edgar/data/813461/000095014801500476/v69258b5e424b5.txt), [Rantapuska 2006](https://efmaefm.org/0EFMSYMPOSIUM/2006/papers/76-EFM06%20-Rantapuska-Irrationality_in_Rights_Issues.pdf) | **Fails** |
| 2 | Shareholder issued rights in a closed-end fund | Same; price is often set only at expiry | 497 prospectus | NYSE-listed right | Same, plus an unknown final price when paying | Dealer manager (may buy and exercise early); record-date holders (over-subscription) | Professional has non-comparable terms. [Franklin 2018](https://www.sec.gov/Archives/edgar/data/1233087/000119312518280093/d626292d497.htm), [DNP 2012](https://www.sec.gov/Archives/edgar/data/806628/000119312512359243/d314129d497.htm) | **Fails** |
| 3 | Foreign or uninstructed holder whose rights the agent sells | Legal or mailing restriction, not cash | Same prospectuses | Same right | As 1 and 2 | Dealer manager may be offered these rights first | Seller is excluded by residence, so it says nothing about cash. [DNP 2012](https://www.sec.gov/Archives/edgar/data/806628/000119312512359243/d314129d497.htm) | **Fails** (general forced sale) |
| 4 | Customer of a German bank who gives no instruction | Default sale "bestens" near the end of rights trading | Bank terms | Nil-paid right | Resale only; exercise by US persons not established | Local dealers and members | Trigger is silence, not lack of cash; US retail access not established. [Berenberg terms 2012, Nr. 15](https://www.berenberg.de/uploads/web/Berenberg/Legal-Information/AGB-Sonderbedingungen/2012-05-31_Sonderbed._Wertpapiergeschaefte.pdf) | **Fails** as a cash test |
| 5 | Holder of heavily dilutive or foreign nil-paid rights | Expiry; shares scarce until delivery | Exchange notices | Nil-paid right | Arbitrage needs a short sale | Whoever can borrow stock | Studies opened explain mispricing by short-sale limits. [Royal Imtech paper](https://research.vu.nl/ws/portalfiles/portal/127963413/Can_the_Market_Divide_and_Multiply_A_Case_of_807_Percent_Mispricing.pdf), [Poitras](https://www.sfu.ca/~poitras/rights.pdf) | **Fails** (no-short account) |
| 6 | Holder of a called listed warrant | Pay the exercise price in roughly 30-45 days, sell, or receive a nominal redemption price | 8-K, press release | Listed warrant | Exercise and sell delivered stock; short gap, not hedged | Warrant arbitrageurs short the stock | No long-only hedge. Only 11 calls confirmed 2001-2018 by an incomplete screen. [FINRA](https://www.finra.org/investors/insights/spac-warrants-5-tips) | **Fails** on present evidence |
| 7 | Holder of an expiring in-the-money equity option | Calls need 100 x strike in cash; puts need 100 shares | Contract expiry; broker policy | Listed option | **Yes for puts:** buy stock, buy put, exercise, receive strike | Market makers and other bidders | No free quote history found; no observed discount; fill quality unknown. [Robinhood](https://robinhood.com/us/en/support/articles/expiration-exercise-and-assignment), [E*TRADE](https://us.etrade.com/l/h/options/expiration-process-risk), [Cboe DataShop](https://datashop.cboe.com/faqs) | **Unresolved** |
| 8 | Partly paid share or instalment-receipt holder | Dated further instalment | Foreign prospectus | Partly paid share, receipt | Resale only; the buyer inherits the call | Not established | No US retail venue or usable record found. Definition page was behind a bot check, so I stopped | **Unresolved, not promising** |
| 9 | Odd-lot holder in an issuer tender | None. Priority for holders of fewer than 100 shares is a benefit | Schedule TO | Common stock | Tender to issuer | The odd-lot holder | No constrained seller. [Lifeway 2017 offer](https://www.sec.gov/Archives/edgar/data/0000814586/000168316817001655/lifeway_ex-99a1a.htm) | **Fails** |
| 10 | Shareholder in a non-transferable rights offering | Pay or be diluted | 424B prospectus | None can change hands | None | Backstop party and over-subscribers | Rights cannot be bought. [US Lime 2001](https://www.sec.gov/Archives/edgar/data/82020/000095013401000022/d81210b3e424b3.txt) | **Fails** |

## 2. Best traced mechanism: listed subscription rights

### How it works
- **Seller.** A shareholder receives rights and must pay, sell or lapse. Selling recovers part of the dilution without new cash.
- **Agent sale.** In many offers the subscription agent sells rights on request, with a cut-off before expiry (one business day for Gabelli 2001; the third trading day before expiry for Westcorp 2001). Unsold, unexercised rights become void.
- **Broker default.** Interactive Brokers says non-exercised rights are "normally removed as worthless" at the end of the offer ([page](https://www.interactivebrokers.com/support/faq/content/subscription-right-38465177)). I found no US broker rule promising an automatic sale. The two Fidelity pages opened ([1](https://fidelity.com/customer-service/corporate-actions-learn-more-voluntary), [2](https://fidelity.com/customer-service/corporate-actions-learn-more-faqs)) do not state the default.
- **Retail access.** Listed rights trade through a broker like stock. The FINRA unit of trading is 100 rights ([Rule 11840](https://www.finra.org/rules-guidance/rulebooks/finra-rules/11840)). To exercise, IBKR requires withdrawable funds when it submits the election, and its general deadline is 12:00 ET the day before the offer expires ([page](https://www.interactivebrokers.com/en/trading/corp-action-instructions.php)). Fidelity debits exercise money at expiration.
- **Next cash call.** The buyer pays for the right now and the full subscription price at expiry. Exercise is generally irrevocable.

### Where it breaks
1. **Exit.** After exercising, the buyer waits for shares. Confirmation dates ran 14 days after expiry (Gabelli 2001), 10 days (Harris & Harris 2002) and up to 10 business days (DNP 2012). Without a short sale the buyer is simply long the stock, or a fund, over that gap. Reselling the right first means selling into the same deadline.
2. **Non-comparable terms.** In the DNP 2012 offer the dealer manager was "authorized to buy and exercise Rights (for delivery of Common Shares prior to the expiration of the Offer)", including uninstructed foreign holders' rights. In the Franklin 2018 offer it intended to exercise on dates of its choosing, under a separate price formula, and resell the shares.
3. **Over-subscription.** In the Gabelli and Franklin fund offers it belongs to record-date holders, not to someone who bought rights in the market. Operating-company terms vary: Bay View and Westcorp describe it as open to rights holders who exercise fully.
4. **Price uncertainty.** Some fund offers fix the final subscription price only at expiry, so the "discount" is not known at entry.

Unreviewed text flags across the 148 prospectuses (regex, so treat as rough): 56 of 81 fund offers mention a dealer manager or similar trading or exercising rights; 31 of 67 operating-company offers mention a standby or backstop party.

### Does lack of cash explain it?
| Study | Sample | What it says about sellers and non-participants | Cash limits tested? |
|---|---|---|---|
| Rantapuska 2006 working paper (opened); Rantapuska and Knupfer 2008 (abstract page only) | Finland, 1995-2002, 18 issues | Losses concentrate in small portfolios, inactive traders, people abroad or not fluent in local languages | No. Liquidity constraint appears only as a conjecture |
| Au Yong, Brown, Ho and Shekhar 2021 (opened, first 100,000 characters) | Australia, 1999-2007, 387 offers | Retail take-up is well below institutional take-up | No. They say their data cannot separate the explanations |
| Holderness and Pontiff 2016 (abstract page only) | US; dates not on the page | About a third of shareholders do not take part | Not verified; full text not opened |
| Massa, Vermaelen and Xu 2013 (opened, first 100,000 characters) | 69 countries, 1995-2008 | Rights are illiquid; many do not trade on many days | No |
| Poitras (opened) | Singapore, 1992-1998 | Discount attributed to short-sale limits and dealers as marginal traders | Not considered |
| Burkart and Zhong 2019 (opened, first 100,000 characters) | Theory, no sample | Models "cash-poor" holders, and treats inattentive holders whose broker sells for them as equivalent | No |

The last row matters. If theory treats the two sellers as equivalent, a price drop at expiry cannot by itself show a cash constraint. On this evidence, rights are a **general liquidity or inattention trade**, not an inequality trade.

### Count
Source: EDGAR full-text search, server-side dates 2001-01-01 to 2018-12-31, forms 424B1-B5 and 497; then hand review of the listing sentence.

| Year | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Events | 10 | 7 | 11 | 6 | 5 | 5 | 5 | 10 | 4 | 12 | 13 | 11 | 10 | 9 | 6 | 3 | 12 | 9 |

- **Raw:** 148 events, 8.2 a year. 81 funds, 67 operating companies.
- **Drop the largest cluster** (Gabelli-managed funds, 23 events): 125 events, 6.9 a year.
- **One position at a time** (my assumption: buy 5 days before expiry, cash back 14 days after): 100 events, 5.6 a year. This ignores price, fills and whether any discount existed.
- **Years to 1,000:** 122 at the raw rate, 144 after dropping the cluster, 180 one at a time. All are optimistic.
- **Recall is imperfect.** Five extra phrase searches over 2002, 2006, 2012 and 2016 turned up a few names not in the pool; I opened two: Liberty All-Star 2002 is non-transferable, so correctly absent; ArcelorMittal 2016 (0001193125-16-500933) expected its rights to trade on the NYSE, so it is a genuine miss. The 148 is therefore a floor, most likely for foreign issuers. Some cancelled or extended offers may also be misdated. Pace after 2019-03-28 is unknown under the seal.

## 3. Event traces

**Selection rule used.** Earliest eligible event on each of the first two distinct filing dates in 2001, the first year EDGAR full-text search covers, plus the earliest near miss. EDGAR holds earlier filings, but they cannot be selected by text search, so an earlier eligible event may exist. Amounts and subscription ratios are omitted.

| | Event 1 | Event 2 | Near miss |
|---|---|---|---|
| Issuer | Gabelli Equity Trust (CIK 794685) | Bay View Capital (CIK 840387) | United States Lime & Minerals (CIK 82020) |
| Record | Form 497, [0000950123-01-000413](https://www.sec.gov/Archives/edgar/data/794685/000095012301000413/y42087ae497.txt) | Form 424B5, 0000898430-01-500136 (companion filing 0000898430-01-500135) | Form 424B3, [0000950134-01-000022](https://www.sec.gov/Archives/edgar/data/82020/000095013401000022/d81210b3e424b3.txt) |
| Filed | 2001-01-18 | 2001-04-16 | 2001-01-03 |
| Acceptance time | Not recorded (EDGAR shows 00:00:00) | Not recorded | Not recorded |
| Public earlier | Fund says it announced on 2000-08-31; N-2 filed 2000-09-29 | Shelf file 333-64877; announcement date not traced | File 333-49118; not traced |
| Record date | 2001-01-10 | 2001-04-23 | 2000-12-26 |
| Rights trading | NYSE, from three business days before the record date to the last trading day before expiry | Expected on NYSE as "BVC rt", to the close on 2001-05-11 | None: "may not be sold or transferred", not listed |
| Agent-sale cut-off | Received by 2001-02-06 | 2001-05-09 | n/a |
| Expiry | 2001-02-07, 5:00 pm New York | 2001-05-14, 5:00 pm New York | 2001-02-05, 5:00 pm Eastern |
| After exercise | Guaranteed-delivery payment due 02-12; confirmation 02-21 | Exercise conditional on a minimum raise; standby purchasers present | Majority holder said it would backstop |
| Why in or out | Transferable, listed, dated | Transferable, listing expected, dated | Fails inclusion test (a): no one can buy the right |

**Same trace with an intraday clock.** Of the filings I checked, the earliest with a real acceptance time was June 2002.

| | Gabelli Utility Trust (CIK 1080720) | Harris & Harris Group (CIK 893739) |
|---|---|---|
| Record | 497, 0000950172-02-001176 | 497, 0001133884-02-000736 |
| Accepted | 2002-06-03 09:22:37 | 2002-07-08 14:01:10 |
| Announced | 2002-01-10 (per prospectus) | Not traced |
| Record date | 2002-05-22 | 2002-06-28 |
| Rights trading | NYSE, from three business days before the record date to the last trading day before expiry | Nasdaq "TINYR", expected from 2002-07-01 |
| Expiry | 2002-06-19 | 2002-07-26, 5:00 pm New York |
| Confirmation | 2002-06-28 | 2002-08-05 |

In both, the final prospectus reached EDGAR after rights trading was due to start. A buyer relying only on that filing would miss the first days, though not the deadline.

## 4. Best alternative: expiring in-the-money equity options

### Why it scores higher on constraint
- **Lack of cash triggers the sale by rule.** Robinhood: if the account lacks the buying power or shares to exercise, it "may attempt to sell the contract in the market for you within the last 30 minutes". E*TRADE and [IBKR](https://ibkb.interactivebrokers.com/article/1767) say expiration-related liquidations generally start two hours before the close. These are current rules; I did not verify what they said before March 2019.
- **The cash need is visible before entry.** It is about 100 times the strike for a call. The individual seller's cash is not visible, so any account-size proxy needs separate validation.

### The trade a cash account can make
Buy 100 shares, buy one in-the-money put whose price plus the stock price is below the strike, hold to exercise, deliver the shares, receive the strike. IBKR says cash accounts can buy calls and puts ([page](https://www.interactivebrokers.com/support/faq/content/limitations-cash-account-options-trading-699747126)).

- **Capital:** about 100 x strike, so the strike must be $35 or less with $3,500.
- **Calls are worse.** Buying a cheap call and exercising leaves the buyer holding stock overnight.
- **Known costs at IBKR:** $1.00 minimum for the option order, $0.025 clearing, no exercise charge ([page](https://www.interactivebrokers.com/en/pricing/commissions-options.php)). The regulatory fee and stock commission were not verified. Assuming $1.00 for the stock order, cost is about $2.03 a lot, or $3.04 at 1.5x. That is about 3 cents a share before spread and slippage.
- **To earn $100 a year** at one lot a week, the needed gap is about 5 cents a share ($100/52 + $3.04 = $4.96 a lot). This is a hurdle, not an observed discount.

### Count
Ceiling only: 52 weekly expiries, one $35-strike lot each, gives 52 a year, or 19 years to 1,000. Three smaller names a week gives 156 a year, or 6.4 years, but all three share one deadline. Neither has been checked against listings or fills.

### Why it probably still fails
- **Professionals do this continuously.** Battalio, Figlewski and Neal (21 trading days, March 2010; opened) report that option bids are often below exercise value, but that few trades happen there. They note the counterparty can exercise immediately.
- **Fills will be adverse.** A resting low bid tends to fill when the stock has just moved. The buyer must also get the stock leg at the same moment. That is market making, not patience.
- **Data.** Cboe DataShop lists Option Quotes from January 2010 as a purchased product. Buying it is outside this assignment.
- **No direct evidence.** I found no paper testing whether broker expiry liquidations move option prices. Jensen and Pedersen (OCC data from 2001; opened) model funding costs but do not isolate customers' cash limits.

### A test that could settle it
**Prediction.** At the same expiry and the same dollar moneyness, options needing more exercise cash per contract trade further below exercise value in the last two hours.

- **Matched comparison.** From 2013-03-18, exchanges listed mini options on SPY, AAPL, GLD, GOOG and AMZN delivering 10 shares, beside the standard 100-share contracts ([SEC notice](https://www.federalregister.gov/documents/2013/03/18/2013-06121/self-regulatory-organizations-chicago-board-options-exchange-incorporated-international-securities)). MIAX delisted four of them from 2014-12-19 ([alert](https://miaxglobal.com/alert/2014/12/18/miax-delisting-alert-mini-options-amzn7-gld7-golg8-and-spy7)). Same asset, same deadline, one-tenth the cash. The window lies wholly before the seal.
- **Placebo.** Cash-settled index options, where no exercise cash is needed, should show no such gap.
- **Abandon if** the gap is no larger for standard contracts than minis after spreads, or appears equally in cash-settled options.
- **Claim supported.** A difference by cash need only. It would not show that rising inequality changes prices.
- **Limit.** The standard contracts on these five names need far more than $3,500, so this tests the mechanism, not the trade.

**Exact missing record:** Cboe DataShop Option Quotes for those five underlyings, 2013-03-18 to 2014-12-18, plus rights allowing this use. **Threshold to reopen:** executable put-plus-stock cost at least 5 cents a share below the strike, at retail size, often enough for one fill a week.

## 5. Search log, 2026-12-21

**Read first:** PROTOCOL.md, directive.md, closeout/desk_rejected.yaml. No other repo files were opened by me; the repo's CLAUDE.md was supplied in my context. I also read two project memory notes, which confirmed the owner had approved the SEC_UA contact for EDGAR.

| Step | Result |
|---|---|
| EDGAR full-text: "transferable subscription rights", by year 2001-2018 | 833 filings |
| Three further phrase sets, same years | 2,406 additional filings, mostly shelf supplements (Prospect Capital, bank notes) |
| First parse of 3,239 filings, amounts redacted before saving | Structured fields and short redacted snippets kept; full text not saved |
| Second parse of 560 filings, then hand review | 148 listed events after removing one shelf filing (Kohlberg, September 2008) |
| 8-K search for warrant calls, 2001-2018 | 11 calls confirmed. Search phrases are narrow, so this is a floor |
| Academic searches on rights, options, warrants | As tabled above |

**Failures**
- The full-text API returned intermittent server errors; failed queries were retried until complete.
- A mixed form list silently returned only amended forms. That output was discarded and the query rerun.
- A noisier phrase search ("transferable rights" with "subscription price") came back incomplete for 2013 and 2017 and was discarded.
- INSEAD page: robots file unreadable. ResearchGate warrant paper and the EFMA 2016 option paper: site errors.
- Consob and SEDI pages redirected to a bot check. I did not follow it.
- investor.gov rights glossary: empty page.

**Exclusions:** bank-conversion subscription rights (non-transferable), OTC-only rights, rights listed only abroad, poison-pill rights, shelf supplements with no offering.

**Accidental exposure**
- Two prospectus extracts, on Gabelli Utility (2003 filing) and Brookfield Global Listed Infrastructure (2015 filing), stated that an earlier offer had been fully subscribed. Not used.
- My redaction removes dollar and percentage amounts but not every ratio or share count, so some subscription ratios and share counts were displayed. They are offer terms, not results, and are omitted here.
- Summaries of published papers included some loss, participation and mispricing figures, and one title contains a mispricing figure. None was used to rank.
- Search results listed some post-seal filings and a 2024 press release by title. None was opened.
- File names of another scout's data were visible in the shared folder. Not opened.

**Not verified:** Holderness and Pontiff full text; pre-2019 wording of broker expiry policies; customer priority for resting option orders (the one Cboe exhibit opened did not settle it); US retail access to foreign nil-paid rights; partly paid shares; fill quality for any mechanism.

**Files:** `code/securities_*.py`; `data/securities_listed_rights_events.csv` (the 148 events), `securities_structure_flags.csv`, `securities_warrant_calls.csv`, and the raw search lists. Rerun the count with `cd data && python3 -I ../code/securities_count.py`.
