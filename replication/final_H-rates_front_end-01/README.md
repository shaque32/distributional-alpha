# Final replication: H-rates_front_end-01

Independent re-implementation of the frozen confirmatory test, written from the registry row, the frozen card
(`hypotheses/frozen/H-rates_front_end-01.yaml`), `governance/policy_cycles.yaml` and the official raw files under
`data/raw_ro` only. No original or shadow code, outputs, reviews or notes were read. No network use.

All results are in the JSON/CSV files written by the code; this README deliberately contains no result numbers.

## How to run

    cd replication/final_H-rates_front_end-01
    python3 -I run.py        # numpy + pandas + pyyaml only; about half a minute
    python3 -I verify.py     # brute-force re-computation of the headline numbers; exits non-zero on mismatch

## Files

| file | content |
|---|---|
| `data.py` | raw loaders (BLS flat files, release-archive index pages, 95 archived earnings releases, GSW curve) with the holdout guard |
| `features.py` | real-time panel: decision dates, target, increments, baseline regressors, W, C |
| `econ.py` | OLS, Newey-West, Hodrick 1B, Clark-West, Student-t and normal tails (no scipy available) |
| `design.py` | regressor list, CP-type factor, expanding walk-forward, first-origin rule |
| `judgment_calls.py` | every place the card was not specific and the choice made (written before the first test run) |
| `run.py` | orchestration: preconditions, then MDE simulation, then the registered test, then labelled sensitivities |
| `verify.py` | loop-based cross-check of b, standard errors, OOS R-squared, Clark-West, first origin |
| `preconditions.json` | decile history start, revision check (first prints versus current file), data audit, holdout guard |
| `mde.json` | minimum-detectable-effect simulation, written before any test statistic is computed |
| `metrics.json` | all test results, threshold criteria and verdict, `judgment_calls`, execution `sequence` |
| `panel.csv` | the estimation panel with reference periods and release dates used on each decision date |
| `forecasts.csv` | walk-forward forecasts and errors per origin |
| `verify.json` | outcome of `verify.py` |

## What is implemented

* Sample: development sample only. Gate 3 approved an empty holdout window, so nothing dated 2024-01-01 or later is
  used. Loaders skip any data line with a 2024+ date key without parsing its values and count such lines
  (`holdout_guard`); release-calendar entries from 2024 on are ignored.
* Decision dates: last weekday of January, April, July, October. Target `rx12(t) = 2*y2(t) - y1(t+12m) - y1(t)`
  from the published GSW zero-coupon columns.
* Predictor: `W(t)*(1 - C(t))`; W from first prints of the first decile and the median (Total, 16 years and over,
  quarterly-average deciles table of each archived Usual Weekly Earnings release), latest quarter released strictly
  before t, expanding standardization, winsorized at 3 SD. C from the latest published 12-month NSA core CPI-U change.
* Baseline: constant, lagged non-overlapping rx12, 2-year minus 3-month zero-coupon slope, recursive CP-type forward
  factor, latest published 12-month payroll growth, unemployment rate, 12-month headline and core CPI, 4-quarter
  median earnings growth, C intercept. OLS, no ridge. (Reduced baseline relative to spec section 2: no survey,
  credit spread or Ludvigson-Ng term.)
* Test: expanding walk-forward from the first origin whose training window holds ten non-overlapping C = 0 origins
  with realized targets; OOS R-squared against the nested baseline; one-sided Clark-West with a Newey-West long-run
  variance (6 quarterly lags). Coefficient b on the full development sample with Newey-West (6 lags), Hodrick (1992)
  1B and the non-overlapping January regression; the most conservative one-sided p is reported. AR(1) of W is checked
  against the 0.9 trigger for Stambaugh/IVX.
* Threshold items: subperiod point estimates on C = 0 dates, leave-one-cycle-out over
  `governance/policy_cycles.yaml`, Holm (row count of the registry only), t above 3.0, and the verdict.
* Preconditions of the card, both run before the test: (1) history start of the decile series and revision status,
  with first prints archived from the stored releases; (2) minimum-detectable-effect simulation for this design.

## Judgment calls

The full list (J1 to J23) is in `judgment_calls.py` and is copied into `metrics.json["judgment_calls"]`. It was fixed
before the first run of the registered test; after that run only this README and `verify.py` were added, and no
design choice was changed. `metrics.json["sensitivity_not_primary"]` re-runs the core statistics under alternative
choices for the standardization burn-in (J3), the earnings vintage in 2003 (J4), the C rounding rule (J6) and the
Newey-West lag (J14). These are for reading deltas against other implementations and are never used for the verdict.

## Known limitations

* Payroll employment and the unemployment rate use real-time release timing but current-vintage values; the raw
  store has no first prints for them. The GSW curve is likewise the current vintage of a revisable staff product.
* The 3-month and other sub-annual zero-coupon yields are evaluated from the published Svensson parameters; the GSW
  short end is an extrapolation.
* The decile series starts in 2000Q1, so the 1990-2007 subperiod and the first three policy cycles have little or no
  data; the sample length and the resulting power are documented in `mde.json`.
* The simulation in `mde.json` also reports the null rejection rates of each test in this design; they are not all
  equal to the nominal level (small sample, overlapping targets, eleven regressors). Read p-values with that in mind.
* Holm across the registry can only be decided at the extremes without the other rows' p-values (J21).
* Stambaugh/IVX are not implemented; the code flags this loudly if the AR(1) trigger were ever met (it is not).
* This replication did not compare itself with the original or shadow results; that comparison is left to the
  lab's own code, which can read `metrics.json` (flat top-level keys for coefficient, standard errors, OOS
  R-squared and Clark-West).
