# Rebuttal D: attacks, and a protocol nobody can wriggle out of

Agent D, 2026-12-17. No new web reads; facts come from the openings.

## Attacks

**A (economics tails).** "300 liquid clusters a year" is unverified and probably high: initial and continuing claims share one release, and CPI, core and year-on-year share another. I expect nearer 150 (judgement). The main series carry maker fees. The z of 2.7 to 4.2 assumes a 5% null win rate at 95 cents and independent hits; one surprise month breaks both.

**B (mentions).** The strongest effect size, and the worst counterparty: someone may know the script. A gap that widened to 10 to 18 points while professionals arrived looks more like payment for insider risk than free money. The 1,500 and 2,000 event counts are inferred, not counted.

**C (stock perps).** Four days of history, a coin-flip that the market survives, and USD 300 a year at best. It fails the dollar bar below. Drop it.

**D (mine).** Weather first was wrong. With 20 cities a day and an assumed same-day correlation of 0.2, 530 days give about 2,200 effective bets; the smallest detectable edge is 3.84 x 35.7 / sqrt(2,200) = 2.9 cents. B's cited weather edge is about 0.5 cents. My holdout could not see it.

## Why the published edge goes first

Maker profit is taker loss shared among makers, and entry is free. Published anomalies in equities lost roughly half their return after publication (unverified from memory). Here the slope had already halved before the papers appeared. The average maker can still earn while the last in the queue earns nothing; that last maker is the owner. Evidence either way: maker return by quarter from May 2025; return on trade-through fills against all maker fills; live spread and depth; new maker fees.

## Protocol (fixed before any pull)

0. **Terms.** The owner reads the Developer Agreement first. If research use is barred, stop.
1. **Families and order.** (1) Mentions, Yes price 20 to 60 cents. (2) Economics tails, Yes 3 to 10 cents. (3) Daily temperature, Yes 5 to 30 cents. Each family whose outcomes are opened is a trial. Required z: 3.0, 3.2, 3.3. Nothing else.
2. **Order.** Sell Yes (buy No), 20 contracts per strike, posted 24 hours before the listed event start at the last taker-Yes trade price; cancelled 60 minutes before start; held to settlement. Markets without a machine-readable start time are excluded and counted.
3. **Fill rule.** Filled only if a taker-Yes trade prints at least 1 cent above my price inside the window. Size is the lesser of the order and 10% of that through-volume. Trades at my price are not fills.
4. **Fees.** The series fee flag from the API on the freeze date, and in addition 0.0175 x P x (1-P) per contract, rounded up per fill, charged to every family as a stress. The bar applies to the stressed result.
5. **Independence.** One cluster is one event; same-day events on one speaker or company merge; weather and economics cluster by calendar date. Statistic: mean cluster profit in cents per filled contract over its standard error across clusters; also a weekly block bootstrap; report the lower z.
6. **Samples.** Design: to 2026-03-11, used only to estimate variance. Sealed: 2026-03-12 to 2026-12-31, opened once. Declared in advance: July to December alone must show a mean of at least 1.5 cents.
7. **Power gate, counts only.** Count sealed clusters with a trade-through fill, with no settlement data loaded. Pass needs N of at least (3.84 x SD / 2.5)^2: 1,360 clusters at SD 24 cents. This detects 2.5 cents, not the published 1.9. Fail means outcomes stay sealed.
8. **Paper phase.** 90 days, no account and no money, against the live public order book. Record the queue ahead at posting; filled only when later taker-Yes volume at my price exceeds it. Pass: 300 filled clusters, mean at least 1.5 cents, and at least half the sealed estimate.
9. **Stop rule.** A failed gate closes that family for good. No re-specification. After three families, a written negative result. Once live: stop at a 25% drawdown, loss of New York access, or a fee above the stress.
10. **Sizing, only if the owner funds it.** Quarter-Kelly on half the paper-phase edge, capped at 1% of bankroll per cluster and 30% in total. On USD 2,000 that is USD 20 per event.

## Success bar

- After stressed fees: at least 1.5 cents per contract.
- z of at least 3.0 on the sealed sample (3.2, 3.3 for later families).
- At least USD 400 a year on USD 2,000, projected from paper-phase fill rates, against about USD 70 from T-bills at 3.5% (rate unverified). That needs about 20,000 filled contracts a year at 2 cents. Tax under gambling treatment could take a large share.

## Revised position

One path: B's mentions rule under this protocol, weather demoted to third. Mentions is the only family where the claimed edge exceeds what the tape can detect.

Odds (judgement): count gate passes 50%; sealed z of 3 or more 20%; survives paper phase 7%; USD 400 a year with New York access a year on 3%.

Most likely killer: trade-through fills land mostly on strikes that then settle Yes, because the buyer knew the script. Then the conservative-fill return is zero or negative while makers in aggregate still profit.
