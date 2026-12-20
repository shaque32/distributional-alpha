# Frozen specification: SCE debt-stress income gap before Dollar General earnings

Version 1. Frozen 2026-12-20 (UTC) by the director before any eligible performance inspection. No asset price, return or earnings result for any period has been opened by any team member. The SHA-256 of this file is recorded in logs/SPEC_HASH.txt. Any change after freezing creates version 2 and counts as a second trial.

## 1. Candidate and claim
Decision claim: "When the aggregate probability of missing a debt payment (U) stays fixed and the gap between households earning under $50k and over $100k (D) widens, I expect Dollar General stock to earn less than its usual earnings-announcement return over the two days to the announcement close, because DG's core low- and fixed-income customers are losing spending capacity faster than aggregate indicators and the analyst consensus reflect. A long-only account therefore stays in cash instead of holding DG through the announcement."
- Sign: beta_D < 0 (frozen). Opposite case: trade-down (middle- and higher-income stress raises DG sales) or D widening because high-income stress falls; either gives beta_D > 0, which counts against the claim.
- Identified hypothesis: a widening gap (D changes) interacting with a fixed exposure (DG's disclosed customer mix). Not a rising national income share. The fixed exposure alone is not evidence that inequality increased.

## 2. Instrument and universe
- Dollar General Corp. common stock, ticker DG (NYSE). One security. DLTR is excluded: its own 10-K says Dollar Tree "serves a broad range of income customers".
- Cash: available cash; for 2013-2023 accounting, cash earns the 4-week Treasury bill rate pro-rated (FRED series DTB4WK) as a proxy for a T-bill ETF sweep. Passive alternative: hold DG continuously (buy and hold) and, separately, a broad index ETF (SPY) continuously.
- Events: every DG quarterly earnings announcement with fiscal-quarter results released 2013-07-01 through 2023-12-31, about 42 events. Each event is one independent decision only to the extent that macro shocks differ; inference is by event.

## 3. Timing (all times US Eastern)
- Announcement day A: date of the Item 2.02 8-K for quarterly results (EDGAR acceptance time). Events whose release was not before 09:30 ET on A are flagged and excluded.
- Eligibility: the announcement date must have been public (company date notice or 8-K 7.01) before the decision time. Otherwise the event is excluded.
- Decision time: 15:30 ET on trading day A-2. Entry: market-on-close at the A-2 close. Exit: market-on-close at the close of A. Fixed; no alternative delays or horizons.
- Predictor vintage: the latest SCE monthly release whose release date is strictly before A-2 (a same-day release at 11:00 ET before 15:30 is allowed only if its timestamp is documented; otherwise strictly before). Delta = change between the value used at this decision and the value used at DG's previous decision. Age limit: if the latest release is more than 45 days old at decision, the feature is set missing and the event is dropped for both B and C.

## 4. Inputs
| Name | Formula | Units | Population | Vintage | Frequency |
|---|---|---|---|---|---|
| U | SCE mean probability of missing a minimum debt payment in next 3 months, all respondents | percentage points | US household heads, ~1,200-1,300 per month | as first published (chart workbook of the release month) | monthly |
| D | Same series, income < $50k minus income > $100k | pp | same, subgroups ~50% and ~20% of sample | as first published | monthly |
| dU, dD | change since DG's previous decision | pp | | | per event |
| dGas | log change in EIA weekly US regular retail gasoline price over the same window | log points | | last release before decision | weekly |
| Peer | WMT return minus SPY return over WMT's own announcement day [-1,0], if WMT announced after DG's previous decision and before A-2; else 0 | log points | | | per event |
| Drift | DG 20-trading-day return minus SPY over the same days, ending at the A-2 close | log points | | | per event |
| dSent | change in University of Michigan sentiment index, final value released before decision | index points | | ALFRED vintage | monthly |
Group weights: the SCE income groups' sample shares move over time (about 50/30/20 in Dec 2013). D is a difference of group means, so a shift in shares does not mechanically move D, but changes in who falls in each nominal bracket (no inflation indexing) do. The report states this limit; no correction is attempted in version 1.

## 5. Target and models
- Target y = log(adjusted close at A / adjusted close at A-2) minus the cash return over the same calendar days.
- Model A (benchmark): cash only; and always-long DG on every eligible event (same timing and costs); and buy-and-hold SPY.
- Model B: ridge regression, intercept unpenalised, features [dU, dGas, Peer, Drift, dSent], standardised with training-window moments, lambda chosen by leave-one-event-out CV inside the training window from the grid {0.1, 1, 10}. Expanding window: before each decision, fit on events whose exit is before the decision. Minimum 12 training events before the first scored decision.
- Model C: B plus dD, with the sign restriction beta_D <= 0 (if the fitted beta_D > 0, set it to 0 and refit the rest). The unrestricted estimate is reported separately. Same lambda grid, same standardisation, same training events.
- Decision: long DG iff forecast > hurdle h, where h = 1.5 x expected round-trip cost as a fraction of position. Otherwise cash. Identical rule for B and C.

## 6. Costs, sizing and loss caps
- Expected round-trip cost = 2 x half-spread + SEC Section 31 fee on the sale + FINRA TAF on the sale. Half-spread for DG is unverified; version 1 uses a stated assumption of 5 bp per side and reports break-even cost. Fees use the rate in force on the trade date (table to be supplied; unknown dates use the current rate and are flagged). Charged once, at 1.5x.
- Account $3,500. Loss caps: $250 per strategy (lifetime of this rule), $500 per calendar year across strategies. A stop cannot guarantee a fill and DG can gap on earnings, so position size = min(cash available, remaining strategy loss budget, remaining annual loss budget). The maximum position is therefore $250 at the start, and the maximum possible loss per trade equals the position.
- Fractional shares at $1 minimum (eligibility of DG unverified; if ineligible, whole shares, rounded down).
- Settlement: T+2 before 2024; cash from an exit is reusable after settlement. Events are about 90 days apart, so no overlap.

## 7. Evaluation (not run in this round)
- Sample boundary: development = earliest 70% of eligible events in time order; untouched = latest 30% as one complete time block with a one-event purge between. All 2024+ data sealed.
- Primary statistic: per-event funded net return above cash on the $3,500 account (idle periods included in the annualised series). Paired series: C minus B per event. Dependence: events are about one quarter apart; inference by event with a Newey-West correction of 1 lag.
- Trial family: this is version 1 of one candidate. Prior trial history of the wider programme is unknown, so a development pass requires net t >= 2.58 (not 2.00). Holdout: same sign and net t >= 1.
- Failure conditions: (a) fewer than 10 decisions where B and C differ in development; (b) C's net dollar gain over B not positive; (c) C's gain comes only from holding more cash (checked against a random-timing placebo with C's exposure fraction); (d) unrestricted beta_D > 0.
- Close-out remains binding: a failed development result ends this candidate; no variant search.

## 8. Permission status
No documented permission covers loading DG/SPY/WMT prices for 2013-2023 for this experiment, and the decisive input (D) cannot be built without opening a workbook that also contains sealed 2024+ observations. Version 1 is therefore delivered unscored.
