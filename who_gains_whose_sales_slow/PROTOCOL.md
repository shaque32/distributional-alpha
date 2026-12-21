# Protocol: Who gains, and whose sales slow down?

Version 1 (draft, director). Date 2026-12-21. Development-only, exploratory. Registered separately from every
earlier study. The dates studied (forecast origins 2012-04-01 to 2018-03-31) were already used by earlier
specifications in this project (stock-return spec bfae70ca, wage-gap earnings protocol 7adf3ce7 and others).
Nothing here can count as holdout evidence. The wage-dispersion strategy stays closed: no wage-gap variable,
mapping or model from 7adf3ce7 is used.

## 0. Boundary

* Sealed: every date from 2019-03-29 onward, every earlier protected window, and the original final 30%.
  No prices, returns, analyst consensus, Kalshi data or orders.
* SEC inputs: Financial Statement Data Sets (FSDS) archives 2010q1 to 2018q4 (authorized private copies from the
  earlier development run, hashes in its MANIFEST.json), EDGAR full-index files 2010Q1 to 2018Q4, and EDGAR
  filing documents filed on or before 2018-12-31 only. The SEC User-Agent is read from the environment variable
  SEC_UA and never written anywhere. At most 3 requests per second per worker.
* BLS inputs: Productivity and Costs news releases (archive copies) dated 2010-01-01 to 2018-12-31 only;
  Consumer Expenditure Survey 2010 aggregate expenditure shares by income quintile (released September 2011).
* Date restrictions are applied before retrieval, including caches: no URL that serves post-2018 values is
  requested (for example no current time series or submissions API).

## 1. National distributional measure D

* Source: BLS Productivity and Costs release, Table 6 (historically), "Nonfinancial corporate sector",
  seasonally adjusted, section "Percent change from corresponding quarter of previous year". Heading and units
  checked in every release; a release whose table is not the nonfinancial corporate sector or not
  year-over-year percent changes is logged and not used.
* At forecast time T, use the latest release published on or before the calendar date of T (releases at
  08:30 ET; T is end of day), and in it the latest reference quarter (top row of the year-over-year section).
* p = unit profits YoY / 100, w = unit labor costs YoY / 100. D = 100 x [ln(1+p) - ln(1+w)].
* Controls from the same row: output per hour, employee hours, real hourly compensation, implicit price
  deflator, each as 100 x ln(1 + x/100).
* No backfilling. A missing or unverifiable value makes the release unusable; the previous release is NOT
  substituted (the origin is then not input-eligible and is logged).
* Interpretation only (never in model selection): labor share growth = (1+ulc)/(1+deflator) - 1.

## 2. Customer exposure H and company assignment

* Weights: CE 2010 Table "Quintiles of income before taxes: Shares of annual aggregate expenditures and sources
  of income" (BLS, released September 2011). H(category) = (share lowest 20% + share second 20%)/100 - 0.213.
  Held fixed. No microdata, no later CE year.
* Frozen nonoverlapping category dictionary (published rows; one leaf per company):
  Food at home; Food away from home; Alcoholic beverages; Other lodging; Electricity; Natural gas; Telephone
  services; Water and other public services; Personal services; Housekeeping supplies; Household furnishings
  and equipment; Apparel and services; Vehicle purchases (net outlay); Gasoline and motor oil; Maintenance and
  repairs; Vehicle rental, leases, licenses, and other charges; Public transportation; Medical services; Drugs;
  Medical supplies; Fees and admissions; Audio and visual equipment and services; Pets, toys, hobbies, and
  playground equipment; Other entertainment supplies, equipment, and services; Personal care products and
  services; Reading; Education; Tobacco products and smoking supplies.
  Not matchable (excluded by definition): shelter rows, health and vehicle insurance, finance charges,
  Miscellaneous, cash contributions, personal insurance and pensions.
* Necessity indicator (locked before any outcome): CE rows inside the BLS Supplemental Poverty Measure basic
  bundle "food, clothing, shelter, utilities (includes telephone)" (BLS presentation spm_pp_foundation11.pdf; PDF created 2011-10-27, slides dated January 2011; both before 2012-04-01):
  Food at home, Food away from home, Apparel and services, Electricity, Natural gas, Water and other public
  services, Telephone services. All other dictionary rows = 0.
* Candidates: US-address (FSDS countryba = US), nonfinancial issuers whose FSDS SIC is in a consumer-facing list
  (retail 5200-5999, consumer services, utilities, telecom; list in customer/candidates.csv), with at least one
  quarterly revenue of $10 million or more filed 2011-01-01 to 2018-03-31. SIC guides discovery only.
* Assignment rule per annual report: an issuer is assigned category k from the date its 10-K becomes public
  (T after its filing date) until its next 10-K, only if that 10-K (or earlier documents) documents that at least
  70% of consolidated revenue is direct US consumer sales in category k. Separate disclosures combine as lower
  bounds: two shares -> max(0, a + b - 1); three -> max(0, a + b + c - 2). Wholesale, franchise royalties,
  rent from franchisees, B2B and government revenue are not direct consumer sales. Indeterminate -> excluded.
  An earlier filing may classify a later date; a later filing never classifies an earlier date.
* Screening economy (disclosed): an issuer whose first in-window 10-K shows a structural reason for exclusion
  (manufacturer selling through wholesale/retail partners, mostly business customers, mostly non-US, multiple
  categories with none near 70%) is rejected for that and later filings unless its SIC changes; this can miss a
  later business change (it never adds future information).
* Restaurants: alcohol sold in restaurants belongs to "Alcoholic beverages". Where alcohol share is disclosed it
  is subtracted from the food-away-from-home share; where undisclosed, the row is flagged alcohol_undisclosed.
* Pharmacies: third-party-paid prescriptions are not consumer out-of-pocket spending (the CE Drugs row is
  out-of-pocket); an issuer qualifies for Drugs only with documented out-of-pocket share >= 70%.

## 3. Accounting panel and target

* One row per issuer x fiscal quarter q from the issuer's own original 10-Q / 10-K (no amendments). Revenue tag
  priority, Q4 = annual minus nine-month YTD from the original Q3 10-Q (same tag, both public), duplicate-value
  conflicts -> noncomparable, fiscal identity windows: carried forward from protocol 7adf3ce7 after verification.
* Public time: EDGAR filing date; forecast time T = end of (filed + 1 calendar day), ET.
* Eligible origins: T from 2012-04-01 through 2018-03-31 (calendar dates of T).
* Inputs (all from original filings public before T): R(q), R(q-1), R(q-4), R(q-5), R(q-2), O(q), O(q-4).
  growth g0 = 100[R(q)/R(q-4) - 1]; lagged growth g1 = 100[R(q-1)/R(q-5) - 1]; size = ln R(q);
  margin m = O(q)/R(q); margin change dm = m(q) - O(q-4)/R(q-4).
  Require R(q) > 0, R(q-1) > 0, and R(q-4), R(q-5), R(q-2) >= $10 million.
* Fiscal windows (period end of target minus period end of q): q-1 -100..-80; q-2 -195..-170; q-4 -380..-350;
  q-5 -475..-440; q+1 80..100; q+2 170..195. Never "next available".
* Timing: T must fall inside q+1 and strictly before q+2 begins. The end of q+1 is predicted from the known
  calendar as period(q) + [period(q-3) - period(q-4)] when q-3 is known, else period(q) + 91; require
  T <= that date. Quarter length (period end minus previous period end) outside 84-98 days -> irregular, excluded.
* Comparable weeks: g0 requires |len(q) - len(q-4)| <= 5 days; g1 the same for q-1, q-5; the outcome requires
  |len(q+2) - len(q-2)| <= 5 days. A failing outcome is logged as label_noncomparable (not scored).
* Outcome Y = 100[R(q+2)/R(q-2) - 1], percentage points of YoY revenue growth. R(q+2) from the issuer's original
  filing for q+2, filed after T, within 270 days of T and on or before 2018-12-31.
* Label flags: scored, late, missing, exited, noncomparable. A disappearing company is never a zero.
* 2016 gap and repair rule: for every candidate issuer and every date, original 10-Q / 10-K accessions in the
  EDGAR full-index but absent from FSDS are recovered from the filing's original XBRL instance with the same
  tags and rules. Unresolved holes are logged with affected rows.

## 4. Models

* Reference: Yhat = g0.
* B (conventional): g0, g1, size, m, dm, fiscal-quarter indicators, category indicators, H, D, the four macro
  controls, H x each control, D x necessity.
* C (distributional): exactly B plus D x H.
* Ridge: minimize mean squared training error + 0.001 x sum of squared slopes; intercept unpenalized. Continuous
  company predictors (g0, g1, size, m, dm) clipped at training 1st/99th percentiles (same bounds on prediction
  rows); interactions built after clipping, then all columns standardized with training mean/SD; constant
  columns dropped. Outcomes unchanged (no target winsorizing). Same rows, history and penalty for B and C.
* Refits at the first day of each calendar quarter, 2014-01-01 to 2018-01-01. Training = origins with T before
  the refit date whose label filing date is before the refit date. Predictions for origins with T inside that
  calendar quarter. Origins 2012Q2-2013Q4 are initial training only.
* Every prediction batch is saved and hashed before labels are attached. Test: removing future rows leaves
  earlier predictions unchanged.

## 5. Scoring

* d = |Y - Bhat| - |Y - Chat| (positive favours C), percentage points.
* Primary: mean within issuer within forecast quarter (calendar quarter of T), then equal weight across issuers,
  then equal weight across forecast quarters. Same weighting for MAE of reference, B, C.
* Also: percentage reduction 100(MAE_B - MAE_C)/MAE_B; share of quarters with positive quarter mean; sign of the
  D x H coefficient (original units) at every refit; R-squared of D x H on B's columns in each training set.
* Per quarter: slope of B's signed error (prediction minus actual) on H across issuers where at least 3 distinct
  H values; correlation of these slopes with the quarter's mean D.
* Interval: 10,000 moving-block draws of 4 consecutive calendar quarters (quarter index includes empty
  quarters, which contribute nothing), seed 20261221, paired quarter means; 2.5th/97.5th percentiles.
* Leave-one-calendar-year-out and leave-one-category-out (no refit), largest contributors, equal-category
  sensitivity (category means within quarter, then across categories, then quarters).
* Prespecified margin-story descriptive: rows with dm > 0 and g0 <= 0; their contribution to the primary sum.
* Missing-label rates by category, quarter and H tercile.

## 6. Decision (applied in this order)

1. Unmeasured: D, H or the revenue panel could not be obtained for any forecast quarter.
2. Inconclusive (coverage): fewer than 3 categories or fewer than 8 forecast quarters with scored rows.
3. No support: primary <= 0, or the D x H coefficient is positive in a majority of refits.
4. Replication candidate: primary > 0, MAE_C < MAE_reference, D x H negative in a majority of refits, interval
   2.5th percentile > 0, and every leave-one-year-out and leave-one-category-out estimate > 0.
5. Otherwise Inconclusive, with the exact limitation.

## 7. Director decisions after wave 1 (before any model fit or outcome statistic)

1. BLS 2017-02-02 release: only the reissued (2017-02-08) copy survives. Strict reading adopted: its values are
   public from 2017-02-08; T from 2017-02-02 to 2017-02-07 uses no release (not input-eligible). 2012-12-05:
   values public from 2012-12-17 (reissue). 2013-08-16: no nonfinancial table; T 2013-08-16..2013-09-04 not
   input-eligible. No substitution of earlier releases.
2. Assignment join: at T, the issuer's latest listed 10-K filed on or before the calendar date of T decides
   (accept -> its category; reject -> excluded). An assignment older than 400 days at T is stale (excluded).
3. A second, outcome-blind customer pass re-reads filings rejected only for extraction reasons (indeterminate,
   US share unverified, alcohol weighting unresolved, revenue parse failed) and proceed issuers without numeric
   disclosure. It may change a decision only with quoted evidence from that filing or earlier ones. Accepted rows
   whose category share rests on the company describing itself as selling only that category's products keep
   the flag b_descriptive_single_category (sensitivity only, no subset selection).
4. Units (corrected in 8.1): acct/origins.csv already stores g0 and g1 in percentage points.
5. Wave-1 feasibility (inputs only, no outcome seen): 8,861 input-eligible origins in the candidate panel; 887
   have an accepted assignment (78 issuers, 10 categories) before pass 2.

## 8. Version 2: amendments after the economist and referee reviews (frozen before scoring)

Reviews: review/economist/ECONOMIST.md, review/referee/REFEREE_PRE.md. The primary test (C = B + D x H), the
target, the scoring weights and the decision rules of section 6 are unchanged.

Disclosure of what the director saw before this freeze: wave-2 tests ran the pipeline on first-pass assignments
and the quant developer reported, from TRAINING labels only, that the D x H coefficient was positive in all 17
refits and that D x H has R-squared 0.80 to 0.995 on B's columns. No evaluation-row error, no B or C accuracy and
no outcome statistic was computed. The amendments below are corrections, data-integrity rules or declared
diagnostics; none changes the primary comparison or the decision rules.

1. Units (referee B1): g0 and g1 are used unchanged (percentage points); the join asserts
   |g0 - 100(R_q/R_qm4 - 1)| < 1e-6 and the same for g1. The reference forecast is g0.
2. Assignments (referee B4): customer/assignments_final.csv is the mechanical merge of pass-1 decisions and every
   pass-2 change carrying quoted evidence (code/make_assignments_final.py), plus two rule applications:
   Flanigan's (bar sales are alcohol under section 2 -> bound about 0.62 -> reject) and related issuers (a
   consolidated, wholly owned subsidiary of another frame issuer is excluded: DISH DBS, subsidiary of DISH Network).
3. D release rule (referee B2): the release with the latest release_date <= date(T) is used whether usable or not;
   the origin is input-eligible only if that release is usable and its values_public_from <= date(T). Never an
   earlier release.
4. Interval and leave-outs (referee B3): quarter index t = 0..16 for 2014Q1..2018Q1, x_t = quarter mean of d
   (issuer means first), missing if empty. rng = numpy.random.default_rng(20261221); S = rng.integers(0, 14,
   size=(10000, 5)); draw b uses indices S[b,j]..S[b,j]+3, j = 0..4, truncated to 17; statistic = mean of
   non-missing x_t (repeats count); numpy.percentile linear, 2.5 and 97.5; no wrapping. Leave-one-year-out drops
   the quarters of one calendar year of T; leave-one-category-out drops that category's rows and recomputes.
   Majority of refits = at least 9 of 17 (a refit without a D x H coefficient counts for neither sign).
5. Freeze order (referee B4): sha256 of this protocol and of assignments_final.csv are recorded in
   freeze/FREEZE.txt before join and predict are rerun; predictions from any other assignment file are void.
6. Interpretation (economist 8.1): "Replication candidate" means only a forecasting regularity worth testing on
   new dates; "No support" does not reject the mechanism, which this design cannot separate from demand-led
   profit swings, real-wage growth with a falling share, or necessity spending.
7. Declared diagnostics (economist 8.2; reported, never used for the decision; same refits, rows and penalty):
   (a) leg split: C_P = B + P x H and C_W = B + W x H, P = 100 ln(1+p), W = 100 ln(1+w); the mechanism implies
   P x H < 0 and W x H > 0. (b) B0 = B without the four H x control columns, C0 = B0 + D x H. (c) Engel necessity:
   necessity_E = 1 where the category's top-quintile aggregate share is below the all-expenditure 38.6; B_E, C_E
   replace D x necessity with D x necessity_E. (d) Without Gasoline and motor oil rows (train and predict).
   (e) DISH DBS kept (sensitivity to rule 8.2). (f) pass-2 changed rows excluded; (g) rows flagged
   b_descriptive_single_category excluded (score-only subsets, no refit).
