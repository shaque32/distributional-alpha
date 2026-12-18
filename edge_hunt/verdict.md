# Edge hunt verdict: four agents, two rounds

Date: 2026-12-17. Scoping only. No account, purchase, trade or vendor contact. The closed programme's ledger, holdout and re-open rule were not touched. Odds are judgement throughout. Web facts were read through a fetch tool's summaries; the owner should read the two Kalshi documents directly.

## Outcome

One path survived, and it costs nothing to test: **replicate the published "longshot bias" on Kalshi from the maker side, on the tape that no paper has yet covered, with daily city temperature markets first and economic-release tails second.** In plain terms: people overpay for cheap long-shot contracts, so the test is whether a small resting order that sells those long shots at 3 to 10 cents earns money after fees when it only gets the fills a newcomer would really get.

It is the first design in this project where statistical power is not the obvious killer: about 20 cities settle every day, against the 14 to 30 units that sank the earlier rounds. It is not about inequality. The economic-release family (jobless claims, payrolls, unemployment, CPI) is the only bridge to the owner's expertise, and on its own it is underpowered (about 85 release clusters a year, measured).

One real blocker stands in front of it, and only the owner can clear it: **Kalshi's data terms.** See "The blocker".

## What each agent proposed and what happened to it

| Idea | Fate | Why |
|---|---|---|
| A: nowcast models versus Kalshi CPI, payrolls, Fed prices | Dead | A Fed staff paper finds Kalshi already matches or beats consensus; about 100 bets a year, z about 0.6 to 0.8 a year |
| A: resting No on far tails of economic-release ladders | Kept as family 2 | Count was 85 clusters a year, not 300; z about 1.7 to 1.8 alone; main series now carry maker fees; one surprise print hits several ladders |
| B: resting No in "mention" markets | Dropped | B's own pilot went against it (mid-priced Yes won 36 of 54); buyers may know the script; event counts were a guess; the category a state geofence blocks first |
| C: funding capture on Coinbase single-stock perpetuals | Withdrawn by C | Four days of history, best case USD 300 a year, even odds the product survives a pending ruling |
| C: everything else outside prediction markets | Dead | Equity anomalies still need a delisted-inclusive price file; crypto funding carry pays about 2 points over T-bills |
| D: weather favourites at 70 to 95 cents | Changed | That band barely exists before the outcome is observable (2 of 120 contracts); late trades are people watching the thermometer |
| Taker-side longshot bets, weather-versus-forecast models, sports, Kalshi versus Polymarket gaps | Dead | Takers lost about 31 percent in the published sample; these niches are the most crowded |
| **Resting No on 3 to 10 cent temperature buckets, posted before the measurement day** | **Lead** | Most independent units, objective settlement, no insiders, no maker fee today, the category Washington's geofence left open |

Final votes: A, B and C back weather tails first. D backs mentions first on effect size; I overrule D because the only measurement taken went against mentions and the adverse-selection and legal risks are worst there.

## Facts established (with caveats)

- Kalshi's public API returns settled markets, trade-level history with the taker side back to 2021, and a live order book with size at each level, all without login (tested by direct calls today).
- Published evidence (two papers, the larger on 41.6 million trades to March 2026): takers lose, makers earn about 0.8 cents a contract in broad markets, the bias weakened in 2025. Both papers measure incumbent makers, not a back-of-queue newcomer. Three agents citing the same two papers is one piece of evidence, not three.
- Maker fees since July 2026 on CPI, Fed, payrolls and major sports series; none shown on daily weather (read from the API fee field, not the fee schedule).
- New York sued Kalshi on 2026-07-31. Kalshi is open to New York adults today; an injunction hearing is reported for 7 or 8 January 2027 (one press source). Washington's August 2026 geofence blocked sports, elections, culture and mentions and left weather open; users could close and withdraw.
- Tiny pilot by B (34 requests, last two months, not a test): weather buckets priced 3 to 10 cents won 0 of 23; economic tails 1 of 15. Nothing is significant. Sampled events are listed in pilot_sampled_tickers.txt and must be excluded from any sealed sample.

## The blocker: data terms

I read both documents (fetch summaries, stored copies of 16 and 17 December 2026):

- **Developer Agreement v1.1** binds any API user, requires exchange membership, limits API use to "facilitating a members own trading", and bars collecting or storing API data for anything else.
- **Kalshi Data Terms of Use** limit website data to personal, non-commercial viewing, bar scripts and bulk retrieval without written permission, and expressly prohibit using Kalshi data for machine learning or AI, including generating output with such models. The document speaks of "the Website" and does not say whether it reaches the API.

Plain reading, not legal advice: a non-member's agent pulling the tape for a backtest is not permitted by the text. So I stopped all further pulls. For transparency: the agents made about 80 light unauthenticated API reads today before these terms were read; the raw responses have been deleted, and only the list of sampled tickers is kept.

Two compliant routes, both free, both needing the owner:

1. **Owner-run (recommended).** The owner reads both documents, opens a Kalshi account (membership; no deposit needed for data), and runs a backtest program on their own computer for their own trading. Agents write and test that program on synthetic data only and never see Kalshi data. Whether an AI may then read the program's summary output is the owner's reading of the terms; the program prints a plain pass or fail the owner can read unaided.
2. **Written consent.** The owner asks Kalshi for written permission for AI-assisted research on API data. Then agents could run the whole test.

## Power, honestly

Sealed sample from May 2025: about 530 days, about 20 cities, roughly 1.15 qualifying buckets per city-day (pilot). Per-contract standard deviation about 23 cents. If same-day cities correlate at 0.2, that is about 2,300 effective bets and the smallest detectable edge at z of 3 with 80 percent power is about 1.9 cents; at 0.05 it is about 1.2 cents. The plausible edge is about 1.5 cents (the published longshot loss, halved for the 2025 weakening), less whatever informed takers extract. So the power gate is close to a coin flip today, and unlike every earlier round it improves by itself: the tape adds about 20 city-days every day at no cost.

## Odds (judgement)

- Owner clears a compliant data route: about 60 percent.
- Free data gives a clear yes or no: about 75 percent given a route.
- Sealed sample shows z of 3 or more after stressed fees and strict fills: about 15 to 20 percent.
- It survives a 90-day paper phase against the live book: about 6 percent.
- It pays at least USD 400 to 500 a year on a USD 2,000 to 5,000 bankroll with New York access intact: about 3 percent.

Scale, so nobody is surprised: success means hundreds of dollars a year, not thousands, because safe sizing is about 1 percent of bankroll per event. The value is a proven, repeatable edge and the method, not the income. The most likely killer is that strict fills land on the buckets that then win, because the buyer had a better forecast.

## Files

BRIEF.md, opening_A to D.md, rebuttal_A to D.md, pilot_sampled_tickers.txt, and the next-round spec at ../revised_prompt_v7.md.
