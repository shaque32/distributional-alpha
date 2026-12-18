# Rebuttal C: the outsider's attack on the Kalshi consensus

Agent C, 2026-12-17. Web facts come from a fetch tool's summaries of copies retrieved 14 to 17 December; the owner should re-read each page.

## 1. Attack on A, B and D

**(a) Negative skew and ruin.** Buying No at 95 cents risks 95 to make 5: one loss cancels 19 wins. If longshots win 3% of the time, the edge is 2.1% per bet (SD 18%). At 4% it is 1.05%; at 5%, zero. A year of 600 bets cannot separate 3% from 4% (18 against 24 losses, about 1.3 SD before clustering).

Chance of ever losing half the bankroll, by the standard drawdown approximation, with variance multiplied by 5 for losses that cluster in one macro shock (the 5 is judgement):

| Stake per tail | Edge 2.1% | Edge 1.05% | Edge 0 |
|---|---|---|---|
| 1.9% of bankroll (A: USD 95 on 5,000) | 0.1% | 7% | certain in time |
| 5% (USD 25 on 500) | 7.5% | 37% | certain in time |

A also holds 40 tails at once, 76% of bankroll. Safe sizing is about 1% per independent cluster and 10% per common shock. That cuts A's income to about USD 630 a year on USD 5,000 and USD 63 on USD 500, before tax, at the full edge.
**(b) Locked capital against T-bills.** Weaker than I expected: bills at about 3.5% cost one basis point a day, so a week-long 95-cent position needs 0.07 cents to match. The dollar comparison bites instead: USD 5,000 in bills earns about USD 175 a year for certain, while A gives 5% odds of over USD 1,000 and D 3% odds of over USD 500. The case for Kalshi is the free test, not the income. Whether Kalshi still pays interest on collateral is (unverified).

**(c) New York.** The injunction hearing is 7 or 8 January 2027. The state asks to block contracts on "sports, culture, elections, and other areas", says it is not seeking to shut Kalshi entirely, and seeks fines and restitution to users (frontofficesports.com/article/kalshi-notches-win-as-judge-denies-new-york-a-temporary-restraining-order/, 2026-11-23). Precedents:
- Washington, 20 August 2026: Sports, Elections, Culture, Tech and Science and **Mentions** were blocked; Climate and Weather, Crypto, Commodities and Financials stayed open; users could close positions and withdraw. Economics is not listed either way (deadspin.com/prediction-markets/legal-news/kalshi-event-contracts-are-now-geofenced-in-washington/).
- Michigan, July 2026: a state court ordered trades voided; the CFTC stayed forced liquidation and told Kalshi to honour them (news.bitcoin.com/cftc-blocks-kalshi-from-cancelling-michigan-sports-trades-ordered-voided/).

So cash is probably not lost, but positions may become close-only into a thin book. Mentions are most exposed; weather least. I found no claim against users; not legal advice.

**(d) Data terms: the main finding.**
- Developer Agreement v1.1 (kalshi-public-docs.s3.amazonaws.com/Kalshi-Developer-Agreement.pdf): binds "any user" of the API; section 4.1.1 requires membership; use is "expressly limited to facilitating a members own trading"; section 3.1 bars collecting, caching or storing data otherwise.
- Kalshi Data Terms of Use (kalshi-public-docs.s3.amazonaws.com/kalshi-data-terms-of-service.pdf), cited by no opening: website data is for personal, non-commercial viewing; cached data sets are barred; use "for any machine learning and/or artificial intelligence" is expressly prohibited.
- Kalshi Research's only programme is a closed grant round (kalshi.com/research/grants). I found no research data licence.

**Plain reading:** a non-member bulk-pulling the tape for an agent-run backtest looks **forbidden by the text**, though tolerated in practice. For a member researching their own trading, storage looks **permitted**; agent processing is **ambiguous**.

**Datasets.** Hugging Face TrevorJS/kalshi-trades is tagged CC-BY-4.0: 154.5 million trades, June 2021 to January 2026, with taker side. It came from the Kalshi API, so the tag cannot grant rights Kalshi withheld, and it covers only nine post-sample months.

**Cleanest route, all owner steps:** read both documents; become a member before any bulk pull; ask Kalshi Research for written consent to agent-assisted research. Until then, no further pulls.

## 2. My own idea: dropped

Four days of history, median funding at fair value, about 50% odds the product survives the 31 December SEC deadline and the court challenge, at best USD 300 a year, API terms unread. I withdraw it, logger included. Revisit only if it is alive in March 2027.

## 3. Revised position

**One path:** D's replication on the post-April-2025 tape, with A's economics tails as the second pre-declared hypothesis. Weather first: it survived the Washington geofence and carries no maker fee. No mentions until the January ruling.

**I back it only if:** the owner clears the data route first; the no-outcome power gate passes; fills count only on trade-through, with errors clustered by event and day and z above 3; sizing is 1% per cluster and 10% per shock; and the January ruling leaves the category open to New York.

**Odds (judgement):** compliant data route within a month, 60%. Holdout shows z above 3, 20%. Survives fill realism and paper trading, 6%. Pays over USD 500 a year after tax with access intact, 2%.