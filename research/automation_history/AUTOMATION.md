# AUTOMATION AND LABOUR SHARE: stock or flow?

Author: automation_history (claude-fable-5-2, Wave 2), 2026-12-15. Source ids refer to SOURCES.md.

## Question

Does automation-driven pressure on lower-wage incomes give a testable FLOW signal for markets at horizons under two
years, or is it a slow STOCK or structural trend (claim level 1)?

## Answer in one paragraph

Mostly level 1, with level 2 evidence for the mechanism, and no free real-time flow series that isolates automation.
The evidence found supports three statements. (1) Automation's effect on the wage structure is measured over
decades. (2) The employment losses it causes are bunched in recessions, so the only "flow" arrives with the ordinary
business cycle and cannot be told apart from it with three or four recessions. (3) The one high-frequency signal
found for the current AI wave uses private payroll data, concerns young workers in exposed occupations rather than
lower-wage workers, and lies inside the sealed holdout period. One level 3 test is possible and worth registering as
an expected null: whether the quarterly change in the labour share adds anything to front-end return forecasts
(card H-automation_history-03). Nothing here supports a level 4 claim.

## Evidence by claim level

Level 1, structural trend (STOCK).
- Acemoglu and Restrepo attribute a majority of the change in the US wage structure "over four decades" to relative
  wage declines of groups specialised in routine tasks in automating industries (S16; PARAPHRASE ONLY, the fetch
  returned no verbatim text, so this is not eligible as a quoted evidence item). A forty-year decomposition is a
  statement about a stock.
- BLS defines the labour share as "the percentage of output that accrues to workers in the form of compensation"
  (S17). Recollection, not fetched: the nonfarm business labour share fell after about 2000. The level is a stock.

Level 2, mechanism.
- Jaimovich and Siu: "First, essentially all employment loss in routine occupations occurs in economic downturns."
  (S15). Their second finding (paraphrase) is that jobless recoveries in the aggregate are accounted for by routine
  occupations. This is the best argument that automation has a flow dimension: displacement is episodic.
- But the episodes are recessions. Since polarisation began there have been four US recessions (recollection:
  1990 to 1991, 2001, 2007 to 2009, 2020), and the 2020 recovery was not jobless (recollection). A predictor that
  switches on only in recessions has an effective sample of three or four and is collinear with every standard cycle
  variable in the baseline. Under spec section 7 that is untestable, so no card is written for it.

Level 3, predictable outcome: weak or absent.
- Cost channel. If automation lowers unit labour costs, the question for rates is whether labour costs pass through
  to prices. Fed staff: "We find little evidence that changes in labor costs have had a material effect on price
  inflation in recent years" (S18, a 2015 paper; "recent years" means before 2015). This cuts against using
  labour-cost or labour-share flows as an inflation, and hence rates, signal.
- AI wave. Brynjolfsson, Chandar and Chen report falling employment for workers aged 22 to 25 in AI-exposed
  occupations and say "Adjustment is occurring through employment rather than base compensation." (S23). Three
  limits for this lab: the data are "high-frequency administrative payroll data from ADP" (private, not a free
  public series); the page does not mention low-wage workers (the exposed group is young and in exposed occupations,
  which need not be lower-wage); and the sample runs "through June 2026", inside the holdout. It is one episode.
  It does show that if a flow exists it is in employment counts by occupation and age, not in wages.

Level 4 and above: no evidence found. No source read in this wave links an automation or labour-share measure to
errors in market pricing.

## Why the sign is ambiguous even in principle

A fall in the labour share equals unit labour cost growth below output price growth. It can come from wages and
employment giving way (demand-negative, disinflationary) or from prices running ahead of labour costs (inflationary).
Recollection, not fetched: the second case fits 2021 to 2022, when real earnings fell (S03 documents the fall) while
rates rose far above forwards (EPISODES.md, episode 5). So "labour share falling" maps to lower-than-priced rates in
one configuration and higher-than-priced in the other, the same split that decides the sign in the historical
episodes. A labour-share flow with no decomposition should therefore forecast nothing, and card 03 registers that
as the prediction.

## What free, usable data could carry a flow test

| Candidate | Source | Flow? | Usable under current data decisions? | Problem |
|---|---|---|---|---|
| Quarterly change in nonfarm business labour share (unit labour costs over the price deflator) | BLS Productivity and Costs | Yes, quarterly | Yes (BLS) | Revised "on a regular schedule" (S17); first print "within 40 days" (S17); dominated by cyclical productivity and profit swings; labour share is in the release text, not in a table (S17), so it must be built from the unit-labour-cost and price columns |
| Real average hourly earnings, production and nonsupervisory employees | BLS Real Earnings (archived first-print releases exist, S03) | Yes, monthly | Yes (BLS) | Job-class split, not income; covers most private workers, so it is a broad lower-paid proxy |
| Employment or unemployment by occupation group (routine against non-routine) | BLS Current Population Survey tables | Yes, monthly | Probably (BLS), NOT verified this wave | Table numbers, history, seasonal adjustment and first-print archive not checked; occupation codes changed over time (recollection) |
| Unemployment rate by education | BLS Employment Situation | Yes, monthly | Probably (BLS), NOT verified this wave | Start date (recollection: 1992) not checked |
| Occupation wages | BLS Occupational Employment and Wage Statistics | No, annual | Yes (BLS) | Annual and slow: a stock for this purpose |
| AI-exposure employment by age | Private payroll data (S23) | Yes | No (paid or private) | Not free; holdout period |

## Conclusion for the director

- Treat automation and the labour share as regime or conditioning variables (level 1), consistent with the spec's
  STOCK rule. Do not expect a tradable flow from them.
- The useful by-product is practical: BLS publishes lower-paid-worker earnings flows with archived first-print
  releases and public-domain terms, while the Wave 1 predictors from the Atlanta Fed and Michigan are blocked on
  licence (data/MARKET_DATA_GAP.md). Cards 01 and 02 use only BLS and Treasury or H.15 inputs for that reason.
- If the lab wants an automation test at all, card 03 is the cheapest honest one, and its expected result is null.
