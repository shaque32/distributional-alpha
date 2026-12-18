# Opening D: feasibility audit (hostile skeptic)

All web facts read 2026-12-17. Most pages were read through a fetch tool's summary, so the owner should re-read any page before relying on it. API facts were confirmed by eight unauthenticated requests to Kalshi and three to Polymarket.

## Facts table

| Topic | Fact | Source |
|---|---|---|
| Kalshi in New York | Open to NY adults today, but under attack. Federal court refused to block the state gaming commission (7 Jul 2026, sports contracts). The state sued on 31 Jul 2026 to stop Kalshi's operations and claw back gains. Appeals court refused relief 3 Nov. A state judge barred sports contracts for under-21s on 1 Dec; next hearing 8 Jan 2027. | shb.com/intelligence/newsletters/securities-litigation-client-alert/2026/schleppenbach-sdny-kalshi-ruling; totalis.trade/blogs/prediction-markets/is-kalshi-legal (a competitor's blog); insurancejournal.com/news/east/2026/11/24/893387.htm |
| Polymarket | The US-regulated venue is reported as operating in NY (CBS Sports, 15 Dec). The international site is closed to US persons (unverified this session); its data is still readable. | cbssports.com/prediction/news/prediction-market-legal-states/ |
| Other venues | Robinhood routes to Kalshi, ForecastEx, Rothera and Crypto.com; NY not on its restricted list. ForecastEx via a broker: about 1 cent a contract, no selling (close by buying the other side). PredictIt: politics only, USD 3,500 cap, 10% fee on profits; its exchange approval status is reported inconsistently. | robinhood.com/us/en/support/articles/event-contracts-overview/; bonus.com/prediction-markets/forecast-ex/; cryptoslate.com/prediction-markets/predictit-review/ |
| Kalshi fees (effective 7 Jul 2026) | Taker: 0.07 x contracts x P x (1-P), rounded up. Maker: 0.0175 x same, but only on listed series. CPI, Fed, payrolls, unemployment, GDP and major sports ARE listed, so makers pay there. Daily weather series are not listed, so resting orders are free. No settlement fee. ACH free; debit card up to 2%. | kalshi.com/docs/kalshi-fee-schedule.pdf |
| Polymarket US fees | Taker 0.11 x P x (1-P) in the app under USD 10k monthly volume; 0.0695 by API. Makers pay nothing; rebates only above USD 10M. Card deposits 2%, ACH free. | docs.polymarket.us/fees |
| Interest | Kalshi help page states 4.05% variable on cash and positions; the page looks old, so the current rate is (unverified). | help.kalshi.com/faq/interest-apy-on-kalshi |
| Tax | No IRS guidance as of 1 Dec 2026. Kalshi and Polymarket are reported to send 1099-MISC. If treated as gambling, only 90% of losses are deductible, and only by itemisers. | frontofficesports.com/article/prediction-market-traders-are-still-guessing-on-taxes/; whitecase.com/insight-alert/tax-implications-predictions-markets-transactions-things-consider |
| Kalshi data (tested) | No login needed. Trades back to 2021 with price, size, time and which side was the taker. Settled markets with result and settlement time. Hourly candles with bid and ask open/high/low/close. No order book depth history. | api.elections.kalshi.com/trade-api/v2/historical/... ; docs.kalshi.com/getting_started/historical_data |
| Kalshi data terms | Developer Agreement v1.1, section 3.1: no collecting, storing or aggregating API data except to facilitate your own trading on Kalshi; no sharing; section 3.5 bars benchmarking. Agent processing is not addressed. | kalshi-public-docs.s3.amazonaws.com/Kalshi-Developer-Agreement.pdf |
| Polymarket data (tested) | Market list with outcomes back to 2020 works without login. The old trade and price-history endpoints are retired and point to a v2 service (not tested). | gamma-api.polymarket.com; data-api.polymarket.com |
| Free archives | pmxt offers free hourly order book snapshots (licence not stated). Dune put Kalshi trade data behind a reported USD 40,000 paywall in May 2026. | archive.pmxt.dev; rooseveltinstitute.org/blog/since-kalshis-launch-ordinary-users-have-lost-half-a-billion-dollars/ |
| Efficiency | Kalshi 2021 to April 2025, 12,403 events: takers lost about 31% after fees, makers about 10 to 12%. Contracts under 10 cents lost over 60%. Makers buying above 50 cents earned 1.9% after fees (SD 33%). The bias coefficient fell from 0.048 in 2024 to 0.021 in 2025. | www2.gwu.edu/~forcpgm/2026-001.pdf |
| Macro markets | Fed staff paper: Kalshi matched or slightly beat the Bloomberg consensus on CPI and unemployment, and matched fed funds futures. | federalreserve.gov/econres/feds/files/2026010pap.pdf |
| Competition | Polymarket 2023 to 2025: 3.1% of accounts are skilled and, with market makers, take over 30% of gains. Press reports name large trading firms building prediction-market desks in 2026; no measured decay figure found. | theblock.co/amp/post/398902/...; cryptoslate.com/?p=549351 |

## Kill-list

1. **Buying cheap longshots, or any strategy that mostly crosses the spread.** The published loss is 31% for takers and over 60% under 10 cents.
2. **Trading on international Polymarket.** Not open to a US person. Use its data only.
3. **Macro nowcasting as the proof vehicle (hits Agent A).** Not killed as an idea, killed on power. All strikes on one CPI release are one bet. About 60 to 100 independent releases a year across indicators. At a 3-point edge on a 50-cent contract (SD 0.5), z after a year is about 0.06 x sqrt(100) = 0.6. A z of 3 needs about 2,500 releases. The market already matches consensus, and makers now pay fees on these series. This is the old lab's problem again.
4. **PredictIt.** Fee of 10% on profits and too few contracts.
5. **Kalshi sports as the base, from New York.** It is the exact subject of the state's case and the most professional corner.
6. **Any backtest on last-trade or candle-close prices.** See below.

Constrained, not killed: cross-venue gaps (two fee legs of roughly 1.75 cents each at 50 cents, capital locked on both sides, two accounts) and non-prediction-market ideas (Agent C; not audited here).

## How a backtest would fool the owner

- **Last-trade look-ahead.** A market's last price is often printed after the outcome is known (the tested CPI market showed 99 cents with ask at 100).
- **Unfillable quotes.** A candle's bid or ask may be one contract deep. Only the trade tape shows prices that actually dealt.
- **Maker fantasy.** The tape shows what makers got in aggregate. A new small maker sits at the back of the queue and gets filled mostly when the price is about to move against them.
- **Fees and rounding.** Fees round up per order; on a one-contract order that is over 1% of stake.
- **False independence.** Strikes in one event, both sides of a game, and neighbouring cities on one day are one bet, not many.
- **Choosing the category after looking.** Seven categories times several price bands times maker or taker is already over 40 tests.

A clean protocol: one rule written down first; prices from the trade tape only, entered strictly before a fixed cut-off time; fees at the July 2026 schedule; standard errors clustered by event and day; the period after April 2025 kept untouched as holdout; every variant counted.

## Constraints on any survivor

- Must work with the owner's money stranded if New York wins on 8 January or later; keep balances small.
- Data use must fit "to facilitate your own trading on Kalshi"; no redistribution. Whether agent processing fits is the owner's reading.
- Gross edge must exceed fee plus half-spread: at 85 cents a taker pays about 1.05% of stake plus 0.6 to 1.2% spread.
- Tax: under gambling treatment, losses equal to 15% of turnover create phantom income of 1.5% of turnover. That can equal the whole edge. Non-itemisers would owe tax on gross winnings.

## Least self-deceiving path

**Replicate a published anomaly on data its authors never saw.** Rule: buy the favourite side at 70 to 95 cents with resting orders, in non-sports series where makers pay no fee (daily weather first). The paper ends April 2025; trades from May 2025 to October 2026 sit in the free API as a ready holdout. This costs nothing and has a stated mechanism (retail takers overpay for longshots).

Power at 85 cents: SD per dollar staked = sqrt(0.85 x 0.15) / 0.85 = 0.42. z = edge / 0.42 x sqrt(N), where N counts independent event-days.

| Net edge per bet | N for z = 3 |
|---|---|
| 2.6% (paper, pre-fee) | 2,350 |
| 1.5% | 7,060 |
| 1.0% | 15,900 |
| 0.5% | 63,500 |

Twenty weather cities give about 7,000 city-days a year, fewer after day clustering (count unverified). So the holdout can detect about 1.5% and cannot detect 0.5%. A live year at 3,000 bets gives z near 1.9 at 1.5%, so live trading can only confirm, not prove. Fills count only when the tape trades strictly through the resting price.

Money: USD 2,000 bankroll, USD 15 a bet, 3,000 bets is USD 45,000 turnover; at 1.5% that is about USD 675 a year before tax. Drift from the inequality thesis: total.

## Odds (judgement)

- The holdout shows the maker-side favourite edge above z = 3 after fees: about 25%.
- It also survives queue-realistic fills and a live confirmation: about 8%.
- It also pays more than USD 500 a year after tax, with New York access intact: about 3%.

The first test is free and takes days. If it fails, it fails cheaply and honestly.
