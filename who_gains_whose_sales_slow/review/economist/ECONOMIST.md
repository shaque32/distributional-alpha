# Economist review, before scoring

Outcome-blind: no label, Y or R(q+2) value was read. Every number comes from
`python3 -I review/economist/code/design.py` (output `design_out.txt`), run on input-side files with the
pre-pass-2 assignments: 708 evaluation origins (T from 2014-01-01), 70 issuers, 10 categories. Sample numbers
will move after pass 2. Release-level numbers will not.

## 1. What the design contains

1. **D is unit-profit growth.** Across the 35 releases serving evaluation dates, D correlates 0.995 with its
   unit-profit leg, whose SD is 6.1 times that of the unit-labor-cost leg. There are 31 distinct D values from
   17 reference quarters. One run dominates: 16 consecutive releases below zero, 2015-09-02 to 2017-08-09,
   reaching -19.35.
2. **B already holds most of D x H.** D regressed on the four controls has release-level R-squared 0.87 in
   evaluation. Adding unit nonlabor cost growth and the consumer price inflation implied by the table's two
   compensation columns raises it to 0.997. That is the table's cost identity. With H x each control in B, C
   therefore adds roughly H x (-2.0 x unit nonlabor cost growth - 5.3 x consumer price inflation). The pooled
   R-squared of D x H on B's columns is 0.92 in evaluation and 0.98 in initial training.
3. **H is an Engel-curve position.** Across the 28 dictionary rows, H correlates -0.94 with the highest
   quintile's share. The necessity indicator does not track it. In evaluation origins corr(H, necessity) is
   0.00, because Food away from home (50.3% of evaluation origins, H = -0.018) is coded a necessity.
4. **The bottom two quintiles are not mainly wage earners.** In CE 2010 Table 55 they account for 21.3% of
   spending, 7.8% of wages and salaries, 36.0% of Social Security and retirement income and 72.6% of public
   assistance. Wages are 52% of their money income (40% in the lowest quintile, 86% in the highest). They spend
   1.39 times their money income.
5. **The cross-section is thin.** Realized H runs from -0.042 (vehicles) to 0.067 (food at home), SD 0.025.
   Audio and visual carries 28% of the variation in D x H that B does not span. That category is two filers,
   DISH Network and DISH DBS, and DISH DBS is "an indirect, wholly-owned subsidiary of DISH Network" (10-K
   filed 2012-03-19, accession 0001104659-12-019207). Gasoline is two issuers (Murphy USA, Pantry) and
   carries 7%.
6. **Six of 17 prediction quarters are extrapolations.** In 2014Q2-Q4 and 2016Q2-Q4, D lies outside the range
   seen in training. The first refit has about 84 training origins and 10 distinct D values, against 10
   release-level regressors in B. (Training membership approximated as T + 180 days before the refit; label
   dates were not read.)

## 2. Items

| # | Challenge | Class | Text |
|---|---|---|---|
| 1 | **Sign.** A negative D x H is also what objection 1 predicts. Profits are procyclical, the cyclical categories are luxuries and durables (Bils and Klenow 1998), the consumption of high-consumption households is the more exposed to aggregate swings (Parker and Vissing-Jorgensen 2009), and low H is the luxury end (fact 3). The direct channel is weak (fact 4): the upper three quintiles hold 92% of wages. | BLOCKING | 8.1, 8.2a |
| 2 | **Household reading of H.** H is a national dollar share by category, ranked on one year's pre-tax income. That ranking puts units with temporarily low income, who spend from savings and credit, at the bottom (Rogers and Gray 1994), along with retirees (fact 4). No issuer's customers are measured. | DISCLOSE | 8.3 |
| 3 | **Inflation.** Y is nominal. The deflator control is the nonfinancial corporate output price, not a category price. The unit-profit leg correlates +0.49 with that deflator in evaluation. Gasoline retailers' revenue follows pump prices and the outcome is not winsorized, so two issuers can move the D x H sign used in section 6.3. | BLOCKING | 8.2d |
| 4 | **Necessity.** The SPM indicator is orthogonal to H in the realized sample (fact 3). It disagrees with an Engel coding from the same table in categories holding 85% of evaluation origins, so D x necessity cannot absorb objection 3. | BLOCKING | 8.2c |
| 5 | **Cycle and oil.** D's 2015-17 trough overlaps the oil collapse the brief names. Cheaper gasoline raises discretionary income (Baumeister and Kilian 2016), shifts spending between groceries and restaurants (Gicheva, Hastings and Villas-Boas 2010) and raises vehicle demand (Edelstein and Kilian 2009). These push D x H in different directions, and one episode cannot sort them from the mechanism. Leave-one-year-out does not remove a three-year episode. | DISCLOSE | 8.1, 8.2e |
| 6 | **What D measures.** Facts 1 and 2. D is national, so the effective sample is releases and episodes, not origins (Moulton 1990). After B's controls the remaining part of D is not a labor-versus-profit measure. | BLOCKING (interpretation) | 8.1, 8.2b |
| 7 | **Related issuers.** DISH is counted twice and forms a whole category (fact 5). | BLOCKING | 8.4 |
| 8 | **Timing.** D's reference quarter ends a median 130 days before T. The target quarter ends about 273 days after that reference quarter. This favors a leading-indicator reading. | NOTE | none |
| 9 | **Source date.** The cached SPM document is Garner's presentation dated 2011-01-08. Section 2 cites "October 2011". | NOTE | fix citation |

## 3. Proposed protocol text (new section 8)

Nothing here changes B, C, the scoring or section 6, except the row exclusion in 8.4.

> **8.1 Interpretation.** Whatever section 6 returns, the report states three things. (i) D is unit-profit
> growth: across the releases serving evaluation dates it correlates 0.995 with its unit-profit leg.
> (ii) Given B's four controls and their H interactions, C adds H times a combination of unit nonlabor cost
> growth and consumer price inflation (release-level R-squared of D on the controls plus those two series:
> 0.997). (iii) The result concerns the forecast accuracy of one category-by-release interaction, in the
> categories and macro episodes counted in 8.2e. It does not identify a shift of income from labor to
> profits acting through lower-income households. "Replication candidate" means only that the forecasting
> regularity merits a test on new dates. "No support" does not reject the mechanism, because B already
> contains most of D x H.
>
> **8.2 Diagnostics.** Same rows, refit dates, ridge, clipping and scoring as sections 4 and 5. Reported beside
> the primary. None enters section 6.
> a. Leg split. P = 100 ln(1+p), W = 100 ln(1+w). C_P = B + P x H and C_W = B + W x H. Report each gain over B
>    and each coefficient sign at every refit. The mechanism requires P x H negative and W x H positive. A
>    gain through P x H alone is what "profits rise because demand is strong" predicts.
> b. No H-control pair. B0 = B without the four H x control columns. C0 = B0 + D x H. Report the gain of C0
>    over B0. If C0 gains and C does not, the signal is the H-specific response to productivity, hours, real
>    pay and prices.
> c. Engel necessity. necessity_E = 1 for a category whose highest-quintile share in CE 2010 Table 55 is
>    below 38.6, that quintile's share of all spending. B_E and C_E replace D x necessity with
>    D x necessity_E. Report the gain of C_E over B_E. If it is not positive, the necessity objection stands.
> d. Without gasoline. Refit B and C with Gasoline and motor oil rows removed from training and scoring.
>    Report the gain and the D x H sign at every refit.
> e. Regimes. For each forecast quarter report mean D, the number of distinct D values in its training set,
>    the training range of D, and whether any predicted row's D is outside that range. Report the primary
>    separately for quarters with mean D at or below zero, quarters with mean D above zero, and quarters with
>    no row outside the training range. Report the number of sign runs of D across evaluation releases.
>
> **8.3 Household disclosure.** H is the 2010 dollar share of the two lowest pre-tax-income quintiles in a
> category's national spending, less 0.213. It does not measure any issuer's customers. In the same table
> those quintiles hold 7.8% of wages and salaries and 36.0% of Social Security and retirement income, and
> spend 1.39 times their money income. H correlates -0.94 with the highest quintile's share across the
> dictionary, so it cannot be told apart from a necessity-to-luxury ranking.
>
> **8.4 Related issuers.** An issuer that is a consolidated subsidiary of another issuer in the frame is
> excluded for all dates (flag related_entity_subsidiary, logged). Known case: DISH DBS Corp (CIK 1042642),
> subsidiary of DISH Network Corp (CIK 1001082).

The alternative to 8.4 is to keep both filers and report a sensitivity without the subsidiary. Either way the
choice is made before scoring.

## 4. Verdict

The test can show whether D x H adds forecast accuracy to B in this sample. It cannot discriminate the
mechanism from the three objections.

* **Profits rise because demand is strong.** Partly handled. H x productivity and H x hours together span
  H x output growth. But profits lead, D is 130 days stale at T, and the objection predicts the same negative
  sign as the mechanism. The one dominant episode overlaps the oil collapse. Not discriminated. Diagnostic
  8.2a is the only lever, and the unit-labor-cost leg has little variance.
* **Real pay can grow while its share falls.** B holds H x real hourly compensation fixed, which is the right
  control. But only 3 of 35 evaluation releases combine D above zero with non-falling real pay, and 18 combine
  D at or below zero with rising real pay. Once real pay, productivity and the deflator are fixed, the
  identity leaves consumer prices and nonlabor costs. The objection is controlled, but what is then tested is
  no longer labor against profits.
* **Lower-income spending is concentrated in necessities.** Not handled. The necessity indicator is
  uncorrelated with H where the data are, and H is itself an Engel ranking. Diagnostic 8.2c can show the
  result failing. It cannot show the mechanism succeeding.

A null is equally uninformative: B spans 92% of D x H, H has an SD of 0.025, and six quarters are
extrapolations. Run the primary test as fixed, with section 8 added first. Its best outcome is a forecasting
regularity worth testing on new dates.

## References

Bibliographic details were checked against Crossref records filtered to publication by 2018-12-31
(`refs/crossref_checked.csv`); Rogers and Gray against the BLS PDF. Only the general findings named above are
attributed to these papers. No number is taken from them.

* Baumeister, C., Kilian, L. (2016). Lower Oil Prices and the U.S. Economy: Is This Time Different? Brookings
  Papers on Economic Activity 2016(2), 287-357.
* Bils, M., Klenow, P. (1998). Using Consumer Theory to Test Competing Business Cycles Models. Journal of
  Political Economy 106(2), 233-261.
* Edelstein, P., Kilian, L. (2009). How sensitive are consumer expenditures to retail energy prices? Journal of
  Monetary Economics 56(6), 766-779.
* Gicheva, D., Hastings, J., Villas-Boas, S. (2010). Investigating Income Effects in Scanner Data: Do Gasoline
  Prices Affect Grocery Purchases? American Economic Review 100(2), 480-484.
* Moulton, B. (1990). An Illustration of a Pitfall in Estimating the Effects of Aggregate Variables on Micro
  Units. Review of Economics and Statistics 72(2), from page 334.
* Parker, J., Vissing-Jorgensen, A. (2009). Who Bears Aggregate Fluctuations and How? American Economic Review
  99(2), 399-405.
* Rogers, J., Gray, M. (1994). CE data: quintiles of income versus quintiles of outlays. Monthly Labor Review,
  December 1994, 32-37. https://www.bls.gov/opub/mlr/1994/12/art4full.pdf
* BLS Productivity and Costs release, 2016-03-03, Table 6 footnotes 2, 6 and 8 (`raw/bls_pc/prod2_03032016.htm`).
* BLS Consumer Expenditure Survey 2010, Table 55 (`raw/ce/q.txt`).
