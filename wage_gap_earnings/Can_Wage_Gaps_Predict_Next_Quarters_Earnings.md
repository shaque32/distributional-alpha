---
title: "Can Wage Gaps Predict Next Quarter's Earnings?"
subtitle: "Development test of an accounting forecast, from Astra to Claude Code, for Shayan"
date: "21 December 2026"
---

# One-page answer

**Adding the wage gap increased forecast error by 15.0 basis points of prior-year same-quarter revenue (0.81% worse than the conventional model).** Mean absolute error rose from 1,852.1 bp for the conventional model B to 1,867.1 bp for the wage-gap model C. The 95% block-bootstrap interval for B minus C is −37.5 to −2.6 bp, so it excludes zero on the unfavourable side. The vintage-year t interval is −28.9 to −3.3 bp.

| Item | Result |
|---|---|
| Company-quarters scored | 13,868 paired rows, 1,115 issuers, 85 four-digit wage industries |
| Forecast quarters | 19 (2013Q4 to 2018Q2), no gaps |
| Wage releases represented | 6 (May 2012 to May 2017 OES vintages) |
| MAE: persistence P, B, C, C without interaction (C0) | 2,291.9, 1,852.1, 1,867.1, 1,869.1 bp |
| B minus C (positive favours C) | −15.0 bp (95% interval −37.5 to −2.6) |
| Relative change in error | −0.81% (C is worse) |
| Did the interaction help? | Slightly, relative to G alone: C beats C0 by 2.0 bp (interval −7.9 to 18.0). G alone made B worse by 17.0 bp, so S × G recovers only a small part of that loss. |
| Quarters where C beat B | 7 of 19 |

**Strongest reason the result could mislead.** The size of the loss is not robust, even though the sign is. Two quarters, 2016Q1 and 2016Q2, contribute most of it. Without them the estimate is −3.6 bp. The 1% of rows with the largest paired differences carry 59% of the pooled sum. Six wage releases, with adjacent vintages sharing survey panels, are a small base for inference.

**Verdict: No improvement observed.** C trails B on the primary measure. The sign stays negative in every leave-one-vintage-out run. It also stays negative without the largest industry, when weighted by issuer, without the top 1% of differences and on median errors. Both intervals exclude zero. A useful gain is not supported: the upper end of every interval is below zero. The independent reviewer rebuilt the result from the prediction rows and endorsed this stop. A loose 19-quarter t interval, which is not part of the protocol, reaches +3.5 bp, about 0.2% of B's error. That is the most the data can still allow.

This was a single preregistered run on development data only. It is not holdout evidence and says nothing about whether markets misprice earnings.

# 1. What was recovered and what stayed sealed

**Prior work.** The previous report *Does the Wage Gap Improve the Trade?* and its private folder were found in the project files. Its specification hash is bfae70caf1640c27…, its split hash 08f6a50c…, and its development boundary was confirmed at 28 March 2019. The per-vintage wage files for May 2008 to May 2017 match the prior manifest hashes exactly. The May 2018 to May 2022 files and the mixed wage grid were never opened. No prior SEC extracts were in the project files, so the SEC Financial Statement Data Sets were downloaded fresh.

| Prior count | Reconciliation this round |
|---|---|
| 2,616 cells across 292 industries | Reported total only. The reserved rows were not opened. |
| 1,928 development cells across seven releases | Reproduced exactly: 291, 279, 277, 276, 287, 289 and 229 eligible cells for May 2011 to May 2017. Every recomputed G matches to 1e-6. Of these, 467 industry-vintage cells survive the company join and are scored. |
| 67,417 filings from 5,041 issuers | The closest comparable count is 67,683 filings from 4,744 issuers (domestic, nonfinancial, comparable S, 2012 to mid-2018). The prior definition was not available, so the gap is explained only by likely causes. |
| 926 events in a 3,000-filing sample | Not used. This test requires no 8-K and no listing. All periodic filings were screened: 204,339 unique issuer-quarters and 187,605 consecutive pairs. |

**Boundary.** Everything from 29 March 2019 was sealed, as was everything from 2024. Only SEC archives 2010Q1 to 2018Q4 were requested. The 2019Q1 archive, which mixes in sealed dates, was never requested. The latest continuously covered filing date, E, was frozen from the 2018Q4 metadata before any label was built: **E = 31 December 2018**. Forecast dates are therefore admitted through 4 July 2018. The last 88 development days (1 January to 28 March 2019) were not fetched separately. The latest date actually read is 31 December 2018.

**Coverage gap.** The 2016Q3 SEC archive has almost no filings from 29 August to 27 September 2016, 21 business days, mostly June year-end 10-K reports. Affected rows appear as missing lags or labels and are flagged, not repaired.

**Trial log.** This is the second frozen specification on these wage inputs. The first, bfae70ca, was a stock-return design that was never executed. Both feed the trial record. This forecast is exploratory within development.

# 2. Employer-to-wage mapping

**Rule.** Each filing's own SEC SIC code was traced through every Census concordance destination. The chain runs from 1987 SIC to 2002 NAICS, then 2007, 2012 and 2017. Auxiliary rows were dropped and every destination kept. A link is accepted for a NAICS version only if all destinations fall in one four-digit group that exists as a four-digit OES wage industry in that version. Rejected codes are ambiguous mappings, groups not published at four digits, finance and real estate (SIC 6000 to 6799), government and nonclassifiable codes (9xxx), and franchise or patent lessors (6794). Foreign business addresses are excluded.

| NAICS version | SIC codes accepted | Ambiguous | Not a four-digit wage industry | Finance | 9xxx |
|---|---|---|---|---|---|
| 2007 (May 2011) | 548 | 335 | 39 | 53 | 27 |
| 2012 (May 2012 to 2016) | 548 | 335 | 39 | 53 | 27 |
| 2017 (May 2017) | 445 | 336 | 141 | 53 | 27 |

**Traced examples.**

- *Accepted:* SIC 2011 (meat packing) maps to 311611 in every revision, so it falls in wage industry 3116.
- *Rejected:* SIC 5812 (eating places) maps to 7111, 7221, 7222 and 7223 under NAICS 2007, which is ambiguous. SIC 7372 (prepackaged software) fans out to 3346 and 5112 and is also rejected.
- *Wage calculation:* Restaurants 722500, May 2015. From the raw BLS file, P10 is $8.12 and P50 is $9.35, so D is 0.141046. G is 0.141046 minus the mean of the three prior D values (0.140414), which gives 0.000633. The stored value matches.

**Limits.** The rule is strict and works at the SIC level. It drops large ambiguous sectors such as software and restaurants. It cannot see issuers that run several businesses, staff overseas or franchise, beyond what the SIC code reveals. Those issuer-level screens were checked on the traced examples only, not across the full set. The NAICS 2017 switch removed 86 issuers between 2018Q1 and 2018Q2, against 41 in a comparable earlier quarter.

# 3. The accounting forecast

**Unit and clock.** The unit is one issuer and fiscal quarter, taken from the original 10-Q or 10-K. Forecast time is the end of the day after the EDGAR filing date. Operating income is OperatingIncomeLoss. Revenue is the first available tag in a fixed priority list. Facts come from each issuer's own original filing, consolidated and in USD. Q4 equals the 10-K annual figure minus the nine-month figure from the issuer's original Q3 10-Q, using the same tag and only when both were public. Fiscal quarters are matched by position and period-end spacing. The pipeline never uses the next available row.

- **Signal:** S = [O(q) − O(q−4)] ÷ R(q−4).
- **Target:** Y = [O(q+1) − O(q−3)] ÷ R(q−3).

**Population.** Of 200,755 issuer-quarter input rows, 18,464 were model-eligible inside the forecast window, covering 1,235 issuers. The largest exclusions:

| Exclusion | Rows |
|---|---|
| SIC rejected by the mapping | 106,943 |
| Outside the origin window | 32,867 |
| Foreign | 13,213 |
| Revenue or operating income not tagged | 14,987 |
| Revenue screen | 6,523 |
| Missing or noncomparable comparison quarter | 5,363 |
| Next result already public | 60 |

**Labels.** A prediction was written for every eligible row before any label was joined. In the 19 primary quarters, 14,342 rows were predicted.

| Label status | Rows |
|---|---|
| Scored | 13,868 |
| Exited (no later periodic filing; acquired, failed or deregistered, not distinguished) | 306 |
| Missing | 116 |
| Noncomparable | 34 |
| Late | 18 |

The overall missing rate is 3.3%. By G tercile it is 3.3%, 3.0% and 3.6%. The highest rates are in small industries, for example 20% of 10 rows in 4431 and 12% of 90 rows in 3341. Label loss cannot plausibly reverse the sign: the reviewer calculated that every unscored row would need a gain of about 449 bp to reach zero.

**Verified against original filings.**

- *Southwest Airlines, Q2 2016 (0000092380-16-000252).* O is $1,276m, R is $5,384m, the prior-year O is $1,085m and the prior-year R is $5,111m, so S = 0.037370. The label filing 0000092380-16-000270 shows O(q+1) of $695m, with q−3 O of $1,225m and R of $5,318m, so Y = −0.099662. All figures match the printed income statements.
- *Texas Instruments, Q3 2016 (0001564590-16-027067).* S = 0.067367. The Q4 label is derived from 10-K 0001564590-17-002142: $4,799m − $3,480m = $1,319m, so Y = 0.055503. The figures match the filing. The 10-K was checked on EDGAR's rendered statement page, not its 6 MB main document.
- *Rejected pair: Analogic, FY2017 10-K.* The q−4 filing falls in the 2016 archive gap. No substitute row was used.

# 4. Frozen design

The protocol was written, audited by the statistical referee before any result, revised once and hashed. The frozen protocol hash is 7adf3ce7…, the input and code manifest 0b80f177…, and the predictions file 054396f2…, hashed before scoring. The models follow the brief.

- **Persistence (P):** predicts Y = S.
- **Conventional (B):** S, margin, growth, log revenue, fiscal-quarter and four-digit industry indicators, industry slopes on S, W and S × W.
- **Wage gap (C):** B plus G and S × G.
- **C0:** B plus G alone, diagnostic only.
- **Fitting:** expanding-window ridge with penalty 0.001 on standardized columns and an unpenalized intercept. Refits happen at each calendar quarter from April 2013 and use only labels filed before the refit.

**Referee changes adopted before scoring.** The referee raised five blocking objections. All five were adopted, along with one recommendation, and the original text is preserved:

1. A vintage-year t interval was added. The wider interval decides the verdict.
2. Prior-year revenues must be at least $10m. S, margin, growth and the training target are winsorized at each refit's 1st and 99th percentiles. Scoring still uses the raw target.
3. Only complete quarters count, which drops a two-day 2018Q3 stub.
4. A quarter counts only once training holds at least 500 labelled rows from each of two wage vintages, which drops 2013Q2 and 2013Q3.
5. Numeric thresholds were fixed for each verdict condition.
6. Industries with fewer than 30 training rows share one pooled indicator and slope.

Tests confirm three things. Removing future rows leaves earlier predictions unchanged. A label filed on or after a refit date never enters that refit. Sealed dates and vintages are refused before any file is read. All 28 tests pass. In a synthetic check, a planted S × G effect is recovered and the null yields about zero.

# 5. What the wage gap added

**Quarterly paired differences (B minus C, bp).** The positive quarters are 2013Q4 (1.1), 2014Q3 (4.7), 2015Q4 (43.8), 2016Q4 (14.4), 2017Q1 (24.9), 2017Q2 (4.4) and 2018Q2 (3.5). The largest negative quarters are 2016Q1 (−119.4), 2016Q2 (−104.8), 2016Q3 (−36.8), 2017Q3 (−33.2) and 2015Q1 (−26.1). Early 2016 coincides with the oil-price trough, and oil and gas extraction is the fourth-largest industry in the sample.

| Check (primary −15.0 bp) | Estimate |
|---|---|
| Leave out May 2012 / 2013 / 2014 / 2015 / 2016 / 2017 vintage | −16.7 / −11.2 / −49.8 / −13.5 / −12.7 / −16.1 |
| Leave out the largest industry (3344, semiconductors, 1,498 rows) | −14.1 |
| Each issuer weighted once | −13.2 |
| Drop the top 1% of absolute differences | −6.3 |
| Drop 2016Q1 and 2016Q2 (descriptive only) | −3.6 |
| Median absolute error, B vs C | 442.9 vs 457.3 bp |
| By vintage-year group (2012–13, 2014, 2015, 2016–17) | −8.3, −19.8, −25.6, −10.7 |
| Without revenue screen or winsorizing (diagnostic) | −111.1 bp; errors become extreme (MAE of B about 91,940 bp) |
| All 21 fitted quarters (diagnostic) | −14.0 bp |

**Interaction.** The interaction moves in the predicted direction relative to G alone, but only weakly. C0 trails B by 17.0 bp, and C recovers 2.0 bp of that, with an interval of −7.9 to 18.0. Nothing here supports either persistence story: wider gaps do not reliably erode gains, and they do not reliably signal savings that persist. About 45% of the variation in S × G remains after B's regressors, so the test was not starved of independent variation.

**Credibility of the comparison.** Both fitted models beat persistence by a wide margin: B improves on P by 440 bp, with an interval of 284 to 586. The benchmark is not weak. Missing labels are low and balanced across G terciles.

**Uncertainty.** There are 19 quarters, 4 full blocks and no calendar gaps. The bootstrap interval (−37.5 to −2.6) is wider than the vintage-year t interval (−28.9 to −3.3, 4 groups, 3 degrees of freedom), so the bootstrap decides. Both intervals still treat adjacent wage years as independent, but adjacent-vintage correlations of G run from 0.30 to 0.71. The scored rows span 467 industry-vintage cells, worth about 120 equally weighted cells. With four vintage groups, an 80%-power detectable difference is about 16.7 bp. The history is too short to estimate a small effect precisely, but it is long enough to show that this specification did not help.

**Independent reconstruction.** The reviewer wrote separate code from the prediction and label rows, without seeing this summary, and obtained a primary estimate of −15.4 bp. The MAEs were 1,843.7 for B and 1,859.1 for C, with a bootstrap interval of −37.8 to −2.8. Timing violations were zero. The small difference from −15.0 is explained: the reviewer averaged rows within each quarter, while the protocol averages issuers first, and 232 issuer-quarters contain two filings. Both readings give the same verdict.

**Interpretation.** This is a predictive result, not a causal one. At a fixed median, the lower-tail gap can move with minimum wages, workforce composition or survey noise. The referee estimates its reliability within an industry to be low. Measurement noise biases any true effect toward zero, so this null is absence of evidence for a useful forecast, not proof that pay structure is irrelevant.

# 6. Decision

**No improvement observed.** C trails B by 15.0 bp, and both preregistered intervals exclude zero. The sign is robust to every concentration check. The size of the loss depends mainly on early 2016. No post-result rescue was attempted. C0 was not promoted, and no subsets, horizons or model families were searched.

**What would change the assessment.** One step would be a broader, still preregistered mapping that admits issuers in ambiguous SIC groups using dated segment evidence. A strict holdout test on the sealed 2019 to 2022 data would be another, but only with a new specification justified by something other than this result. Neither is recommended on this evidence.

The trading rules stay intact for any later study:

- eight usable years or 1,000 independent bets, at 1.5× costs;
- net t of at least 2.00 for one version, 2.33 for two to five and 2.58 for six to ten;
- the sealed 30% with a same-sign t of at least 1;
- six months and 1,000 tiny live bets;
- a $3,500 cash account with no leverage, a $250 loss cap per strategy and a $500 annual aggregate cap.

# Appendix A. Agents, models and substitutions

| Role | Model used | Notes |
|---|---|---|
| Director | Opus 5.5 | Protocol, mapping (see below), referee changes, scoring run, report |
| Industry researcher | Not run as a separate agent | The launch was blocked by the session's safety controls. The director performed the mapping as a separate pass. That is a disclosed limitation: the mapping was not independently checked. |
| Accounting analyst | Opus 5.5 | SEC panel, E, labels, 12 tests, EDGAR verification |
| Wage researcher | Sonnet 5.5 | Hashes, recomputation of 1,928 cells, raw BLS check |
| Quant developer | Opus 5.5 | Features, ridge, expanding window, scoring, 16 tests, synthetic checks |
| Statistical referee | Fable 5.2 | Audited the protocol before results: 5 blocking objections and 9 notes |
| Independent reviewer | Fable 5.2 | Rebuilt the result from rows; challenged the stop |

A separate project session downloaded the SEC archives using the owner-approved contact from an environment variable. That contact appears in no file. Effort was requested as high, but the setting is not observable inside the workers.

# Appendix B. Reproduce

From the study folder, with SEC_UA set to the approved contact:

```
python3 -I scripts/fetch_fsds.py raw/fsds/                     # SEC data sets 2010Q1-2018Q4 only
python3 -I code/industry_map.py industry/raw <wage_by_vintage dir> industry
bash code/run_all.sh real                                      # accounting -> features -> forecasts -> scoring
python3 -I code/director_diag.py
python3 -m pytest tests                                        # 28 tests
```

The manifests are freeze/SHA256SUMS.txt and freeze/SHA256SUMS_predictions.txt. The trial log is freeze/TRIALS.csv. Source rights cover SEC EDGAR public data used under SEC fair-access rules, BLS OES public-domain data and the Census NAICS concordances (public). Census and BLS files were fetched with a generic research client name. No prices, returns or market data were opened.
