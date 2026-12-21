# Appendix: reproducible record

## Rerun

```
cd top_income_nowcast/code && bash nowcast/run_all.sh     # tests, build, forecasts (hashed)
python3 -m nowcast.score                                   # scorer (after freeze)
python3 -I ../memos/referee_recon.py                       # independent referee rebuild
python3 make_report.py                                     # this report
```

Forecast hashes (SHA-256, frozen before scoring): primary `628295ea56036f71080e61b8d2c913b107f652c851da336b6e4feb461606044c`, S1 `0a1993b77347c97c3e6a2f29f33d4a9319fa702c4d13a394208312b01769310c`, S2 `7bc68f6b0cc519f8257693844cb06db23fbad3f27bee6a0984907b74bfe0316c`. Input/code manifest: `freeze/MANIFEST.sha256`. Freeze record copied outside the study folder before scoring (`FROZEN_AT.txt`). Tests: `out/pytest_output.txt`.

## Two complete timelines

**2013.**
- MTS June 2012: Withheld 70,886, Other 43,320 ($ million, gross); released 2012-07-12 (verified_exact_day).
- MTS September 2012: Withheld 70,012, Other 49,664 ($ million, gross); released 2012-10-12 (verified_public_by).
- MTS June 2013: Withheld 72,874, Other 50,481 ($ million, gross); released 2013-07-11 (verified_exact_day).
- MTS September 2013: Withheld 85,481, Other 58,362 ($ million, gross); released 2013-10-30 (verified_exact_day).
- L: 2012 gap from TabFig2012prel (public 2013-09-03) = 3.127 pp. G = 11.68, X = 4.07.
- Origin 2013-12-31: training rows 2006, 2007, 2008, 2009, 2010, 2011, 2012 (n = 7). Forecasts carry 3.127, median 3.054, B 3.579, C 3.576.
- First release 2015-01-25 in TabFig2013prel (Table A3 minus Table A1, P99-100): actual 2.539 pp, 390 days after the origin. Latest pre-seal vintage TabFig2017prel: 2.581 pp (revision 0.042).

**2014.**
- MTS June 2013: Withheld 72,874, Other 50,481 ($ million, gross); released 2013-07-11 (verified_exact_day).
- MTS September 2013: Withheld 85,481, Other 58,362 ($ million, gross); released 2013-10-30 (verified_exact_day).
- MTS June 2014: Withheld 89,738, Other 59,516 ($ million, gross); released 2014-07-11 (verified_exact_day).
- MTS September 2014: Withheld 94,971, Other 69,297 ($ million, gross); released 2014-10-15 (verified_public_by).
- L: 2012 gap from TabFig2012prel (public 2013-09-03) = 3.127 pp. G = 15.39, X = 1.45.
- Origin 2014-12-31: training rows 2006, 2007, 2008, 2009, 2010, 2011, 2012 (n = 7). Forecasts carry 3.127, median 3.054, B 3.783, C 3.654.
- First release 2015-06-25 in TabFig2014prel (Table A3 minus Table A1, P99-100): actual 3.394 pp, 176 days after the origin. Latest pre-seal vintage TabFig2017prel: 3.718 pp (revision 0.324).

## Release chronology (Saez vintages)

| Vintage | Known public | Note date | Tier A | Years | Both series |
|---|---|---|---|---|---|
| PS_NBER8467_2001-09 | 2001-09-30 | - | no | 1913-1998 | yes |
| PS_QJE_2003-02 | 2003-02-28 | - | no | 1913-1998 | yes |
| PS_OUP04_2004-11 | 2004-11-30 | - | no | 1913-2002 | yes |
| TabFig2004prel | 2006-07-16 | - | no | 1913-2004 | yes |
| TabFig2004 | 2006-09-12 | - | no | 1913-2004 | yes |
| TabFig2005prel | 2007-04-27 | - | no | 1913-2005 | yes |
| TabFig2005 | 2007-09-12 | - | no | 1913-2005 | yes |
| TabFig2006prel | 2008-06-17 | 2008-03-15 | no | 1913-2006 | yes |
| TabFig2006 | 2008-07-04 | - | no | 1913-2006 | yes |
| TabFig2007 | 2009-08-03 | 2009-08-05 | yes | 1913-2007 | yes |
| TabFig2008 | 2010-07-17 | 2010-07-17 | yes | 1913-2008 | yes |
| TabFig2010 | 2012-03-03 | 2012-03-02 | yes | 1913-2010 | yes |
| TabFig2011prel | 2013-01-31 | 2013-01-23 | yes | 1913-2011 | yes |
| TabFig2012prel | 2013-09-03 | 2013-09-03 | yes | 1913-2012 | yes |
| TabFig2013prel | 2015-01-25 | 2015-01-25 | yes | 1913-2013 | yes |
| TabFig2014prel | 2015-07-04 | 2015-06-25 | yes | 1913-2014 | yes |
| TabFig2015prel | 2016-10-26 | 2016-06-30 | no | 1913-2015 | yes |
| TabFig2016 | 2018-01-19 | - | no | 1913-2016 | yes |
| TabFig2017prel | 2018-06-28 | - | no | 1913-2017 | yes |

Sealed or withheld, never opened: TabFig2017.xls and saez-UStopincomes-2017.pdf (hosted 2019-03-02), TabFig2018prel.xls, TabFig2018.xls, saez-UStopincomes-2018.pdf and later.

## Coverage and exclusions

| Year | L year | n train | First release | Tier | Primary | Reason (primary) |
|---|---|---|---|---|---|---|
| 1985 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | G missing (MTS); X missing (MTS); L missing; n_train 0 < 5; not tier A |
| 1986 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 1987 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 1988 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 1989 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 1990 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 1991 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 1992 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 1993 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 1994 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 1995 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 1996 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 1997 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 1998 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 1999 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 2000 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 2001 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 2002 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 2003 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A (earlier-release evidence) |
| 2004 | - | 0 | TabFig2004prel 2006-07-16 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 2005 | - | 0 | TabFig2005prel 2007-04-27 | unverified | False | L missing; n_train 0 < 5; not tier A |
| 2006 | 2004.0 | 0 | TabFig2006prel 2008-06-17 | unverified | False | n_train 0 < 5; not tier A |
| 2007 | 2005.0 | 0 | TabFig2007 2009-08-05 | unverified | False | n_train 0 < 5; not tier A (earlier-release evidence) |
| 2008 | 2006.0 | 1 | TabFig2008 2010-07-17 | A | False | n_train 1 < 5 |
| 2009 | 2007.0 | 2 | TabFig2010 2012-03-02 | A | False | n_train 2 < 5 |
| 2010 | 2008.0 | 3 | TabFig2010 2012-03-02 | A | False | n_train 3 < 5 |
| 2011 | 2008.0 | 3 | TabFig2011prel 2013-01-23 | A | False | n_train 3 < 5 |
| 2012 | 2010.0 | 5 | TabFig2012prel 2013-09-03 | A | True | - |
| 2013 | 2012.0 | 7 | TabFig2013prel 2015-01-25 | A | True | - |
| 2014 | 2012.0 | 7 | TabFig2014prel 2015-06-25 | A | True | - |
| 2015 | 2014.0 | 9 | TabFig2015prel 2016-10-26 | unverified | False | not tier A |
| 2016 | 2015.0 | 10 | TabFig2016 2018-01-19 | unverified | False | not tier A |
| 2017 | 2015.0 | 10 | TabFig2017prel 2018-06-28 | unverified | False | not tier A |
| 2018 | 2017.0 | 12 |   | none | False | no first-release vintage; not tier A |

## Forecast rows, secondary sets

S1:

| Year | Forecast date | Release | Days gained | n | Carry | Median | B | C | Actual | |e| carry | |e| median | |e| B | |e| C | X sign |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2012 | 2012-12-31 | 2013-09-03 | 246 | 5 | 2.353 | 3.054 | 2.200 | 4.578 | 3.127 | 0.774 | 0.073 | 0.927 | 1.451 | + |
| 2013 | 2013-12-31 | 2015-01-25 | 390 | 7 | 3.127 | 3.054 | 3.579 | 3.576 | 2.539 | 0.588 | 0.515 | 1.040 | 1.037 | + |
| 2014 | 2014-12-31 | 2015-06-25 | 176 | 7 | 3.127 | 3.054 | 3.783 | 3.654 | 3.394 | 0.267 | 0.340 | 0.389 | 0.260 | + |
| 2015 | 2015-12-31 | 2016-10-26 | 300 | 9 | 3.394 | 3.054 | 2.973 | 3.413 | 3.638 | 0.244 | 0.584 | 0.665 | 0.225 | + |
| 2016 | 2016-12-31 | 2018-01-19 | 384 | 10 | 3.638 | 3.249 | 2.839 | 2.977 | 2.923 | 0.715 | 0.326 | 0.084 | 0.054 | + |
| 2017 | 2017-12-31 | 2018-06-28 | 179 | 10 | 3.638 | 3.249 | 3.479 | 2.964 | 3.406 | 0.232 | 0.157 | 0.073 | 0.442 | + |

S2:

| Year | Forecast date | Release | Days gained | n | Carry | Median | B | C | Actual | |e| carry | |e| median | |e| B | |e| C | X sign |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2008 | 2008-12-31 | 2010-07-17 | 563 | 6 | 4.843 | 3.261 | 2.744 | 3.142 | 3.278 | 1.565 | 0.017 | 0.534 | 0.136 | + |
| 2009 | 2009-12-31 | 2012-03-02 | 792 | 7 | 5.216 | 3.674 | 2.672 | 0.701 | 1.440 | 3.776 | 2.234 | 1.232 | 0.739 | + |
| 2010 | 2010-12-31 | 2012-03-02 | 427 | 8 | 3.278 | 3.476 | 4.218 | 3.832 | 2.353 | 0.925 | 1.123 | 1.865 | 1.479 | + |
| 2011 | 2011-12-31 | 2013-01-23 | 389 | 8 | 3.278 | 3.476 | 3.750 | 4.331 | 2.389 | 0.889 | 1.087 | 1.361 | 1.942 | + |
| 2012 | 2012-12-31 | 2013-09-03 | 246 | 10 | 2.353 | 2.951 | 3.646 | 3.443 | 3.127 | 0.774 | 0.175 | 0.519 | 0.316 | + |
| 2013 | 2013-12-31 | 2015-01-25 | 390 | 12 | 3.127 | 2.951 | 3.478 | 3.725 | 2.539 | 0.588 | 0.413 | 0.939 | 1.186 | + |
| 2014 | 2014-12-31 | 2015-06-25 | 176 | 12 | 3.127 | 2.951 | 3.561 | 3.781 | 3.394 | 0.267 | 0.442 | 0.167 | 0.387 | + |

## Revisions (primary)

| Year | First vintage | First | Latest vintage | Latest | Revision |
|---|---|---|---|---|---|
| 2012 | TabFig2012prel | 3.127 | TabFig2017prel | 3.953 | 0.826 |
| 2013 | TabFig2013prel | 2.539 | TabFig2017prel | 2.581 | 0.042 |
| 2014 | TabFig2014prel | 3.394 | TabFig2017prel | 3.718 | 0.324 |

## Source and rights logs

- `logs/SOURCE_AND_RIGHTS_INCOME.md`: Saez-hosted files have no stated terms; robots.txt allows all; NBER WP 8467 and QJE copyright notices logged; no explicit grant for AI processing or storage. Raw workbooks are kept out of version control.
- `logs/SOURCE_AND_RIGHTS_TREASURY.md`: MTS is a US Government work (17 U.S.C. 105); no restrictions found. Every URL attempt is in `logs/url_attempts.tsv`.
- Exposures: incidental live-ticker boilerplate on news pages used for release dates, and post-seal titles in search results. Neither was used.

## Agents and independence

| Role | Model | Work product |
|---|---|---|
| Director | Claude Opus 5.5 | PROTOCOL.md, data/vintage_dates.csv, verdict, report |
| Income data researcher | Claude Sonnet (general-purpose agent, high effort) | release_chronology.csv, sealed vintages, INCOME_TRACE.md |
| Treasury researcher | Claude Sonnet (general-purpose agent, high effort) | mts_receipts.csv, MTS_TRACE.md |
| Skeptical economist | Claude Opus (general-purpose agent, high effort) | memos/economist.md |
| Forecast engineer | Claude Sonnet (general-purpose agent, high effort) | code/nowcast, tests, forecasts, hashes |
| Statistical referee | Claude Opus (general-purpose agent, high effort; two separate passes) | memos/referee_prescoring.md, referee_postscoring.md, referee_recon.py |

Custom agent types were not used; all agents were general-purpose with model overrides.

Independence limits:

- All agents share one model family.
- The director wrote the tiering file after the sealed file existed but did not open it. The referee could not rule this out from timestamps.
- The referee's rebuild matched every field (0 mismatches at 1e-9).

## Deviations

- The scorer is run as a module (`python3 -m nowcast.score`). The code is unchanged.
- The "Unmeasured" verdict is not coded; it did not apply.
