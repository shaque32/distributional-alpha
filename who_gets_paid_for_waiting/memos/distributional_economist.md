# Distributional economist memo: is either lead an inequality trade?

Written 2026-12-21 by Claude Opus 5.6, one agent, no subagents. Seal applied; exposures are logged in section 8. L1 is the sale of expiring in-the-money (ITM) equity options. L2 is US listed transferable subscription rights. This memo gives a classification, not the final verdict.

## Bottom line

| | L1 expiring options | L2 subscription rights |
|---|---|---|
| Is there a binding cash rule on the holder? | Yes, at account level. Brokers test buying power or shares and may sell | Weak. The holder already owns listed stock that can be sold to fund the call |
| Does it identify a cash-poor **household**? | No. It is a test of one account against one contract | No |
| Best direct evidence found | Retail-type sell imbalance in the last hour of expiry day (Bryzgalova et al.). It is not split by cash, moneyness or price | Small, inactive and remote holders lose most (Finland). Cash is conjectured, not measured |
| Can free data test the household claim? | Who holds options: yes, partly. Price effect: no | No |
| **Classification** | **General liquidity trade**, started by broker credit rules | **General liquidity or inattention trade** |

- **The leg the $3,500 account can trade is the leg with the weakest cash story.** The scout's executable trade buys ITM puts. A put holder flagged by Robinhood lacks *shares*, not cash. The clean cash constraint is on calls, where the buyer must carry stock risk.
- **The mini-option test is lopsided.** It could support the mechanism but cannot reject it, because minis had much wider trading costs.
- **I would not buy the quote data proposed by the securities scout.** Even a clean result would show an account constraint, not a role for household resources.

## 1. The resource gap

### L1: options
| Question | Answer |
|---|---|
| Which resource? | Buying power in the brokerage account at the broker's test time. Calls need about 100 x strike. Puts need 100 shares, or cash to buy them, or short-sale permission |
| Whose? | The option holder's account, not the household |
| Observable before entry | Exercise cash per contract (100 x strike), moneyness, expiry, and the broker's published sale clock. **The seller's cash is not observable** |
| How it varies | By strike and multiplier across contracts; by free cash and margin permission across accounts |
| Map to sellers | Account is short AND holder has not already sold or rolled AND broker chooses to sell |
| Independent validation | (a) Broker records: free cash, margin equity, other holdings, sale initiator. (b) FINRA Foundation survey, below |

The mapping leaks in three places:
1. **The broker has other choices.** Robinhood tries to sell and otherwise may submit do-not-exercise ([page](https://robinhood.com/us/en/support/articles/expiration-exercise-and-assignment)). Moomoo lists sale, waiver, or exercise followed by closing the stock ([page](https://www.moomoo.com/us/support/topic4_220?from_platform=1)). IBKR lists the same three routes ([page](https://ibkb.interactivebrokers.com/article/1767)). A do-not-exercise gives the value to option *writers*, not to a patient bidder. Exercise-and-sell removes the need to sell the option at all.
2. **Constrained and attentive holders leave early.** The deadline is known for weeks. Those still holding at the clock are constrained *and* late. Price pressure would need both.
3. **The flow is foreseeable.** Everyone knows the clock. A predictable, uninformed sell order is what market makers want, so a concession beyond normal spread needs scarce dealer capacity, not just poor sellers.

**What does "lacks buying power to exercise 100 shares" measure?** Mostly contract size and account allocation, not thin household buffers. An account holding $3,500 cannot fund a call with a strike above $35, whatever its owner has elsewhere. A wealthy household with a small options account is flagged; a poor household with a $10-strike call is not. Someone who bought a call for leverage and never meant to exercise is also flagged. That person has a *settlement* constraint they chose, not a shortage of money. To measure a thin buffer one needs liquid assets outside the account.

**A free check on clientele, inside the seal.** The July 2018 FINRA Foundation Investor Survey asks about options ownership (B2_22), portfolio value (B4), margin and the value of an expiring call (G23). Its 2,003 respondents had also completed the State-by-State Survey, which asks about a three-month emergency fund (J5) and ability to raise $2,000 (J20). A [Cambridge paper](https://www.cambridge.org/core/product/123F12F04B99AC4651BF1EDB53831E7B/core-reader) says the two files can be merged. That can ask whether option owners have thin buffers, *separately from* knowledge. Limits: options were owned by 10% of the sample (weighted), so roughly 200 people; holdings are not expiry behaviour; one pre-seal wave has the options item; the merge key and data terms are unverified. I did not download the data.

### L2: rights
| Question | Answer |
|---|---|
| Which resource? | Liquid funds available by expiry, relative to the call |
| Whose? | The record-date shareholder |
| Observable before entry | Subscription price x rights ratio, as a share of the existing holding. Some fund offers fix the price only at expiry, so it is then an estimate. **Holder cash is not observable** |
| How it varies | Across offers by terms, which issuers choose, often when distressed. Across holders by deposits |
| Map to sellers | Weak: the seller may be a holder raising money, an arbitrageur, or a broker's default sale |
| Independent validation | Registers that join bank deposits to security holdings. Norwegian tax and shareholder records have both, with security-level data for 2004-2016 ([Norges Bank WP 5/2024](https://norges-bank.no/contentassets/a6b861424aa6474a9f481ff10f1de517/wp-5-24-stock_dynamics.pdf)). Restricted access; not US |

**The structural problem.** Every initial rights holder owns the underlying listed stock. They can sell some shares to fund the exercise, or sell some rights to fund the rest. A strict cash constraint therefore hardly binds. What stops them is attention, effort, trading cost, tax, or not wanting more of the stock.

## 2. Falsifiable sentences

- **L1.** *Among customers holding the same ITM call at the same broker clock on expiry day, accounts whose free buying power falls just short of 100 x strike have more sales, at a larger shortfall below exercise value, than accounts just above it; and among those just short, the gap is larger for households with less liquid wealth outside the account.*
- **L2.** *In the same rights offer, holders with fewer bank deposits relative to the cash call, but equal portfolio size, trading experience and prior use of rights, are more likely to **sell** rights (not let them lapse), and they accept lower prices as expiry nears.*

In each case the first half can be true with no inequality content. Only the outside-wealth gradient (L1) or the deposit gradient (L2) makes it a claim about household resources.

## 3. Rival mechanisms

| Rival | L1: what separates it from cash | L2: what separates it from cash |
|---|---|---|
| Inattention | Attentive holders with cash do not sell at the clock. If accounts just *above* the threshold sell just as much, it is not cash | Inattention predicts **lapse**; cash shortage in an attentive holder predicts **sale**. Broker default sales blur this and must be removed |
| Sophistication | Condition on knowledge (survey G23) or past correct exercises | Condition on experience; the deposit gradient must survive |
| Small stakes | Shortfall tracks dollar value at risk, not exercise cash | Lapses cluster in tiny allotments whatever the deposits |
| Leverage or lottery preference | Sale is planned and occurs in cash-rich accounts too; no jump at the threshold | Seller also sells rights in offers they could easily fund |
| Transaction costs | Gap equals spread plus fees and appears on other days | Gap equals fixed fee divided by allotment |
| Market-maker inventory | Same gap in contracts with no exercise cash need, or following dealer position | Gap follows arbitrage capital, not holder type |
| Short-sale limits | Gap concentrates in hard-to-borrow stocks | Same. It also explains dilutive nil-paid rights |
| Private information | Stock moves against the buyer after the sale and stays there | Low take-up predicts bad issuer news |
| Tax | Clusters by gain or loss and near year end | Sale depends on basis or treaty status |

**One signature rivals do not easily produce (L2).** An attentive holder who wants the shares but lacks cash sells *just enough* rights to pay for the rest. Partial sales bunched at that self-financing fraction would be good evidence. I found no study reporting this.

## 4. The decisive comparison

### The mini versus standard design, criticised
The attraction is real: same stock, strike and expiry, with one-tenth of the exercise cash. It still does not decide the question.

1. **Costs push the other way.** Li, Zhao and Zhong (2019, abstract only) report much higher transaction costs in minis and attribute this partly to price discrimination against retail. Wider spreads make *minis* trade further below exercise value. The cash story predicts *standards* do. So "standard larger than mini" would be informative, but "mini larger or equal" proves nothing. The scout's abandonment rule would wrongly kill the idea.
2. **Premium shrinks as well as exercise cash.** The design cannot separate exercise cash from small stakes, cheap tickets or fixed fees.
3. **Different people.** Fidelity describes minis as designed for retail investors, who often hold fewer than 100 shares ([FAQ](https://www.fidelity.com/research/options/13.06/pdf/Mini_Options_FAQs.pdf)). An odd-lot stock owner is not cash-poor, and can deliver on a put. Li, Zhao and Zhong (2021, abstract only) find mini traders more prone to limited attention, which is itself a rival. Nothing I found shows that low-cash households held them.
4. **Five names, one short period.** Five underlyings are at most five clusters. The sample is also uneven: MIAX delisted AAPL minis before the open on [2014-05-22](https://miaxglobal.com/alert/2014/05/21/miax-delisting-alert-mini-options-apple-inc-aapl7), months before the other four. Other exchanges' dates were not checked.
5. **Same tick, different fees.** Exchanges set the same minimum quote increment per share for both ([2013 notice](https://www.federalregister.gov/documents/2013/03/18/2013-06121/self-regulatory-organizations-chicago-board-options-exchange-incorporated-international-securities)). Any fixed per-contract fee weighs ten times more per share on a mini.

### Better designs, best first

| Design | High vs low pressure | Why better | Obstacle |
|---|---|---|---|
| **A. Account threshold (decisive for L1)** | Accounts just below vs just above 100 x strike, same contract, day and minute | Holds asset, risk, news, spread and mostly clientele fixed. Outside wealth can then be added | Needs broker records. Not public. Check for bunching, since customers can add cash |
| **B. Broker clock** | Before vs after a published sale time; expiring vs next-week option on the same stock and strike; repeat a week earlier | Uses a rule. The clock may have moved: a 2022 paper records about one hour before the close, the current page says 30 minutes | Mixed brokers in one tape; old rules need archives; that change is after the seal; paid quotes |
| **C. India's settlement change** | Same stock's options before vs after cash settlement became physical delivery | The delivery need appears by regulation, in steps by market value (April, July, October 2019 expiries; [SEBI circular](https://taxguru.in/sebi/mandatory-physical-settlement-stock-derivatives.html)) | These phases start after the seal; phase order follows size; not tradable for this buyer. Mechanism only |
| **D. Stock splits** | Same firm, less exercise cash per new contract | Probably many more events than five minis (not counted) | Splits follow price rises, change clientele and tick size |
| **E. Register test (decisive for L2)** | Low vs high deposits in the same offer | Directly measures cash and separates sale, lapse and self-financing | Restricted foreign registers |

**Matched period without pressure.** For A and B: same contract and minute one week before expiry, plus the next expiry on the same day. For E: the same holders' ordinary share sales in that stock outside the offer window.

**Placebo that should fail**
- **L1:** cash-settled index options on their expiry afternoon. They have retail holders, deadlines and dealer risk but no exercise cash. A step at the equity-option broker clock should not appear.
- **L2:** free-allocation rights in Spanish scrip dividends. Holders can take fully paid shares without cash or sell the rights on the market ([Iberdrola](https://www.iberdrola.com/shareholders-investors/shareholders/dividend-iberdrola-retribucion-flexible/tax-treatment)). A deposit gradient in sales should be absent. The issuer's own cash alternative must be allowed for. If the same discount appears without a cash call, inattention or ordinary illiquidity is enough.

**Abandon the mechanism if**
- **L1:** there is no jump in sales or shortfall at the account threshold. **Abandon the inequality version**, even if there is a jump, if it is unrelated to liquid wealth outside the account.
- **L2:** sales and discounts do not vary with deposits once portfolio size and experience are held fixed, or low-cash holders mostly lapse rather than sell.

With exchange quotes alone, only the general liquidity version of L1 can be rejected. The household version cannot even be tested.

## 5. Two different claims

| | Difference across households | Change as inequality rises |
|---|---|---|
| **L1** | Not supported now. The survey can test who owns options; only linked broker and bank data can test selling | Not supported |
| **L2** | Finland supports a gradient by portfolio size and activity, **not** by cash | Not supported |
| **Contract-level gradient** (more exercise cash, larger gap) | This is across *contracts*, not households. Quotes could support this and no more | No |

For the second claim one would need all of these:
1. The share of option (or rights) *holders* who are short of buffer, over time. A national income share is not this.
2. A price gap that widens when that share rises, by more in high exercise-cash contracts.
3. A way to rule out rising share prices, splits, new low-fee brokers and changed clocks. Each shifts exercise need or clientele without any change in inequality.

The Survey of Consumer Finances is triennial, so 2010, 2013 and 2016 are the only waves fully inside the seal that overlap the scout's quote history. Three points cannot carry this claim. The sign is also unclear: broader access could bring in thin-buffer traders while inequality is flat.

## 6. Literature

*Opened, targeted* = I pulled the full text and read the relevant sections. *Opened, extract* = the fetch tool read the document and returned passages. *Abstract* = abstract or catalogue page only. No return estimate was used to rank.

| Source | Access | Sample | Shows about sellers and cash | Does not show |
|---|---|---|---|---|
| [Battalio, Figlewski, Neal 2020](https://scholarworks.iupui.edu/bitstream/1805/18640/1/EBV%20Aug%2016%2C%202017.pdf) (2017 draft) | Opened, extract | 21 trading days, March 2010 | Bids below exercise value are common; few trades occur there. Cannot tell closing sales from new shorts | Seller type, account size or cash. **It excludes expiration day**, so it is not evidence on L1's event |
| [Bryzgalova, Pavlova, Sikorskaya](https://conference.nber.org/conf_papers/f163907/f163907.pdf) (April 2022 draft; published 2023) | Opened, targeted: s.2.3.1, Tables 25-26 | Nov 2019-Jun 2021 | Uses the Robinhood rule as a test. Retail-type trades lean to selling in the last hour of expiry day; other trade types do not. **Closest evidence for L1; the scout missed it** | Not split by ITM status or buying power; no price concession tested. Day traders closing out would look the same. Calls retail "cash-constrained" without account data |
| [Lopez Avila](https://fmai.memberclicks.net/assets/docs/Derivatives2025/Lopez.pdf) (working paper) | Opened, targeted | 2014-2022 | Small customers put much of their dollars in short-dated ITM calls on expensive stocks; read as affordability | Cash is inferred from *stock price*. The roughly $550 cutoff was estimated from the data. The text says ITM demand is higher above it in one place and falls in another |
| Bogousslavsky, Muravyev ([seminar page](https://hkubs.hku.hk/event/an-anatomy-of-retail-option-trading)) | Abstract | Not stated | Trader-level data: options used for exposure to high-priced stocks; average investor looks fairly sophisticated; little leverage-seeking | Cash or expiry sales |
| [Bauer, Cosemans, Eichholtz 2009](https://www.netspar.nl/wp-content/uploads/bauer07034.pdf) (working paper) | Opened, targeted | Dutch online broker, Jan 2000-Mar 2006, 68,146 accounts | Median account EUR 7,773, mean EUR 32,327, for all accounts | Wealth outside the account; expiry sales |
| [Poteshman, Serbin 2003](https://ideas.repec.org/a/bla/jfinan/v58y2003i1p37-70.html) | Abstract | 1996-1999 | Irrational early *exercise* by discount and full-service customers, none by large-house traders | Early exercise uses cash, so this points to mistakes, not shortage |
| [Jensen, Pedersen 2016](https://research-api.cbs.dk/ws/files/44936283/1_s2.0_S0304405X1630099X_main_1_.pdf) | Opened, targeted | OCC exercises Jul 2001-Aug 2010 | Funding and trading frictions can justify early exercise | "Customers" mixes retail and hedge funds |
| Pool, Stoll, Whaley 2008 | Catalogue page; no abstract | Not verified | Title only: failure to exercise calls | Everything else unverified |
| Li, Zhao, Zhong [2019](https://econpapers.repec.org/RePEc:eee:jbfina:v:106:y:2019:i:c:p:50-64), [2021](https://ideas.repec.org/a/eee/jbfina/v133y2021ics0378426621002090.html) | Abstract | Not stated | Minis: higher costs, limited attention | Buyers' cash |
| [Rantapuska 2006](https://efmaefm.org/0EFMSYMPOSIUM/2006/papers/76-EFM06%20-Rantapuska-Irrationality_in_Rights_Issues.pdf); [Rantapuska, Knupfer 2008](https://ideas.repec.org/a/oup/revfin/v12y2008i4p701-733.html) | Opened, targeted; abstract | Finland, 1995-2002, 18 issues | Small, inactive, foreign-based holders lose most. Poorer households exercising *later* "may be" liquidity constrained. Some brokers sell for silent holders | Bank deposits. Some "sales" are silence, not choice |
| [Holderness, Pontiff 2016](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2173543) | Abstract; full text not reached | US; dates not stated | About 64% participate; small, less sophisticated holders less likely; transfers larger when rights are *non*-transferable | Cash. Whether the text tests it is unverified |
| [Xia](https://acfr.aut.ac.nz/__data/assets/pdf_file/0008/928070/Shareholder-participation-and-wealth-transfer-in-rights-offerings_Qinqin-Xia.pdf) (working paper) | Opened, extract | Australia, Apr 2009-Dec 2022 | Retail participates less than institutions; financing limits mentioned in passing | Any cash test |
| [Coyne, Fadlon, Porzio](https://pages.ucsd.edu/~yfadlon/pdfs/MeasuringLiquidity.pdf) | Opened, extract | US tax data, 1999-2018, ages 45-59 | Households *do* pay a known penalty for cash; use rises after job loss | Bank balances. The penalty goes to government, so no buyer earns it |
| [Basten, Fagereng, Telle 2016](https://dnb.nl/media/lu0ahshf/christoph-20basten-20-20final-20version_tcm47-279031.pdf) (working paper) | Opened, extract | Norway, 1995-2007 | Households build safe assets before job loss and run down assets after | Forced discounts; not split by liquid wealth |

**Reading across.** Household liquidity need is real and measurable (retirement withdrawals). Mistakes and small stakes in rights and options are also real. I found **no study** joining the two: none measures a seller's cash and the price they accept against a deadline in either market.

## 7. One look for a missed transaction

**None qualifies.** Two were worth checking.

| Case | Attraction | Decisive blocker |
|---|---|---|
| Privatisation instalment receipts, e.g. Telstra's second sale | Standard listed claim, dated final call (2 Nov 2000), sold widely to the public, with US interim ADSs ([ANAO audit](https://anao.gov.au/sites/default/files/anao_report_2000-2001_20.pdf)). The trustee may sell a defaulter's shares | A handful of events, none verified as recurring now. The buyer inherits the call and stock risk. The audit extract reported no instalment defaults or holder cash |
| Retail futures closed before delivery | Dated broker deadline, standard contract ([IBKR](https://www.interactivebrokers.ca/en/trading/marginRequirements/physicalDeliveryLiquidationRules.php)) | The page ties closure to delivery not being allowed, not to lack of cash. The other side needs a futures margin account. Overlaps the general roll |

**Why the structure seems to rule it out.** Four things are needed together: a standard transferable claim, a dated deadline, a seller *verified* as cash-poor, and access for a small buyer.
- **Standard and liquid** means the seller can sell to anyone, so competition shrinks the discount and hides the seller.
- **Verified cash-poor** normally comes from a private file: a broker margin record, court petition or pawn ticket. Whoever holds the file is the intermediary, and takes the discount.
- **Protection rules** often make a household's most needed claims non-transferable (benefits, savings bonds, retirement accounts).

The seller is either visible to a middleman or anonymous in a market. This is an inference from the cases reviewed, not a proof.

## 8. View, next step and log

**L1 is a general liquidity trade.** The constraint is real, rule-based and dated, but it sits in the account and the contract. **L2 is a general liquidity or inattention trade.** Its holders own the asset that could fund the call. Under the directive, both belong in the separate "general liquidity" class.

**What would change my view:** broker records permitting design A with wealth outside the account, or register evidence for design E. Neither is free or open to this project as far as I could find.

**Cheapest next fact:** merge the two 2018 FINRA Foundation files. If option owners have ample buffers, the household story for L1 loses its premise. If they do not, that supports the premise only, not a price effect or a trade. I would not pay for option quotes first.

### Search log, all 2026-12-21
| Step | Result |
|---|---|
| Read PROTOCOL.md, directive.md, desk_rejected.yaml, three scout memos | Done |
| Below-value option sales; exercise failures; retail option accounts | Battalio et al., Bryzgalova et al., Lopez Avila, Bauer et al. opened; Bogousslavsky-Muravyev, Poteshman-Serbin abstract; Pool et al. catalogue only |
| Mini options | Two abstracts, Fidelity FAQ, exchange notice, MIAX alert |
| Rights non-participation | Rantapuska, Xia opened; Holderness-Pontiff and Rantapuska-Knupfer abstract |
| Household liquidity and asset sales | Coyne et al., Basten et al., Norges Bank opened |
| Broker expiry rules | Robinhood, IBKR, Moomoo, Schwab, Fidelity. Current rules only. Schwab and Fidelity pages gave general statements, not firm procedures |
| Household surveys | FINRA 2015 and 2018 reports, 2018 questionnaires and method note; SCF 2017 article extract |
| India physical settlement; Spanish scrip rights; instalment receipts; futures delivery | One search each |

**Failures.** Au Yong et al. (Melbourne): bot page, not pursued; I rely on the securities scout's reading. NBER PDF for Coyne et al. and the PwC India note: 403; other open copies used. Holderness-Pontiff: the PDF link returned only the abstract page. The Indianapolis repository failed a certificate check by direct download, so I used the fetch tool's stored copy. ANAO direct download failed; fetch tool used.

**Exposure to outcome-type information, none used to rank.** Rantapuska's Table 6 (rights price deviations by named Finnish issue, 1995-2002) was displayed, as were loss or performance figures in Bryzgalova et al. and Lopez Avila, whose samples run past the seal. I used those two papers only for who trades and when. The Xia extract included wealth-transfer averages. No quotes, trades or prices were retrieved from any market data source.

**Not verified.** Broker rules before March 2019; whether broker sales use market orders; the survey merge key and terms; tax and same-day-sale treatment of exercised stock by broker; mini delisting dates outside MIAX.

**Repository.** `uv run lab status` was not run: no environment was installed, and running it would have created files in a repository this assignment treats as read-only. Nothing there was changed.
