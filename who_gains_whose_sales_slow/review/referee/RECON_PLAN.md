# RECON_PLAN: independent reconstruction of the primary gain from the prediction rows

Written 2026-12-21, before any scoring, by the statistical referee. To be executed after the freeze by a referee
who has not read the quant developer's scorer (`model/code/score.py`) or its outputs. The reconstruction script is
`review/referee/code/recon.py` (to be written from this plan only; pandas and numpy only; it imports nothing
from `/home/user/wgs/model`). Run it with `python3 -I`. All paths are command-line arguments.

## 0. Preconditions (stop if any fails)

1. PROTOCOL.md and customer/assignments_final.csv have recorded sha256 values, and the prediction manifest
   (`model/out/PREDICTIONS_MANIFEST.txt`) lists the same two hashes and one sha256 per prediction batch.
2. Recompute sha256 of every `model/out/predictions_batch_<refit>.csv`; each must equal the manifest value.
3. From `model/` read ONLY the prediction batch files and the manifest. Read the header of one batch and record,
   in the output, which columns are taken as: issuer (cik), origin accession (adsh), T, reference prediction,
   B prediction, C prediction, category. If any of these cannot be identified unambiguously from the header, stop
   and ask the director; do not open the scorer to find out.

## 1. Dry run without real outcomes (before step 3 is ever run on real labels)

1. Known answer: a hand-made table of 3 quarters, 3 issuers (one issuer with two rows in a quarter, one empty
   quarter) with values chosen so the primary, the three MAEs and the share of positive quarters can be computed
   by hand; `recon.py --selftest` must reproduce them exactly.
2. Synthetic labels: write `review/referee/out/synthetic_labels.csv` with the same keys and columns as
   `acct/labels.csv`, Y drawn from numpy.random.default_rng(777).normal(5, 15) for every eligible origin, the real
   label_status and label_filed kept. Ask the director to run the quant scorer on this file. Compare all outputs
   of section 4 below. Differences are resolved against the protocol text before any real label is used.

## 2. Prediction rows (input side only)

1. Concatenate the 17 batches (refit dates 2014-01-01, 2014-04-01, ..., 2018-01-01). Assert: 17 batches present;
   (cik, adsh) unique across batches; every row's T lies in the calendar quarter that starts at its batch's refit
   date; predictions are finite.
2. Join to `acct/origins.csv` on (cik, adsh). Assert every row has input_status == eligible, the same T, and
   reference prediction == g0 of origins.csv within 1e-9 (g0 is in percentage points; see REFEREE_PRE B1).
3. Rebuild the expected row set independently with `review/referee/code/check_join.py` given
   `customer/assignments_final.csv` (strict D release rule of REFEREE_PRE B2; latest listed 10-K filed on or
   before T decides; age at most 400 days; category in the dictionary). The set of (cik, adsh) with T on or after
   2014-01-01 must equal the prediction rows. Report every difference by row and reason; do not repair either side.
4. Record the category of each row from my own join (not from the batch file); report disagreements.

## 3. Outcomes

1. Read `acct/labels.csv` columns cik, adsh, T, label_status, label_filed, Y. Join to the prediction rows on
   (cik, adsh). Keep label_status == scored. Assert for each kept row: label_filed > T; label_filed <= T + 270
   days; label_filed <= 2018-12-31.
2. Recompute Y independently from `acct/panel.csv` and `acct/origins.csv`: the q+2 row is the unique panel row of
   the same cik whose period end is 170 to 195 days after the origin's period end; Y = 100 x [R(q+2) / R_qm2 - 1]
   with R_qm2 from origins.csv. Assert it equals labels.csv Y within 1e-6 for every scored row, and that
   |qlen(q+2) - len_qm2| <= 5. Report mismatches; score with labels.csv Y only if there are none.
3. Row errors: eR = |Y - reference|, eB = |Y - B|, eC = |Y - C|, d = eB - eC.

## 4. Aggregation (PROTOCOL section 5 with the definitions of REFEREE_PRE B3)

1. Quarter of a row = calendar quarter of T; quarter index t = 0..16 for 2014Q1..2018Q1.
2. Issuer-quarter value = arithmetic mean of the rows of one cik in one quarter (for d, eR, eB, eC).
3. Quarter value x_t = arithmetic mean of issuer-quarter values over the ciks present in quarter t; missing if no
   scored row.
4. Primary = arithmetic mean of the non-missing x_t. MAE_reference, MAE_B, MAE_C the same way from eR, eB, eC.
   Identity check: primary must equal MAE_B - MAE_C within 1e-12.
5. Percentage reduction = 100 x (MAE_B - MAE_C) / MAE_B. Share of quarters improved = count of x_t > 0 divided by
   the count of non-missing x_t.
6. Interval: rng = numpy.random.default_rng(20261221); S = rng.integers(0, 14, size=(10000, 5)) in one call. For
   draw b, index list = [S[b,0], S[b,0]+1, S[b,0]+2, S[b,0]+3, S[b,1], ..., S[b,4]+3] truncated to its first 17
   entries; statistic = mean of the non-missing x_t over that list (repeats count). Interval =
   numpy.percentile(statistics, [2.5, 97.5]) (default linear). Also report: number of non-missing quarters, full
   blocks = 4.
7. Leave-one-year-out: for each calendar year of T in 2014..2018, mean of non-missing x_t over the other years'
   quarters. Leave-one-category-out: for each category present, delete its rows, recompute steps 2-4.
8. Coverage counts: categories with scored rows; quarters with scored rows; scored rows, issuers, issuer-quarters.

## 5. Decision inputs that cannot be rebuilt from prediction rows

The sign of the D x H coefficient at each refit comes from the quant developer's coefficient file. Mark it "taken
from the developer, not reconstructed" unless the optional step is run: refit B and C per PROTOCOL section 4 with
own code (training rows = sample rows with T < refit date, label_status scored, label_filed < refit date; clip g0,
g1, size, m, dm at training 1st/99th percentiles, numpy linear; interactions after clipping; standardize with
training mean and ddof = 0 standard deviation; drop constant columns; minimize mean squared error + 0.001 x sum of
squared standardized slopes with an unpenalized intercept, solved as (X'X/n + 0.001 I) b = X'y/n on centred data;
coefficient in original units = standardized slope / training SD). Compare own predictions with the batch files
(tolerance 1e-6) and own D x H signs with the developer's.

## 6. Decision and comparison

1. Apply PROTOCOL section 6 in order (rules 1-5) to my own numbers; "majority" = at least 9 of 17 refits.
2. Write `review/referee/out/recon_results.json` (all quantities of section 4, the column mapping, row counts
   after each step, assertion results) and its sha256 BEFORE opening the developer's `results.json`.
3. Then compare: primary, three MAEs, percentage reduction and leave-out estimates within 1e-9; share of quarters
   exactly; interval within 1e-9 if the developer followed the same random-number calls, otherwise report both
   intervals and the reason. Any disagreement is reported with the rows responsible; neither result is edited to
   match the other.
4. Report: agreement table, every failed assertion, the decision reached from my numbers, and whether it equals
   the developer's.
