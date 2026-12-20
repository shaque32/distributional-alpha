# Critique 01: Equity factor quant (cross-sectional anomalies, event studies, earnings-announcement returns)

## Verdict
Round 4 was run honestly: it killed R4-L on real noise before any outcome, and it dropped R4-M with arithmetic that is correct (median consumer 3-v-3 spread volatility 11.5 percent a year, so a 2 percent spread needs about 493 years). My direct answer to the main question is **none**. Events are the right unit for return tests, but only when two things hold: the event windows are short and many, and the inequality signal varies across firms within an event date. Under the hard limits, the only cleared return data is the Ken French daily industry file. It gives at most about 33 macro-release events in the horizon, and their drift windows tile the calendar, so the "event" design falls back to a time series. The firm-level earnings-announcement design is the only return design with enough events. It has no free licence-clean price source, and even with paid prices its inequality slope is identified by about 10 quarters unless the signal is firm-specific. I recommend a programme close-out report, not a Round 5 search.

## What Round 4 got right
- R4-M was judged on calendar-time Sharpe from an exposure-free covariance read (`round4/power/R4-M/years_needed.json`), not on the count of stocks.
- R4-L reported effective clusters (8.1) and the top industry's weight (0.32), not the 8,788 cells.
- The report says the earnings-announcement proposal is "Power not estimated" rather than inventing a number (report_4, costed proposal item 2).

## Top flaws or risks in Round 4
1. **The costed proposal oversells event power.** Item 2 says the Norgate design makes "events, not one spread, the unit". That holds for the announcement return. It does not hold for the inequality slope when the signal is national (for example low-wage earnings growth), because every firm in a quarter shares it. With quarter effects the slope is identified by about 10 forward quarters. This is the same failure as R4-L's 8 effective industries, moved to the time axis. The proposal should say so.
2. **The proposal pairs prices with no firm-specific inequality signal.** It notes that prices "do not create a group-incidence link by itself", but it does not price the signal that would create one. Without it the design is a generic earnings-announcement anomaly, which is out of mission.
3. **No event-window volatility was recorded anywhere.** The R4 review synthesis rejected my earlier "about 30 events" because it used daily rather than window volatility (correct). Round 4 then computed no window volatility for any event design, even though the cleared French daily file allows it. Spread volatility per window is a second-moment read that touches no outcome.
4. **The tradeability path is untested.** French portfolios are a "gross proxy, not tradeable" and no ETF price source is cleared.

## Candidate free-data themes considered
I use the lab's bar: one-sided z above 3 with 80 percent power, so the required signal-to-noise is 3.00 + 0.84 = 3.84. For a slope on a standardised signal with N independent events, the minimum detectable effect is b = 3.84 × σ_window / √N. For a two-group difference split evenly, N = 4 × (3.84 σ / d)².

**A. Industry drift after BLS earnings releases (French daily 49 industries; BLS LABSTAT).**
- Unit: monthly Employment Situation releases, with the surprise in production and nonsupervisory average hourly earnings as a lower-wage proxy. Outcome: low-income-customer minus high-income-customer consumer industries.
- Events: registration is about 2027Q1 at the earliest, and the verdict must allow publication lag, so N is about 33 releases.
- Window volatility: 11.54% / √252 = 0.73 percent a day (median from `years_needed.json`).
- Drift window, days 1 to 20: σ = 0.73 × √20 = 3.26 percent, so b = 3.84 × 3.26 / √33 = 3.84 × 3.26 / 5.745 = 2.18 percent per 1-SD surprise per release. At 12 releases a year that is about 26 percent a year of conditional drift, more than ten times R4-M's 2 percent premium. It is not plausible.
- The 20-day windows also cover almost every trading day, so this is a calendar time series in disguise.
- Day-0 window: b = 3.84 × 0.73 / 5.745 = 0.49 percent. That is reachable, but a day-0 reaction to news is pricing, not mispricing. The lab's level-4 rule needs drift.
- Other gaps: there is no free consensus, so "surprise" is an AR residual the market may already beat. The CPS usual-weekly-earnings deciles are a cleaner inequality signal, but they come out quarterly, giving about 11 events, which is worse.
- Licence: French is local use only, not redistributable (lab ruling). BLS is cleared. No external anchor exists for macro-release industry drift (none found).
- Trade path: none cleared (no ETF prices). **Fail.**

**B. Consumer-firm earnings announcements conditioned on public low-wage income data.**
- Unit: firm announcement, with a 3-day abnormal return.
- Supply: roughly 300 consumer-facing US firms above the 20th NYSE size percentile (my estimate, unverified) × about 10 forward quarters, so about 3,000 events. Dates would come from 8-K item 2.02, which needs EDGAR, and EDGAR has no approved contact.
- Window volatility: 3-day abnormal-return SD of about 6 percent for mid and large caps (my assumption, unverified; the gate must measure it).
- Anchor: Froot, Kang, Ozik and Sadka (JFE 2017; NBER w22366, verified to exist) link a firm-specific real-time sales proxy (mobile-device foot traffic) to excess announcement returns of 3.4 percent (the summary figure; the sort definition is unverified). The lab's haircut gives 3.4 × (1 - 0.58) × 0.5 = 0.71 percent. Required events: 4 × (3.84 × 6 / 0.71)² = 4 × 32.45² ≈ 4,210. That is above the roughly 3,000 supply even with a proprietary firm-specific signal.
- A public state-level low-wage signal mapped through store footprints would capture a fraction of that. At a quarter of the anchor (0.18 percent) it needs about 65,000 events.
- If the signal is national, effective units are about 10 quarters.
- Licence: no free single-name price source clears. Yahoo and Stooq are excluded. Tiingo needs an account and token (sign-up is banned) and limits free data to "internal and personal use" with no redistribution (verified on its documentation page). Every API-key vendor fails the same way.
- Trade path: a 3-day long/short in large-cap consumer names is executable for an individual, at round-trip costs of perhaps 10 to 20 basis points (unverified). But there is no test. **Fail (data and power).**

**C. Earnings-season concentration in French daily industry returns.**
- Diluting firm events into value-weighted industries keeps the noise and divides the signal by the event's portfolio weight. Announcement dates still need EDGAR. **Fail.**

## If none: the smallest paid or approval-only option that changes the answer
In order of cost:
1. **EDGAR contact approval (free, owner action).** This buys 8-K announcement dates and store footprints by state from 10-Ks. It enables no return test by itself, because there are no prices. It is necessary for any firm-event design, but not sufficient.
2. **Norgate US packages, USD 270 to 787.50 a year** (`round4/proposal/sources.md`; delisted coverage and AI-processing licence unverified), **plus EDGAR.** This buys about 3,000 consumer-firm announcement events in a 10-quarter window. Effective units for an inequality slope: about 10 quarters with a national signal. With a footprint-weighted state wage signal, the units come only from the cross-firm spread of footprints, which is small for national chains. I estimate tens of firm-quarters' worth (unverified). This does **not** change the answer on its own.
3. **Income-segmented card-spending or foot-traffic panels at firm level** (price not public), plus prices. This is the first purchase that adds a firm-specific, inequality-linked signal: spending by low-income customers at each firm. It buys about 3,000 nearly independent events after quarter effects. Against the haircut anchor that needs about 4,200, it still falls short within 36 months, so even this is marginal. The owner should treat it as the only purchase worth pricing, and only if the horizon or the sample of firms can grow.

## Must-have clauses for a Round 5 prompt, or for a programme close-out report
- "Close-out finding: under the hard limits, no free licence-clean single-name or ETF price source exists (Yahoo and Stooq excluded; key-based vendors such as Tiingo require sign-up and bar redistribution). Market-level tests run with power to date: 0."
- "An event design counts its effective units as the number of independent values of the signal, not the number of events. If the inequality signal varies only by date, effective units equal the number of dates."
- "Every event card records the event-window volatility from a second-moment read of cleared data, then computes b = 3.84 × σ_window / √N_eff. Windows that overlap or tile the calendar are scored as a calendar time series."
- "Level 4 requires post-event drift. A day-0 reaction to public news is reported as pricing, not mispricing."
- "Costed proposal item 2 is restated: prices alone buy events but not inequality variation. It is paired with the firm-specific signal it needs, and power is estimated at the haircut anchor (Froot et al. 2017: 3.4% × 0.42 × 0.5 = 0.71%), which needs about 4,200 independent events at 6% window volatility."
- "No Round 5 search runs unless the owner buys or approves a firm-specific inequality signal, not prices alone."

Sources checked: [NBER w22366](https://www.nber.org/papers/w22366); [Tiingo documentation](https://www.tiingo.com/documentation/); repository files cited above.
