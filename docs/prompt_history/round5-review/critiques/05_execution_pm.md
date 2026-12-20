# Critique 05: Execution-focused portfolio manager (small independent book)

## Verdict
Round 4 was honest: it killed R4-L and R4-M on arithmetic before touching an outcome and did not loosen its controls to rescue a card. But its mandatory card could never become a trade: R4-L had no market stage, so even a pass would have given a trader nothing to buy or sell. My direct answer to the main question is **none**. Sorted by trade path: themes with a cheap, liquid instrument (sector ETFs, a few large caps) are one or a few time series and die on power; themes with many units (states, industry-by-state cells) have no instrument and die at the trade path whatever their power. The middle ground, single-name events on consumer firms, needs paid prices and still collapses to a few effective units, because who the customers are is measured at category level, not firm level. Close the programme; the one paid option that matters is firm-level customer-income data, price not public.

## What Round 4 got right
- Power on the real exposure vector and real noise before any outcome load; 8.1 effective industries reported, not 8,788 cells (`round4/power/R4-L/`).
- R4-M priced as one time series: `14.8 / SR^2` in `round4/power/R4-M/years_needed.json` is right ((3 + 0.84)^2 = 14.75); median 492 years.

## Top flaws or risks in Round 4
1. **The mandatory card had no trade path.** R4-L is "market stage: no, claim level 3" (report table). Spec v5 section 7 would have let it spend alpha slot 4 of 5 on a result no trader can act on, against the owner's goal of "an edge an independent researcher can trade".
2. **The costed proposal misprices its own cheapest item.** `report_4.md` item 2 and `round4/proposal/sources.md` quote Norgate at "USD 270 to 787.50" for "survivorship-free US daily stock prices with delisted securities". I fetched the public page on 2026-12-17. The USD 270 (Silver, 10 years) and USD 360 (Gold, 20 years) tiers exclude delisted securities. Delisted coverage starts at Platinum, USD 630 per year (from 1990), and Diamond is USD 787.50 (from 1950). The survivorship-free floor at Norgate is therefore USD 630, not USD 270. Licence terms for AI processing remain unverified.
3. **Nobody asked at what level the inequality variable varies.** R4-L fell from 242 industries to 8.1 effective units (business support services 32 percent of weight) because exposure is industry-level. R4-F and the costed earnings-announcement design share that structure: firm outcomes, category-level customer mix. The report's "events, not one spread, are the unit" is true only for the noise; the proposal implies far more power than it buys (see E).
4. **No borrow or capacity fact was ever verified** (correctly, as nothing was gated). So there is no evidence that inequality-sorted short legs (dollar stores, subprime lenders, rent-to-own) are borrowable at retail size; these are the squeeze-prone names flagged in Round 4 critique 05, flaw 3.

## Candidate free-data themes considered

**A. Industry or sector return spread by customer income (French 49 or sector ETFs).** Unit: one spread, so one time series. Anchor: none clean; the 2 percent per year used in R4-M is a smallest effect of interest. Power: R4-M shows a Sharpe of 2.22 is needed within 36 months; the realistic Sharpe is 0.17 before haircuts. Licence: the French library is usable but may not be redistributed (per brief). Trade path: excellent. XLY/XLP/XRT-type ETFs, tight spreads, no borrow problem, T1 or T2. **Fail on power.**

**B. State-level macro incidence (Round 3 style, 50 states; QWI or LAUS).** Units: up to 50 states; Round 3 showed one such test can be powered. Licence: public domain. Trade path: none. State munis are the only state-specific instrument; single-state muni ETFs exist for only a few states (unverified), each one series, and retail odd-lot muni round trips cost more than any plausible spread move (unverified magnitude). **Fail at trade path, regardless of power.**

**C. Labour incidence (R4-L and variants by age, wage or occupation).** Power: failed, with 8.1 effective industries. Trade path: none by construction. **Fail at both.**

**D. Consumer lenders and dollar-store or low-income retailer baskets (e.g. subprime auto, card issuers, dollar stores).** Units: 10 to 20 names on one common factor, effectively one or two series. Trade path: large caps fine; mid-cap subprime shorts carry borrow and squeeze risk, and borrow history is licensed. Free prices: none cleared. **Fail on power and on data.**

**E. Earnings-announcement reactions of consumer firms, sorted by customer income mix (the costed design).** Treatment unit: spending category, with income-quintile shares from the BLS Consumer Expenditure Survey (public domain, approved BLS contact). Noise unit: firm-quarter. Because low-income demand news moves all exposed categories together, the honest test is a Fama-MacBeth series of quarterly slopes. Arithmetic: a forward window of 8 quarters gives df = 7. The one-sided p for z = 3 is 0.00135, which gives a t critical value of 4.47 (my simulation). 80 percent power then needs a noncentrality of about 5.6. That is a per-quarter slope Sharpe of 5.6 / sqrt(8) = 1.98, or about 4.0 annualised. Stretching to 12 quarters (df = 11, critical value 3.86) still needs a per-quarter Sharpe of 1.41, about 2.8 annualised, and 12 quarters plus filing lags overruns 36 months. No external anchor exists for an "inequality underreaction" at announcements. Data: firm prices are not free and licence-clean, and EDGAR has no approved contact. Trade path if it passed: good. Large and mid caps, IBKR Pro tiered USD 0.0035 per share, USD 0.35 minimum (verified), event-window round trip 10 to 20 bp (unverified); about 1,600 round trips a year is fine at USD 100k to 1M under a 1 percent ADV cap. **Fail on power and data. Trade path passes.**

**F. Dated policy events (SNAP changes, state minimum-wage steps, tax-credit expiries).** Federal events in 36 months: perhaps 1 to 5 (unverified). State minimum-wage steps are many, but listed firms are not state-specific. **Fail on power (federal) or trade path (state).**

## If none: the smallest paid or approval-only option that changes the answer
Prices below are from public pages I fetched on 2026-12-16/17. No contact, login or trial was made.

| Option | Public price | What it buys | Changes the answer? |
|---|---|---|---|
| SEC EDGAR contact approval | Free (owner action; sec.gov states a 10 requests per second limit and a declared User-Agent) | Filing timestamps (8-K item 2.02 earnings dates), XBRL fundamentals, SIC codes, and 10-K text where firms describe their customers' income | Enables the R4-F fundamentals leg; no prices |
| EODHD "Historian" EOD All-World | USD 19.99 per month or USD 199 per year, labelled "Personal use" | 30+ years of EOD prices; its delisted page says "Delisted tickers are available in any of our packages", mostly from 2000 | Cheapest survivorship-aware price feed. The personal-use licence for AI agent processing is unverified. Earnings calendar only on the USD 599.90 or 999.90 per year plans |
| Norgate Platinum | USD 630 per year | Delisted US securities from 1990 | Same role; licence unverified |
| Sharadar bundle | Price not shown on the page I read (unverified) | Survivorship-free prices and fundamentals | Same role |
| Firm-level customer income or card-panel data (e.g. Placer.ai, Numerator, Consumer Edge) | Price not public (unverified; my desk experience says five figures or more) | Firm-specific customer income mix, so treatment varies across hundreds of firms, not about 20 categories | **This is the only option that changes the effective-unit count** |

The cheapest stack, EDGAR approval plus EODHD at about USD 199 per year, makes candidate E buildable but does not change the answer: effective units stay at about 8 quarterly slopes. A partial free route with EDGAR (10-K text describing core customers' income) gives perhaps a few dozen firms (unverified), too few and author-selectable. Close the programme; reopen only if the owner obtains a price for firm-level customer data and chooses to buy it.

## Must-have clauses (for a close-out report, or a Round 5 prompt if the owner reopens)
- "No card receives an alpha slot unless it names, before Gate 1, a listed instrument a USD 100k to 1M retail account can trade (ETF, index future, or large or mid-cap single name), with its tier, costs at 1x/2x/3x and borrow assumption. Mechanism-only (claim level 3) cards are exploratory and never registered."
- "The power gate states the unit at which the inequality variable varies, and counts effective units at that level and per period, not by securities or events. If treatment is industry or category-level, the confirmatory statistic is the per-period cross-sectional slope, and power uses the number of forward periods."
- "Costed proposals quote the tier that delivers each claimed feature, with URL and date: survivorship-free at Norgate starts at USD 630 per year, not USD 270."
- "Close-out statement: free, licence-clean data supports either tradeable instruments with one or a few time series, or many units with no instrument. No in-mission design satisfies both within 36 months at z above 3. Market-level tests run with power: zero."
- "The only paid input that changes effective units is firm-level customer income data. The owner obtains its price; the lab does not contact vendors. Cheaper price feeds (EODHD about USD 199 per year, Norgate USD 630 per year) are listed as enabling but not sufficient."
