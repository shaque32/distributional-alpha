# Protocol: Can we see the top 1% income gap before publication?

Version 1.0, frozen before any outcome value is unmasked. Director: Claude Opus 5.5. Date 2026-12-21.
Exploratory development study. It cannot count as holdout evidence. New trial id: `top_income_nowcast_v1`.

## 0. Boundary and prior trials

* Sealed: every publication dated on or after 2019-03-29, every observation in any file published on or after that
  date, and the lab holdout from 2024-01-01. The original final 30% of the earlier specification begins 2019-03-29,
  so it is covered by the same date. Files never opened: TabFig2017.xls and saez-UStopincomes-2017.pdf (hosted
  2019-03-02, no independent date, withheld as seal-adjacent; costs no first-release coverage), TabFig2018prel.xls,
  TabFig2018.xls, saez-UStopincomes-2018.pdf and later. MTS: June and September 1980 to 2018 only.
* Prior trials checked: round2/trial_ledger.csv, closeout/desk_rejected.yaml (DR01 to DR22), wage_gap_earnings
  TRIALS.csv (branch claude/project-thread-c3p5y8), who_gains_whose_sales_slow (draft PR 11, branch
  claude/project-thread-231px5). No earlier test uses top income shares, capital gains or Treasury receipts as a
  predictor or target. DR20 (distributional national accounts, one national series) is the nearest theme; this
  study is a measurement test, not a trading test, and does not reopen it.
* No prices, returns, consensus, Kalshi, orders, payments, accounts or invented data.

## 1. Outcome

Y(t) = Table A3 column P99-100 (top 1% share of pretax income including realized capital gains, ranked by income
including gains, denominator including all gains) minus Table A1 column P99-100 (top 1% share excluding gains,
ranked and normalised excluding gains), in percentage points, from the Saez TabFig workbooks. This matches the
working paper's cgdiff(1%) construction (see report for version differences). Tax units, United States.

* Admitted vintages: TabFig workbooks only (TabFig2004prel to TabFig2017prel). The 2001, 2003 and 2004 paper
  vintages use a different including-gains denominator (only gains of the top decile) and are not comparable; they
  enter no primary feature or outcome.
* Information date of a vintage, `asof(v)` = the later of its recorded known-public date (bytes held) and any
  printed note date. A vintage is usable at origin t only if asof(v) <= December 31 of t.
* First-release date of year t, `rel(t)`: the earliest admitted vintage containing both series for t.
  * Verified (tier A): a printed-date Saez note names the exact workbook, and the held workbook's internal save
    date is no later than the note date plus 14 days. rel(t) = note date.
  * Otherwise unverified: listed separately with its inferred date, excluded from the primary score.
  * Positive evidence of an earlier, unrecovered release excludes the year from the primary score (2003, and 2007
    via the November 2008 citation). 2009 first appears with 2010 (batch flagged).
* Scoring target: Y(t) from the first-release vintage. Later revisions are recorded separately and never travel
  backward.

## 2. Signal

From original MTS Table 4 (Table III before 1985), current-month gross receipts, June plus September of year t.
W(t) = Withheld, O(t) = Other. G(t) = 100 ln[W(t)/W(t-1)]; X(t) = 100 ln[O(t)/O(t-1)] - G(t). Values as
originally released, reallocations left inside the month as printed. Rows whose release status is `unresolved`
(1980 to 1984) are not used. All used statements were public before December 31 of their year.

## 3. Rows, origins and eligibility

* Feature row s: L(s) = Y of the latest year in the latest admitted vintage with asof <= December 31 of s (never
  from a later vintage); G(s), X(s) as above. Complete if L, G and X exist.
* Training set at origin t (December 31 of t, 23:59 ET): complete rows s < t whose outcome is public by t; outcome
  = Y(s) from the latest admitted vintage with asof <= December 31 of t.
* Forecast origin t requires: complete feature row t; at least five training rows; rel(t) after December 31 of t
  and before 2019-03-29.
* Primary evaluation set: forecast origins with a tier-A first release and no positive evidence of an earlier one.
* Secondary set S1: all forecast origins with any first-release date (adds unverified years). Reported, not used for
  the verdict.
* Sensitivity S2 (definition break, labelled): as primary but L(s) may come from the paper vintages when no TabFig
  vintage is public. Outcomes stay TabFig only. Reported, not used for the verdict.

## 4. Forecasts

Carry: L(t). Median: median of the training outcomes. B: ridge of Y on L and G. C: B plus X. Ridge minimises
(1/n) sum of squared errors + 0.1 sum of squared standardized slopes; training-only standardization with population
standard deviations; unpenalized intercept; constant columns dropped; X flagged unestimable if constant. No tuning,
no other months, features or models.

Forecasts are written and SHA-256 hashed before any first-release value is joined. A separate scorer joins them.
Deletion test: removing all records dated after an origin leaves that origin's forecast unchanged.

## 5. Scoring and verdict

Equal-weight years. Paired MAE (pp) for all four on identical years. Primary gain = MAE(B) - MAE(C); also
MAE(carry) - MAE(C), MAE(median) - MAE(C), median paired gain, years won, sign of X coefficient per refit, and the
smallest gain after dropping each year and each release batch (no refit). Most influential year.

* Worth independent replication: >= 8 scored years and >= 8 release batches, C beats all three, X positive in most
  refits, and every leave-one-year-out and leave-one-batch-out keeps all three gains positive.
* No support: adequately measured and C fails to beat the benchmarks or X has the wrong sign.
* Inconclusive: fewer than 8 years or batches, or concentrated evidence. The frozen paired score is still reported.
* Unmeasured: records cannot be verified.

Any deviation after freezing is registered in logs/DEVIATIONS.md.
