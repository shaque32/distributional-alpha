# Opening proposal B: rest NO-side maker quotes in thin Kalshi "mention" and single-name markets

All web facts read 2026-12-17 unless noted. (unverified) means I could not confirm it.

## Verdict on the lens, in one pass

- **Favourite-longshot, taker side:** dead. Takers lose about 31% on average; contracts under 10c lose over 60% (CESifo WP 12122, sample 2021 to Apr 2025, https://www.ifo.de/DocDL/cesifo1_wp12122.pdf). The bias slope halved in early 2025.
- **Weather vs public forecasts:** crowded. Kalshi lists 170 daily weather series (API count) and one NYC day traded about 280,000 contracts. One non-academic study of 40,032 contracts found prices absorb NWS updates in 10 to 30 minutes, longshot bias 0.4 points, tail-selling +0.62% at taker fees (https://oddsreference.pages.dev/predictions/research/weather-efficiency-paper). Settlement now cites The Weather Company, so older history may not transfer.
- **Cross-venue arbitrage, sports, index and crypto ranges:** professional territory; maker fees now apply to 129 series, mostly sports and economics (https://www.oddsshopper.com/articles/prediction-markets/kalshi-fee-schedule-by-market, dated 2026-08-12).
- **Best remaining:** maker side of thin long-tail markets, where the documented loser is an optimistic retail YES buyer and dollar volume is too small for funds.

## The path

**Markets.** Kalshi "Mentions" (will a speaker say word X on an earnings call, press briefing, broadcast) plus other single-name markets. The API lists 502 mention series today, all fee type "quadratic" with no maker fee.

**Hypothesised edge.** Post resting offers only; buy NO (sell YES) across every strike of an event at mid-range prices; hold to settlement. A Stanford and Cornell working paper (version 2026-07-02, 41.6m trades to 2026-03-11, https://conference.nber.org/conf_papers/f243677.pdf) finds makers earn 1.91c per contract gross in 15,516 single-name markets against 0.82c in broad markets. YES prices sit about 4.5 points above settlement rates, 8.6 points in the forties, and the gap widened to roughly 10 to 18 points by early 2026. An independent trade-level study (72m trades to Nov 2025) puts the taker minus maker gap at 4.8 to 7.3 points in entertainment and media, against 0.17 in finance.

**Why it could persist.** Takers buy YES on words they hope to hear. Median lifetime volume is about 7,100 contracts per market, so a professional earns tens of dollars per market. Insider risk (someone knows the script) keeps large makers cautious. This suits an owner who accepts small, capacity-limited edges and has agent labour to quote hundreds of markets.

## Data

- Kalshi public API, free, no login: settled markets, every trade with price, size, time and **taker side**, 1-minute candles, live order book. I confirmed trades, series, events and order book endpoints respond unauthenticated. History runs from 2021; mention markets are dense only from late 2024 (unverified).
- **Terms problem.** Developer Agreement v1.1 limits API use to "facilitating a member's own trading" and bars storing or aggregating data otherwise (https://kalshi-public-docs.s3.amazonaws.com/Kalshi-Developer-Agreement.pdf). Whether it binds an unauthenticated non-member is unclear. Academics use this API at scale, but the owner must read the agreement. A community trade dump exists on GitHub; its licence is (unverified).

## Costs

- Taker fee 0.07 x P x (1-P) per contract, rounded up; maker fee 0.0175 x P x (1-P) only where a series is flagged (fee schedule effective 2026-07-07, https://kalshi.com/docs/kalshi-fee-schedule.pdf). Mentions: maker fee zero today, changeable any time.
- Capital locked until settlement, usually hours to days. Research cost: zero.
- Kalshi liquidity incentive terms: (unverified), page was empty.

## Legal access from New York

- New York sued Kalshi on 2026-07-31 as illegal gambling. On 2026-11-23 the state court refused to shut it; a 2026-12-02 order blocks only under-21 sports trading. Kalshi operates in New York today, weather and economics included (https://www.covers.com/industry/kalshi-sports-event-contracts-continue-new-york-november-23-2026; https://www.si.com/prediction-markets/reviews/kalshi-new-york, dated 2026-12-15). A preliminary injunction ruling is expected early 2027.
- New York sued Polymarket US on 2026-09-24; no ruling, apparently still open (unverified). Coinbase and Gemini were sued in April. Polymarket takers pay 0.04 to 0.07 x p(1-p), makers nothing, and makers share 15 to 25% of fees (https://docs.polymarket.com/trading/fees.md).
- So: usable today, with a real chance of losing access within months. Research is unaffected; trading is the owner's legal call.

## Power arithmetic

- **Unit:** the event (one call or broadcast), not the strike. About 10 strikes per event.
- **Per-contract volatility:** about 45c for mid-priced binaries. With within-event correlation of 0.2 across 10 strikes, the event-average SD is 45 x sqrt((1 + 9 x 0.2)/10) = 24c.
- **Edge per contract after fees, three cases:** 1.0c (paper average halved for a back-of-queue newcomer), 1.9c (paper average), 4c (half the recent gap). Per-event signal-to-noise: 0.042, 0.08, 0.17.
- **Independent events:** about 1,500 in existing history and about 2,000 a year going forward (both unverified; inferred from 15,516 markets and 502 series).
- **Expected z from history:** 0.042 x sqrt(1,500) = 1.6; central 3.1; optimistic 6.5.
- **Expected z from one further year alone:** 1.9, 3.6, 7.5. History plus one year at the low case: 2.5.
- **Minimum detectable edge** at z above 3 with 80% power on 3,500 events: 3.84 x 24 / sqrt(3,500) = 1.6c. The central case clears it narrowly; the low case does not. Power is no longer hopeless, but it is not comfortable.

## Test design

1. **Power gate first, outcomes hidden.** Pull markets and trades to 2026-03-11. Compute only event counts and the SD of event-level maker profit. Proceed only if the detectable edge at z above 3 and 80% power is 1.9c or less.
2. **Training (to 2026-03-11):** fix one rule: price band, hours before close, equal stake per strike, hold to settlement. Fill model is conservative: an order counts as filled only when a later trade prints through its price.
3. **Sealed holdout (2026-03-12 to 2026-12-31):** after every cited paper's sample, run once. Pass needs event-clustered z above 3 and mean above 1c after fees.
4. **Forward paper quoting, 90 days:** log order book snapshots and check whether the conservative fill model matches what a real back-of-queue order would get. No account needed.

## Capacity

Taking 1 to 2% of a median market's flow is 70 to 140 contracts, about USD 40 to 80 at risk per market. USD 500 to 5,000 spreads across 10 to 100 open markets. Realistic profit if the edge holds: hundreds to low thousands of dollars a year. It will not scale.

## Three strongest objections

1. **Aggregate maker profit is not my profit.** A newcomer at the back of the queue fills mostly when informed traders sweep the book. These are the markets where insiders exist, and makers lose on YES-settling markets. The halved-edge case fails the gate.
2. **The venue and the data can be taken away.** New York may win an injunction in early 2027; regulators may restrict mention markets over insider concerns; the Developer Agreement may bar the research use itself.
3. **Published edges decay.** Two widely read 2026 papers advertise this gap. Fees can be added by rule filing. The holdout is nine months.

## Runner-up

Same resting-order rule on **daily temperature tails** (sell YES under 10c as maker). Roughly 3,000 effectively independent event-days a year after cross-city correlation (unverified), but the documented edge is about 0.5c on 19c volatility: z near 1.4 a year. It fails the gate unless a forecast model adds edge, and bots already react within minutes. Listed only as the fallback.

## Drift from the inequality thesis

Large. This is market microstructure and retail optimism, with no inequality content. The only bridge: mention markets on Fed, jobs and earnings events contain labour and price words, where the owner's domain knowledge might help pick strikes. I would not count on that.

## Odds (judgement)

- Historical plus holdout test shows an after-cost maker edge at z above 3: about 35%.
- That edge is achievable by a small back-of-queue maker in forward paper quoting: about 15 to 20%.
- And still legally tradable from New York a year from now: about 10% overall.
