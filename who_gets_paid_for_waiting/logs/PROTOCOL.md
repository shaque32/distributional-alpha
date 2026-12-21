# Protocol, fixed before candidates were compared

Written 2026-12-21, before any scout reported. The full directive is `logs/directive.md`; it controls where this file is silent.

## Question
Where can a US retail buyer with a $3,500 cash account (no margin, no shorting) buy an asset at a temporary discount because some holders cannot wait, identify the event in advance, separate the discount from risk, and repeat it often enough to validate?

## Seal (applies before retrieval, including caches and mixed files)
- No transaction-level or market observation dated 2019-03-29 or later. No prices, returns, premiums, discounts, bid rates, redemption or default outcomes of any date for a candidate event. No analyst forecasts. No Kalshi data.
- Current documents may be used ONLY for rules, fees, access, licence terms and dataset structure.
- Published academic papers may be used for documented mechanisms and for who the sellers are. Record the paper's sample dates. Do not use their return estimates to rank candidates.
- If a search result or page exposes protected information by accident, stop reading it, log the exposure, do not use it.
- If a source cannot be filtered before retrieval, read its documentation only.

## Event definition
One distinct bet = one economic decision by the buyer about one issuer, obligor or auction, with its own deadline. Many orders, lots or certificates bought under the same decision are one bet. Raw records are listed separately from bets.

## Inclusion
(a) a US retail cash account can take the buying side under the venue's own rules; (b) signal public before the last retail action time; (c) the holder faces a dated cash decision; (d) exit or eventual cash source is documented; (e) commitment per event fits $3,500 including any further funding call; (f) maximum loss can be kept to $250 per strategy and $500 a year.

## Ranking order (no scoring across a fatal defect)
1. Strength of evidence that a household cash constraint moves the price. 2. Credible independent bets per year. 3. Cost and capital hurdle. Ties and uncertainty are recorded.

## Event trace selection rule
From the earliest year for which the needed original records are retrievable, take the earliest eligible event on each of the first two distinct dates, plus the first near miss that fails exactly one inclusion test. Omit amounts that reveal outcomes.

## Count rule
Raw events, then unique decisions, observable signals, retail-eligible, feasible cash commitments, plausible fills. Cancelled events and missed fills remain in the denominator. Cluster by issuer, sponsor family, venue, common deadline, sector, currency, overlapping holding window. Recalculate after dropping the largest cluster. Years to 1,000 = max(0.5, 1000 / r).

## Closed mechanisms (a new name earns nothing)
The 27 themes in `closeout/desk_rejected.yaml`, geography proxies, consumer lenders, BNPL, Brazil fund flows, overdraft fees, national macro signals, Kalshi. Employee share plans and mandatory tax sales stay closed without new evidence on timing, seller identity and sale pressure.

## Conduct
Read only. No accounts, messages, purchases, orders, paid data, access-control bypass or private personal data. No invented evidence; mark anything not opened as unverified. No agent delegates further.
