# Who Gains, and Whose Sales Slow Down?

Development study, protocol version 2 (sha256 53cfe73f…), frozen 2026-12-21 07:28 UTC. Director: Claude Opus 5.5.
For Shayan, from Claude Code via Astra. Exploratory only: these 2012–2018 dates were used by earlier studies, so nothing
here is holdout evidence. The sealed period (2019-03-29 onward) and every earlier protected window were not opened.

## 1. Result first

**Verdict: No support.** Adding the distributional term made forecasts slightly worse, and the term had the wrong sign.

* **Change in forecast error.** Model C (conventional model B plus D × H) changed mean absolute error by **−0.033
  percentage points** of year-over-year revenue growth (positive would favour C). B's error was 7.810 points and C's
  was 7.843 points, a 0.42% deterioration. C beat B in 9 of 17 forecast quarters.
* **Direction.** The thesis needs a negative D × H coefficient. It was **positive in 16 of 17 refits**, so the
  predicted direction did not hold.
* **Uncertainty.** The 95% moving-block interval for the gain is **−0.194 to +0.058 points**. It contains zero, so a
  small gain of up to about 0.06 points cannot be ruled out. The wrong-sign coefficient and the poor benchmark
  (below) are the firmer findings.
* **Scale of the evidence.** 888 scored forecasts from **93 issuers** in **11 spending categories**, with **11 distinct
  H values**, over **17 forecast quarters** (2014Q1 to 2018Q1). The national input took **31 distinct D values** from
  35 releases covering 17 reference quarters. One national release shared by every firm is one macro observation,
  so the effective sample is closer to 17 macro readings times 11 category constants than to 888 rows.
* **Independent check.** The statistical referee wrote separate code, refitted both models (all 1,004 predictions
  matched to 5 × 10⁻¹¹) and reproduced all 102 reported quantities with no difference above 10⁻⁹.

**Biggest threat, in plain English.** The test had little power and a weak benchmark. Simply carrying current sales
growth forward (the reference forecast) had an error of 5.851 points, about a third better than the conventional
model B. B lost to the reference in 13 of 17 quarters, mostly because the national macro columns pushed 2015
forecasts several points too high. When the yardstick is that noisy, a one-term improvement is hard to detect, so
"No support" means "not detected in this sample", not "refuted". The mechanism also cannot be separated from its
competing explanations with one national series (section 6).

Under the directive, the economic prediction did not survive, so this study does not earn the right to investigate
incremental trading profit. The trading question stays open and the holdout stays sealed.

## 2. What was tested

When US nonfinancial corporate profits grow faster than employee compensation, do conventional revenue forecasts
become too optimistic for businesses whose customers are more often lower-income households?

* **D (national, dated as published).** From each Bureau of Labor Statistics Productivity and Costs release, Table 6
  (nonfinancial corporate sector, seasonally adjusted), the year-over-year row for the latest reference quarter:
  D = 100 × [ln(1 + unit profits growth) − ln(1 + unit labor cost growth)]. Positive D means profits per unit of output
  grew faster than labor cost per unit. At each forecast time the latest release published by then is used, as
  printed then; no revised value is backfilled and no earlier release is substituted when the latest one is unusable.
* **H (category exposure, fixed).** From the 2010 Consumer Expenditure Survey table of aggregate expenditure shares
  by income quintile (released September 2011): the bottom two quintiles' share of all dollars spent in the category,
  minus their 21.3% share of all spending. Food at home: 12.5% + 15.5% = 28.0%, H = +0.067. Food away from home:
  8.3% + 11.2% = 19.5%, H = −0.018.
* **Target.** Revenue growth for the next full fiscal quarter that had not yet begun: Y = 100 × [R(q+2) ÷ R(q−2) − 1],
  in percentage points, from the company's original filing, published within 270 days of the forecast and by
  31 December 2018. Forecast time is the end of the day after the original 10-Q or 10-K became public.
* **Models.** Reference: current growth carried forward. B (conventional): current and lagged growth, log revenue,
  operating margin and its change, fiscal-quarter and category indicators, H, D, four macro controls (output per hour,
  employee hours, real hourly compensation, implicit price deflator), H × each control, and D × a necessity indicator.
  C: exactly B plus D × H. Expanding ridge regressions refit each calendar quarter on origins whose outcomes were
  public before the refit; 2012Q2–2013Q4 origins are initial training only.

## 3. Measuring the shift toward profits

The macro researcher rebuilt the nonfinancial corporate table from all **72 releases** dated 2010–2018 in the BLS
archive; 71 contain it. 48 releases served forecast dates from April 2012 to March 2018.

* **Worked example (verified in code).** March 3, 2016 release, 2015Q3 row: unit profits −7.1%, unit labor costs
  +1.8%, D = 100 × ln(0.929 ÷ 1.018) = −9.15.
* **Positive D.** September 7, 2017 release, 2017Q2 first print: unit profits +3.8%, unit labor costs −0.8%, D = +4.53.
* **A revision.** 2015Q3 was first printed on December 2, 2015 at −5.3% and +1.5% (D = −6.93). The February 4, 2016
  release revised it to −7.1% and +1.8% (D = −9.15). Each version enters only after its own publication date.
* **Revisions overall.** 37 of the 71 latest rows were first prints and 34 repeated an earlier quarter; in 27 of those
  34 the profit or labor-cost figure had changed.
* **Gaps, not filled.** The August 16, 2013 release carried no nonfinancial table; the December 5, 2012 and
  February 2, 2017 releases survive only as reissued copies. Forecasts in those windows were left without D
  (65 eligible origins, 8 in the final frame) rather than borrowing an older release.
* **What positive D looked like.** Of the 26 positive-D releases serving forecast dates, 8 coincided with rising
  productivity, 18 with falling real hourly compensation, and 2 were profit rebounds. Labor share growth, computed as
  (1 + unit labor cost growth) ÷ (1 + deflator growth) − 1, rose in the same step as D in only 4 of 48
  release-to-release steps. That check was kept out of model selection.
* **The sample's macro history** is dominated by one episode: D was negative in every release from September 2015 to August 2017 (as low as
  −19.3 in May 2016), a span that overlaps the 2014–2016 oil-price collapse.

## 4. Measuring who buys the product

* **Candidates.** 807 US-address nonfinancial issuers in consumer-facing SIC codes (retail, restaurants, consumer
  services, utilities, telecom) with at least $10 million of quarterly revenue. SIC guided discovery only.
* **Rule.** A company is assigned category k only when its latest annual report documents that at least 70% of
  consolidated revenue is direct US consumer sales in that one category. Separately reported shares were combined
  as lower bounds, for example max(0, US share + category share + direct share − 2). Franchise royalties, wholesale,
  sales to businesses and insurer-paid prescriptions do not count. A later filing never classifies an earlier date.
* **Counts after each filter.** 807 candidates → 191 passed the business-description screen → 973 annual reports
  evaluated in detail → 733 accepted filing-years from 150 issuers in 12 categories → 1,259 forecast origins with
  all inputs (110 issuers) → 1,004 forecasts in evaluation quarters (100 issuers) → 888 scored (93 issuers, 11
  categories).
* **Two weights and one exclusion reproduced from original records.** The two H values above, from the BLS table.
  Exclusion: Dine Brands' fiscal-2011 report shows company restaurant sales of $531.0 million of $1,075.2 million
  (49%), so the franchisor was rejected.
* **Darden audit (fiscal 2015).** 1,528 of 1,534 company-operated restaurants were in the US; franchise and packaged
  goods revenue sat in a segment treated as non-direct; brand-weighted alcohol was at most 14.1%. Lower bound 0.718,
  so accepted. Darden's fiscal 2010–2014 reports were rejected because the alcohol share could not be bounded.
* **Second pass.** The first pass rejected many filings for extraction reasons (an unparsed sales-mix table, a
  foreign store with no revenue split). A second, outcome-blind pass re-read 443 such filings by hand and accepted
  249 of them with quoted evidence. Two rule applications followed: Flanigan's was rejected because bar sales are
  alcohol under the dictionary, and DISH DBS was dropped as a wholly owned subsidiary of DISH Network.
* **Where variation disappeared.** Restaurants and apparel supply 69% of scored rows, and their H values are close to
  zero (−0.018 and +0.014). Five categories have one or two issuers. The realized H range runs from −0.101 (Fees and
  admissions, one gym chain) to +0.067 (Food at home).
* **Necessity indicator.** Locked before scoring from the food, clothing, shelter and utilities bundle that BLS uses
  for Supplemental Poverty Measure thresholds. Because restaurants count as food, necessity and H are nearly
  uncorrelated in the sample, which weakens the test of the necessity objection (section 6).

## 5. The forecast test

### Accounting and timing

The analyst reused and re-verified the earlier wage-gap study's SEC pipeline (date guards, issuer identifiers,
original-quarter extraction, Q4 = annual minus nine months, filing dates and tests). The reused logic reproduced the
earlier output on 18,841 of 18,867 rows; the 26 differences are rows whose third-quarter 10-Q was repaired from SEC
filings. 40 of 40 spot checks matched the original filings.

**The 2016 filing gap.** Comparing EDGAR filing indexes with the SEC financial statement files confirmed the hole:
of 649 original 10-Qs and 10-Ks filed between August 29 and September 27, 2016, 643 were missing. All 82 missing
candidate filings in that window were recovered from the original XBRL filings. Applying the same repair rule to every
date recovered 121 filings in total. 2,839 candidate filings remain missing because they have no XBRL data;
2,621 of them predate July 2011, and 218 (162 issuers) were filed later.

**Calendars.** 219 issuers use 52/53-week years. Quarters whose comparison period differed by more than five days
(14-week quarters) were excluded on the input side and counted as noncomparable on the outcome side. Of 14,451
origins in the window, 8,861 had complete, comparable inputs and passed the rule that the forecast falls inside q+1
and strictly before q+2 begins.

**Missing outcomes** in the evaluation frame were 11.6% (79 noncomparable, 18 exited, 16 missing, 3 late). Rates by
H tercile were similar: 10.7% low, 12.9% middle, 11.1% high.

### Scores

All rates are percentage points of year-over-year revenue growth, weighted equally across issuers within each
quarter and then across quarters.

| Measure | Value |
|---|---|
| Mean absolute error, reference (growth carried forward) | 5.851 |
| Mean absolute error, B (conventional) | 7.810 |
| Mean absolute error, C (B + D × H) | 7.843 |
| Primary gain, B minus C (positive favours C) | −0.033 |
| 95% moving-block interval (10,000 draws, 4-quarter blocks, seed 20261221) | −0.194 to +0.058 |
| Quarters favouring C | 9 of 17 |
| D × H coefficient negative, as predicted | 1 of 17 refits |
| Equal-category score | −0.041 |

The interval uses 17 quarters, so each draw holds only four full blocks plus one partial block. Overlapping annual
growth rates and one shared national series mean it is narrower than the true uncertainty.

**Identification.** D × H is 81% to 98% explained by B's other columns across refits, leaving 2% to 19% independent
variation. The economist's decomposition shows that what is left over is mostly H times unit nonlabor-cost growth
and consumer-price inflation, not a clean profits-versus-pay signal.

**Robustness without refitting.** Leaving out one calendar year, the gain is negative for 2014, 2016, 2017 and 2018,
and positive (+0.055) only without 2015. Leaving out one category, it turns positive only without Apparel (+0.064) or
Food at home (+0.003). Without 2015Q2, a single quarter, it would be +0.025. The largest single contributors were
Fresh Market, Murphy USA, Publix, Village Super Market and Nutrisystem, all pulling against C.

**Error slope on H.** In each quarter, the slope of B's signed error (prediction minus actual) on H ranged from −100
to +162. Its correlation with the quarter's average D was +0.24 over 17 quarters. That is the thesis direction, but
weak and descriptive.

**Prespecified margin-story check.** Firms with rising margins and flat or falling sales (92 rows) contributed
−0.009 to the score. Nothing here documents labor cuts. A common business cycle, including the 2015–2016 energy-price
swing, explains the pattern as plausibly as the margin story.

### Two firms on the same information date

On November 3, 2015, the latest release available was September 2, 2015 (2015Q2, D = −2.41).

| Firm | Category (H) | Reference | B | C | Actual |
|---|---|---|---|---|---|
| Nutrisystem | Food at home (+0.067) | +15.8 | +13.7 | +19.1 | +18.1 |
| Town Sports International | Fees and admissions (−0.101) | −7.8 | −6.6 | −14.1 | −9.0 |

With D negative, C moved the high-H forecast up and the low-H forecast down. It was closer for Nutrisystem and
further away for Town Sports. Most forecast pairs moved by much less: the average gap between C and B was 0.92 points.

## 6. Can the test separate the mechanism from the objections?

The skeptical economist concluded that it cannot, and the data agree.

* **Demand-led profits.** In this sample D tracks unit profits almost one for one (correlation 0.995). Strong demand
  raises profits first, so a demand story predicts the same sign as the mechanism. The declared leg split shows the
  problem: the profit leg (P × H) was positive in 16 of 17 refits, and the labor-cost leg (W × H) was negative in 13
  of 17. The mechanism requires the opposite signs on both.
* **Real pay can rise while its share falls.** B controls for real hourly compensation, but then little independent
  variation is left in D × H.
* **Necessity spending.** Restaurants are both a necessity and low-H, so the necessity control and H barely overlap.
  With a published alternative (Engel-style: necessities are categories where the top quintile's share is below its
  38.6% share of all spending), the gain was +0.015, but the coefficient was positive in all 17 refits.
* **Household reading of H.** The bottom two quintiles hold 21.3% of spending but only 7.8% of wages and 36.0% of
  Social Security and retirement income. H describes a category's average buyer, not any firm's customers.

**Declared diagnostics** (reported, never used for the verdict):

| Variant | Gain | Sign of added term |
|---|---|---|
| Without the H × control columns | −0.064 | positive in 11 of 17 |
| Without Gasoline and motor oil | −0.014 | positive in 17 of 17 |
| DISH DBS kept | −0.028 | positive in 16 of 17 |
| Second-pass accepts removed (600 rows) | +0.039 | not refit |
| Description-only category evidence removed (560 rows) | +0.032 | not refit |

The two subsets with small positive gains still rely on the same wrong-sign coefficients, so they do not change the
reading.

## 7. Integrity notes

* **Freeze order.** The protocol, assignment file and code were hashed (freeze/FREEZE.txt) before the final
  predictions were built. Every prediction batch was hashed before outcomes were attached.
* **One pre-freeze exposure.** During pipeline testing on first-pass assignments, the developer reported
  training-only D × H signs (all positive) and their collinearity with B. No evaluation error or accuracy was
  computed. The amendments that followed are corrections (units, release rule, exact bootstrap draws), two rule
  applications and declared diagnostics; none changed the primary comparison or the decision rules.
* **Search history.** This is the tenth study in this project on 2012–2018 data, and the second accounting forecast.
  The earlier wage-gap study raised error by 15.0 basis points of prior-year revenue across 13,868 company-quarters.
  Its models, mapping and holdout were left untouched.
* **Rights.** BLS releases are public domain. SEC EDGAR was accessed within its fair-access rules (at most 3 requests
  per second per worker), using the approved contact header from the environment, never written to any file. Neither
  source's terms address AI processing. No prices, returns, analyst consensus, Kalshi data or orders were used.

## 8. Team and models

| Role | Requested | Used | Contribution |
|---|---|---|---|
| Director | Opus, high | Claude Opus 5.5 | Protocol, merges, freeze, scoring run, verdict, report |
| Macro researcher | Opus, high | Opus-family subagent, high | 72 releases, D vintages, revision trace |
| Customer researcher | Sonnet, high | Three Sonnet-family subagents, high (groups A and B, then a second pass) | Screen, assignments, Darden audit, CE weights |
| Accounting analyst | Sonnet, high | Sonnet-family subagent, high | Reuse audit, 2016 gap repair, panel, origins, outcomes |
| Quant developer | Opus, high | Opus-family subagent, high | Guarded joins, ridge forecasts, scorer, 13 tests, synthetic checks |
| Skeptical economist | Fable, high | Fable-family subagent, high | Design critique, leg split, necessity and household reading |
| Statistical referee | Fable, high | Fable-family subagents, high (pre-score audit, then reconstruction) | Four blocking fixes, independent reconstruction |

Substitutions: generic subagents with model overrides were used instead of named agent types, and the customer role
was split into three instances to run in parallel. Exact model version strings for subagents were not exposed.

## 9. Appendix

The reproducible appendix (APPENDIX.md) lists every file, hash and rerun command. It covers the source and rights
logs, release chronology, category assignments with quoted evidence, exclusion counts, missing labels, forecast
rows, code and tests.
