# Round 4 card adversary review

One pass, target-free. No outcome series was loaded, downloaded or computed (no QWI values, returns or revenue).
No power run was made on the real predictor, so no design version was spent. Evidence beyond the assigned reading:
arithmetic on `round4/exposure/industry_exposure_naics4.csv` (weighted moments, quartiles, residuals on sector
dummies, RTI and log wage), `round4/facts/c11_first_print.json`, `round4/contamination_register.csv`. Figures I give
from memory are marked "recalled" and must be verified before use.

| Card | Verdict | Strongest reason |
|---|---|---|
| R4-L | proceed with required changes (13) | Identifying variation is 12% of exposure variance and sits in a handful of industries; the anchor is not pinned by its own arithmetic; the verdict date has about zero slack against the 36-month cap |
| R4-M | drop (do not build the concordance, do not gate, do not freeze) | Needs a Sharpe ratio of 2.2 on a spread with a plausible Sharpe near 0.2; the predictor contains no AI term; the chain is broken by two orders of magnitude |
| R4-F | drop (confirm the G_data ruling) | Outcome source and mapping source are both excluded; nothing to review |

## Findings from the exposure file (measured)

All on the 244 QWI-matched units unless stated; "SD" is the card's unit (employment-weighted SD of industry
exposure, 0.584 in file units over 247 units, 0.598 over 244).

1. Quartiles. Employment-weighted quartile means are -1.23, -0.45, +0.32, +1.37 SD (gap 2.60). The card states
   -1.50, -0.76, -0.05, +1.18 (gap 2.68). The card's four numbers average -0.28; equal-employment quartiles of a
   variable standardised to weighted mean 0 must average 0. No weighting I tried reproduces them (closest:
   unweighted industry quartiles, -1.39, -0.78, -0.07, +1.12, gap 2.51). The card says "code: round4/exposure" but
   no committed code writes these numbers.
2. Residual variation. Sector effects leave 21% of exposure variance (card: 22%). Adding the card's own RTI and
   log wage controls leaves 12.3% (employment-weighted) or 14.2% (unweighted). Residual SD is 0.21 file units, which
   is 0.36 SD. The card reports only the sector figure.
3. Concentration. With OEWS employment weights (a proxy; the card's weights are base-quarter young employment,
   which I cannot see), the residual identifying variation has an effective count of 14 industries, not 240. Shares:
   Business Support Services (5614, call centres) 21%, Services to Buildings and Dwellings (5617) 10%, Legal Services
   (5411) 8%; top three 39%, top ten 60%. Unweighted: effective count 35, 5614 alone 12%. After the controls the
   test is largely "call centres, law offices and office administration against janitorial and security services".
4. Unit mismatch. One exposure value is assigned to several QWI codes for 14 OEWS aggregates and 6 three-digit
   units (274 concordance rows for 244 units). Clustering on QWI NAICS4 would split one exposure draw into several
   clusters.
5. The 247-unit standardisation includes three government designations (9991 to 9993) that cannot enter a private-
   ownership QWI sample. Ownership codes other than private appear on 16 rows (schools, hospitals, Postal Service).

## R4-L: proceed with listed required changes

Mission test: in mission as the incidence leg (group contrast is in the outcome; SPEC 5.1 seeds it). It is not a
technology factor. Closed test: not a re-parameterisation (see change 13 for the missing sentence).

Anchor. The value -0.03 is not derived from the chain. The card argues that below it the R4-M leg could not matter,
but the same argument holds at any feasible value: households with a reference person under 25 are about 3% of
aggregate consumer spending (recalled from CE 2022; verify), so a loss of a few tenths of a percent of under-25
labour income is at most about 0.02% of sales even in the most young-skewed industry. The "next leg" bound therefore
pins nothing, and -0.03 reads as chosen. The only outside magnitude (the contamination-register paper, context only:
about a 13% relative fall for ages 22 to 25 in the most exposed occupations over roughly 33 months, recalled) scales
to about -0.02 at this card's unit: 13% over about 2.8 occupation SD is -0.046 per occupation SD; one industry SD is
0.62 occupation SD, giving -0.029; times 24/33 months gives -0.021. A design powered only at -0.03 can fail without
excluding the effect size that motivated the round, and rule 6 would still call that null "well-powered".

Required changes:

1. `plausible_effect.value`: replace with "-0.02 log points per 1 SD of exposure over 8 quarters (difference from
   placebo); the gate also reports power at -0.03 and -0.015; only -0.02 gates." Reason: -0.03 is not pinned by the
   chain and exceeds the dilution-adjusted context magnitude; a pass only at -0.03 is a near miss.
2. `plausible_effect.arithmetic`: replace with "Employment-weighted exposure quartile means are -1.23, -0.45,
   +0.32, +1.37 SD (gap 2.60; written by code to round4/exposure/summary.json). The smallest effect of interest is a
   5 percent relative fall in entry employment between top and bottom quartile over two years, net of the placebo
   contrast: 0.05 / 2.60 = 0.019, registered as -0.02. The demand leg does not pin this value: at any feasible value
   the under-25 income loss is far below 1 percent of any consumer industry's sales." Reason: the card's quartile
   numbers are not reproducible and its derivation is circular.
3. `distributional_content.c_variance_kept`: add "After sector effects, RTI and log wage, 12 percent of exposure
   variance remains (residual SD 0.36 SD)." `effective_independent_units`: replace with "inverse-Herfindahl count of
   industries' shares of weighted residual exposure variation, computed by the gate from base weights and reported
   beside the cluster count (target-free proxy with OEWS weights: 14 weighted, 35 unweighted); not 240." Reason:
   rule 3 asks for effective units; 240 overstates them by an order of magnitude.
4. Clustering: replace "two-way cluster; industry-only cluster" with "cluster unit is the OEWS exposure unit (244),
   never the QWI code; registered SEs are (a) two-way exposure unit and state, (b) exposure unit only, (c) NAICS
   3-digit subsector; all with CR2 correction; pass needs t below the 0.00135 quantile of a t distribution with
   Satterthwaite (Imbens-Kolesar) degrees of freedom under the most conservative of the three, and one-sided
   p < 0.01." Reason: with about 14 to 35 effective clusters the normal critical value over-rejects, and subsector
   shocks (561x) are shared.
5. Add to `primary_statistic`: "Fixed effects and all controls are fully interacted with the outcome-equation
   indicator. Pass also requires the statistic to stay negative with t < -2.0 when each of the five industries with
   the largest weighted leverage is dropped in turn (list fixed by rule from the frozen exposure file and base
   weights)." Reason: one industry can carry 12 to 21% of the identifying variation.
6. `weights`: replace with "base-quarter Emp(A03), winsorised at the 99th percentile, then rescaled so that no
   exposure unit holds more than 5 percent of total weight." Reason: caps single-industry leverage without changing
   the estimand much.
7. `core_baseline`: add "log base-quarter Emp(A03) and log base-quarter Emp(A05+A06) of the cell." Reason: the
   filter Emp(A03) >= 30 selects cells with transitorily high young employment, which then mean-revert (negative Y);
   thin young cells are more common in exposed professional industries, and the 35-44 versus 45-54 placebo has no
   such selection, so the difference from placebo does not remove it. A lagged filter is barred (it would read the
   sealed window).
8. Add registered secondary: "the same statistic with the cell's change in ln Emp(A05+A06) as an added control; a
   positive sign on the secondary at the verdict is a fail." Reason: hiring is young, so any industry slowdown
   (rates, a technology-sector cycle) lowers the young-to-prime ratio while barely moving 35-44 versus 45-54; the
   placebo does not net out industry growth.
9. `placebo_dates`: replace with "base 2007Q1 -> 2009Q1, 2012Q1 -> 2014Q1, 2016Q1 -> 2018Q1, states available in
   each window. A placebo rejects if |t| > 2.576 under any registered SE (two-sided), or if the mean of the three
   point estimates is outside +/- 0.007 (one third of the plausible effect)." Reason: the card's three windows are
   one expansion, and its one-sided test cannot see the known pre-trend, which is positive; a positive pre-trend
   makes a forward fail uninformative, a negative one makes a pass spurious, and a downturn window is the regime
   most likely in 2027 to 2029.
10. `forward_window` and `forward_horizon`: add "T_reg must fall before 2027-01-01; otherwise the base slides to
    2027Q2 and the card is untestable within 36 months and is not frozen. Verdict date = T_reg + 36 months - 7 days,
    scored on the latest QWI release at that date. States whose 2029Q1 is absent from that release are dropped and
    counted; if retained states hold less than 85 percent of base weight the result is recorded 'fail: not scored,
    data' and labelled not evidence. Before the gate, read release metadata only (no values) for R2026Q2 to R2026Q4
    and record the latest quarter per state." Reason: R2026Q4 is dated 2026-11-30; if it carries a three-quarter
    lag, 2029Q1 arrives about three weeks before the cap, and state lags are unverified.
11. Vintage rule: add "Base and end quarter are both taken from the verdict-date release. The cell universe, filter
    and weights come from the first release that contains 2027Q1, stored with its hash at a registered universe-read
    date (base quarter only, no outcome). The Gate 1 record states that Emp(2027Q1) is a stock dated 2027-01-01
    whose definition uses 2026Q4 earnings." Reason: QWI recomputes all history each release, so a base value read in
    2029 embeds post-base edits, and mixing two releases adds revision noise to a two-year difference.
12. `cell_filter`: add "Report the end-quarter drop rate by exposure tercile, and the statistic with dropped cells
    assigned the 10th and the 90th percentile of observed Y; if the two bounds differ in sign the verdict is
    labelled attrition-sensitive." Reason: dropping cells whose young employment fell into suppression conditions on
    the outcome and biases toward zero.
13. `closed_check`: add "Not a redesign of R3-state-03 or R3-state-02: unit is industry by state, not state;
    outcome is an age contrast in employment, not all-age unemployment; no state exposure index." Add
    `interpretation_limit`: "A pass shows that exposure predicts a relative fall in entry employment over 2027 to
    2029. It does not separate AI from a continuing post-2022 white-collar hiring slump, and exposure is not
    displacement." Reason: SPEC 4 requires the ruling for every closed card; no pre-trend control is available
    because 2024 to T_reg is sealed.

Optional suggestions:
- Standardise exposure over the 244 matched units, or state that the SD unit includes three government units.
- Add a fourth placebo window 2001Q1 -> 2003Q1 (young workers in exposed industries after the dot-com peak) if
  enough states exist; it is the adverse case for a spurious pass and fits inside the six-run allowance.
- Report the statistic without the RTI control (correlation -0.81) as a labelled sensitivity; if the sign depends on
  RTI the result is about routineness, not language exposure.
- Noise infusion: distortion factors are fixed per establishment, so they largely cancel in a log change; say so, and
  note that it does not hold for cells dominated by establishments that open or close.
- Drop units with crosswalk coverage below 0.8 (7 units) or flag them.

## R4-M: drop

- Horizon arithmetic is right and fatal: 36 months needs a Sharpe ratio above sqrt(14.8 / 3) = 2.22. A 2% spread
  has that Sharpe only if its volatility is 0.9% a year. A three-against-three industry spread has volatility near
  8 to 12% (recalled order of magnitude; the exposure-free covariance read gives the exact figure), so Sharpe is
  about 0.2 and the record needed is 250 to 500 years. No design version changes this.
- Mission test: the predictor has no AI term. It is a static age-of-customer sort (roughly restaurants, apparel and
  entertainment against health care and utilities); any 2027 to 2029 spread would be read as AI. The chain also
  fails on size: the R4-L loss at the plausible effect is at most about 0.02% of sales, so there is nothing for a
  price to miss, and "why not priced" has no content.
- Group mismatch: CE classifies by reference person. Many workers aged 22 to 24 are not reference persons, and
  under-25 reference persons are mostly students and low-wage workers, not entry workers in exposed industries.
- Concordance: the largest young-skewed categories (rent, education) map to no French portfolio; most goods spending
  lands in the single Rtail portfolio; perhaps a dozen portfolios have a usable mapping. The mapping is by hand and
  unverifiable with the BEA bridge excluded.
- The card claims level 4 with a monthly spread; SPEC 5.8 caps a uniform spread at level 3.

Required instead (not card changes):
1. Do not build the CE concordance and do not run the predictor through the power gate. Reason: it would spend a
   design version on a card that cannot pass.
2. For the terminal report, compute from the exposure-free pre-2022-11 French covariance the volatility range of
   all three-against-three spreads among consumer industries, and report years needed = 14.8 / SR^2 at a 2% spread
   for the minimum, median and maximum. Reason: SPEC 7 asks for the months R4-M would need; this gives them without
   a predictor.
3. Leave slot 5 unused. Reason: SPEC 5.1; R4-F is not buildable.

## R4-F: drop

Confirmed. Both the outcome source (EDGAR) and the mapping source (BEA bridge) are excluded at G_data. List it in
the costed proposal only. The size argument above applies to it as well.

## What would make a forward pass spurious or a fail uninformative

- Spurious pass: industry slowdown unrelated to AI (change 8); threshold mean reversion (change 7); normal critical
  values with few effective clusters (change 4); one industry such as call centres (changes 5 and 6); continuation
  of an existing slump read as AI (change 13).
- Uninformative fail: anchor above the realistic effect (changes 1 and 2); late or partial QWI release at the cap
  (change 10); attrition of collapsed cells (change 12); positive pre-trend invisible to a one-sided placebo
  (change 9); revision noise from mixed releases (change 11).
