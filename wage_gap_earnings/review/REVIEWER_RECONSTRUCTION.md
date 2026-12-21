# Reviewer reconstruction (independent, written before opening PROPOSED_STOP.md)

Reviewer: Fable (independent reviewer). Date 2026-12-21. Code: `review/reviewer/recon.py`, `review/reviewer/variant_t.py`
(run with `python3 -I`). Inputs read: PROTOCOL.md, out/model/predictions.csv, out/acct/labels.csv,
out/model/forecast_log.csv, out/acct/inputs.csv, out/acct/E.json. Not read: results.json, quarterly.csv, lovo.csv,
scored_rows.csv, missing_by_*.csv, out/diag_*, code/score.py. All numbers below are produced by my code from the rows
(saved in review/reviewer/recon.json and quarter_means.csv). Units: basis points of prior-year same-quarter revenue.

## Sample

* Primary quarters (complete, ending <= 2018-07-04, refit with >= 500 labelled rows in each of >= 2 vintages, recomputed
  by me from the `train_vintages` strings; agrees with the `identified` flag in all 21 log rows):
  2013Q4 to 2018Q2, 19 consecutive quarters, no gaps. 2013Q2 and 2013Q3 are excluded (one vintage >= 500).
* Predictions in primary quarters: 14,342 issuer-quarters per model. Scored (paired) rows: 13,868.
  Non-scored: exited 306, missing 116, noncomparable 34, late 18 (non-scored share 3.30498%).

## Primary and MAEs (mean over quarters of within-quarter issuer means)

| quantity | value |
|---|---|
| Primary estimate, mean d = MAE_B - MAE_C | -15.3856 |
| MAE P | 2285.65 |
| MAE B | 1843.67 |
| MAE C | 1859.06 |
| MAE C0 | 1860.78 |
| Relative reduction 100 x (MAE_B - MAE_C)/MAE_B | -0.834507 % |
| C vs C0 (MAE_C0 - MAE_C, identical rows; positive favours C) | 1.71872 |
| B vs C0 (MAE_B - MAE_C0) | -17.1043 |
| Pooled row mean of d (not the primary; reference) | -15.0405 |
| Quarters with positive mean d | 7 of 19 |

## Intervals

* Moving-block bootstrap (blocks of 4, with replacement, truncated to 19, 10,000 draws, seed 20261221,
  `default_rng`, `starts = rng.integers(0, 16, size=(10000, 5))`): 2.5th / 97.5th percentiles
  **[-37.7568, -2.84092]**. Bootstrap SD 9.16102. Share of draws <= 0: 0.996000. Full blocks: 4 (19 quarters,
  16 possible starts). Gaps: 0.
* Vintage-year t interval. Modal vintage among scored rows per quarter: M2012 (2013Q4-2014Q1, 2 quarters),
  M2013 (2014Q2-2015Q1), M2014 (2015Q2-2016Q1), M2015 (2016Q2-2017Q1), M2016 (2017Q2-2018Q1), M2017 (2018Q2, 1 quarter).
  M2017 merges into M2016. The leading M2012 group has 2 quarters and no preceding group; the protocol does not say what
  to do. Two readings:
  * (a) leave it as its own group, 5 groups, 4 df: group means -0.711993, -13.3381, -20.1352, -25.8186, -10.7469;
    mean of group means -14.1501, SE 4.27082; t interval [-26.0078, -2.29244] (centred on the primary estimate:
    [-27.2433, -3.52786]).
  * (b) merge it forward into M2013, 4 groups, 3 df: group means -9.12939, -20.1352, -25.8186, -10.7469; mean
    -16.4575, SE 3.95250; t interval [-29.0361, -3.87888] (centred on the primary: [-27.9642, -2.80694]).
* The block bootstrap is the wider interval under every reading, so the decision interval is [-37.7568, -2.84092].
  It lies wholly below zero.
* Reference only (not a protocol quantity): naive t across the 19 quarter means = -1.71198; lag-1 autocorrelation of
  quarter means 0.259456.

## Quarter means of d

2013Q4 1.03197; 2014Q1 -2.45595; 2014Q2 -22.8878; 2014Q3 4.62457; 2014Q4 -9.18675; 2015Q1 -25.9024; 2015Q2 -3.56368;
2015Q3 -0.833029; 2015Q4 42.9958; 2016Q1 -119.140; 2016Q2 -105.645; 2016Q3 -36.4877; 2016Q4 13.6658; 2017Q1 25.1930;
2017Q2 4.43500; 2017Q3 -32.9602; 2017Q4 -11.5067; 2018Q1 -14.2523; 2018Q2 0.549825.

## Timing and row integrity (count of violating rows; all 63,664 prediction rows, 15,916 filings x 4 models)

| check | violations |
|---|---|
| duplicate (adsh, model) | 0 |
| adsh without exactly 4 models | 0 |
| latest_train_label_date >= refit_date | 0 |
| T outside its calendar quarter | 0 |
| refit_date not the first day of the quarter | 0 |
| T on/after 2019-03-29 | 0 (T range 2013-04-02 to 2018-06-30) |
| T > E - 180 | 0 |
| wage vintage M2018 or later | 0 |
| prediction without a label row / cik or T mismatch vs labels and inputs | 0 |
| T != filed + 1 day (inputs) | 0 |
| scored label next_filed <= T | 0 |
| scored label next_filed > T + 180 days or > E | 0 (max next_filed 2018-10-30) |
| scored Y null; Y != (O_next - O_qm3)/R_qm3 | 0 (max abs diff 1.8e-15) |
| P prediction != S in inputs | 0 |
| R(q-4) or R(q-3) < $10m | 0 |
| forecast_log n_pred / n_train vs predictions | 0 |

Limits of what I verified: these are row-level consistency checks on saved outputs. I did not refit the ridge models,
did not rebuild the accounting panel from FSDS, and cannot verify from rows alone that a label filed before a refit
date was actually the only kind used in training (only that the recorded latest training-label date precedes it).

## Classification implied by protocol section 6.5

Estimate <= 0 -> "No improvement observed". The benchmark is not weak (MAE_B < MAE_P), missing labels are not
material by the 20% rule (3.3%; I did not compute the G-tercile gap here), and C does beat P; none of these change the
outcome because the primary estimate is negative with a decision interval below zero.
