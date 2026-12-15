# NOTES: rates_front_end, Wave 1 (2026-12-15)

Answers to the director's five questions. "Fetched" means supported by a quote in SOURCES.md (not yet code-checked).
"Recollection" means from model memory, not verified this wave. Claim-ladder levels in brackets.

## (a) Which distributional FLOW series have real-time history covering both 2009 to 2015 and 2021 onward?

Short answer: none of the series named in spec H1 does. Bottom-quintile real disposable income growth has no
point-in-time history before 2020, and new delinquency transitions are public in real time only from about 2010
and are not split by income.

| Series | Split unit | Freq. | First public | Vintage status | 2009-15 real time | 2021+ |
|---|---|---|---|---|---|---|
| BEA Distribution of Personal Income | household decile/quintile | annual | prototype 2020-03-06 (fetched) | every release "revises all previous years" (fetched); none archived | no | from snapshots only; long lag |
| Realtime Inequality (Blanchet, Mouillet, Saez, Zucman) | income group | monthly | 2022 working paper (fetched) | model-based, history rebuilt; none archived | no | from 2022 by snapshot |
| NY Fed transition into 30+ day delinquency | loan type, age, state; NOT income (fetched) | quarterly, 4-quarter moving sum (fetched) | Consumer Credit Panel paper Nov 2010 (fetched); first quarterly report Aug 2010 (recollection) | old report PDFs still online (seen for 2019, 2021, 2022); usable as report vintages if terms allow | from about 2010-Q3, not 2009 | yes |
| Atlanta Fed Wage Growth Tracker, 1st wage quartile | wage quartile of continuously employed (fetched) | monthly, 12-month average (fetched) | about 2014 (blog marks 10 years in Feb 2024) | method changed 2023 to 2025 (fetched); before 2014 must be rebuilt from CPS microdata | reconstructed only | yes |
| Michigan sentiment within income terciles (Table 2n) | self-reported income tercile (fetched) | monthly | table start NOT established | survey data; revision between preliminary and final not checked | probably, unverified | yes |
| BLS production and nonsupervisory earnings | job class, not income | monthly | long history (recollection) | ALFRED vintages (recollection, not verified) | yes if ALFRED confirmed | yes |
| Fed Distributional Financial Accounts | wealth and income groups | quarterly | 2019 (recollection) | STOCK; spec section 6 says final-vintage only | excluded as predictor | excluded |
| NY Fed SCE by income, SHED, card-spending trackers by income | various | various | 2013 or later (recollection) | none | no | partly |

Consequences. (1) H1 as written ("bottom-two-quintile real disposable income growth ... using vintage data") cannot
be tested point-in-time in 2009 to 2015. Card 01 replaces it with low-wage nominal wage growth and says so. (2) The
delinquency series is a household-credit flow by loan type; calling it a low-income series would break the spec's
construct-validity rule. (3) The only candidate with a long, unrevised, income-split history is the Michigan
tercile table, which is why the falsification card (02) uses it. Its start date and terms are the most valuable
open item for data_licensing.

## (b) Do distributional data enter the Fed's reaction function? [level 1 facts, level 2 inference]

- Fetched: Powell, 2020-08-27: "In addition, our revised statement emphasizes that maximum employment is a
  broad-based and inclusive goal." The same speech ties the change to benefits "particularly for many in low- and
  moderate-income communities".
- Fetched: the statement as amended 2025-08-22 keeps only "fosters broad-based economic opportunities and benefits
  for all Americans"; WebFetch reported that "inclusive" and "shortfalls" are absent. Powell, 2025-08-22: "we
  returned to a framework of flexible inflation targeting"; the earlier wording "was not intended as a commitment
  to permanently forswear preemption".
- Fetched: Fed staff (FEDS 2020-073) analyse distribution as an outcome of strategy choice, finding
  "disproportionate improvements for historically disadvantaged households" from make-up strategies.
- Fetched (decision) and paraphrased (discussion): October 2026 minutes held the range at "3-3/4 to 4 percent"
  while, per the fetch summary, a few participants noted necessities prices straining lower- and middle-income
  budgets and two members preferred a hike. FACTS.yaml records the hike on 2026-12-09.
- Not found: any Fed statement that low-income or distributional data carry their own weight in the decision.
  Press-conference transcripts were not read.

Inference [level 2]: distributional data are an information input about aggregate demand and, between August 2020
and August 2025, a stated reason to weight employment shortfalls. They are not a separate argument. This gives a
dated, ex-ante regime marker (2020-08-27 to 2025-08-22), but it is a single window and it coincides with the
inflation shock, so it cannot be tested statistically.

## (c) Best free tradable target

1. PROXY, primary: 12-month excess return of a 2-year zero over the 1-year yield from the Federal Reserve
   zero-coupon curve (daily "from 1961 to the present", fetched). Net of carry and roll-down by construction.
2. PROXY, secondary: 6-month excess return of the 1-year point over the H.15 6-month bill; and the 1-year yield
   minus the realized average 3-month bill rate (closest free analogue of a 12-month futures or OIS receiver).
3. NOT a proxy, a different object: SPF expectation error for the 3-month bill rate (TBILL, from 1981:Q3, fetched;
   quarterly averages; deadline mid-quarter, fetched). Free of term premium; not tradable; forecasters are not the
   marginal investor.
4. Card 03 combines 2 and 3: excess return = survey-implied premium + survey expectation error.

Honest labels: Treasury-based returns differ from fed funds or SOFR futures returns by the bill safety and
liquidity premium, which rises in stress and is therefore correlated with the predictors. The zero-coupon curve
excludes bills (fetched), so mixing it with bill rates adds a basis. Tracking error against futures cannot be
measured without the paid history. Recollection to verify: 52-week bills were not issued for some years in the
2000s, so the H.15 1-year bill series has a gap; the cards therefore use the fitted 1-year zero.

## (d) Regime logic

- Stevenson-sign regime ("realized below implied" after bottom-end stress): inflation at or below objective, most
  clearly the effective lower bound with lift-off priced (2009 to 2015). There, errors were one-signed, so a
  constant explains them; the distributional predictor must explain variation beyond a subsample constant.
- Symmetric case: bottom-end strength predicts "realized above implied". Low-wage wage growth was unusually strong
  after the pandemic (fetched, Autor, Dube, McGrew), so a linear rule did not need a flip to get 2021 to 2022 right;
  this is stated with the caveat that the author model knows the outcome.
- Flip: inflation-constrained regime, proposed definition real-time 12-month core PCE above 2.5 percent. Reasons:
  real-income stress caused by prices is also inflation; rising delinquency is intended transmission. Current
  regime (FACTS.yaml): tightening, core PCE 3.3 percent, so the cards do NOT predict "realized below implied" now.
- Why the regime variable is the inflation gap and not the direction of the last policy move: in 2006 to 2007
  (recollection) delinquency stress rose after the last hike and large cuts followed, with inflation near objective.
- Important for Gate 1: on recollected inflation data the sealed holdout (2024 onward) is entirely
  inflation-constrained. If so, the holdout can test only the flipped or zero sign. H1's registered sign should be
  made regime-conditional before registration, or a regime-independent sign should be registered knowingly.

## (e) Term-premium and r-star channels

- Term premium: card 03 splits the 12-month excess return into survey-implied premium and survey expectation
  error, and then splits the error by realized aggregate surprises. Prior: the premium route is weak (fetched
  summary of BIS WP 996, unquoted; no source links low-income stress to front-end premia).
- r-star: Mian, Straub and Sufi argue inequality lowers the neutral rate ("rising income inequality is the more
  important factor", fetched) [level 2]. This is slow and stock-like. No FLOW measure of top-decile saving with
  real-time history was found; at front-end horizons the sample is one or two secular episodes. Verdict:
  UNTESTABLE in this lab's design. No card written. It remains a competing explanation for one-signed errors in
  2009 to 2015 (a drifting neutral rate produces the same pattern as the Stevenson story).

## Things I could not establish (do not assume)

- Whether any historical fed funds or SOFR futures settlements are free under an acceptable licence.
- Start date, release timing and terms for Michigan Table 2n.
- ALFRED vintage coverage for the wage, CPI and PCE series; first-release date of the NY Fed quarterly report.
- Any numerical tracking error between the Treasury proxy and futures.
- Core PCE readings for 2024 and 2025 (used only as recollection for the holdout remark).

## Process note

Before reading research/briefs/wave1_common.md this agent ran two read-only shell commands (to print the brief,
STATE.md, SCHEMA.yaml, FACTS.yaml and the SPEC.md outline). The brief forbids shell use; no shell was used after
that, and nothing was written or executed by shell. Cards were therefore not run through `lab validate`.
