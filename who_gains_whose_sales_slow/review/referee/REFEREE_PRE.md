# Referee pre-score audit: "Who gains, and whose sales slow down?"

Statistical referee, 2026-12-21. Scope: timing, dependence, selection, before any scoring. Every number below
comes from `review/referee/code/*.py` (outputs in `review/referee/out/`; rerun: `bash review/referee/code/run_all.sh`).
Assignments used: first-pass union of GROUP_A and GROUP_B (pass 2 not finished), so sample counts will move.

Access statement: no outcome value (Y, R_q2, O_q2) was read. From `acct/labels.csv` only `cik, adsh, T,
label_status, label_filed` were loaded. Beyond pure timing checks I tabulated label_status counts by category and
quarter (counts only) for the "missing labels by category" item of my brief; say so if that exceeds the access rule.
I did not open `/home/user/wgs/model`.

## A. What passed

* 10 random eligible origins (seed 20261221) re-linked from `panel.csv`: 10 of 10 unique window links, all inputs
  filed before T, features reproduced, q+1 and q+2 filed after T (`out/spot_check_10_origins.csv`).
* All 8,861 eligible origins: T = filed + 1; every q-1, q-2, q-4, q-5 filing dated on or before T (0 violations)
  and inside its window (0); size screens, 84-98 day rule and the 5-day comparability rule hold (0 violations);
  no q+1 filing public at T; only original 10-Q / 10-K forms in the panel.
* Labels: all 8,154 scored labels are filed after T (gap 121 to 262 days), none after 270 days. The latest label
  is filed 2018-10-15 and the latest T + 270 is 2018-12-26, so the 2018-12-31 cap never binds (no end truncation).
* Assignment dating: assignment and listing filing dates equal the EDGAR index dates (0 differences); no undecided
  10-K sits behind an accepted one; maximum age of a deciding 10-K is 364 days; 5 eligible origins are stale.
* Refit guard: at each refit 57 to 93 sample rows have T before the refit date but a label not yet public, so
  the guard is material and must be tested; training availability is in `out/refit_training_availability.csv`.

## B. BLOCKING (change before scoring)

**B1. Units of g0 and g1 are wrong in PROTOCOL 7.4 and in the quant brief.** `acct/origins.csv` already stores
percentage points: 8,861 of 8,861 eligible rows equal 100 x [R(q)/R(q-4) - 1]; 4 equal the fraction. Multiplying by
100 again inflates the reference forecast a hundredfold, so "MAE_C < MAE_reference" (rule 4) would pass trivially.
Replace 7.4 with:
> "4. Units: acct/origins.csv stores g0 and g1 in percentage points, 100 x [R(q)/R(q-4) - 1]. They are used
> unchanged. The join asserts, for every row, |g0 - 100 x (R_q/R_qm4 - 1)| < 1e-6 and the same for g1, and stops
> otherwise. The reference forecast is g0 from the file."

**B2. The D release rule is not computable as written and a natural implementation substitutes an earlier
release.** Selecting "the latest usable release with values_public_from <= T" silently substitutes the previous
release for all 65 eligible origins in the three gaps (14 after 2012-12-05, 27 after 2013-08-16, 24 after
2017-02-02; 8 of them in the accepted sample, 2 in evaluation). `vintage_D.csv` still shows 2017-02-02 for the
reissued release. Add to section 1:
> "Release selection: take the release with the latest release_date <= calendar date of T, whether usable or not.
> The origin is input-eligible only if that release is usable and its values_public_from (2017-02-08 for the
> 2017-02-02 release) is <= the calendar date of T. No earlier release is ever used in its place. The join logs
> the count of origins removed per release."

**B3. The interval and the leave-out estimates are not uniquely defined.** Add to section 5:
> "Quarter index t = 0..16 for 2014Q1..2018Q1; x_t = quarter mean of d (issuer means first), missing if the
> quarter has no scored row. Bootstrap: rng = numpy.random.default_rng(20261221); S = rng.integers(0, 14,
> size=(10000, 5)), one call. Draw b uses the 20 indices S[b,j]..S[b,j]+3 for j = 0..4 in order, truncated to the
> first 17; its statistic is the mean of the non-missing x_t among them (repeats count). Interval =
> numpy.percentile(statistics, [2.5, 97.5]), linear interpolation. Blocks do not wrap. Leave-one-year-out: drop
> the quarters of one calendar year of T (2014, 2015, 2016, 2017, 2018), mean of remaining x_t. Leave-one-
> category-out: drop that category's rows, recompute issuer means, x_t and their mean; a quarter left empty is
> dropped. 'Majority of refits' = at least 9 of the 17 refits; a refit where D x H was dropped counts for neither
> sign. Issuer = cik."

**B4. Freeze order.** Later refits train on labels of 2014-2017 origins, and the quant brief allows reporting
D x H signs (a decision criterion) before the assignment file exists. Add as section 8:
> "Freeze order: (1) sha256 of this protocol; (2) sha256 of customer/assignments_final.csv; (3) join and predict,
> the manifest recording both hashes and each batch hash; (4) only then may any quantity computed from real labels
> (including refit coefficients) be reported; (5) scoring. The scorer stops if a hash differs. Predictions built
> from any other assignment file are void. Pass-2 decisions are merged mechanically (every change that carries
> quoted evidence), never selected. Anything label-derived that was seen before step 2 is listed in the report."

## C. DISCLOSE (exact text for the report)

**C1. One macro path.** > "D is one national number per release. Evaluation origins use 35 releases, 31 distinct
D values and 17 reference quarters; 89% of the variance of D across input-eligible origins is between calendar
quarters. Quarter-mean D is negative in 10 of 17 quarters, 8 of them consecutive (2015Q4-2017Q3), changes sign 4
times and has lag-1 autocorrelation 0.56. The study observes essentially one profit downturn and its reversal."

**C2. What the interval means.** > "17 quarters give 4 full blocks of 4. Y is a year-over-year rate, so one
issuer's consecutive outcomes share 3, 2 and 1 of 4 quarterly changes; D is itself year-over-year and is repeated
across releases; coefficients come from nested training sets. Dependence can therefore exceed 4 quarters. The
interval measures variability of the mean quarter gain under resampling of these 17 quarters with models, issuers
and the D path held fixed. With about 4 independent blocks, percentile intervals are too narrow (the Student t
multiplier at 3 degrees of freedom is 3.18, not 1.96). It is not evidence about other periods, other D regimes or
the uncertainty of the D x H coefficient."

**C3. The sign-vote is not 17 votes.** > "Refit training sets are nested (74 rows, 32 issuers, 10 distinct D
values at the first refit against roughly 29 slopes and a near-zero penalty; 690 rows at the last). Coefficient
signs across refits are strongly dependent and early ones are weakly identified."

**C4. Concentration.** > "Food away from home and Apparel are 52% and 21% of evaluation issuer-quarters; their H
values are -0.018 and 0.014 and both are necessities, so D x necessity barely differs from D. The standard
deviation of H across issuer-quarters is 0.025. 55% of the centred sum of squares of D x H comes from three
categories with 8 registrants (Audio and visual 20%, Vehicle purchases 19%, Food at home 16%); 39% comes from
calendar 2016. No Electricity, Natural gas or Water issuer is in the sample."

**C5. Duplicate entity.** DISH Network (cik 1001082) and its subsidiary DISH DBS (cik 1042642) are both accepted;
DBS revenue is about 97% of the parent's. They are the entire Audio and visual category. > "Two registrants are
one firm. Prespecified sensitivity (not decision): primary and D x H signs with cik 1042642 removed from training
and scoring."

**C6. Screening.** > "616 of 807 candidates were rejected on one 10-K (the last before 2012-04-01, else the first
after); 2,527 later 10-Ks of these issuers were never read. 108 of the rejections are 'indeterminate' rather than
structural (53 utilities, 28 telecom and 13 airlines in group A) and were not re-read in pass 2. This goes beyond
the screening economy of section 2; it removes the highest-H necessity categories and never adds future
information." Also: GROUP_B used one hand-written configuration per issuer, written after seeing all its
filings; 197 sample rows rest on a descriptive single-category statement and 258 restaurant rows have alcohol
undisclosed.

**C7. Input filters differ by category.** > "Of 1,696 origins holding an accepted assignment at T (107 issuers),
887 are input-eligible; 29 issuers have none. Operating income is unavailable for 34% of Vehicle, 32% of Household
furnishings, 29% of Gasoline, 24% of Food at home, 19% of Apparel and 8% of Food away from home origins. Fixed
windows also exclude 16/12/12/12-week calendars."

**C8. Missing outcomes.** > "In the evaluation sample 634 of 708 rows are scored. Non-scored rows are 45 of 356
for Food away from home and 21 of 163 for Apparel, and none for Vehicle purchases or Audio and visual. Most are
53-week non-comparable quarters, clustered in time (74 of 411 eligible origins in 2017Q3). 'Exited' requires no
later periodic filing at all; an issuer that files once more and then disappears is counted 'missing'."

**C9. Accounting basis.** > "Y compares originally filed values, so acquisitions, disposals and recasts enter Y,
and outcomes are not winsorized in training. 84 evaluation rows have q+2 ending in 2018 (new revenue standard); in
31 the revenue tag of q+2 differs from that of q-2, 28 of them in 2017Q4-2018Q1."

**C10. Timing residue.** > "The end of q+1 is predicted, not observed: 5 eligible origins (2 in the sample) have T
one day after the actual end of q+1 (leap-year effect); 184 eligible origins have no q+1 row to check. 68 10-Ks
of accepted issuers are in the EDGAR index but not in the 10-K listing (58 filed in 2011); one sample row
(cik 1067294, T 2016-09-27) is classified by a 10-K older than an unlisted one already public."

## D. Additional descriptive (not decision) statistics proposed

1. Counts in C1 for the final sample, plus per-quarter distinct D values (`out/frame_by_eval_quarter.csv`).
2. After scoring: autocorrelation of x_t at lags 1-4; correlation of x_t with quarter-mean D; the primary
   separately for the 10 negative-D and 7 positive-D quarters.
3. Interval sensitivity: block lengths 2 and 6, and wrapping blocks.
4. Non-overlap check: the primary computed separately for each calendar quarter of the year (four estimates;
   within each, one issuer's outcome windows do not overlap).
5. Leverage table of C4 for the final sample; leave-one-category-out with refit for the three highest-leverage
   categories; sensitivity C5.
6. Primary excluding the 31 tag-change rows of C9; split of 'missing' into exits and true gaps.

## E. NOTES

* N1. Fix for reproducibility: percentiles by numpy linear interpolation, standard deviation with ddof = 0,
  fiscal-quarter indicators from `pos`.
* N2. H is an exact linear function of the category indicators; only the near-zero penalty separates them. No
  evaluation row has a category unseen in training, but 10 rows at the first refit have fewer than 8 training rows.
* N3. 108 eligible issuer-quarters hold two origins; the within-issuer mean handles them.
* N4. All dates were used by earlier specifications, and the dictionary, necessity list and reading of filings were
  produced with present-day knowledge. The result is development evidence only.
* N5. Decision rules of section 6 were not changed.
