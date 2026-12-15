# STATE: rates_front_end

Updated 2026-12-15 (Wave 2b, amendment pass). WebFetch calls used this wave: 11 of 25. No shell used.

## Done
- Cards 01 to 04 revised in place as version 2 (v1 kept in hypotheses/archive/). Not validated by code.
- Every registered test now runs on usable data (BLS, Board, New York Fed). Each falsification_rule ends
  with the exact test to freeze.
  - 01 (level 4, Treasury pricing only): predictor W = first-decile minus median usual weekly earnings growth
    (BLS Table 5), sign reversed. Delinquency transitions count only when W confirms them. Atlanta Fed series
    kept as blocked replication.
  - 02 (level 3): design U, W against the SEP funds-rate and unemployment errors (12 observations, labelled
    untestable with power). Design L, Michigan gap against SPF errors, kept but blocked.
  - 03 (level 3): premium against expectation error using the ACM 1-year term premium; SEP and SPF versions
    as cross-checks.
  - 04 (level 3): regime C = 1 if core CPI exceeds 3.0 or the SEP core PCE median for the current year
    exceeds 2.5. Sign map by source of stress. C = 1 today (SEP median 3.3; core CPI 2.9).
- Target for all cards: rx12 from the Board fitted curve, H.15 fallback, never FRED.
- Losing episodes (1994, 2013, 2016 to 2018, 2021 to 2023) each mapped to the rule in cards 01 and 04.
- SOURCES.md appended (entries 26 to 36); three new questions in ASKS_OUT.md.

## Open questions
- Is the Board yield-curve file usable (model disclaimer unread)?
- Start date and revision policy of the quarterly decile series; all core CPI regime dates are recollection.
- Will fiscal_inflation and housing adopt the same C?
- 1990 to 1992 (easing with core CPI above 3.0) threatens the C = 1 sign.
- Holdout is probably mostly C = 1, so it cannot confirm the positive sign.

## Next step
Wave 3 checkers. Before Gate 1: compute C from BLS data, freeze thresholds, and decide whether H1's registered
sign is regime-conditional.
