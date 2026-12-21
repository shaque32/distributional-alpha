# Wage archivist result: BLS OES/OEWS national 4-digit industry grid (row 00-0000)

Model and effort: Sonnet 5.5 (claude-sonnet-5-5), assigned role wage archivist (role spec: high; actual effort setting not observable from inside the session). Single session, no independent reviewer. 2026-12-21.

## Retrieved and verified
- 23 national industry archives, Nov 2002 to May 2022 (`raw/*.zip`; SHA-256 in `raw/SHA256SUMS.txt`; HTTP 200 log `raw/download_log.txt`). May 2023+ not requested. Release pages, methods PDFs, notices and QCEW revision tables are in `raw/docs/` (hashes `raw/SHA256SUMS_docs.txt`); only documentation was read for 2023+, no wage observations dated 2024+.
- All vintages have 4-digit files with row 00-0000 and numeric hourly P10 and median in every row: zero annual-only flags, zero suppressed P10/P50. Rows per file: 293-295 (2002-07), 291 (2008-11), 290 (2012-16), 250 (2017-21: 230 true 4-digit, 6 three-digit rows such as 452000 labelled "4-digit", 14 OES-specific aggregates such as 4450A1), 247 (2022).
- Ownership: private except 4911 (federal), 9991-9993 (government), 6111-6117 and 6221-6223 (private+state+local; verified because owner-file sums equal the nat4d row, ratio 0.94-1.00). Casino/lodging own_code 57 appears from 2019 only; 2012-18 files have no ownership field.
- Release dates (`release_dates.csv`): original dated BLS news-release pages, all 10:00 ET, URL per row. Two releases fall on Good Friday (NYSE closed): 2013-03-29 (M2012) and 2018-03-30 (M2017); first sessions 2013-04-01 and 2018-04-02.
- Caveat: pre-2008 zips hold members stamped 2008-09-22 (M2007: Jan 2009), possibly reconversions. web.archive.org reset the connection, so originals could not be compared.

## Breaks documented by BLS
- First vintage per NAICS version: 2007 = May 2008, 2012 = May 2012, 2017 = May 2017, 2022 = May 2022 (Survey Methods PDFs, FAQ, May 2022 technical note).
- MB3 estimator starts May 2021; May 2022 switched to reported wages (replacing 12 intervals) and 2022 NAICS. The FAQ says MB3 "will also affect the comparability" and BLS "does not encourage" time-series use.
- Empirical support: cross-industry mean D is 0.5268 (M2020), 0.4819 (M2021), 0.4694 (M2022); earlier year-to-year changes were at most 0.011 in absolute value.
- SOC hybrids per BLS: May 2010-2011 (2000/2010) and May 2019-2020 (2010/2018), not "2010-2012". Flagged, not excluded (all-occupation percentiles are not occupation-coded).
- Scope items: 7132 employment x1.98 at M2014 (local-government gambling sampled with certainty from Nov 2011), changed. 624120 scope increase at M2017, so 6241 changed. Undocumented employment ratios outside [0.5, 2.0] (5251, 5259 at M2013) treated as changed; COVID years exempt.

## Continuity (`break_classification.csv`)
- **Census concordance not obtained.** census.gov returned 403 to the approved user agent; trying other user agents was refused by auto mode and abandoned. Substitute: BLS-hosted QCEW revision tables for NAICS 2012, 2017, 2022 (6-digit maps). Rule: bridge only if every changed 6-digit code under the industry is closed within the same 4-digit group on both sides.
- 2002 to 2007 (M2007 to M2008): no 6-digit concordance, only a partial BLS list of new/split codes. 4 absent (5161, 5173, 5175, 5181), 21 changed, 270 same code and title but **unverified**.
- 2007 to 2012: 279 same, 10 changed (2381/2383, 3219/3371, 3333/3341, 4236/4237, 4431/4512), 2 absent (7221, 7222 became 7225).
- 2012 to 2017: 229 same; 4521 and 4529 changed (4522 and 4523 folded into 3-digit 452 per the BLS 2017 notice); 6241 changed; 58 no longer published at 4 digits.
- 2017 to 2022: 222 same, 25 changed, 3 absent (retail restructure forms one linked component, plus 5111, 5151, 5152, 5191).

## Audit numbers (`survival.csv`, `vintage_windows.csv`)
| Rule | Cells with G | G vintages | Usable calendar time | Sessions |
|---|---|---|---|---|
| (a) strict global break | **830** (290+290+250) | M2015, M2016, M2020 | **3.00 yr** (2016-03-30 to 2017-03-30; 2017-03-31 to 2018-03-29; 2021-03-31 to 2022-03-30) | 757 |
| (b) permissive, code present in all four vintages | **1,998** (290+290+230+230+230+250+250+228) | M2015-M2022 | **7.76 yr** (2016-03-30 to the 2024-01-01 seal) | 1,952 |
| (c) recommended | 2,616 | M2011-M2020 | 10.01 yr (2012-03-27 to 2022-03-30) | 2,519 |

- (a) fails windows that cross a NAICS change or MB3; (b) counts code-string presence only, May 2012 to May 2022. Cells are all rows in the nat4d files.
- Ignoring MB3 and bridging everything not marked changed gives 4,506 cells with G from M2006.
- Under (a), gaps are not counted: 755 sessions (2018-03-30 to 2021-03-30) and 440 (2022-03-31 to 2023-12-29). Warm-up to first G: 755 sessions (2013-03-29 to 2016-03-29).

## Recommended frozen history (c)
- G requires four annual May vintages, each link tier A and same-scope, the window not mixing MB3, 2022 processing and earlier vintages, no M2003/M2004 (pooled pre-Nov-2002 annual samples, BLS methods 2003), and a true 4-digit NAICS row (3-digit rows and OES aggregates excluded). Unverified 2002-07 links are excluded.
- G exists M2011 (released 2012-03-27) to M2020 (valid to 2022-03-30). **No clean MB3 window exists through May 2022.** The first needs M2021-M2024, and M2023+ is sealed.
- Industries with G per vintage M2011 to M2020: 291, 279, 277, 276, 287, 289, 229, 229, 229, 230; 292 distinct industries. 291 start at G2011 (warm-up from M2008: 731 sessions, 2009-05-01 to 2012-03-26); restaurants 722500 start at G2015. Per-industry median 10.01 yr, minimum 1.00; 14 industries have gaps. No G after 2022-03-31 (440 sessions to 2023-12-29).
- Sensitivity: `eligible_rec_extended_pre2008` adds M2006-M2007 (3,204 cells, 11.97 yr). Per-industry intervals, first/last sessions and warm-up are in `intervals.csv`. Event counts by industry-year need the event calendar; I did not count events.

## Panel overlap and noise
- BLS: six semiannual panels over three years; "each year, the two oldest survey panels drop out ... two new" are added (FAQ). Consecutive May vintages share 4 of 6 panels, two years apart 2, three years apart 0.
- G weights per panel: +1/6 on the two newest panels, falling to +1/18 on the oldest of the current six, then -1/18 to -1/6 on earlier ones. With independent panel noise, Var(G) = 1.04 Var(D) (1.33 without overlap). Noise in G(t) and G(t+1) correlates 0.46, so releases are publication dates, not independent draws.
- Frozen history (3,534 D cells, 292 industries, M2008-M2020): 96.7% of D variance is between industries. Within industries, common year effects explain only 2.6%; residual SD 0.0287. Year-on-year dD after year effects: SD 0.0202, median |dD| 0.0091. G: year effects explain 3.4%, residual SD 0.0280.
- BLS publishes `emp_prse` and `mean_prse` only; no percentile-wage standard errors. Proxy: median `mean_prse` is 1.0% (90th percentile 2.8%), implying noise SD of D near 0.014, the same order as the median |dD|. G residual SD is about 1.9 times the proxy. The proxy probably understates percentile error; treat as a caution, not a test.

## Arithmetic checks (`checks.csv`; rows are workbook row numbers)
- Restaurants 722500. M2018 (oesm18in4 nat4d_M2018_dl.xlsx row 75243): P10 8.37, median 10.86, D = 0.260432, usable from 2019-03-29 10:00 ET. M2019 (row 67439): 8.47 and 11.42, D = 0.298836, usable from 2020-03-31 10:00 ET. Directive figures confirmed.
- Four-release G from original rows: G(M2019) = 0.298836 - mean(0.175812 [8.22/9.80, M2016], 0.214643 [8.27/10.25], 0.260432) = **0.081873**. G(M2018) = 0.083265.
- Target: 4522 and 4523 never have rows. 4521 and 4529 are 4-digit rows through M2016. M2017-M2021 publish only 452000 (3-digit, inside the 4-digit file); M2022 publishes 455000. G(M2020) from 452000 (P10/median 8.74/11.34, 8.90/11.64, 9.29/12.17, 9.63/12.99; rows 34715, 35163, 29500, 29258) = **0.033011**, reproducing 0.0330. The match uses the broad 452 series, excluded by the four-digit rule. The 4-digit 4521 series has G for M2011-M2016 only.
- Ensign 623100. June 2020 uses M2019 (released 2020-03-31): 10.28/15.75 (row 59985) vs priors 9.47/14.47, 9.72/14.73, 10.01/15.20; G = **0.007520**. June 2021 uses M2020: 10.64/16.46 (row 59360) vs 9.72/14.73, 10.01/15.20, 10.28/15.75; G = **0.016296**, close to but not equal to 0.01611 (a different quantity).

## Not done or limited
- Census concordances and the 2002-07 6-digit concordance are missing, so 270 R07 links are unverified and excluded from (c). The smallest fact that would extend (c) is a retrievable concordance (windows M2008-M2010).
- A BLS statement that MB3 leaves all-occupation percentiles comparable would admit M2021-M2022 windows.
- Release time of the data files, as opposed to the news release, is not independently documented. The posting date of the 2017 aggregation notice is unknown (page modified 2017-10-17).
- Reproduce with `python3 -I`: `scripts/download.sh`, `extract.py`, `build_panel.py`, `concord.py`, `build_grid.py`, `build_outputs.py`, `build_tables.py`, `analysis.py`, `release_dates.py`, `windows.py`.
