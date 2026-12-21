# Can We See the Top 1% Income Gap Before Publication?

*Private development study, trial `top_income_nowcast_v1`. Director: Claude Opus 5.5. Run date 2026-12-21. Exploratory; not holdout evidence. All numbers are produced by `code/make_report.py` from frozen outputs.*

## Headline

- **Years scored (primary, verified first releases):** 3 (2012, 2013, 2014), in 3 release batches. Median lead time 246 days.
- **Gains of C (Treasury signal) in mean absolute error, pp:** versus B -0.131, versus carry -0.373, versus historical median -0.607. Negative means C was worse. C won 2 of 3 years against B; median paired gain versus B 0.003.
- **Verdict: Inconclusive.** The frozen rules leave 3 scorable verified years, far below the screening minimum of 8 years and 8 batches. On that small sample C was the worst of the four forecasts and the simple median was best (MAE 0.309). X's coefficient was positive in 3 of 3 refits, which is weak because the refits share most training rows.
- **Strongest objection:** June and September "Other" receipts are mostly estimated-tax installments that taxpayers can peg to the *prior* year's liability under the safe-harbor rules, and gains realized late in the year are paid in January or April. X is therefore largely a lagged, market-driven signal, not a measure of this year's realized gains.

## What was tested

At December 31 of year t, before Saez publishes it, we forecast Y(t), the top 1% pretax income share including realized capital gains (Table A3, P99-100) minus the share excluding them (Table A1, P99-100). This is the working paper's cgdiff(1%) (Toda and Walsh, version of March 1, 2017, p. 9 and Table 1). The two groups are ranked separately and use different denominators. The working paper takes the series from the World Inequality Database (Piketty-Saez, 1913-2014); we use the dated Saez workbooks that carry the same series. The published version (Review of Financial Studies 33(8), August 2020) was read as a description only, because it postdates the seal; its tables were not compared.

Signal: original Monthly Treasury Statement, Table 4, gross current-month individual income tax receipts. W = June plus September Withheld, O = June plus September Other, G = 100 ln(W/W lag), X = 100 ln(O/O lag) - G. Calibration reproduced June 2014 exactly (Withheld 89,738, Other 59,516).

Forecasts: carry (latest public gap L), training median, ridge B (L, G), ridge C (B plus X). Expanding window, at least five complete prior rows, ridge penalty 0.1 on standardized slopes, nothing tuned.

## Results

| Set | Years | Batches | Median lead (days) | MAE carry | MAE median | MAE B | MAE C | B-C | carry-C | median-C | Worst leave-one-out B-C | X > 0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Primary (verified) | 3 | 3 | 246 | 0.543 | 0.309 | 0.785 | 0.916 | -0.131 | -0.373 | -0.607 | -0.261 | 3/3 |
| S1 (+ unverified dates) | 6 | 6 | 273 | 0.470 | 0.332 | 0.530 | 0.578 | -0.049 | -0.108 | -0.246 | -0.146 | 6/6 |
| S2 (definition-break lag) | 7 | 6 | 390 | 1.255 | 0.784 | 0.945 | 0.884 | 0.062 | 0.371 | -0.099 | -0.089 | 7/7 |

Primary forecast rows:

| Year | Forecast date | Release | Days gained | n | Carry | Median | B | C | Actual | |e| carry | |e| median | |e| B | |e| C | X sign |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2012 | 2012-12-31 | 2013-09-03 | 246 | 5 | 2.353 | 3.054 | 2.200 | 4.578 | 3.127 | 0.774 | 0.073 | 0.927 | 1.451 | + |
| 2013 | 2013-12-31 | 2015-01-25 | 390 | 7 | 3.127 | 3.054 | 3.579 | 3.576 | 2.539 | 0.588 | 0.515 | 1.040 | 1.037 | + |
| 2014 | 2014-12-31 | 2015-06-25 | 176 | 7 | 3.127 | 3.054 | 3.783 | 3.654 | 3.394 | 0.267 | 0.340 | 0.389 | 0.260 | + |

The 2012 forecast drives the primary ranking. It was fitted on five rows with three slopes, and the large X that year (the year before the 2013 rate increase) pushed C far above the first release. That first release was later revised by 0.826 pp. First-release-to-latest revisions in the primary years were 0.83, 0.04, 0.32 pp, about the size of the benchmark errors, so differences under roughly 0.3 pp sit inside revision noise. Scoring on the first release follows the frozen rule.

In the secondary sets C does no better. Adding the unverified release years (2015, 2016, 2017) gives B-C -0.049. Allowing lags from the earlier papers, whose including-gains series uses a different denominator, gives B-C 0.062 and carry-C 0.371, but C still loses to the median (-0.099) and one dropped year turns B-C negative (-0.010). Neither set reaches 8 years or 8 batches, and neither counts toward the verdict.

## Why so few years

The sample is limited by when the data first appeared, not by the scores.

- The first comparable workbook (TabFig2004prel) became public on 2006-07-16. No comparable lag exists for any earlier origin, so complete rows begin in 2006.
- Outcomes appear one to two years after the year ends, so five training rows are first available at the 2012 origin.
- Only 7 of 16 comparable workbooks have a dated release note that matches the file held (tier A). The 2015 to 2017 first releases have only hosting dates, so they are excluded from the primary score.
- 2007 is excluded because a November 2008 citation implies an earlier, unrecovered estimate. 2009 and 2010 first appear together.
- 2013 and 2014 share one training set, so the primary set is really two fits.

Treasury coverage was not the constraint. June and September statements are recovered for 1985 to 2018.

## Interpretation

Even a clean positive result would not isolate an inequality effect. The economist's memo (`memos/economist.md`) sets out the defeat conditions:

- X explained by April receipts or by its own lag;
- the effect vanishing once SECA reallocation footnotes are netted out;
- gains confined to crash years or to years when L is preliminary.

These checks were not run, because extra diagnostics were not preregistered. They are the first tests for any reopening.

## Could this ever support a trade?

No credible route exists today.

- **Past market moves.** A tax statistic that tracks realized gains largely reflects past market moves. Any price-based benchmark would need to control for:
  - trailing one-year and multi-year index returns to the origin;
  - the price-dividend and price-earnings ratios;
  - consumption-wealth ratios and short rates;
  - capital gains tax-rate changes;
  - the information in prices on December 31.
- **One decision a year.** The signal is one national number per year, so it gives one independent decision a year. Reaching 1,000 independent bets would take 1,000 years. Multiplying by tickers does not create independent bets.
- **Too few years for the t-test.** Under the eight-year route, a net t of at least 2.00 on 8 annual observations needs an annual Sharpe ratio of about 0.71. At an illustrative 0.3 or 0.5, it needs about 45 or 16 years.
- **Long-only limits.** The cash account is long-only and unlevered, so a "lower expected return" signal can only move between equity and cash. It never shorts, and it must still be judged against a buy-and-hold benchmark.
- **Live testing is too slow.** The $250 cap is 7.14% of $3,500. One annual decision cannot produce 1,000 tiny live bets in six months.
- **Other countries do not fix it.** Comparable dated top-income series from other countries would add only tens of correlated units, with different tax calendars.

Returns were not tested in this run.

## Decision

**Inconclusive.** The frozen paired score is reported on 3 verified years and does not favor C. The binding limit is history: comparable dated vintages start in 2006, and verified first releases are few.

The smallest evidence that would change the verdict:

1. Dated copies of the 2015 to 2017 preliminary workbooks as first posted, for example from an archive this container cannot reach. These would add three verified years.
2. Recovery of the pre-2006 dated estimates (a 2003 workbook and the November 2008 estimate for 2007).
3. A comparable including-gains series for the 2001 and 2004 papers.

Items 1 and 2 alone stay below 8 years. Only item 3 combined with item 1 could reach the screening minimum before the 2019 seal, and item 3 may not exist because the papers used a different definition. Park the test. Reopen it only if items 1 and 3 are found. Keep the pipeline, which runs end to end and rebuilds exactly.
