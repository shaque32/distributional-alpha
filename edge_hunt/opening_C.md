# Opening C: the best path outside prediction markets

Agent C, 2026-12-17. All web facts read 2026-12-17 unless noted. Odds are judgement.

## Verdict first

Nothing I found outside prediction markets clearly beats them for this owner. Classic small-cap equity anomalies still fail on data. One new setting is worth a free, parallel look: **hedged funding capture on the US single-stock perpetual futures that Coinbase listed four days ago.** It is a mechanical carry, not a forecast, in a market too small for funds. Its weakness is that almost no history exists yet, so the first step is a logger, not a test.

## What I rejected, briefly

- **Micro-cap earnings drift, insider clusters, 8-K events, spin-offs, index adds.** The equity data problem is not solved. Alpaca's free plan gives bars from 2016 at 200 calls a minute, but its docs do not say delisted names are kept (https://docs.alpaca.markets/us/docs/about-market-data-api.md). A 2025 working paper finds drift at t = 2.18 with all stocks and 1.43 without micro-caps, 2001 to 2024 (https://anderson-review.ucla.edu/is-post-earnings-announcement-drift-a-thing-again). So the effect lives exactly where free data is worst and spreads are widest. I say this cannot be solved free today.
- **Crypto funding carry.** Binance BTC funding averaged about 5.3% in 2025 against T-bills near 3.5% (https://elmwealth.com/perpetual-futures/). My snapshot of 24 Coinbase US crypto perps shows a median near 6% a year. Excess of about 2 points on USD 4,000 is USD 80 a year. Dead.
- **Labour-linked firm events (WARN, minimum wage).** Same data wall, plus the old effective-units ceiling.

## Lead proposal: stock-perp funding capture

**Instruments.** Coinbase Derivatives perps on 55 stocks plus SPY and QQQ, about 50 more self-certified on 11 December, hours Sunday 8pm to Friday 5pm ET, cash settled, one contract = 0.01 share (https://theblock.co/news/business/2026-12-15-coinbase-stock-perps-the-us-57-listings-jpmorgan-visa-tesla-455631; https://www.bankless.com/read/news/coinbase-rolls-out-dozens-of-stock-perps-for-us-traders). Funding is hourly, capped at 0.1% an hour, and does not accrue when the market is closed. Trade: when a perp's funding is high, hold the real share at a zero-commission broker and short the perp. Price risk cancels; you collect funding plus dividends.

**Why an edge could exist and persist.** Retail longs pay for leverage. Arbitrage needs capital in two accounts with no cross-margin, so professionals want a wide spread. Top-of-book on the NVDA perp was 6,750 contracts, about USD 8,600. That is too small for a fund and fine for USD 5,000.

**What I measured (one snapshot, public endpoint, no account).** 62 non-crypto perps. Median funding 0.0002% an hour, about 1.2% a year over 6,240 funding hours. That is at or below fair value (T-bill minus dividend yield, roughly 2%). So there is **no blanket carry**. The dispersion is wide: the top six names paid 0.0019% to 0.0087% an hour, about 12% to 54% a year, or 4.6 to 21 basis points per day. NVDA spread was 5.5 basis points; thin names showed last-versus-mid gaps above 1%.

**Data.** `api.coinbase.com/api/v3/brokerage/market/products` returns, unauthenticated, current funding rate, index price, open interest and margin rate for every contract. The candles endpoint returned daily bars for the BTC perp back to August 2025. I found no public funding-history endpoint, so funding must be logged hourly going forward (one request an hour). Cost zero. Because the exchange publishes its own index price and the underlyings are about 100 mega-caps, **no equity price file and no delisting problem**. API terms for automated research were not read: (unverified).

**History depth.** Stock perps: listed 2026-12-13, four days. Index-style perps: since June 2026. Crypto perps on the same venue: July 2025 onward.

**Costs per round trip (bps of notional).** Perp taker fee about 2 each way, "as low as 0.02%" was the 2025 launch figure (https://cryptoslate.com/coinbase-starts-cftc-regulated-perpetuals-for-us-traders-offering-10x-leverage-and-0-02-fees/); stock-perp fees (unverified). Perp spread about 5 in liquid names, 30 or more in thin ones. Stock leg about 2. Total about 12 liquid, 40 thin. Margin on NVDA is 18.75%; with a safety buffer, USD 5,000 supports about USD 3,700 of hedged stock.

**Power arithmetic.** Unit = one episode: a name enters the high-funding bucket and is held until funding returns to fair.
- Bets: about 110 names x 8 episodes = 900 a year. Episodes cluster when leverage demand rises market-wide; effective independent bets about 200 a year (judgement).
- Edge per bet: break-even is about 3 days of holding at 4.6 bps a day. If episodes last about 6 days: 30 gross, minus 12 costs, minus 8 basis slippage = about 10 bps net. If funding reverts within hours, the edge is negative.
- Volatility per bet: about 40 bps from basis moves at entry and exit (judgement).
- Expected z: per-bet ratio 0.25; one year gives 0.25 x sqrt(200) = 3.5. At a 4 bps edge, z = 1.4.
- From existing history: stock perps, about zero. Crypto and index perps on the venue give perhaps 100 to 150 effective episodes for a method check only; a different asset class.
- Dollars: USD 3,700 at a net 8% excess is about USD 300 a year, best case.

**Test design.**
1. Predictor-only pre-screen, eight weeks of hourly logs, no P&L. Measure the half-life of high funding and the number of effective episodes. Pre-set gate: at least 60 effective episodes a quarter, and median gross funding per episode at least twice round-trip cost. Fail either and close.
2. If passed, freeze the entry and exit rule using those eight weeks plus the crypto history. Run a null by shuffling episode dates.
3. Untouched out-of-sample: the following six months of logs, paper-filled at logged book prices, taker side. Pass needs z above 3 after costs. No money before that.

**Capacity.** Perhaps USD 10,000 to 50,000 across names (judgement from book depth).

## Three strongest objections

1. **The market may not survive.** A judge found the challengers likely to succeed on the claim that the CFTC exceeded its authority; the SEC has until 31 December to act; Coinbase has certified dated replacements (The Block and Bankless, above). Four days of history is not evidence of anything.
2. **Median funding is already fair.** High readings may be noise in thin names that reverts faster than costs, and designated market makers hedge more cheaply than a two-account retail setup.
3. **Small and fiddly.** About USD 300 a year at best, liquidation risk on the short perp in a rally, stock leg tradable only in market hours, only the positive-funding side is usable without shorting, and New York eligibility for Coinbase futures is (unverified): the help pages say "residents of the US" and name no states (https://help.coinbase.com/en/coinbase/derivatives/us-derivatives-intro).

## Runner-up: odd-lot tender offers

Holders of under 100 shares are bought in full when a tender is prorated. Example: a July 2026 deal paid about USD 144 on 99 shares, less a USD 20 to 45 broker fee (https://www.doctorofcredit.com/odd-lot-tender-opportunity-buy-optu-for-1-05-sell-for-2-5-145-money-maker/, read 2026-12-16). Events come from free SEC tender filings. Frequency is perhaps 5 to 15 a year (unverified), so this can never reach z of 3. It is a contractual edge worth a few hundred dollars a year, not a research result.

## Drift from the inequality thesis

Total for both. Neither says anything about inequality. The only honest link is that retail leverage demand funds the carry.

## Odds (judgement)

- Stock-perp capture proven out of sample after costs within about nine months: **8%**. Chance the market still exists in its current form in six months: about 50%.
- Odd-lot tenders yield positive cash in a year if done carefully: about 65%, but never "proven" statistically.
- Prediction markets remain the better main path on count of independent outcomes and on thesis fit. I recommend the free logger as a side option only, started with the owner's approval.
