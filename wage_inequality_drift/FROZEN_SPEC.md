# Frozen specification: wage_gap_drift_v1 (exploratory, unvalidated, unscored)

Frozen 2026-12-21 before any outcome was viewed. No outcome has been viewed. Hash recorded in out/spec_hash.txt.

## Inputs
- Wage source: BLS OES/OEWS national industry-specific files `oesm{yy}in4.zip`, vintages May 2012 to May 2022, file `nat4d_M{yyyy}_dl`, row OCC_CODE 00-0000, hourly columns H_PCT10 and H_MEDIAN. May 2023 (released 2024) is excluded.
- W = ln(P50). D = ln(P50 / P10). Suppressed or top-coded cells are missing; never imputed, never replaced by the mean, never built from occupational percentiles.
- Availability = BLS news release date at 10:00 a.m. Eastern for that vintage. A vintage stays current until the next release. No interpolation.
- G = D_t minus mean(D_{t-1}, D_{t-2}, D_{t-3}), same NAICS code, all four vintages inside one comparability regime.
- Primary regime (strict): {2012-2016}, {2017-2020}, {2021}, {2022}. Breaks: NAICS 2017 mapping (May 2017), MB3 estimation (May 2021), NAICS 2022 and MB3 wage-processing update (May 2022). The lenient regime (no breaks) is a sensitivity count only and may not be scored as a second version.

## Events
- Domestic exchange-listed nonfinancial operating companies, historical membership from contemporaneous records (not yet built).
- News timestamp = EDGAR acceptance time (Eastern) of the 8-K carrying Item 2.02 and Exhibit 99.1, unless an earlier public release or preliminary figure is documented; unresolved timing is excluded.
- S = (GAAP operating income, current quarter minus same quarter last year, both as originally disclosed) / same-quarter revenue last year. Prior revenue must be positive. Restated, reclassified or otherwise noncomparable prior figures are excluded.
- Signal frozen at close of the first full regular session that starts after the news is usable. Entry at next regular open (session 1). Exit at close of session 20.
- Industry: one 2017 NAICS four-digit group (BLS aggregate where BLS publishes one) from the issuer's previously disclosed primary business; diversified, foreign-payroll-dominant, franchise-dominant and ambiguous issuers excluded before any outcome is seen.

## Models (expanding-window ridge, lambda = 10 on standardized slopes, intercept unpenalized, warm-up 250 completed outcomes, rows with any missing input dropped identically from B and C)
- B: S, W, S*W, industry intercepts, industry slopes on S, labor intensity, log size, momentum, first market reaction when lawfully observable.
- C: B plus G and S*G.
- Diagnostic: B plus G only. Not a trading rule.
- Predicted sign (frozen, one direction only): S*G coefficient positive, meaning a widening lower-tail gap lengthens drift after operating news. Long only.

## Portfolio
- $3,500 cash, long only, no leverage; B and C equally funded; $250 open worst-case loss per strategy; $500 annual realized-loss cap across both; worst-case loss = full notional plus stressed fees.
- Trade only when forecast excess return > 1.5 x expected round-trip cost. Rank by forecast net of cost; ties by issuer ID. Missed fills are not replaced.

## Gates (unchanged from directive)
- Coverage: >= 8 usable years or >= 1,000 independent bets after warm-up and losses, development and reserved spans reported separately.
- Development net t >= 2.00 for this single version. Trial count for this study: 1 (lenient regime is not a second version).
- Final 30% chronological holdout and everything from 2024-01-01 stay closed.
- Live validation requires separate authorization, >= 6 months and >= 1,000 tiny live bets.

## Status
Scoring is blocked: no authorization covers this study, data and version. guard.load_returns() raises.
