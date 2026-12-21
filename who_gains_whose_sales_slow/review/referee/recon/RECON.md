# RECON: independent reconstruction of the primary result (statistical referee)

Study "Who gains, and whose sales slow down?". Written by `code/make_report.py`; every number below is read from
`out/*.json` produced by the scripts in `code/`. Rerun everything with `bash code/run_all.sh`.
My numbers were written and hashed (`recon_results.json`, sha256 `e0efecd141b09edeba3815dbdcbcd5bb895deb1fa8fbfc115e4f476e0a45c9b6`) before
the developer's `score.py`, `out/score/` or `out/diagnostics/` were opened (first written 2026-12-21T07:33:12Z; reruns reproduce the
same hash).

## 1. Result in one paragraph

Adding the D x H term made the forecasts slightly worse, not better: primary gain = -0.0328 percentage
points (MAE of B 7.8099, MAE of C 7.8427, a -0.42% change). The interval is
[-0.1945, 0.0577] and contains zero. C beat B in 9 of
17 forecast quarters. The D x H coefficient was positive (the opposite of the sign the idea
predicts) in 16 of 17 refits. Decision under PROTOCOL section 6: **No support** (rule 3).
Both fitted models lost to the naive reference forecast (MAE 5.8505). My numbers and the developer's
agree on all 102 compared quantities (largest absolute difference 2.5e-13).

## 2. My numbers

| quantity | value |
|---|---|
| primary gain (pp, positive favours C) | -0.032830269685 |
| MAE reference (g0) | 5.850544826460 |
| MAE B | 7.809896205726 |
| MAE C | 7.842726475411 |
| percentage reduction 100(MAE_B - MAE_C)/MAE_B | -0.420367554449 |
| quarters with positive mean | 9 of 17 (share 0.5294) |
| interval 2.5th / 97.5th percentile | -0.194464670237 / 0.057719646027 |
| share of the 10,000 draws at or below zero | 0.7594 |
| D x H coefficient positive / negative refits | 16 / 1 (own refit (reconstructed)) |
| decision | No support |

Quarter means of d (issuer means first), issuers and scored rows:

| quarter | mean d | MAE ref | MAE B | MAE C | issuers | rows |
|---|---|---|---|---|---|---|
| 2014Q1 | -0.0140 | 5.256 | 6.586 | 6.600 | 36 | 36 |
| 2014Q2 | -0.1271 | 3.714 | 5.984 | 6.111 | 36 | 37 |
| 2014Q3 | 0.3786 | 7.013 | 8.810 | 8.431 | 61 | 62 |
| 2014Q4 | 0.2363 | 5.505 | 7.412 | 7.175 | 69 | 70 |
| 2015Q1 | -0.3682 | 7.426 | 12.326 | 12.694 | 51 | 51 |
| 2015Q2 | -0.9532 | 6.102 | 17.105 | 18.059 | 63 | 74 |
| 2015Q3 | -0.0954 | 9.597 | 14.036 | 14.132 | 58 | 58 |
| 2015Q4 | 0.1437 | 6.284 | 5.772 | 5.628 | 65 | 66 |
| 2016Q1 | 0.0362 | 7.532 | 7.065 | 7.029 | 50 | 50 |
| 2016Q2 | -0.0452 | 5.939 | 5.597 | 5.642 | 58 | 63 |
| 2016Q3 | -0.0753 | 6.924 | 5.762 | 5.837 | 49 | 49 |
| 2016Q4 | -0.0092 | 5.054 | 5.129 | 5.139 | 61 | 61 |
| 2017Q1 | 0.0011 | 4.108 | 6.505 | 6.504 | 44 | 44 |
| 2017Q2 | 0.0233 | 4.595 | 6.328 | 6.305 | 53 | 57 |
| 2017Q3 | 0.0659 | 3.709 | 5.543 | 5.477 | 27 | 27 |
| 2017Q4 | 0.2350 | 4.814 | 6.638 | 6.403 | 58 | 58 |
| 2018Q1 | 0.0094 | 5.886 | 6.170 | 6.161 | 25 | 25 |

Leave-one-calendar-year-out (no refit): 2014: -0.0794; 2015: 0.0550; 2016: -0.0357; 2017: -0.0680; 2018: -0.0355.

Leave-one-category-out (no refit):

| category left out | primary | H | scored rows | issuers | contribution to primary |
|---|---|---|---|---|---|
| Apparel and services | 0.0637 | 0.014 | 302 | 32 | -0.0712 |
| Audio and visual equipment and services | -0.0254 | 0.047 | 29 | 2 | -0.0090 |
| Fees and admissions | -0.0342 | -0.101 | 9 | 1 | 0.0007 |
| Food at home | 0.0032 | 0.067 | 59 | 6 | -0.0376 |
| Food away from home | -0.1113 | -0.018 | 313 | 36 | 0.0422 |
| Gasoline and motor oil | -0.0248 | 0.032 | 15 | 2 | -0.0083 |
| Household furnishings and equipment | -0.0523 | -0.028 | 60 | 7 | 0.0169 |
| Personal care products and services | -0.0318 | 0.015 | 13 | 1 | -0.0011 |
| Pets, toys, hobbies, and playground equipment | -0.0349 | 0.008 | 16 | 1 | 0.0012 |
| Telephone services | -0.0400 | 0.061 | 4 | 1 | 0.0074 |
| Vehicle purchases (net outlay) | -0.0634 | -0.042 | 68 | 4 | 0.0260 |

D x H coefficient (original units) at each refit, from my own refit of models B and C:

| refit | training rows | distinct D in training | coefficient | R-squared of D x H on B's columns |
|---|---|---|---|---|
| 2014-01-01 | 104 | 10 | -1.6306 | 0.9828 |
| 2014-04-01 | 133 | 11 | 21.6790 | 0.9518 |
| 2014-07-01 | 205 | 13 | 8.2978 | 0.9454 |
| 2014-10-01 | 241 | 14 | 6.1526 | 0.9598 |
| 2015-01-01 | 277 | 16 | 15.5421 | 0.9090 |
| 2015-04-01 | 330 | 18 | 11.5610 | 0.9258 |
| 2015-07-01 | 410 | 20 | 10.3524 | 0.9247 |
| 2015-10-01 | 470 | 21 | 11.1291 | 0.9221 |
| 2016-01-01 | 533 | 23 | 9.8934 | 0.8716 |
| 2016-04-01 | 589 | 25 | 4.1621 | 0.8142 |
| 2016-07-01 | 659 | 27 | 5.3815 | 0.8097 |
| 2016-10-01 | 713 | 28 | 4.2692 | 0.8428 |
| 2017-01-01 | 770 | 30 | 2.9276 | 0.8916 |
| 2017-04-01 | 816 | 32 | 2.1437 | 0.8925 |
| 2017-07-01 | 884 | 34 | 1.4847 | 0.9022 |
| 2017-10-01 | 929 | 35 | 2.5300 | 0.8950 |
| 2018-01-01 | 983 | 37 | 2.6534 | 0.8904 |

My refit reproduces all 1004 B and C predictions in the hashed batch files (largest absolute difference
5.0e-11; the files store 12 significant digits) using only rows whose origin and
label filing dates are before the refit date. The coefficient signs are therefore reconstructed, not taken from the developer.

Decision steps: rule 1 not triggered: D, H and the revenue panel available in every forecast quarter with rows | rule 2 not triggered: 11 categories, 17 quarters scored | rule 3 triggered: primary -0.032830 <= 0; D x H coefficient positive in 16 of 17 refits (majority).

## 3. Dependence counts

| count | prediction rows | scored rows |
|---|---|---|
| rows | 1004 | 888 |
| issuers | 100 | 93 |
| categories | 11 | 11 |
| distinct D values | 31 | 31 |
| distinct H values | 11 | 11 |

The 31 D values come from 35 releases covering
17 reference quarters; 83% of the variance of D
across evaluation rows is between forecast quarters. Scored issuer-quarters: 864; forecast quarters with
scored rows: 17. Label status of the 1004 prediction rows: scored 888, noncomparable 79, exited 18, missing 16, late 3 (11.6% not scored).
Food away from home and Apparel and services hold 70% of the prediction rows; 6 of the 11 categories have one or two issuers.

## 4. Comparison with the developer

Compared after my file was hashed: 102 quantities (primary, three MAEs, percentage reduction, share of quarters,
17 quarter means, both interval ends, 5 leave-one-year-out and 11 leave-one-category-out estimates, 17 D x H coefficients and the
sign counts, row, issuer, category, quarter and label-status counts, category contributions, and the supplementary equal-category,
margin-story and H-slope statistics). Full table: `out/comparison_table.csv`.

* Differences larger than 1e-9: **0**. Largest absolute difference: 2.5e-13.
* Interval: both ends agree within 1e-9, so the developer made the random-number calls of PROTOCOL 8.4.
* Scored rows: same 888 (cik, adsh) keys on both sides; largest row difference in Y 5.0e-11 and in d
  5.0e-12 (rounding in the developer's rows.csv).
* Decision: mine No support; developer's No support; the same: True.

## 5. Checks (all passed unless listed)

41 of 42 assertions passed. Failed: manifest_lists_protocol_and_assignment_hashes (plan 0.1).

* The 17 batch files have the sha256 values and row counts of the manifest; PROTOCOL.md, assignments_final.csv, origins.csv,
  labels.csv, vintage_D.csv and ce_weights.csv have the sha256 values of freeze/FREEZE.txt.
* Failed plan item 0.1 (wording only): the prediction manifest does not list the protocol and assignment hashes; it lists the hash of
  model/out/frame.csv and of labels.csv. The link to the frozen assignment file is instead shown directly: my own join from
  customer/assignments_final.csv gives exactly the 1004 prediction rows (no row on one side only), with the same category,
  H, necessity and D on every row, and my refit on that sample reproduces every prediction.
* Sample rebuilt from inputs: 1259 rows, 110 issuers, 12 categories; 1004 evaluation rows and
  255 initial-training rows. One of the 12 categories appears in training only.
* Reference prediction equals g0 of origins.csv (largest difference 6.5e-11); g0 and g1 are percentage points.
* Every prediction row's T lies in the calendar quarter of its batch; (cik, adsh) is unique across batches.
* Outcomes: every scored label was filed after T (lag 131 to 233 days, median
  181), within 270 days and by 2018-12-31. Y recomputed from acct/panel.csv equals labels.csv for all
  888 scored rows (largest difference 7.1e-15); the q+2 panel row is unique for every scored row and its
  quarter length is within 5 days of q-2.
* Known-answer self test (hand-made table with an empty quarter and an issuer with two rows; direct replay of bootstrap draws) passes.

## 6. Departures from RECON_PLAN.md

1. Outputs are in review/referee/recon/ (brief), not review/referee/out/.
2. Plan step 1.2 (developer's scorer run on synthetic labels by the director) was not done. The real comparison agrees on every
   quantity, which is the purpose that step served.
3. Before my numbers were written I read, besides the batch files and manifest: model/out/refits.csv (allowed by the brief) and
   model/out/join_counts.csv and join_meta.json (row counts and input hashes only; no outcome or accuracy number). I listed the file
   names of model/out/score/ and model/out/diagnostics/ without opening them. Plan 0.3 allowed only the batches and manifest.
4. Optional step 5 was run (own refit), so the D x H signs are reconstructed.
5. Supplementary numbers (equal-category, margin story, H slopes, section 7 descriptives) were computed after the developer's
   results had been opened; they are not part of the decision.
6. Cosmetic: PROTOCOL.md still says "Version 1 (draft, director)" in its header although section 8 makes it version 2; the hash
   in the freeze record is of the file with section 8.

## 7. Biggest threat, in plain English

**The test had very little power, and the benchmark it was run against was poor, so "No support" means "nothing could be
detected", not "shown to be false".**

* The national measure D is one number for the whole country. The evaluation rows carry only 31 distinct
  values of it, describing 17 quarters, and only 11 distinct exposure values H (one per
  category). The 888 scored rows are therefore closer to 17 observations times a handful of categories than to
  888 independent ones. At the first five refits the model with 32 to 33 columns was trained on 10 to 16 distinct D values.
* The conventional model B, which C is measured against, is worse than doing nothing clever: its error is 33.5% above the
  naive forecast (last year's growth rate repeated), and it beats the naive forecast in only 4 of 17 quarters. In 2015 its
  forecasts were on average 10.4, 14.8 and 6.6 points too high in Q1 to Q3. I traced this to the national
  columns (D, the four controls and their interactions): in those three quarters they added 10.1, 12.5 and 7.3 points to the average
  forecast, with macro readings up to 4.8 training standard deviations from the training
  mean; across the 17 quarters the national part of the forecast and B's average error correlate 0.90
  (`out/macro_check.csv`). Fitted on very few macro readings with an almost zero penalty, the national columns extrapolated badly.
  A comparison between two models that are both unstable says little about the economic idea.
* The sign of the primary rests on one quarter. 2015Q2 alone contributes -0.0561 of the total
  -0.0328; without it the gain is 0.0247. Leaving out 2015 gives 0.0550; leaving out Apparel gives
  0.0637. The median quarter is 0.0011. The gain is 0.42% of B's error, against a quarter-to-quarter
  standard deviation of 0.289. A sign-flip test on the 17 quarter means gives p = 0.72 (descriptive).
  In the developer's declared diagnostics (not reconstructed by me) the sign also changes with small design changes: 0.0146 with the Engel
  necessity flag, 0.0393 without rows changed in the second customer pass, 0.0320 without descriptively assigned rows.
* The wrong-sign coefficient (16 of 17 positive) is the firmer half of the verdict, but it is not 16 separate confirmations: the
  refits use expanding, overlapping training sets, D x H is 81% to 98% explained by B's other columns, and the coefficient
  shrinks from 21.7 to 2.7 as data accumulate. The developer's diagnostics show the sign count moves to 11 positive, 6 negative
  when the H x control columns are removed.

What this does not threaten: the arithmetic. Row set, labels, predictions, weights, interval and decision were all rebuilt from the
frozen inputs and agree with the developer to rounding error; no future information enters the predictions (my refit reproduces them
from rows public before each refit date). The decision rule was fixed before scoring and gives No support on either of its two
triggers. The reading I would attach is the one in PROTOCOL 8.6: this design cannot reject the mechanism; it found no forecasting
regularity in these dates, which were in any case development dates and not a holdout.

Not checked here (as in the pre-score audit): correctness of individual customer assignments, the BLS table parser, the XBRL repairs.

## 8. Files

* `recon_results.json` (+ `.sha256`): my numbers, column mapping, row counts, assertion results. Identical copy in `out/`.
* `out/comparison.json`, `out/comparison_table.csv`: agreement table. `out/threats.json`: section 7 numbers.
* `out/referee_frame.csv`, `out/build_frame.json`: sample rebuilt from inputs. `out/own_refit_signs.csv`, `out/own_predictions.csv`: own refit.
* `out/recon_rows.csv`, `out/recon_quarters.csv`: scored rows and quarter means. `out/check_join/`: pre-score audit script on the final assignments.
* `out/macro_check.csv`: part of B's forecast that comes from the national columns, by quarter.
* `code/`: build_frame.py, refit.py, recon.py, compare.py, threats.py, macro_check.py, make_report.py, run_all.sh.

No network access was used and no external source was read, so there is no sources-and-rights entry for this folder.
