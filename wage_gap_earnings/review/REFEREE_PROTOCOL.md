# Statistical referee audit of PROTOCOL.md (version 1), before any result

Referee: Fable. Date 2026-12-21. Files read: PROTOCOL.md, wage/RESULT.md, industry/counts.csv,
code/industry_map.py. Nothing under out/ was opened, no code was run on real data, and no result exists yet.
Every number below is either quoted from those four files or is my own arithmetic from the protocol's dates;
the second kind is marked "derived" and should be re-checked by code from input-side data only.

Derived calendar used throughout (assumes E = 2018-12-31 as the protocol expects):

* E - 180 days = 2018-07-04, so the last admitted filing date is 2018-07-03.
* Scored forecast quarters: 2013Q2 to 2018Q2 = 21 complete calendar quarters, plus a 2018Q3 stub of about
  two business days. That is the "about 22".
* Wage vintages reaching scored rows: M2012 to M2016 for roughly four quarters each, M2017 for 2018Q2 and the
  stub only. M2011 reaches training rows only. I took the late-March/early-April release pattern from the
  protocol's earliest origin (2012-03-27) and the sealed boundary (2019-03-29); I did not open
  release_timestamps.csv, so the exact vintage-to-quarter table must be produced by code.

## Summary

The timing and date guards are sound: I found no path by which a sealed date, a future label or an unreleased
wage vintage can enter a prediction. The problems are elsewhere. The 95% interval will be too narrow for the
dependence this design creates, the ratio features are unprotected against tiny denominators, two edge
periods are mis-handled, and the decision rule has four undefined terms. Five items are BLOCKING. Each has a
single fixed correction that needs no result and no search.

## BLOCKING

### 1. The block bootstrap understates uncertainty, and the decision rule rests on it

Three separate reasons, all pointing the same way.

* **Too few blocks.** With 21 or 22 quarters and blocks of 4, a draw contains about 5.5 blocks taken from 18
  or 19 overlapping start positions. Percentile intervals built from about five blocks are known to be too
  narrow. Truncated non-circular blocks also under-sample the first and last three quarters, and the last
  quarters are the only ones carrying M2017.
* **Blocks shorter than the dependence.** One wage vintage is applied for four consecutive quarters, and the
  expanding window changes C's two wage coefficients only slowly between refits. So d for a quarter is close
  to the same coefficient times the same G as its neighbours for a year at a time. A 4-quarter block that is
  not aligned to the release date splits each vintage across blocks and treats the pieces as exchangeable.
* **Dependence across vintages.** G(v) is built from 12 semiannual panels (D(v) from 6, the three prior D from
  the 6 before). Under an idealized equal-weight, independent-panel approximation (derived, not estimated) the
  sampling error of G has correlation about +0.46 at one vintage apart, about -0.07 at two, about -0.50 at
  three, and is not free of overlap until six apart. Adjacent vintage-years are therefore not independent
  draws either.

Correction (one fixed procedure, stated before scoring):

* Keep the declared bootstrap and report it as declared.
* Add a vintage-year interval and make it the decision interval whenever it is wider. Group scored quarters by
  the wage vintage in force. Merge any group with fewer than three scored quarters into the preceding group
  (this merges M2017 into M2016). Take each group's mean of quarter means, then a t interval across the groups
  with (groups - 1) degrees of freedom. Expected: 5 groups, 4 degrees of freedom, multiplier 2.776.
* State in the report that even this interval treats adjacent vintage-years as independent, which the panel
  overlap contradicts, so it is still a lower bound on the true width.

### 2. Ratio features with tiny denominators will drive both fits and the paired difference

S, margin and growth all divide by revenue, with only R > 0 required. Issuers with near-zero revenue
(development-stage drug companies are the obvious case, and SIC 2834 maps cleanly to one wage industry, so
they are likely the largest group) will produce values thousands of times the typical size. Consequences:

* Standardizing by a training SD that a few rows dominate compresses every ordinary row toward zero.
* Squared-error fitting then sets the S, industry x S and S x G coefficients from those few rows.
* B and C predictions for extreme-S rows differ by large amounts. Because |d| can never exceed
  |Bhat - Chat| (triangle inequality), the paired difference is exposed through the predictions, not through
  the label. The label needs no trimming for d; the features do.
* B is then likely to lose to P, which the decision rule converts into "inconclusive" whatever the wage data
  say. The test would be uninformative by construction.

The protocol has outlier diagnostics but no rule, and "survives the concentration checks" has no definition.

Correction (fixed, input-side, applied identically to B, C, C0):

* Promote the screen from diagnostic to eligibility: R(q-4) >= $10m and R(q-3) >= $10m. Both are public
  before T.
* At each refit, winsorize S, margin and growth at the 1st and 99th percentiles of that refit's training rows,
  before forming interactions. Apply the same bounds to the rows predicted in that quarter. Winsorize the
  training target at the same refit's 1st and 99th training percentiles.
* Score against the raw, untrimmed Y. P stays as raw S.
* Keep the existing top-1% share and report the unscreened, unwinsorized result as a diagnostic.

### 3. The 2018Q3 stub gets the same weight as a full quarter

The primary is an unweighted mean of quarter means. The stub quarter (filings dated 2018-07-02 and 03, by my
derivation) holds a handful of off-cycle filers yet carries 1/22 of the estimate and sits at the least-sampled
end of the bootstrap. Its quarter mean is noise from a non-representative set of issuers.

Correction: only complete calendar quarters inside the admitted range enter the primary and the interval.
Predictions for the stub are still written and reported separately. Fix the list of scored quarters from
input-side dates before labels are joined.

### 4. In the first scored quarters C's wage coefficients are not identified

Training for the 2013-04-01 refit contains only rows whose wage vintage is M2011 (derived). Within one vintage
G is constant inside each industry, so G is an exact linear combination of the industry indicators and S x G
of the industry x S slopes. The two wage coefficients are then set by the penalty alone, and C - B in 2013Q2
is an artefact of how a 0.001 penalty splits a collinear direction. The 2013-07-01 refit is almost certainly
the same, since few M2012-vintage rows can have a label filed by then.

Correction: a quarter enters the primary only if its refit's training set holds at least 500 labelled rows
from each of at least two wage vintages. Determine the first qualifying refit from input-side dates and log
it (I expect 2013-10-01, leaving 19 scored quarters). Earlier quarters are reported as diagnostics. Also log,
for every refit, the number of vintages in training.

### 5. Four terms in the decision rule are undefined, so the verdict can be chosen after the fact

"Survives the concentration checks", "depends on one period", "weak benchmark" and "material missing labels"
have no thresholds. Fix them now. Proposed definitions (the director may substitute others, but before
scoring):

* **Beats B and P:** primary estimate > 0, and MAE_C < MAE_P on the same weighting. Point estimates.
* **Interval above zero:** the decision interval of item 1.
* **Concentration checks:** the estimate stays > 0 in every leave-one-wage-vintage-out run, after dropping the
  industry with most scored rows, in the issuer-clustered version, and after dropping the top 1% of |d|. Sign
  only; no interval is asked of these.
* **One period:** fails if any single vintage-year supplies more than half of the summed positive quarter
  contributions.
* **Weak benchmark:** MAE_B >= MAE_P.
* **Material missing labels:** non-scored share of input-eligible rows above 20% overall, or differing by more
  than 5 percentage points between the top and bottom G terciles.

## NOTES

### 6. Timing and date guards: pass

Checked and found consistent:

* T = end of (filed + 1 day) is conservative against the 17:30 acceptance rule.
* Wage vintage is selected by release date <= forecast date, with a 10:00 release against an end-of-day T.
* Admission at T <= E - 180 means every 180-day label window closes on or before E; no window is censored by
  the archive end.
* A training label must be filed before the refit day, and a test for that is specified.
* E is 88 days before the sealed boundary; no 2019 archive, M2018 vintage or grid.csv is touched;
  industry_map.py reads development vintages only.

Disclose three residual points:

* Release times are the files' own stamps, not observed publication times (RESULT section 4), and the wage
  files are as downloaded today, not as first published; any later BLS correction is silently included.
* A wage industry counts as "existing" in version V if it appears in any development vintage coded in V. That
  is a small look-ahead in eligibility, identical for B and C.
* The sub.txt SIC and country are as of archive construction, not strictly the filing date.

### 7. Effective number of independent wage-information units

The row count will be in the tens of thousands. The wage information is far smaller.

* **Distinct values.** 1,928 industry-vintage cells in total; 1,637 in the scored vintages M2012 to M2017
  (279 + 277 + 276 + 287 + 289 + 229, from RESULT). Only cells that contain issuers count, and M2017 serves
  one scored quarter.
* **After industry indicators.** B absorbs each industry's level and its S slope, so C learns only from
  within-industry movement of G across at most six releases per industry.
* **Across issuers.** Rows are concentrated in a few industries. Report, from input-eligible rows before
  labels, the effective cell count (sum of n)^2 / sum of n^2 over industry-vintage cells. I expect a few
  dozen, not hundreds.
* **Across time.** Five vintage-years in scoring after item 1's merge, with adjacent ones correlated by panel
  overlap. Only M2011 and M2017 are built from fully disjoint panels.

For inference on the primary estimate the honest unit is the vintage-year: about five, not independent.

### 8. Minimum detectable effect, intuition

* With five groups and 4 degrees of freedom, 80% power needs a true mean of about
  (2.776 + 0.941) / sqrt(5) = 1.66 times the SD of the vintage-year means (derived).
* A sign test cannot reach 5%: five positive years out of five gives a two-sided p of 0.0625.
* So the rule can be met only if C beats B in essentially every vintage-year by a similar amount.
* A plausible wage effect on next-quarter operating income is a small fraction of forecast error. The study is
  therefore likely underpowered, and "no improvement observed" must be worded as absence of evidence. The MDE
  in basis points cannot be stated before the error scale is seen; report it afterwards from the formula
  above.

### 9. G may proxy for calendar time

B has no time or vintage term. The cross-industry mean of G moves by release (minimum-wage changes compress
P50/P10 in many low-wage industries at once), and so do aggregate earnings. With six releases, C can be
credited for what is really a year effect. Disclose the per-vintage mean and SD of G (input-only), and state
that a positive result cannot separate industry-specific wage information from an aggregate-year proxy.
Leave-one-vintage-out helps but does not settle it.

### 10. Ridge penalty of 0.001 is effectively no penalty on industry columns

On standardized columns the penalty shrinks every well-identified direction by about 0.1%, including an
industry with one training row (derived: the standardization cancels the row count). So B and C are close to
least squares with a full set of industry intercepts and industry-specific S slopes, and a slope for an
industry with five rows is fitted through those five rows. This hurts B and C equally, so it does not bias the
paired difference, but it adds noise and makes the "weak benchmark" outcome more likely. Also, the industry
slopes sum exactly to S, so the main S coefficient is set by the penalty, and an unseen industry receives
only that partial slope.

Recommended fixed rule, not a search: an industry gets its own indicator and slope at a refit only with at
least 30 training rows; the rest share one pooled "other" pair. If not adopted, disclose the count of
industries below 30 rows per refit.

### 11. Attenuation from wage measurement noise

* OES percentiles are survey estimates published to the cent. The one G checked against raw data is 0.000633,
  while a one-cent rounding step in a P10 near $8 is about 0.0006 in logs (derived). In low-wage industries G
  is the size of rounding, and P10 there largely tracks statutory minimum wages.
* G is a difference of noisy levels and industry indicators remove the stable part, so reliability within
  industry is lower than for D itself. Noise in S compounds this in S x G.
* The bias is toward zero. It does not undermine a positive finding; it weakens a null. Report an input-only
  reliability check: the correlation of G across adjacent vintages against the mechanical value of about 0.46.

### 12. Paired design, loss and weighting

* B and C on identical rows with the same penalty and refit dates is the right comparison, and C0 isolates
  the interaction.
* Fitting by squared error and scoring by absolute error is a mismatch; a gain in the tails can be invisible
  in d and the reverse. Disclose.
* Equal weight per issuer within a quarter makes the estimate a statement about the typical small filer, not
  about revenue-weighted earnings. Calendar Q1 rows carry derived Q4 values, which are noisier. Disclose row
  counts and the share of derived-Q4 rows per quarter.

### 13. Label selection

Scoring requires a label filed within 180 days. It is the same row set for B and C, so the paired difference
is internally valid, but the estimate describes survivors that file on time. The missing-label table by G
tercile is the right check; item 5 gives it a threshold. Many issuers report no OperatingIncomeLoss tag at
all, which is a further input-side selection to count and disclose. Labels use original filings on both
sides, so later restatements of the prior-year quarter are ignored consistently.

### 14. M2017 composition break

M2017 has 229 eligible cells against 276 to 291 earlier, and the NAICS2017 mapping accepts 445 SIC codes
against 548. The 2018Q2 row set therefore differs in industry mix from every earlier quarter. Disclose the
count of issuers lost at the switch.
