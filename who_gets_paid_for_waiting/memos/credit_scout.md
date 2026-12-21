# Credit scout memo: who sells a payment claim, who needs cash, who gets the discount

Written 2026-12-21. Seal applied; accidental exposures are logged at the end. Nothing was bought, registered or messaged.

## Bottom line

**No verified count. No candidate survives.** Under the protocol no candidate shows all three of: a seller short of cash, a purchase a $3,500 account can make, and a signal visible before acting.

- **Closest on access:** county property tax certificate auctions. Decisive blocker: the county sells because statute tells it to, at the full tax bill. The cash-short party is the property owner, who borrows rather than sells. The buyer's return is payment for lending and waiting, not a resale discount.
- **Best alternative:** secondary brokered CDs. A retail holder who needs cash generally has to sell, and a retail buyer can buy. Blocker: the buyer sees only the dealer's marked-up offer, cannot tell why the CD is for sale, and has no lawful free history of offers.
- **Clearest household seller:** structured settlement payees. An intermediary takes the court-approved purchase, and the retail resale seen starts around $10,000.

## Candidate table

| # | Seller (current holder) | Constraint | Information source | Instrument | Exit / eventual cash | Who captures the discount | First decisive blocker (source) | Status |
|---|---|---|---|---|---|---|---|---|
| C1 | County tax collector | Statutory sale date; no household cash constraint on the seller | Delinquent list and sale notice | Tax certificate or lien (FL, AZ, IA) | Owner redeems; else tax deed or foreclosure; or private assignment | Lowest-rate bidder; owner pays the interest | No cash-short seller; no discount to face ([Fla. Stat. 197.432](https://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0100-0199/0197/Sections/0197.432.html)) | fails |
| C2 | Retail brokered CD holder | No early withdrawal except death or incompetence | None before the offer appears | FDIC-insured CD, $1,000 units | Bank pays at maturity | Dealer (mark-up, bid-ask); buyer gets what remains | Seller pressure not observable ([Fidelity CD disclosure](https://www.fidelity.com/bin-public/060_www_fidelity_com/documents/fixed-income/cddisclosure.pdf)) | fails |
| C3 | Structured settlement payee (household) | Wants lump sum before scheduled payments | Court petition (contains private data) | Court-ordered assignment of payments | Annuity insurer pays on schedule | Factoring company, then dealer commission | Retail resale typically $10,000 minimum ([dealer FAQ](https://secondaryannuities.com/sma-faqs/)); direct purchase needs a court order or a 40% excise applies ([26 USC 5891](https://www.law.cornell.edu/uscode/text/26/5891)) | fails |
| C4 | Lottery prize winner | As C3 | Court file | Court-ordered prize assignment | State lottery instalments | Specialist buyer | Court order for each assignment ([Fla. Stat. 24.1153](http://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0000-0099/0024/Sections/0024.1153.html)) | fails |
| C5 | Note investor (LendingClub, Prosper) | May need cash before loan matures | Platform listing | Borrower-payment-dependent note | Borrower pays | Platform investors | Markets closed: [Folio ended for LendingClub 28 Aug 2020](https://www.sec.gov/Archives/edgar/data/1409970/000140997020000981/fwpasfiledon8620.htm); [Prosper's closed 2016](https://www.americanbanker.com/news/marketplace-lending/prosper-shuts-down-the-secondary-market-for-its-loans-1091729-1.html). Also a closed theme (consumer lending) | fails |
| C6 | State payee holding an IOU (California 2009) | State paid in paper; payee needed cash | Controller and SEC notices | Registered warrant | State redeems | Bank or secondary buyer | Not repeatable: one verified episode, 2 Jul to 4 Sep 2009 ([SEC](https://www.sec.gov/investor/pubs/californiaiou-alert.htm), [Treasurer](https://www.treasurer.ca.gov/news/releases/2009/20090813.pdf)) | fails |
| C7 | Illinois state vendor | State pays late | Vendor's own invoices | Receivable plus late-payment penalty | State pays invoice and penalty | Qualified Purchaser (advances 90%, takes penalty) | Seat requires an approved purchaser with a minimum purchase commitment ([74 Ill. Adm. Code](https://www.ilga.gov/commission/jcar/admincode/074/074009000001250R.html), [CMS](https://cms.illinois.gov/about/vendorpayment/vppeligibility.html)) | fails |
| C8 | Small-lot corporate or muni holder | May sell to raise cash (household link not shown) | Trade tape | Bond | Coupon and maturity, or resale | Dealer | Data use: FINRA terms bar bots, databases and AI use ([FINRA terms](https://www.finra.org/investors/terms-use)); EMMA bulk access already ruled out (closeout DR08) | fails |
| C9 | Trade creditor in a bankruptcy | Cannot wait for the estate | Claims register | Transferred claim | Estate distributions, date unknown | Claim-trading firms | No known payment date or standard unit; transfer is legal ([FRBP 3001(e)](https://www.law.cornell.edu/rules/frbp/rule_3001)). No retail venue verified | fails |
| C10 | Holder of federal benefit, refund or savings bond | Needs cash | n/a | n/a | n/a | n/a | Not transferable: [Social Security](https://www.law.cornell.edu/uscode/text/42/407), [VA](https://www.law.cornell.edu/uscode/text/38/5301), [claims on the US](https://www.law.cornell.edu/uscode/text/31/3727), [EE/HH bonds](https://www.law.cornell.edu/cfr/text/31/353.15) | fails |

## Terms by candidate

| # | Transferable? | Minimum | Servicing / recovery | Operating? | Seller pressure seen before purchase? | Rights to records |
|---|---|---|---|---|---|---|
| C1 | Yes: [FL 197.462](https://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0100-0199/0197/Sections/0197.462.html), [AZ 42-18118](https://www.azleg.gov/ars/42/18118.htm), [IA 446.31](https://www.legis.iowa.gov/docs/code/2012/446.pdf) | No statutory floor found; one parcel's bill; deposit (10% in the county pages opened) | Collector services. FL tax deed after 2 years, void after 7; AZ foreclosure after 3, limit 10 | Yes | Delinquency yes; bidder or seller cash no | Statutes and county notices readable; LienHub and Arizona auction sites refused automated requests (403); their terms unread |
| C2 | Secondary sale through a dealer, no market obligation | $1,000; $1 per CD secondary fee ([Fidelity](https://www.fidelity.com/fixed-income-bonds/cds)) | Broker custody; FDIC within limits | Yes | No | [Fidelity terms](https://fidelity.com/terms-of-use): no automated or repeated access, no copying, purge third-party content when access ends; AI use not addressed |
| C3, C4 | Court order; later resale of acquired rights falls outside the 5891 "factoring" definition. Some states license buyers ([Maryland: registration, $2,000 fee, $100,000 bond or deposit](https://oag.maryland.gov/i-need-to/Pages/structured-settlement-transferee.aspx)) | Dealers: [typically $10,000](https://secondaryannuities.com/sma-faqs/); another [typically $50,000 to $500,000](https://www.immediateannuities.com/secondary-market-annuities/) | Insurer pays; [SEC/FINRA](https://www.investor.gov/news-alerts/investor-bulletins/pension-or-settlement-income-streams): illiquid, commissions of 7% or more possible | Dealer pages live | No (only via court files with private data) | Not collected |
| C5 | Closed | n/a | n/a | No. One search found no open US retail market for consumer notes; not exhaustive | n/a | n/a |
| C6 | Negotiable | Face of warrant | State General Fund | No | Public notice of IOUs; individual need no | Public releases |
| C7 | To Qualified Purchaser only | Program-set commitment | State pays | Program page live; current activity unverified | No | n/a |
| C8 | Yes | About $1,000 (unverified for munis) | Trustee | Yes | No | Restricted |
| C9 | Yes | Unverified | Estate | Yes | Partly | Court records; unreviewed |

Also considered: pawn needs a licence or a resale business (outside mandate, unverified); commercial invoice platforms were not researched to source level.

## Best candidate: county tax certificate auctions (C1)

**The four parties.** Obligor: the delinquent property owner. Seller: the county. Intermediary: the auction platform. Buyer: the winning bidder. The county is not short of cash in any observable, event-specific way, and the winner pays the taxes and costs in full.

**Mechanism in venue rules.** Florida awards each certificate to whoever accepts the lowest interest rate; unsold ones are struck to the county (197.432(6)) and can be bought later by anyone ([197.4725](https://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0100-0199/0197/Sections/0197.4725.html)). Redemption carries a minimum 5% unless the winning bid was zero ([197.472](https://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0100-0199/0197/Sections/0197.472.html)). Arizona sells in February ([42-18112](https://www.azleg.gov/ars/42/18112.htm)), bidding down from 16% ([Pima booklet](https://www.to.pima.gov/static/files/TaxLienSaleBooklet.pdf)). Iowa sells on the third Monday of June, bids down the ownership share, pays 2% a month and breaks ties at random ([446.7, 446.16, 447.1, 2012 edition](https://www.legis.iowa.gov/docs/code/2012/446.pdf)). Florida bids start from 18% ([197.402(3)](https://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0100-0199/0197/Sections/0197.402.html) shows that rate on delinquency). The statutory rates are ceilings, not expected returns.

**Who else is there.** Banks and hedge funds have owned or financed certificate buyers; one bought through 17 affiliated entities in a Pinellas sale ([NCLC 2012, pp. 16-18](https://www.nclc.org/wp-content/uploads/2022/09/tax-lien-sales-report.pdf)). Pima applies a one-entity-one-registration rule.

**Household link.** [Anderson and Dokko](https://www.federalreserve.gov/econres/feds/liquidity-problems-and-early-payment-default-among-subprime-mortgages.htm) (subprime loans originated 2000 to 2007) use property tax due dates to show that lump-sum bills reduce borrowers' liquidity and affect default. That supports who ends up owing, not what a certificate costs.

**The one way this could still be a liquidity trade (untested).** "Where more owners cannot pay by the same deadline, more certificates chase a slow-moving pool of bidder cash, so the winning rate is higher than for comparable parcels in low-pressure county-years." That is scarce bidder capital, not a constrained seller. Placebo: county-held certificates bought months later should show no deadline effect. Abandon if rates do not move with the volume offered. It needs bid rates, which are sealed here, and it would be a change from the directive's question.

**Trace** (`data/credit_event_trace.csv`). Frame, fixed by what I could retrieve: online sales by Alachua County FL. 2007 was its first. This is one county, not an exhaustive earliest-event search.

| | Record | Public | Retail action | Deadline |
|---|---|---|---|---|
| E1 | [2007 Tax Certificate Sale](https://alachuacounty.us/Depts/Communications/Documents/comm_update/Update-2007-05-11.htm), "First ever Internet Tax Certificate Sale" | 11 May 2007 | Bidding from 15 May to 9:00 on 31 May (page says "Wednesday"; it was a Thursday). 10% pre-deposit | Owner payment by 17:30 on 30 May, Eastern |
| E2 | [2008 sale, 2007 taxes](https://alachuacounty.us/Depts/Communications/Documents/comm_update/Update-2008-04-25.htm) | 25 Apr 2008 | 14 May to 30 May 9:00. 10% pre-deposit | Owner payment by 17:30 on 29 May |
| Near miss | [New York City 2012 lien sale](https://comptroller.nyc.gov/wp-content/uploads/documents/NYC_TaxLienReport_v8.pdf): liens go to a trust financed by institutions | May 2012 report; 90/60/30/10-day notices | None for retail | Owner action by 17 May 2012 |

E1 and E2 pass retail access, public signal, dated obligor deadline and cash source. They fail a strict reading of "the holder faces a dated cash decision", so **eligible events under the protocol are zero**. The near miss is illustrative; I did not show it is the first one.

**Cash clock.** Deposit, then full payment (within 48 hours of notice under FL 197.432(7)); certificate then issues. No further call unless the holder chooses to apply for a tax deed, which requires paying other certificates and costs. Exit date is unknown: redemption can come any day or never. Redemption money reaches the holder within 15 business days (197.472(5)).

**Outcome data (documentation only).** FL 197.432(9) requires a "list of tax certificates sold" with date, rate bid and amount. It also holds owner names, which would have to be stripped. Historical completeness, vintage and reuse rights are unverified.

**Count.** Ceiling from `code/credit_count.py`: 181 county auctions a year across FL, AZ and IA (county totals are from general knowledge, not a source opened here), 5.5 years to 1,000 if each were independent. Clustered by state deadline there are 3 a year, 333 years. Dropping Iowa leaves 82 auctions in 2 windows. Bets with a cash-short seller: 0.

**Hurdle.** Loss can be the whole certificate (worthless parcel, bankruptcy). If the $250 strategy cap is applied to principal, deployment is $250 and earning $100 needs 40% net a year, above every statutory maximum cited. If the director accepts a modelled loss across many certificates with $3,500 deployed, the figure is 2.9%. That choice changes the answer on economics. Fees at 1.5x: Florida's $6.25 redemption fee is 3.75% of a $250 certificate; Arizona's maximum $10 processing fee is 6%. Iowa charges $100 to assign a certificate.

**Closed-list note.** The protocol keeps "mandatory tax sales" closed without new evidence. If that phrase covers county tax sales, C1 is closed regardless. I brought no new evidence on seller pressure.

## Best alternative: secondary brokered CDs (C2)

**Transaction.** A holder who needs cash asks the broker to sell; withdrawal is generally allowed only on death or adjudicated incompetence. The firm may make a secondary market but need not ([disclosure](https://www.fidelity.com/bin-public/060_www_fidelity_com/documents/fixed-income/cddisclosure.pdf); [SEC bulletin](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/investor-bulletin-brokered-cds); [NASD 02-69](https://www.finra.org/rules-guidance/notices/02-69)). Another retail account can buy at the offer, in $1,000 units, and the bank repays at maturity with FDIC cover within limits.

**Why it is attractive.** Credit risk is mostly removed, so a shortfall against a matched new-issue CD would be close to a pure liquidity effect. Three units fit the account, and worst-case loss on an insured CD held to maturity is small relative to principal (price above par and call terms still matter).

**Why it fails now.**
1. The dealer stands between the two households and takes a mark-up. No rule or page I opened lets a retail buyer post a bid to the seller (limit orders: unverified).
2. An offer below par mostly reflects rate moves. Nothing shows the seller was forced.
3. No free, permitted history of offers found. Brokered CDs are generally bank products, not securities; I infer they are outside TRACE (unverified). Broker terms bar automated or repeated collection and require purging third-party content.
4. No evidence found on who sells them or whether thinner buffers matter.
5. To earn $100 on $3,000 needs about 3.3 points a year above the best new-issue CD of like term, after the $1 per CD fee.

**What would change it.** A licensed, timestamped history of secondary CD offers with sale reason (survivor, forced, other), or a venue where retail can bid. The same test could use a calendar pressure window such as the April tax deadline as a placebo-checked signal; that is a general liquidity trade unless the household gradient is shown.

Related lead for the director, not pursued: [Feldhütter 2012](https://ideas.repec.org/a/oup/rfinst/v25y2012i4p1155-1206.html) measures corporate bond selling pressure as small-trader versus large-trader prices (sample dates not stated on the page opened). It shows how pressure can be identified, not that households are the sellers.

## Search log (all 2026-12-21)

**Opened (full or targeted extract):** FL 197.402, .432, .462, .472, .4725, .482, .502; FL 24.1153; AZ 42-18112, -18114, -18116, -18118, -18121, -18122, -18151, -18201, -18208; Iowa ch. 446 and 447 (2012); Pima booklet; Escambia buyer page; Alachua updates 2007 and 2008; NYC lien sale archive page and Comptroller report (few lines); Polk County IA buyer page; investor.gov (two bulletins); Fidelity disclosure, CD page, terms; Schwab CD article; NASD 02-69; SEC California IOU alert; Pillsbury IOU note; Treasurer release 13 Aug 2009; LendingClub FWP; American Banker (Prosper); FINRA terms; 26 USC 5891; NY GOL 5-1701; Maryland AG page; US Code and CFR sections in C10; FRBP 3001; Illinois rule and CMS page; dealer pages; annuityadvantage brochure; Wikipedia annuity page; NCLC 2012 (buyer paragraphs); Anderson-Dokko abstract and sample years. Several WebFetch pages were stored copies.

**Search snippet only:** Georgia film tax credit transfer (excluded: seller is a production company, buyer needs Georgia tax liability); Grant Street online-auction release was opened but not used (2009, later than E1).

**Failures:** web.archive.org unreachable through the proxy (so no archived county pages, and no earlier-vintage search). 403: LienHub pages and robots.txt, arizonataxsale.com, Pinal legal calendar, Jacksonville Daily Record, Kitces, ThinkAdvisor, NAIC, California Controller sample letter. 404: older Pima booklets, a WealthManagement article, GovEase terms. Alachua 2003 to 2006 weekly updates for April and May that loaded showed no certificate-sale item.

**Deliberately not opened** (owner names or results): Marion County 2011 sale advertisement, Business Observer 2012 notice, NYC lien sale lists, Escambia 2011 sale results.

**Accidental exposure to protected or private material; none used:**
- Alachua 2008 notice printed the prior (2007, i.e. E1) sale's total proceeds and certificate count. The 2007 page has a similar prior-year line that I filtered from display.
- NCLC report showed a 2009 sponsor return estimate for a securitised lien bond.
- The annuity brochure made a qualitative claim that resale yields exceed new annuities.
- The Wikipedia annuity page named private investors in disputes and one purchase amount; not recorded.

**Scope note:** I did not run `uv run lab status` or read SPEC.md; the task limited repository access to `closeout/desk_rejected.yaml`.

**Files:** `code/credit_fetch.py`, `code/credit_count.py`, `data/credit_count_output.txt`, `data/credit_event_trace.csv`. Rerun: `cd /mnt/project-files/patient-buyer/code && python3 -I credit_count.py`.
