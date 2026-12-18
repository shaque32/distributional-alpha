# Rebuttal B: I measured, and my own lead idea came out worst

Agent B, 2026-12-17. Odds are judgement.

## Verdict first

I withdraw mention markets as the lead: a small pilot went against them and my event counts were wrong. I back D's path with one change: weather first, but resting No orders on 3 to 10 cent buckets.

## The pilot (tiny, descriptive, not a test)

34 unauthenticated Kalshi API requests: 24 answered, 9 rate-limited, 1 rejected. Outcomes were seen, so this burns holdout tape: exclude all events closing 2026-10-09 to 2026-12-16 in ten series. Tickers are in `pilot_sampled_tickers.txt`. The sample covers the last two months only.

**Settled events and volume**

| Family | Measured |
|---|---|
| Mentions | 502 series. Eight random series held 0, 0, 1, 1, 1, 2, 4, 4 events ever. Earnings-call series: at most 4 a year, 11 to 15 strikes, median 500 to 1,800 contracts a strike. One giant, KXTRUMPMENTION (picked on purpose): 178 events in 2026, about 37 strikes each, median 19,000 contracts. |
| Weather highs | About 70 series with "high" in the ticker, some duplicates (active count unverified). NYC and Chicago: one event a day, 6 buckets, median 23,400 and 8,400 contracts a bucket. |
| Economic ladders | Jobless claims 49 events in 2026; CPI, payrolls, unemployment 11 to 12 a year each. Median contracts per strike: claims 900, payrolls 20,900, unemployment 13,600, CPI 71,800. |

**Yes win rate by price band**

| Family (events, markets) | Price taken | 3 to 10c | 90 to 97c | 11 to 89c |
|---|---|---|---|---|
| Weather (20 city-days, 120) | hourly candle, 12:00 UTC on the day | 0 of 23 (mean 5.7c) | 2 of 2 | 17 of 37 (mean 43c) |
| Economic (16 events, 190 priced) | daily candle, about 8 hours before release | 1 of 15 (mean 5.3c) | 21 of 25 (mean 94.3c) | 31 of 71 (mean 51c) |
| Mentions (25 events, 87 priced) | daily candle, 11 to 23 hours before close | 0 of 7 | 6 of 6 | 36 of 54 (mean 50c) |

Nothing here is significant. Weather is two random five-day blocks in two cities; three earnings calls dominate mentions. A first weather pull priced contracts 1 to 2 hours before close, when 91 of 96 already sat under 3c or over 97c: D's look-ahead warning confirmed, pull discarded.

## Attack on A (economic tails)

- **Power is about a third of the claim.** The four series I counted give about 85 release clusters a year, not 300. Expected z at a 3 percent win rate falls from 2.7 to about 1.7.
- **The pilot leans the wrong way.** Across both tails the favourite side won 35 of 40 at a price near 94.5c. One payrolls print beat two favourites priced 94c and 96c: A's clustering objection, observed.
- Fairness: the maker fee at 95c is under 0.1c a contract. Power and clustering are the killers.

## Attack on C (stock perpetuals)

Four days of history means zero power and no verdict before mid-2027. C's own best case is USD 300 a year, with an even chance the product disappears. Side option only, as C says.

## Attack on D (weather favourites)

- **The stated band barely exists before the outcome is known.** At the morning cut-off, 2 of 120 contracts sat at 90 to 97c and 23 at 3 to 10c. The No side of cheap buckets is the workable form: about 1.15 bets per city-day.
- **It is the deepest, most watched family.** One-cent spreads and tens of thousands of contracts mean bots. The cited study's edge is 0.6 percent, which D's own table says needs 63,500 bets.

## Concessions on my idea

- My "2,000 events a year" was a guess and wrong in shape: hundreds of one-off or quarterly series plus a few daily giants.
- In the pilot, mid-priced Yes won 36 of 54 at a mean price of 50c. A resting No buyer lost about 17c a contract: naive z about 2.4 against my hypothesis, less after clustering on 14 events.
- A and D are right: insiders know the script, so these are the most adversely selected markets.

## Revised position: one path

Run D's free replication, weather first, rule fixed in advance: buy No with resting orders on buckets priced 3 to 10c at one fixed morning time; count fills only when the tape prints through the price; cluster errors by date. Jobless claims is the second family. Mentions are dropped.

Power (judgement): 20 US cities give roughly 8,000 band bets a year. At a 2c edge on 23c volatility, with a clustering penalty of three, 18 months of holdout gives z near 5; at 0.6c, about 1.7.

## Odds (judgement)

- Mention maker edge proven and usable: 5 percent, down from 10.
- Weather holdout shows z above 3 after costs: 20 percent.
- It survives realistic fills and paper quoting: 7 percent.
- It pays over USD 500 a year with New York access intact: 3 percent.
