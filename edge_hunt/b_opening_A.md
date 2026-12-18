# Round B opening, Agent A: the signal side

Date: 2026-12-17. Scoping only. No Kalshi or Polymarket calls or page fetches. Kalshi listings below are known only from search-result titles and third-party papers.

## Short answer

- No on a live-market test. One thesis signal merits a free history test.
- Best candidate: unemployment rates of less-educated and Black workers in this month's jobs report, as a predictor of next month's headline unemployment surprise.
- Screenable on about 390 months of free history. Live contracts cannot reach z of 3 in under about ten years.

## What exists and when it publishes

| Series | Timing against a settle-able headline | Use |
|---|---|---|
| Jobs report group rates (age, education, race) | Same minute as the headline; leads next month by 4 to 5 weeks | Best. Monthly, free, history from the 1970s on FRED |
| Bank of America Institute by-income card spending | 11 Dec 2026 for November; about 4 to 6 days before Census retail sales | Possible. Short free history, PDFs only |
| Michigan sentiment by income tercile | Data site embargoed four weeks after the final print | Too late for the same month |
| Atlanta Fed wage tracker by quartile | Updated 10 Dec 2026 for November, after the jobs report | Too late; cuts are smoothed (unverified: 12-month averages) |
| New York Fed debt report, Fed DFA, Philadelphia Fed card data | Quarterly, lags of 6 weeks to 4 months (unverified lags) | 4 a year. Dead on power |
| SNAP caseloads, Census Pulse successor | Months late (unverified) | Dead |

Sources: atlantafed.org wage-growth-tracker; data.sca.isr.umich.edu/faq.php; institute.bankofamerica.com consumer-checkpoint-december-2026.pdf.

## Published evidence that the signal beats the headline

- **For.** Cleveland Fed Economic Commentary 2026-10 (18 May 2026). After controlling for three months of the overall rate, a 1-point rise in the less-than-high-school rate goes with about 0.2 points on the overall rate from 2 months out. Black workers: about 0.2 at 5 to 6 months. Ages 35 to 44: 0.1 at 1 month, 0.3 by 4 months. (clevelandfed.org, EC 2026-10)
- **Against the thesis story.** Same paper: ages 16 to 19 carry about zero. Joint tests are weak for Black workers. The strongest group, ages 35 to 44, is not a distributional variable.
- **Against, retail sales.** A Fed note (11 Oct 2024) finds aggregate retail spending tracks middle and high earners. Low-income households cut real spending for two years (2021 to 2023) while the aggregate grew. Low-income stress does not mechanically produce headline misses.
- **Benchmark.** A Fed labour-flows model beat professional forecasters on unemployment by about 30 percent (FEDS 2013-19). Consensus was beatable by flows, not distribution.
- **None found** for: sentiment splits predicting the headline print, quartile wages predicting average hourly earnings, delinquency predicting Fed cuts beyond futures.
- No study found tests any of these against consensus. That gap is the reason to run the screen.

## Targets

- Kalshi lists (titles seen in search, not fetched): monthly unemployment rate, Sahm rule, maximum unemployment in the year, retail sales month on month, Michigan sentiment preliminary, economy end-state. ForecastEx lists Michigan final (ibkrcampus.com, 11 Jun 2026).
- Fed staff paper 2026-010: day-before unemployment error 0.109 for the Bloomberg consensus, 0.107 for the Kalshi median. No significant gap. The market is the consensus. Retail sales and sentiment markets are not covered by any paper I found.
- Fed decision: market error is zero the day before. Dead. Recession by date: one outcome. Dead.
- Michigan final: May 2026 printed 44.8 against 48.2 consensus (CME Econoday page). Fat tails, but no thesis signal arrives in time.

## Power arithmetic

- Independent monthly families: unemployment, retail sales, sentiment. Sahm and maximum-unemployment contracts are the same bet as unemployment. So about 36 bets a year, about 30 effective after shared macro shocks (judgement).
- Signal strength: z is roughly correlation times root N. Judged correlation of the signal with the consensus surprise: 0.05 to 0.15.
- Live: at 0.15 and 12 a year, z is 0.5 after one year. Pooled 36 a year, z is 0.9. Z of 3 needs about 400 bets: 11 years pooled, 33 years on unemployment alone.
- Profit view is worse: 3 cents net edge on a 50-cent standard deviation needs about 2,500 bets.
- History: 1994 to 2026 is about 390 months. At 0.15, z is 3.0. At 0.10, z is 2.0. The screen itself is marginal.

## Free pre-screen (no market data)

1. Pull first-release vintages from ALFRED: overall rate, rates for less than high school, high school only, Black, ages 20 to 24. Fix the list before looking.
2. Target: next month's first-print change in the overall rate.
3. Consensus proxy A: no change, plus own lags, plus initial and continuing claims for the reference week.
4. Test whether last month's group-rate changes add out-of-sample skill, expanding window, 2020 and 2021 excluded by rule set in advance.
5. Consensus proxy B: I found no free bulk consensus file. Econoday event pages on CME show consensus and actual one event at a time (reuse terms unverified). Hand-collect 60 to 120 months only if step 4 passes.
6. Repeat for retail sales with by-income card growth only if 60 months of history exist in the free PDFs.

## Falsifier

The path is dead if less-educated and Black group-rate changes add no out-of-sample skill (z below 3 on about 390 months) once own lags and claims are controlled, or if the skill vanishes against actual consensus. A pass driven only by ages 35 to 44 is not a thesis result and counts as a fail.

## How much is thesis

About half. The signal is distributional. The mechanism (marginal workers lose jobs first) is ordinary labour economics.

## Odds (judgement)

- Step 4 passes at z of 3: 10 percent.
- It also survives real consensus: 4 percent.
- A proven tradable edge after fees within three years: 1 percent.
- The screen gives a clear answer at zero cost: 85 percent.
