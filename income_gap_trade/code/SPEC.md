# FROZEN SPECIFICATION: income-gap-dev-1

Exploratory research, not trading advice. Outcome (returns) access is CLOSED. Code in this folder is UNSCORED and may run on
real returns only if a valid authorization file exists (see item 12). No such file exists.

1. Inputs (smallest compatible interface, CSV)
   - survey.csv: release_date (YYYY-MM-DD), ref_month (YYYY-MM), U, L, H (percent; L/H may be missing).
   - events.csv: event_id, cik, issuer, sector, fiscal_period, t_public (ISO datetime, America/New_York),
     timestamp_source (wire|edgar_acceptance), S (comp surprise, pp), conventional predictors (up to 5 columns named x_conv_*).
   - calendar: list of NYSE trading days (input file trading_days.csv; tests use a synthetic calendar).
   - returns are NOT an input of any default path.
2. Derived: D = L - H; dD, dU = value at release k minus release k-1 (immediately preceding monthly release; if a month is
   missing, dD is missing, do not bridge). Report components dL and dH alongside dD.
3. As-of join: for each event, use the latest survey release with release_date strictly before the calendar date of t_public
   (time of day of survey releases is unknown, so a same-day release is NOT eligible).
4. Entry: open of the first trading day that begins after at least one full regular session (09:30-16:00 ET) has elapsed after
   t_public. (07:00 news on day D -> entry open D+1; news at 16:15 on D -> entry open D+2; news at 11:00 on D -> entry open D+2.)
   Exit: close of the 20th trading day after the entry day. Exclude the event (with reason) if any survey release_date falls in
   (date of t_public, entry date] inclusive of entry date, or if t_public lacks a time.
5. Dedup: key (cik, fiscal_period); keep min t_public; later copies/amendments flagged, never new events.
6. Models, paired, identical rows: B features = [S, dU, S x dU, sector dummies, quarter-of-year dummies, x_conv_*];
   C = B + [dD, S x dD]; Diagnostic = C minus S x dD (computed once, never used for decisions). Rows with any missing feature in
   C are dropped from BOTH. Ridge: minimize sum (y - a - Xb)^2 + lambda ||b||^2, intercept unpenalized, X standardized with
   training-window mean/SD only, lambda = n_train (fixed policy, no tuning). Direction policy: two-sided, unrestricted
   (no sign constraint).
7. Walk-forward: at each event's decision date, train only on events whose exit date (label maturity) is strictly before that
   decision date; minimum 24 distinct survey release months in training, else no forecast (cash).
8. Action rule: buy if predicted gross excess return over cash > stressed hurdle = 1.5 x expected round-trip cost (parameter,
   default from a cost table keyed by size bin; placeholder values are parameters, not data). Otherwise cash.
9. Ledger (separate for B and C): start cash $3,500. Hard loss cap: total open notional + costs for a strategy may never exceed
   that strategy's remaining loss budget (initial $250 per strategy per calendar year, combined B+C cap $500 per year), so the
   worst case (all positions to zero) fits the budget. Realized losses reduce the remaining budget. Competing opportunities on
   the same entry date: rank by predicted net excess return descending, ties by earlier t_public then cik ascending. Fractional
   shares as a parameter (default True); if False, floor to whole shares. Settlement T+2 parameter (cash unavailable until
   settled). Dividends and cash interest as optional inputs. No shorts, leverage, derivatives; orders fill at the stated
   open/close only (assumption recorded) plus cost; a missed-fill probability parameter applied deterministically via a seeded draw.
10. Attribution C - B: trades added, trades removed, losses avoided, gains missed, sizing changes, displaced positions, cost
    difference; count of decisions that differ; incremental turnover. Also a lower-risk B variant: B with the hurdle scaled so its
    training-period participation equals C's (calibrated on training data only).
11. Statistics: net t with standard errors clustered by survey release month; block bootstrap by whole survey months;
    chronological seal of the final 30% of survey months in whole-month blocks, with purge of events whose label window overlaps
    the seal boundary. The seal must be enforced in code: any function that touches labels refuses rows in the sealed block.
12. GUARD (fail closed): returns can only be loaded through one function load_returns(path, auth_path). It must raise unless
    auth_path exists, contains the exact SHA-256 of SPEC.md, a study_id equal to "income-gap-dev-1", and approver "shaque32".
    No such file exists and none may be created outside tests (tests create synthetic ones only inside a pytest tmp_path).
13. Trial ledger: trials.csv lists every specification counted (B, C, diagnostic, plus the prior-round single-retailer test as
    "retired, counted") and the t-threshold implied (2.00 / 2.33 / 2.58) given the count; since prior history is incomplete,
    default to 2.58.

## Implementation interpretations (recorded where the specification was silent; these are not changes to the above)

- A. Decision date of an event = the calendar date of t_public (most conservative: the model is frozen no later than the news).
  Training rows need exit date strictly before it.
- B. Survey-month block of an event = YYYY-MM of its as-of survey release (used for clustering, the 24-month count and the
  bootstrap). Seal = last ceil(0.30 x N) distinct survey release months in survey.csv; boundary = first day of the first sealed
  month. Label window = [date of t_public, exit date]. Window start >= boundary: sealed. Start < boundary <= exit: purged.
  Both are refused by every label read.
- C. events.csv may carry an optional size_bin column (small|mid|large) selecting the cost-table row; default "mid".
  The cost table (0.60% / 0.30% / 0.15% round trip) is a PLACEHOLDER parameter, not data.
- D. Cost = round-trip cost fraction x notional, charged in full at entry (reserved in cash and in the loss budget).
  Realized loss of a closed trade = max(0, -net pnl); gains do not restore the budget. Budget year = calendar year of the day.
  Open positions carried into a new year count against the new year's budget. Per-position notional cap and minimum order are
  PLACEHOLDER parameters. The combined B+C cap is implied by the two per-strategy caps and is also verified daily.
- E. Early-close sessions are treated as full regular sessions. Naive datetimes are read as America/New_York.
  A date-only t_public is excluded as "no_time". Dedup is applied before exclusions (a copy is never promoted).
- F. Net excess return y = (exit close + dividend) / entry open - 1 - cash return over the window (cash return a parameter,
  default 0). Dummy levels (first level and Q1 as baselines) come from event metadata only.
- G. Lower-risk B: multiplier k >= 0 on the hurdle chosen from in-sample training predictions so that the share of training rows
  with predB > k x hurdle equals the share with predC > hurdle; k = infinity if C has no training participation.
- H. Net t = mean / SE, SE = sqrt(G/(G-1) x sum over month clusters of (cluster sum of deviations)^2) / n. The statistic used
  by run_unscored.py is the per-event net return difference (C action - B action) x (y - cost).
