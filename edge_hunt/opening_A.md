# Opening A: sell the fear tails on Kalshi economic-release ladders

Agent A, 2026-12-17. All web facts read 2026-12-17 unless noted. Odds are judgement.

## Verdict first

Beating the market with nowcasts fails on power. The least-bad variant is a calibration bet: rest maker orders on the favourite side of far-tail strikes of scheduled economic-release ladders. It is testable now on existing trade history at zero cost.

## Why the nowcast path dies

- A Fed staff paper (FEDS 2026-010, federalreserve.gov/econres/feds/files/2026010pap.pdf) finds Kalshi's day-of-release error equal to or lower than Bloomberg consensus: headline CPI MAE 0.063 to 0.069 against 0.081; core CPI and unemployment not different. A Bloomberg headline of 2026-05-07 says Kalshi does no better than experts on payrolls (headline only, article not read).
- So a free nowcast must beat a market that already matches consensus. Generous case: 4 cents of edge on a 50-cent contract, per-bet SD 0.5, about 100 labour events a year (weekly initial and continuing claims). z is about 0.08 x sqrt(100) = 0.8 a year. Dead as a lead; kept only as a veto overlay.

## The path: far-tail favourite side, as maker

**Markets.** Kalshi "Economics" ladders with scheduled releases: KXCPI, KXCPIYOY, core CPI, KXU3, KXPAYROLLS, KXJOBLESSCLAIMS, KXCONTCLAIMS, KXADP, KXAHEMOM, KXJOLTSOPEN, KXPCECORE, KXRETAIL, KXGDP, KXFED, weekly gas, diesel, mortgage rate, EIA and TSA series. The public API lists 1,030 economics series: 286 monthly, 45 weekly, 114 daily (verified by one unauthenticated call). Most are thin; my working figure is about 300 liquid release-date clusters a year (unverified, and the first thing the test counts).

**Hypothesis.** Longshot contracts are overpriced, so buying No at 90 to 97 cents on tail strikes earns a small positive return. Evidence:
- Bürgi, Deng and Whelan (CESifo WP 12122, ifo.de/DocDL/cesifo1_wp12122.pdf; 2021 to April 2025, 46,282 contracts): 5-cent contracts won about 2 percent of the time; contracts at or under 10 cents lost over 60 percent; makers buying above 50 cents earned about 1.9 percent after fees. The bias is significant within Economics (slope 0.034, 24,405 observations). The slope fell to 0.021 in early 2025.
- The Fed paper reports risk premia "overstating the odds of higher inflation and higher unemployment". That gives one directional sub-hypothesis: the upper (bad-news) tail is the richer one.

**Why it could persist.** Retail takers buy cheap lottery and hedge tickets. Tail volume is too small for professional makers to bother: on the 10 December claims ladder the tail strikes traded 51 to 770 contracts. That smallness is the moat and also the capacity limit.

## Data

- Source: Kalshi public REST API, free, answered without a key today. Verified: settled events and markets with results; trade-level history with price, size, time and taker side on live and /historical/ endpoints; claims markets back to 2022. The live/historical cutoff is 2026-10-17. One candlestick call on a settled market returned empty (unverified whether my parameters were wrong). I was rate-limited after about four quick calls.
- Terms: the Developer Agreement v1.1 (kalshi-public-docs.s3.amazonaws.com/Kalshi-Developer-Agreement.pdf, read through a fetch summary, so unverified until the owner reads it) limits API use to members' own trading and bars storing data except to facilitate own trading. It does not mention research or AI use. It is not clean permission for pre-account research.

## Costs

- Fees (kalshi.com/docs/kalshi-fee-schedule.pdf, effective 2026-07-07): taker 0.07 x C x P x (1-P), rounded up; maker 0.0175 x C x P x (1-P) on listed series including KXCPI, KXCPIYOY, KXFED, KXGDP, KXPAYROLLS and KXU3 (the API shows 10 economics series with maker fees); other series have no maker fee. At 95 cents the maker fee is 0.08 cents a contract and the taker fee 0.33 cents. Round-up hurts small orders.
- Spreads seen today on the open claims ladder: 1 to 4 cents near the money, 2 to 10 cents in the tails.
- Position limits: set per contract; a secondary source cites 25,000 contracts per strike as the usual accountability level (unverified for these series). Not binding at this size.
- Data and software: USD 0.

## Power arithmetic

- Unit: one tail (upper or lower) per release-date cluster. Same-day releases (CPI, core, CPI year on year) count once.
- Bets: about 300 clusters x 2 tails = 600 a year. Clean history after the published sample: May 2025 to December 2026, about 1.6 years, about 960 tail bets.
- Per bet at 95 cents: if the longshot wins 2 percent of the time the return is +3.2 percent with SD 15 percent; at 3 percent, +2.1 percent with SD 18 percent; the null is 5 percent wins and zero return.
- Expected z from existing history (hit counts): null 48 hits. At a 3 percent win rate, 29 hits, z about 2.7. At 2 percent, 19 hits, z about 4.2.
- With one further year (1,560 bets): null 78 hits against 47, z about 3.5 at the weaker effect.
- If the bias has closed, as the 2025 trend hints, expected z is zero.
- These z values overstate certainty: returns are skewed and hits cluster in macro surprises. The registered test is an exact binomial on cluster-level hits.

## Test design

1. Power check with no outcomes: count date-clusters with maker-side fills at 3 to 10 cents (taker bought the longshot) since May 2025. Under 800 tail bets, stop.
2. Discovery: replicate the published bias in Economics up to April 2025.
3. Validation: May 2025 to June 2026. Two hypotheses only: tails pooled, and upper versus lower tail.
4. Sealed holdout: July to December 2026, opened once.
5. Returns counted only at prices where a taker actually bought the longshot, net of maker fees, assuming a back-of-queue share.
6. Then six months of paper orders before any account or money.

## Capacity

A fill of 100 contracts costs USD 95 per tail. About 40 tails open at once ties up about USD 3,800. At 1.5 to 3 cents of edge and 1,000 tails a year, a USD 5,000 bankroll earns perhaps USD 1,000 to 2,000 a year if fills arrive. At USD 500 it earns roughly USD 100 to 200 and fee rounding eats much of that. Small by construction.

## Runner-up

Daily national AAA gasoline ladder (KXAAAGASD): about 365 events a year; near-the-money strikes traded 40,000 to 97,000 contracts on 16 December (verified). That volume implies bots; expected z about 1 a year.

## Three strongest objections

1. The bias may already be gone. The slope halved in 2025, maker fees arrived, professional makers scaled up, and no published evidence covers May 2025 onward.
2. Backtested maker returns are not my returns. Queue position is unknowable, fills arrive when someone knows something, and one surprise month hits several ladders at once. It is picking up pennies with a skewed loss.
3. Access is fragile. New York sued Kalshi on 2026-07-31 to stop it operating (ag.ny.gov press release); a court barred under-21 sports trading in early December; an appeal is pending. A page dated 2026-12-16 says New Yorkers aged 21 and over can still trade all markets (cbssports.com/prediction/news/kalshi-new-york/). That could end abruptly. Polymarket US availability in New York is unverified.

## Drift from the inequality thesis

Moderate to large. The contracts are on labour and price data, but the edge is behavioural, not about inequality. No liquid contract on wages by quantile or unemployment by group exists; the nearest are KXAHEMOM, KXREALWAGES, KXWAGESBEAT and KXYOUTHUN, all thin. The owner's expertise helps only with vetoes: knowing when a tail is not a tail (shutdowns, benchmark revisions, strikes, storms in claims).

## Odds (judgement)

- The test gives a clear answer from existing data: 70 percent.
- A proven after-cost edge after holdout and paper trading: about 10 percent.
- That edge earning over USD 1,000 a year on USD 5,000: about 5 percent.
