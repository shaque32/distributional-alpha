# REPORT: Accounting analyst (study "Who gains, and whose sales slow down?")

Rerun everything: `bash /home/user/wgs/acct/code/run_all.sh` (needs SEC_UA in the environment; caches in raw/edgar/xbrl/ make a rerun network-free).
Tests: `cd /home/user/wgs/acct && python3 -m pytest code_reused/tests tests -q` (12 reused + 18 new, all pass).

## Produced
* panel.csv (18,988 rows, 807 issuers; 121 rows from XBRL repair), origins.csv (14,451 rows with T in 2012-04-01..2018-03-31; input side only), labels.csv
  (outcome side, separate file; Y is written but no statistic of Y was computed or viewed), repaired_filings.csv (2,960 missing candidate accessions with status),
  fiscal_calendars.csv, CALENDAR_LOG.md, GAP_REPORT.md, COUNTS.md, TIMELINES.md, REUSE_AUDIT.md, SOURCES.md, code/, code_reused/, tests/, data/.

## Key counts (details in COUNTS.md, GAP_REPORT.md)
* EDGAR index vs FSDS: 276,840 original 10-Q/10-K, 66,680 absent from FSDS. 2016 gap 2016-08-29..2016-09-27: 649 index filings, 643 absent (FSDS holds 6);
  candidates: 84 in window, 82 absent, 82 repaired, 0 unresolved.
* Candidate repair: 2,960 missing accessions, 121 repaired from original XBRL (82 in the 2016 gap, 31 in 2011Q4, 8 other), 2,839 unresolved (no XBRL instance on the filing page):
  2,621 filed before 2011-07-01, 218 since (162 issuers).
* Origins: 14,451 rows -> 8,861 eligible origins (618 issuers) after the precedence-ordered filters. Label status on eligible origins: scored 8,154, noncomparable 354,
  missing 183, exited 150, late 20.

## Findings that change the reused panel (REUSE_AUDIT.md)
* FSDS `period` and `ddate` are rounded to month-end, so 52/53-week calendars and 14-week quarters are invisible in FSDS. True period ends were read from 9,019 EDGAR filing pages
  (all 10-Ks and every filing of issuers with non-month-end year ends); 219 issuers flagged 52/53-week, 258 quarters of 96-100 days.
* FSDS `filed` is later than the EDGAR index date for 227 filings (never earlier); the panel uses the index date, FSDS date kept in `filed_fsds`.
* Reused extraction logic reproduces the earlier output exactly except 26 Q4 rows whose Q3 10-Q was repaired. Spot check 40 of 40 filings match EDGAR instances.

## Open issues
* O (OperatingIncomeLoss) is unavailable for 1,321 origin rows (largest single filter after the window); 134 eligible origins compare different revenue tags in g0.
* Conservative exclusions when a quarter length cannot be computed (previous quarter missing): length_unknown rows 326 (q) and 394 (g1) as first reasons.
* Unresolved holes remain for 162 issuers since 2011-07-01 (list in GAP_REPORT.md); reasons were not investigated.
* Issuers whose 10-Ks all end on month-ends are assumed to have month-end quarters (period from FSDS, exact only under that assumption).
* 53 rows kept the FSDS period because the EDGAR page header period differed by more than 16 days.
* `exited` means no later periodic filing of any kind (including amendments) in the EDGAR index through 2018-12-31; acquisition/failure/deregistration are not distinguished.
* Index filing date is treated as public time; acceptance timestamps were not used for inputs.
