# Round B opening, Agent B: the contract side

Read 2026-12-17. Web search, trackers and papers only; no venue APIs, no kalshi.com. Tracker figures are unchecked. Odds are judgement.

## Short answer

Closer to an honest no than a yes. Thesis-sensitive contracts are numerous in two places only: earnings-call word markets (Kalshi) and earnings-beat markets (Polymarket). Both count only if the signal differs by company. One national stress series gives about four independent looks a year: the old lab failure again.

## Inventory

| Family | Venue | Settles on | Independent events a year | Liquidity reported | Thesis view |
|---|---|---|---|---|---|
| Unemployment rate ladder | K | BLS first print | 12 | 63k to 1.27m contracts a release [1] | Youth and entry-level rates lead headline. Weak |
| Payrolls, temp-help jobs | K | BLS | 12 (same day as above) | Temp-help 496 to 3,903 [1] | Temp help is a low-wage lead. Too thin |
| Initial and continuing claims | K | DOL | 52 | 2k to 135k [1] | Little. Tracker says actual fell below market middle 49 of 68 weeks; generic, not thesis |
| Retail sales | K | Census advance | 12 | 6k to 28k [2] | K-shape: top earners carry the total. Weak sign |
| Consumer sentiment (Michigan) | P | Survey print | 12 (unverified whether preliminary too) | Unknown | Lower-income sentiment leads. Unverified |
| Real hourly earnings, youth unemployment | K | BLS | 1 each a year | 10.7k contracts; USD 26.5k [3][4] | Direct thesis. One-offs |
| Information-sector layoff rate (JOLTS) | K | BLS first print, ties settle No | 12 | 0 to 89k [5] | AI displacement. Market was right 31 of 49, Brier 0.25: no skill shown |
| Tech and white-collar layoffs versus 2025, AI as top job-cut reason, company headcounts | K | Layoff trackers, filings (unverified) | About 5 to 20, mostly annual | USD 31m on tech layoffs [6] | Direct thesis. One-offs, heavily watched |
| GDP, recession, Fed decision and path, state industry jobs [7] | K, P | BEA, FOMC, BLS | 4, 1, 8, 17 (annual) | Large | Weak or killed in round A |
| Gas (daily to yearly, state), eggs, groceries | K | AAA, BLS | 52 weekly, overlapping | Unknown | Costs hit the poor, but price is not a distribution variable |
| Tariff cheques, tax, student loans, SNAP, federal minimum wage | K, P | Official action | One-offs. Tariff-cheque rungs all settled No [8] | 518k open interest [8] | Policy response. No count |
| 2026 ballot measures | K | Vote counts | 139 markets, 39 states, every two years [9] | Unknown | Minimum-wage subset is a handful (unverified) |
| Company results ladders (for example Walmart US comparable sales) | K | Company report | Tens a quarter | USD 52 total on one ladder [10] | Direct. Dead on liquidity |
| Earnings beats | P | EPS against a stated threshold | About 1,300 a year (686 contracts, 417 tickers, six months) [11] | Median USD 4,532 a contract [11] | Low-income-exposed firms |
| Earnings-call word markets | K | Word said on the call | About 500 calls a year, 13 words each (691 calls, 225 firms to November 2026) [12] | About USD 1k to 8k a word on a dollar-store call [13] | Words such as "consumer spending", "recession", "tariff" |
| Gini, poverty rate, median income, consumer credit, delinquencies, wage growth by tier | none found | | 0 | | Not listed anywhere I could find |

K is Kalshi, P is Polymarket. The US-regulated Polymarket venue lists economics and weather and is open in New York; earnings markets unconfirmed there [14].

## Where a thesis view and counts might coexist

**1. Earnings-call words on consumer-facing firms (Kalshi).**
- A November 2026 paper: public text beats the price a week before the call. Plus 5.4 cents a contract after fees, t of 3.7, 1,154 trades on 291 calls [12]. That edge is text, not the thesis.
- Thesis version: does a firm's low-income customer share, times current low-income stress (subprime delinquencies, SNAP changes, bottom-tier wage growth), predict stress words beyond price and the firm's own word history?
- Count (unverified): 50 consumer firms, four calls, one to three stress words. About 200 calls, 300 to 400 contracts a year.
- Power: standard deviation about 0.42 a contract. With 200 calls a year and a 4 cent edge, z is about 4 / 42 × √200 = 1.3 a year. With two years of history, about 1.9. Words on calls in the same season move together, so the true figure is lower. Reaching z of 3 needs about 9 cents.
- Round A's objections (pilot, geofence risk) stand.

**2. Earnings beats for low-income-exposed firms (Polymarket).**
- Papers: well calibrated near release, no long-shot bias, about 75 percent beat rate, peer news partly priced [11][15].
- Thesis version: stress index times customer mix predicts beat or miss for dollar stores, discounters, subprime lenders, pay-later firms, fast food.
- Count (unverified): 40 firms × 4 = 160 a year. Standard deviation 0.43. A 4 cent edge gives z of about 1.2 a year. History starts September 2025.
- Sign unclear: trade-down helps discounters. New York access unverified. A cousin of the rejected retailer equity events.

**3. Pooled distribution-sensitive releases (Kalshi).**
- Unemployment, retail sales, sentiment, information-sector layoffs: about 50 to 60 clusters a year beyond claims. Standard deviation 0.5. A 5 cent edge gives z of about 0.75 a year. Underpowered.
- The information-sector layoff market shows no skill, but 12 thin events a year.

## Falsifier

For each: fit price plus headline consensus plus own history first. Add the distributional variable. If it does not improve out-of-sample Brier score, clustered by call or release and by season, the thesis adds nothing and the path dies. For 1 and 2 the variable must differ by firm; if only the national series matters, count seasons, not contracts.

## Odds (judgement)

- Path 1 reaches z of 3 on a sealed sample from the thesis variable alone: about 5 percent. From text plus thesis: about 15 percent, but then it is mostly not the thesis.
- Path 2: about 4 percent.
- Path 3: about 2 percent.
- Any thesis-reliant edge testable within a year: about 8 percent.
- Kalshi data terms (verdict.md) still block agent-run backtests of 1 and 3.

## Sources (read 2026-12-17, fetch summaries)

1. predictionscout.com/research/jobs-report-prediction-market-accuracy/
2. predictionscout.com/research/retail-sales-prediction-market-accuracy/
3. predictionscout.com/research/productivity-real-wages-prediction-markets/
4. probsee.com/predictions/event/kalshi/kxyouthun-26dec04
5. predictionscout.com/research/tech-layoff-rate-prediction-markets/
6. fastcompany.com/91593769/prediction-markets-let-you-bet-on-layoffs-do-the-masses-think-your-company-is-next
7. predictionscout.com/research/state-industry-jobs-prediction-markets/
8. oddsshopper.com/articles/prediction-markets/tariff-stimulus-checks-model-verdict
9. predictionscout.com/research/ (index)
10. probsee.com/predictions/event/kalshi/kxwmt-27mayuscomp
11. afajof.org/management/viewp.php?n=271488
12. arxiv.org/abs/2611.41813
13. frenzycap.com/predictions/event/kalshi/KXEARNINGSMENTIONDOLLARGENERAL-26DEC03
14. predictionmarketspicks.com/learn/is-polymarket-legal-in-new-york
15. fa-mag.com/news/can-prediction-markets-beat-wall-street-analysts--the-evidence-says-yes-and-by-a-lot-87889.html
