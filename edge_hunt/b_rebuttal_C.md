# Round B rebuttal, Agent C

Read 2026-12-17 via fetch-tool summaries, some from stored copies. No Kalshi, Polymarket API or polymarket.com calls. The shared fetch budget ran out; gaps are marked. Not legal advice.

## 1. Tradability

**US-regulated Polymarket venue**
- Economics: yes. 696 markets, USD 143K 24-hour volume, USD 700K open interest (defirate.com/prediction-markets/economics/, feed of 2026-12-17). A review counts 227 (cryptoslate.com/prediction-markets/polymarket-us-review/, updated 2026-12-04). The counts conflict.
- Earnings beats: **not confirmed**. The review's category list has none. One tracker implies yes without saying the US entity lists them (sailgp.com/prediction-markets/economy/earnings, 2026-12-10). Treat as international only.
- Fee: taker 0.11 × p × (1 − p): 2.75 cents at 50 cents, 2.1 at 75. Maker zero. Median spread 1 cent on 12 sampled markets (same review).
- New York: open, suit pending.

**If earnings stay international**
- A US person cannot trade there. The same view can go elsewhere, at different thresholds.
- Kalshi: earnings-beat, company-metric and call-word markets (sailgp page; search titles). Via a broker: 1 cent commission plus 1 cent exchange fee (brokerage.ibkr.com/en/pricing/commissions-events.php).
- Cboe company-metric options on Robinhood: live 2026-11-24, SEC-regulated, 23 companies, fees waived to 2026-12-31, later fees unpublished (cryptobriefing.com/cboe-kpi-binary-options-robinhood/). Named firms are megacaps.
- ForecastEx: payrolls, retail sales, CPI, claims, rates. One cent a matched pair. Buy only (ibkrcampus.com article, 2024-08-06). Earnings there: unconfirmed.
- **Catch:** Polymarket beats settle against the analyst estimate. Kalshi and Cboe use fixed thresholds. A back-test on one does not price the other.

## 2. Open archives

| Hugging Face archive | Fills | Metadata | Licence |
|---|---|---|---|
| SII-WANGZJ/Polymarket_data | 2022-11-21 to 2026-10-04, 46 GB | Question, end date, final prices; no category. From the Gamma API | MIT |
| vgregoire/polymarket-users | To 2026-03-29, 119 GB | Category, resolution | CC BY 4.0, **but API-origin fields excluded**: question text "remains subject to Polymarket's terms" |
| arXiv 2606.04217 set | To 2026-04-28 | Categories; no resolutions | Card not re-read |

- Earnings beats began 2025-09-26: at most five seasons, about 1,400 contracts (extrapolated from afajof.org/management/viewp.php?n=271488).
- **Metadata is not under the same open licence.** One card says so. Fills are clean; question text is not.
- Fills-only test: honest for a taker. Enter at the next same-side fill after the signal, capped at its size, plus fee. No maker test.
- Limits: 21.3% of contract-hours have a trade; median USD 4,532 a contract (same paper). Capacity: tens of dollars a contract. Spreads unobserved.

## 3. Attacks

**A and D, pre-screen (and my own stage 1)**
- It tests a forecast against a consensus proxy, not a trade.
- The market already beats consensus (D: 0.063 against 0.081).
- A's proxy is weaker than real consensus, so passes are inflated.
- Useful only as a kill switch. A pass is not bankable: D's own sum needs 15 to 70 years live.

**B, firm-level**
- Signal = national stress × customer mix. Mix barely moves, so all time variation is national.
- It collapses: four looks a year, five in the archive.
- 40 firms a season, within-season correlation 0.2 (judgement), design effect 8.8. About 18 effective bets a year. z = 0.04 / 0.43 × √18 = 0.4, not 1.2.
- Sign unclear. Prices sit within 5 points of outcomes a day out.

**D, forward log**
- z near 1 assumes the thesis beats the market by 15 points. Heroic.
- 60 contracts on one factor are 4 to 8 effective bets.
- A diary, not a test. Keep only if free.

## 4. Revised position

**Honest no on a tradable thesis edge.** Closest hybrid, zero cost:
1. Pre-screen as kill switch.
2. Only on a pass: one sealed archive test on earnings beats, exposure × stress, clustered by season, fills only.
3. No live trading on either result alone.

About half is truly thesis. Falsifier: with price and firm history in the model, exposure × stress adds no out-of-sample skill across seasons.

Odds (judgement):
- US venue lists earnings beats today: 30%.
- Private use of third-party metadata causes no trouble: 75%.
- Archive test reaches z of 3: 2%.
- Thesis edge paying USD 100 a year within three years: 1%.
- Clear no within two months: 80%.
