# Protocol: Can wage gaps predict next quarter's earnings?

Version 1 (draft for referee audit). Director: Opus 5.5. Date 2026-12-21. Registered separately from the
earlier stock-return specification bfae70ca (wage_gap_trade). This is a new exploratory forecast inside the
development period. It cannot count as independent holdout evidence.

## 0. Boundary

* Sealed: every date from 2019-03-29 onward (holdout of spec bfae70ca), plus 2024-01-01 onward. Wage vintages
  M2018 and later are never opened. The mixed file wage/grid.csv is never opened.
* SEC inputs: Financial Statement Data Sets (FSDS) quarterly archives 2010q1 to 2018q4 only. The 2019q1 archive
  (mixes sealed dates) is never requested. Filings dated 2019-01-01 to 2019-03-28 are not used (not separately
  fetched in this run).
* E = latest continuously covered filing date, frozen from archive metadata (max `filed` in sub.txt of 2018q4,
  expected 2018-12-31) before any label is evaluated.
* Earliest forecast origin 2012-03-27. Filings before that supply lagged inputs only.
* Admit only forecast dates <= E - 180 days. Label window: 180 calendar days after forecast time.

## 1. Industry and wage inputs

* Mapping (code/industry_map.py, frozen): SEC SIC (1987) -> all 2002 NAICS destinations (Census 1987 SIC to
  2002 NAICS concordance, auxiliary rows dropped) -> all destinations through Census 2002->2007, 2007->2012 and
  2012->2017 concordances. Accepted for NAICS version V only when every destination lies in ONE four-digit group
  that exists as a four-digit OES wage industry (code NNNN00) in a development vintage coded in V. Rejected:
  ambiguous (2+ groups), group not a four-digit wage industry, SIC 6000-6799, SIC 9xxx, 6794, SIC absent from
  the concordance. Issuer SIC is the `sic` field of the filing's own FSDS sub.txt row (dated at filing).
* Issuer exclusions: business address country (countryba) not US; SIC rejected by the mapping. Issuer-level
  multi-business, overseas-staffing and franchise screens beyond the SIC rule are verified on a sample only
  (limitation disclosed).
* Wage: OES national four-digit industry, all occupations, hourly P10 and P50. W = ln(P50), D = ln(P50/P10),
  G = D - mean of previous three annual D (four comparable releases, per prior continuity chains). Cells from
  wage/wage_dev_cells.csv (1,928 eligible cells, M2011-M2017; reproduced exactly).
* At forecast time t the wage vintage is the latest one with release date <= forecast date (release 10:00 ET,
  forecast time is end of day). Its NAICS version selects the mapping. No eligible G -> not input-eligible.

## 2. Accounting panel (one row per issuer x fiscal quarter)

* Population: original 10-Q and 10-K submissions (no /A, no transition forms) in FSDS, domestic, nonfinancial.
* Facts from num.txt of the issuer's own original filing for that quarter, coreg empty (consolidated),
  uom USD, ddate = period end of the filing.
  * O: tag OperatingIncomeLoss.
  * R: first available of Revenues, RevenueFromContractWithCustomerExcludingAssessedTax, SalesRevenueNet,
    RevenueFromContractWithCustomerIncludingAssessedTax, SalesRevenueGoodsNet, SalesRevenueServicesNet
    (fixed priority, recorded per row).
  * 10-Q: qtrs = 1 value. 10-K: Q4 = annual (qtrs = 4) minus nine-month YTD (qtrs = 3) from the issuer's own
    original Q3 10-Q for the same fiscal year, same tag, both public by the 10-K's public date; otherwise Q4
    is noncomparable.
  * Duplicate values for the same key (adsh, tag, ddate, qtrs, uom, coreg) with different values -> noncomparable.
* Fiscal identity: fiscal position from period end and fp (Q1, Q2, Q3, FY->Q4). Quarter q-4: same position,
  period end 350-380 days earlier. Next quarter q+1: next position, period end 80-100 days later.
  q-3: position of q+1, period end 350-380 days before q+1's period end, i.e. 255-290 days before q's.
  Never take "next available row".
* Public time: EDGAR filing date `filed` (EDGAR assigns the next business day to filings accepted after
  17:30 ET). Forecast time T = end of (filed + 1 calendar day), ET. Comparison periods q-4, q-3 must have
  original filings public before T.
* S(q) = [O(q) - O(q-4)] / R(q-4), R(q-4) > 0. Y(q) = S(q+1) = [O(q+1) - O(q-3)] / R(q-3), R(q-3) > 0.
  Margin = O(q)/R(q); growth = R(q)/R(q-4) - 1; size = ln R(q); R(q) > 0 required.
* Input-eligible row: all features available at T, eligible G, accepted mapping, domestic, T in
  [2012-03-27, E - 180]. A prediction is written for every input-eligible row before labels are joined.
* Label: O(q+1) from the issuer's original filing for q+1 (10-Q qtrs=1 or 10-K derived Q4), filed after T and
  within 180 days of T and on or before E. Outcome flags: scored, late (next filing after 180 days), missing
  (no filing for q+1 although issuer files later), exited (no later periodic filing by E: acquired, failed or
  deregistered, not distinguished), noncomparable (filing found but O or derivation unavailable),
  already_public (q+1 filed before T: excluded from inputs).

## 3. Models

* P (persistence): Yhat = S.
* B: S, margin, growth, size, fiscal-quarter indicators (Q1..Q4), four-digit industry indicators,
  industry x S slopes, W, S x W.
* C: B + G + S x G. C0 (diagnostic only): B + G.
* Ridge: minimize mean squared training error + 0.001 x sum of squared slopes; intercept unpenalized.
  Interactions formed before scaling; all columns standardized with training means and SDs; zero-variance
  columns dropped; unseen industries in prediction get zero indicator and slope effects. Same for every model.
* Expanding window: origins before 2013-04-01 are initial training only. Refit at the first day of each
  calendar quarter from 2013-04-01 using rows whose label filing date < that day; coefficients fixed within
  the quarter. A quarter with fewer than 500 training rows is skipped and logged.
* Saved before labels: issuer, quarter, T, model, prediction, feature sources, model id, latest training-label
  date. Tests: removing future rows leaves earlier predictions unchanged; a label filed on/after a refit date
  cannot enter that refit.

## 4. Scoring and inference

* d_i = |Y - Bhat| - |Y - Chat| (positive favours C), x 10,000 = basis points of prior-year same-quarter revenue.
* Primary: mean over forecast calendar quarters of the within-quarter issuer mean of d. MAE of P, B, C, C0 with
  the same weighting. Relative reduction 100 x (MAE_B - MAE_C)/MAE_B.
* Uncertainty: moving blocks of 4 consecutive forecast quarters drawn with replacement, truncated to the
  observed number of quarters, 10,000 draws, seed 20261221; 2.5th and 97.5th percentiles of the primary
  estimate. Quarter means of B and C errors kept paired. Report gaps and number of full blocks.
* Diagnostics (no selection): C vs C0 on identical rows; quarterly series; leave-one-wage-vintage-out;
  leave-out of the industry with most scored rows; one-issuer-one-row check (issuer-clustered mean);
  residual variance of S x G after B's regressors; exposure to outliers (share of the primary sum from the top
  1% |d|, estimate after dropping rows with R(q-3) < $10m as an input-side screen); missing-label rates by
  industry, quarter and G tercile.

## 5. Decision rule (from the brief, unchanged)

* Worth independent replication: C beats B and P on primary measure, survives the concentration checks, and
  the 95% interval lies above zero.
* Inconclusive: positive estimate that depends on one period, weak benchmark (B no better than P), material
  missing labels, or interval including zero.
* No improvement observed: C matches or trails B (estimate <= 0).
* Unmeasured: required input or window demonstrably unavailable.

## 6. Version 2 changes after the referee audit (before any result)

Referee report: review/REFEREE_PROTOCOL.md (5 blocking, 9 notes). All five blocking items and note 10 adopted
as fixed rules. No result, error or label summary had been computed when these were adopted.

1. Interval: the declared block bootstrap is reported as declared. A vintage-year t interval is added: scored
   quarters grouped by the modal wage vintage in force, groups with fewer than 3 quarters merged into the
   preceding group, t interval across group means with (groups - 1) df. The wider of the two is the decision
   interval. Both still treat adjacent vintage-years as independent (lower bound on true width).
2. Revenue screen: R(q-4) >= $10m and R(q-3) >= $10m for eligibility. At each refit S, margin and growth are
   winsorized at training 1st/99th percentiles before interactions, with the same bounds applied to predicted
   rows; the training target is winsorized at its training 1st/99th percentiles. Scoring uses raw Y; P = raw S.
   The unscreened frame is run as a diagnostic only.
3. Only complete calendar quarters ending on or before E - 180 enter the primary (drops the 2018Q3 stub).
4. A quarter enters the primary only if its refit's training set has >= 500 labelled rows from each of >= 2
   wage vintages. Earlier fitted quarters are diagnostics.
5. Decision thresholds: C beats B = primary > 0; C beats P = MAE_C < MAE_P; weak benchmark = MAE_B >= MAE_P;
   concentration checks = estimate > 0 in every leave-one-vintage-out run, without the top industry,
   issuer-clustered, and after dropping the top 1% |d|; one period = one vintage group supplies > 50% of summed
   positive group contributions; material missing labels = non-scored share > 20% or G-tercile gap > 5 pp.
   Worth independent replication requires all of: C beats B and P, decision interval above 0, all concentration
   checks positive, not one period, not weak benchmark, not material missing. Estimate <= 0 -> No improvement
   observed. Otherwise Inconclusive.
6. (Note 10) Industry indicator and S slope only for industries with >= 30 training rows at the refit; seen
   industries below the floor share one pooled pair; unseen industries get zero effects.

Accounting facts discovered before scoring (input side, disclosed): E = 2018-12-31, E - 180 = 2018-07-04. The
2016q3 archive has a 21-business-day coverage gap (2016-08-29 to 2016-09-27); affected rows show as missing
lags or missing labels and are flagged, not repaired. Archives were reprocessed by SEC (files dated 2024-10/11).
