---
title: "Does the Wage Gap Improve the Trade?"
subtitle: "Development test of the frozen wage-gap strategy for a $3,500 cash account"
date: "21 December 2026"
---

# Page one

**Additional net dollars earned by C over B in development: unmeasured.** No stock price source was cleared for this use. Two workers read the terms of 20 vendors and archives. None offered dated daily US prices for 2012 to 2019, with exited stocks, splits and dividends, that an AI agent may retrieve without an account or payment. Separately, the frozen order of $15.625 could not be executed at the assumed broker anywhere in the development window. Interactive Brokers launched US fractional shares on 25 November 2019, and development ends on 28 March 2019.

**C's result above cash: unmeasured** for the same two reasons. No return, price or forecast error was opened. The holdout stayed sealed.

**Coverage calculation.**

| Route | Requirement | Measured | Status |
|---|---|---|---|
| 1. Usable history | 8 years | 10.01 years of usable G (2,520 sessions, 27 Mar 2012 to 30 Mar 2022) under industry-level bridges; 9.0 years after the first window serves as model warm-up; development 6.99 years | Passes on full history; reproduced independently |
| 2. Independent bets | 1,000 | Generous ceiling of 1,164 completed positions at 16 slots on the actual 2013 to 2019 filing calendar; 999 at the 14 slots that costs allow, at the batch-verified eligibility rate; about 352 effective bets at an assumed 0.2 stock correlation; about 600 effective G observations | Fails on independence |

**Strongest objection.** Even with prices, the frozen trade would almost never fire. A $15.625 position pays at least $0.35 commission each way under the fee schedule in the frozen spec (2026 IBKR Pro Tiered), so the stressed round trip is 6.7% to 10.0% of notional, or 19.2% at a $1.00 minimum. The referee estimates that a forecast with 1.2% spread clears that hurdle with probability 2.5e-9. Both portfolios would sit in cash and C minus B would be zero by rule.

**Verdict: reject the frozen implementation on evidence.** The trade as specified is not executable in the development window and its cost hurdle exceeds any plausible 20-session forecast. The forecasting question itself is not refuted. It is parked against one named fact: a lawfully held daily price file, from 27 March 2012, covering exited stocks, splits and dividends, under terms that permit agent or owner-run processing. No real-money recommendation follows.

# 1. What was reproduced

The prior folder was treated as unavailable, under the standing rule that the prompt is the only context. Every prior claim was rebuilt from original BLS and SEC files.

| Prior claim | Result |
|---|---|
| Three strict years, 7.76 lenient | Reproduced: 830 cells (290+290+250) with G at May 2015, 2016 and 2020; 3.00 years in three disconnected windows. 1,998 cells and 7.76 years when code presence alone counts. A calendar bug in the archivist's script dropped three New Year's Eve sessions; corrected counts are 758 and 1,953 sessions. |
| Three independent releases | Reclassified as publication dates. Consecutive May vintages share 4 of 6 semiannual survey panels; sampling noise in G(t) and G(t+1) correlates 0.46. Development holds 7 release dates and 1,928 industry-vintage cells. |
| Two qualifying events | Target excluded: its G(M2020) = 0.033011 is rebuilt exactly, but from the three-digit 452000 row (BLS stopped publishing 4522 and 4523 from May 2017). Ensign's S = (64,854 - 55,434) / 584,699 = 0.016111 is confirmed from the original June 2020 10-Q; the 2021 reclassification only split revenue lines. Ensign's actual G was 0.007520 (June 2020) and 0.016296 (June 2021). |
| 0.51% edge worth $16 a year | Reproduced as 2.00 × 8% / √1,000 = 0.506%, times $15.625 × 201.6 positions a year = $15.94. Assumptions inferred: one-sample test, 1,000 independent bets, 8% position SD, full deployment, no costs. That edge crosses t = 2 only half the time; 80% power needs 0.719% ($22.64). |

**Wage arithmetic.** Restaurants (722500): May 2018 P10 $8.37, median $10.86, D = 0.260432, usable 29 March 2019 at 10:00 ET. May 2019 P10 $8.47, median $11.42, D = 0.298836, usable 31 March 2020. A full four-release calculation from original rows gives G(M2019) = 0.298836 minus the mean of 0.175812, 0.214643 and 0.260432, or 0.081873.

# 2. How much wage history exists

The archivist retrieved 23 BLS national industry files (November 2002 to May 2022), hashed each, and dated every release from original BLS news pages. May 2023 and later were not requested.

Continuity was judged industry by industry, using BLS-hosted QCEW NAICS revision tables and the BLS 2017 aggregation notice. An industry bridges a NAICS revision only if every changed six-digit code under it closes within the same four-digit group.

| Revision | Same scope | Changed | Not published |
|---|---|---|---|
| 2007 to 2012 | 279 | 10 | 2 |
| 2012 to 2017 | 229 | 3 | 58 |
| 2017 to 2022 | 222 | 25 | 3 |

The frozen history requires four annual May vintages with same-scope links, true four-digit rows, and no mixing of the May 2021 MB3 estimator or May 2022 processing with earlier vintages. G exists for vintages May 2011 to May 2020: 2,616 cells, 292 industries, usable from 27 March 2012 to 30 March 2022. Annual survival is 291, 279, 277, 276, 287, 289, 229, 229, 229 and 230 industries. The reviewer rebuilt all 2,616 cells from raw files with independent code; every G value matches to six decimals.

Two facts limit what this history can say. First, 96.7% of the variance in D is between industries, and common year effects explain only 2.6% of the within-industry rest; residual SD is 0.0287. Second, BLS publishes no percentile standard errors. A proxy from published mean-wage errors puts noise in D near 0.014, about the size of a typical year-on-year change. The referee puts the reliability of G at 0.6 to 0.7 at best, and possibly below 0.3. Any S × G coefficient would be attenuated by that fraction.

Not extended: the 2002 to 2007 concordance could not be retrieved (Census returned 403, and a retry was blocked by the session's safety controls), so May 2008 to May 2010 windows stay excluded.

# 3. Event calendar

With the owner-approved SEC contact, the pipeline pulled EDGAR quarterly indexes for 1994 to 2018 and the SEC Financial Statement Data Sets for 2011 to 2018. That gave 67,417 periodic filings from domestic nonfinancial registrants with a comparable S, filed 2012 to 2018, across 5,041 issuers. Filings dated 2019 or later were not requested, so the January to March 2019 earnings season is missing from development.

A reproducible batch of 3,000 filings (seed 20261221) was run through the full event logic, reading 4,057 8-K headers to find each earliest Item 2.02 release and its acceptance time.

| Filter (batch of 3,000) | Excluded | Remaining |
|---|---|---|
| Comparable S, domestic, nonfinancial | | 3,000 |
| No Item 2.02 8-K between quarter end and filing | 959 | |
| Listing status exited, ambiguous or unknown from dated filings | 1,090 | |
| Foreign business address or missing SIC | 25 | |
| **Verified eligible events** | | **926 (30.9%)** |

The 926 eligible events cover 653 issuers and 213 SIC codes. First availability was after 16:00 ET for 539, before 09:30 for 326 and intraday for 61; for 63 the 10-Q was accepted before the 8-K. Using the periodic filing as a timing proxy shifts entry by a median of 1 session (90th percentile 14). Scaled to the full set, the verified rate implies about 20,800 events in 2012 to 2018, and the upper bound including unresolved listing cases is about 45,000.

Not completed: the SIC to four-digit NAICS mapping and the multibusiness, franchise and overseas exclusion log. The mapping needs the Census concordance noted above. Industry counts are therefore by SIC, not by wage industry.

# 4. Capacity bound

The capacity routine selects the largest set of 20-session holdings with no day above K open positions, using an earliest-finish greedy that matched an exact integer program on 300 test cases. The slot cap is valid because the frozen budget is $250 per strategy at $15.625 a slot. Including costs, each position ties up $16.77, so at most 14 can be open.

| Calendar (development, after warm-up, 2013-04-01 to 2019-03-28) | Events | K = 16 | K = 14 |
|---|---|---|---|
| All 57,001 proxy-timed events | 57,001 | 1,164 | 1,020 |
| Thinned to the batch's verified 30.9% | 17,648 | 1,139 | 999 |
| Thinned to 10% | 5,662 | 1,045 | 928 |
| Thinned to 3% | 1,720 | 715 | 658 |

Slots, not events, bind: 1,409 of 1,510 sessions are at the cap. Selected positions run 160 to 207 a year. The bound is generous: it ignores costs, industry eligibility and settlement, and assumes every event triggers. The developer's metadata bound with T+3 settlement falls from 1,200 to 1,104. At the cost-feasible 14 slots, the count route sits at or just below 1,000 before settlement. Positions are not independent either: 16 concurrent positions at an assumed 0.2 correlation are worth about 4 bets, giving about 352 in development.

# 5. Frozen study and access controls

The study was frozen before any outcome existed. The specification hash is bfae70caf1640c27c736a8371bfdfc4e9df6f8caa169b8a4c680ebf37ecb53dc (code manifest c2f5a73c..., split 08f6a50c...). The prior hash beginning a07a3b1f could not be opened; the differences are the new wage history, continuity judgments and split.

- **Split.** Development is the May 2011 to May 2017 windows (1,762 sessions). The holdout is the May 2018 to May 2020 windows from 29 March 2019 (758 sessions, 30.1%). Also sealed: 31 March 2022 to 31 December 2023, and everything from 1 January 2024. Events whose holding period touches 29 March 2019 are purged.
- **Access guard.** Every loader declares a date range before any request, cache read or file open. Protected ranges are refused before retrieval, and mixed files are refused whole. The SEC client enforces the same rule on URLs before fetching.
- **Models.** B is an expanding-window ridge with S, W, S × W, industry effects and slopes, labor intensity, size, momentum and initial reaction. C adds only G and S × G. The diagnostic drops only S × G and is never traded. Only matured labels train; transforms fit inside each window.
- **Ledgers and inference.** Two $3,500 long-only cash ledgers with the $250 and $500 loss caps, 1.5× stressed costs, settlement, dividends, delistings and a whole-share mode. Daily paired C minus B with moving-block bootstrap and clustering by industry-vintage, issuer, date, sector and parent.
- **Tests.** 57 developer tests and 62 event-pipeline tests pass. A synthetic plant of S × G = 0.04 is recovered in 20 of 20 runs; under the null, neither ledger trades and C minus B is $0.

**Trial accounting.** This is a second frozen specification after the prior study. The prior trial record was unavailable, so the binding threshold is t ≥ 2.33, and under the directive unknown trial history prevents clearance in any case. No outcome access was used in this run.

# 6. Power, if the test ran

Over 6.91 development years, C minus B needs an annualised mean-to-SD ratio of 0.76 to cross t = 2.00, and 1.08 for 80% power (0.89 and 1.21 at 2.33). In dollars, crossing t = 2.00 needs $3 to $34 a year depending on changed decisions (10 to 200 a year) and position volatility (8% to 20%, assumed). Seven release dates leave few clusters: matching the normal p-value of t = 2.00 needs t = 2.52 with date clustering. A null result would be inconclusive, not negative.

# 7. The reviewer's challenge

The reviewer was given the claim "no lawful free price source exists" and tried to overturn it with original terms. Stooq's terms and robots file could not be read and its data now reportedly needs a key; Nasdaq Data Link WIKI is described as public domain but ends 27 March 2018, needs an account, and does not document exits; Alpaca, FINRA, IEX HIST and open-data archives failed on account, scope or dates. The claim was not overturned, but the reviewer correctly narrowed it: no source was found among those read. The reviewer did overturn one sub-claim: the Federal Reserve H.15 three-month bill rate is public domain and usable as the cash benchmark without a FRED key.

# 8. What would reverse the decision

1. **Execution.** Dated evidence that the named broker accepted a $15.63 fractional or dollar-amount order at the regular open, with round-trip costs well under 1%, before 29 March 2019. Without it, any changed execution rule is a separate proposal.
2. **Forecast test.** One lawfully held daily price file from 27 March 2012 with exits, splits and dividends, under terms allowing agent or owner-run processing. The resume command is in the appendix.
3. **Coverage.** A retrievable 2002 to 2007 NAICS concordance would add May 2008 to May 2010 windows; the Census SIC to NAICS file would complete the industry mapping.

**One precise request.** If you want the forecast diagnostic run, provide or license a daily US price file with delisted coverage (for example, a personal vendor plan with written confirmation that delisted tickers back to 2012 are covered and that private agent processing is allowed), and confirm whether the agent may process it or you will run the owner-side script.

# 9. Thesis boundary

Industry wage dispersion measures how workers are paid, not which households can afford to wait. Even a passing result would have shown only that employer-side wage conditions help judge the persistence of company news. Household liquidity and causality remain unresolved.

# Appendix A. Agents and independence

| Role | Model actually used | Work |
|---|---|---|
| Director | Opus 5.5 | Briefs, SEC runs, capacity, batch, synthesis, verdict |
| Wage archivist | Sonnet 5.5 | 23 BLS files, grid, continuity, checks |
| Event researcher | Opus 5.5 | EDGAR pipeline, calendar, examples, capacity algorithm |
| Data rights auditor | Sonnet 5.5 | 20-row rights ledger, broker assumptions |
| Quant developer | Opus 5.5 | Split, guard, joins, ridge B and C, ledgers, inference, spec |
| Statistical referee | Fable 5.2 | Independence, reliability, power, trial accounting |
| Independent reviewer | Fable 5.2 | Rights overturn attempt; independent rebuild of the wage cells |

The six specialists ran as separate workers: the first three in parallel, then the last three in parallel. Effort settings were requested as high but are not observable inside the workers, and two reported a lower setting. Each worker's output was checked against its files; the director reran capacity and the event batch.

# Appendix B. Reproduce

```
# wage grid (archivist)            cd wage && sh scripts/download.sh && python3 -I scripts/extract.py ... (see wage/RESULT.md)
# independent wage rebuild         cd review && python3 -I scripts/compute_g.py && python3 -I scripts/usable_window.py
# SEC indexes and data sets        cd events && SEC_UA="<approved name> <approved email>" python3 -I scripts/run_pipeline.py --start 1994Q1 --end 2018Q4 --stage index
#                                  SEC_UA=... python3 -I scripts/run_pipeline.py --start 2011Q1 --end 2018Q4 --stage fsds
# 8-K batch (resumable from cache)  SEC_UA=... SAMPLE=3000 OUTF=work/headers_sample.csv python3 -I director/run_headers_earliest.py
# full 8-K expansion               SEC_UA=... python3 -I director/run_headers_earliest.py   (about 90,000 requests)
# batch events, capacity           python3 -I director/sample_events.py; python3 -I director/capacity_actual.py; python3 -I director/capacity_thinned.py
# tests                            cd events && python3 -I -m pytest tests; cd dev && python3 -I -m pytest tests
# referee                          sh ref/scripts/run_all.sh
# resume with a cleared price file  add a loader behind dev/src/wgtdev/guard.py (dated sidecar required; anything from 2019-03-29 is refused),
#                                  then run dev/src/wgtdev/pipeline.py on the real event manifest; no real-outcome runner exists yet by design
```
