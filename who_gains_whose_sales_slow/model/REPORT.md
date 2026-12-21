# REPORT: Quant developer (model/)

Rerun command and file list: README.md. Tables below are printed by `python3 code/report_tables.py` from the
output files. No statistic of real evaluation labels was computed; score.py was run only on synthetic labels
(out_synth/, out_synth_null/). Real labels were read only through `TrainingLabels.for_refit` in predict.py (scored
labels with label_filed < refit date; Y discarded on load for label_filed >= 2018-01-01).

## Produced
* code/join.py, predict.py, score.py, make_synthetic.py, run_synthetic.sh, common.py, report_tables.py; tests/ (13 tests, all pass).
* out/frame.csv (879 origins, 78 issuers, 10 categories), join_counts.csv, join_exclusions.csv (every excluded origin with reason),
  join_meta.json (input sha256s, flags), 17 prediction batches + PREDICTIONS_MANIFEST.txt, refits.csv/json, coefficients.csv.
* Assignments used: union of customer/GROUP_A and GROUP_B assignments.csv (assignments_final.csv does not exist yet).

## Counts after each join filter (first failing reason)
| step | rows | issuers | categories | removed |
|---|---|---|---|---|
| origins.csv rows (T in 2012-04-01..2018-03-31) | 14451 | 796 |  | 0 |
| input_status == eligible | 8861 | 618 |  | 5590 |
| T in 2012-04-01..2018-03-31 | 8861 | 618 |  | 0 |
| D vintage: drop d_no_release_before_T | 8861 | 618 |  | 0 |
| D vintage: drop d_release_unusable | 8834 | 618 |  | 27 |
| D vintage: drop d_release_not_yet_public | 8796 | 618 |  | 38 |
| D vintage: drop d_values_missing | 8796 | 618 |  | 0 |
| assignment: drop issuer_not_in_assignments | 1733 | 142 | 17 | 7063 |
| assignment: drop no_listed_10k_on_or_before_T | 1732 | 142 | 17 | 1 |
| assignment: drop assignment_conflict_same_day | 1732 | 142 | 17 | 0 |
| assignment: drop assignment_stale_over_400d | 1724 | 142 | 17 | 8 |
| assignment: drop assignment_reject | 879 | 78 | 10 | 845 |
| assignment: drop other assignment reasons | 879 | 78 | 10 | 0 |
| category in CE dictionary (H, necessity) | 879 | 78 | 10 | 0 |
| finite g0, g1, size, m, dm | 879 | 78 | 10 | 0 |
| fiscal quarter known | 879 | 78 | 10 | 0 |

The 887 accepted-assignment origins in PROTOCOL 7.5 are reproduced before the D guards; 8 of them fall in the
D gaps (2012-12-05..16, 2013-08-16..09-04, 2017-02-02..07), giving 879. Prediction rows (T in 2014Q1..2018Q1): 708;
2012Q2-2013Q4 rows (171) are initial training only.

## Refits (training-only quantities; real labels used only as training labels)

| refit | n_train | issuers | categories | n_pred | D x H sign | D x H coef (orig units) | D x H coef (std) | R2 D x H on B cols | synthetic (beta=-40) coef |
|---|---|---|---|---|---|---|---|---|---|
| 2014-01-01 | 74 | 32 | 10 | 28 | + | 39.63 | 4.488 | 0.995 | -52.8 |
| 2014-04-01 | 96 | 35 | 10 | 30 | + | 44.90 | 4.572 | 0.977 | -37.9 |
| 2014-07-01 | 144 | 53 | 10 | 51 | + | 35.94 | 3.300 | 0.972 | -43.4 |
| 2014-10-01 | 172 | 54 | 10 | 53 | + | 22.94 | 2.217 | 0.976 | -29.6 |
| 2015-01-01 | 201 | 56 | 10 | 32 | + | 12.41 | 1.285 | 0.941 | -38.4 |
| 2015-04-01 | 237 | 59 | 10 | 51 | + | 14.85 | 1.916 | 0.961 | -41.0 |
| 2015-07-01 | 295 | 61 | 10 | 45 | + | 9.19 | 1.096 | 0.955 | -44.5 |
| 2015-10-01 | 333 | 62 | 10 | 46 | + | 3.17 | 0.358 | 0.950 | -46.2 |
| 2016-01-01 | 373 | 63 | 10 | 37 | + | 12.56 | 1.354 | 0.852 | -43.5 |
| 2016-04-01 | 411 | 64 | 10 | 47 | + | 9.44 | 0.989 | 0.803 | -43.2 |
| 2016-07-01 | 460 | 64 | 10 | 46 | + | 9.35 | 0.974 | 0.802 | -40.6 |
| 2016-10-01 | 499 | 64 | 10 | 48 | + | 8.52 | 0.991 | 0.840 | -39.9 |
| 2017-01-01 | 538 | 65 | 10 | 34 | + | 5.48 | 0.824 | 0.883 | -38.8 |
| 2017-04-01 | 570 | 65 | 10 | 44 | + | 6.53 | 1.042 | 0.887 | -40.0 |
| 2017-07-01 | 619 | 69 | 10 | 44 | + | 5.25 | 0.874 | 0.894 | -39.8 |
| 2017-10-01 | 651 | 71 | 10 | 45 | + | 7.14 | 1.190 | 0.888 | -40.0 |
| 2018-01-01 | 690 | 73 | 10 | 27 | + | 6.12 | 1.019 | 0.882 | -39.7 |

Original units: pp of Y per unit of D x H (D in 100 x log points, H as a share). R2 is the OLS R-squared of D x H on
B's clipped, standardized, non-constant columns (with intercept) in that training set. B has 30 columns and C 31 in
every refit (no constant column was dropped).

## Synthetic checks (planted Y = 0.5 clip(g0) + 0.2 clip(g1) + beta D H + 2 necessity + N(0, 25) on the real inputs)
flag_newer_unlisted_10k_rows 0
flag_b_descriptive_single_category_rows 197
flag_alcohol_undisclosed_rows 258
g0_g1_units_in_origins_csv percentage_points
out_synth {'decision': 'Replication candidate', 'primary': 1.3026794873493082, 'MAE_ref': 7.728274342049877, 'MAE_B': 5.921878386859385, 'MAE_C': 4.619198899510077, 'dxh_negative_refits': 17, 'share_quarters_positive': 0.8823529411764706} interval 0.8129538772954331 2.24219546041119
out_synth_null {'decision': 'No support', 'primary': -0.02789482425861303, 'MAE_ref': 5.541974512272724, 'MAE_B': 4.599193593895087, 'MAE_C': 4.627088418153701, 'dxh_negative_refits': 13, 'share_quarters_positive': 0.35294117647058826} interval -0.08461164593898181 0.01263422330939613

## Problems and open issues
1. Units: PROTOCOL 7.4 says origins.csv stores g0/g1 as fractions. They are already percentage points
   (g0 equals 100[R(q)/R(q-4)-1] to 3e-14 on all 8,861 eligible rows). join.py checks the stored values against the
   revenue columns and multiplies by 100 only if they are fractions; here it did not. B and C are unaffected
   (standardization is scale-free); the Reference forecast would have been 100x too large under a literal x100.
   Y's units were not checked (that would require reading outcomes); acct/TIMELINES.md documents Y in pp.
2. D x H is nearly collinear with B's columns (R2 0.80-0.99): category indicators, H, D, D x necessity and
   H x controls span most of it, so its coefficient is weakly identified. In the null synthetic run (beta = 0) the
   sign was negative in 13 of 17 refits; refits share most of their training data, so "majority of refits" is a
   weak criterion.
3. Training sets are small early (74 rows, 32 issuers at 2014-01-01) because labels must be filed before the refit.
4. Category indicators: all K categories are included (no reference level); with the unpenalized intercept the
   ridge penalty resolves the collinearity. Fiscal-quarter indicators likewise (Q1, Q2, Q3, FY).
5. PROTOCOL 7.2 rule implemented as written ("latest listed 10-K"); a flag for a newer candidate 10-K absent from
   the list found 0 rows. 197 frame rows carry b_descriptive_single_category, 258 alcohol_undisclosed (kept, flagged).
6. Rerun join.py and predict.py after assignments_final.csv exists; the manifest will change.
7. Scoring choices for the director to confirm: slope of B's signed error uses issuer-mean errors and issuer H per
   quarter; H terciles use 1/3 and 2/3 percentiles of H over predicted rows; equal-category sensitivity averages
   issuer means within category; bootstrap draws 5 blocks of 4 starting in 0..13 of the 17-quarter index and
   truncates to 17 (4 full blocks per draw).
8. No external sources were used; inputs are workspace files whose sha256 values are in join_meta.json and the manifest.
