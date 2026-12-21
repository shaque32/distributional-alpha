# Gap report: EDGAR full-index vs FSDS, and repair from original XBRL

Method (code/gap.py, code/repair.py, code/assemble_repairs.py): every original `10-Q` and `10-K` row of the EDGAR full-index form.idx files 2010Q1..2018Q4 (36 files, hashes in data/index_sources.csv) is compared by accession number with the union of all FSDS sub.txt rows 2010q1..2018q4 (any form). Amendments (10-Q/A, 10-K/A) and transition forms are not counted. A filing is 'missing' if its accession is in no FSDS archive. Quarter = calendar quarter of the index filing date.

All issuers: 276,840 original 10-Q/10-K in the index, 66,680 absent from FSDS (24.1%). FSDS originals not in the index: 2. FSDS originals whose `filed` differs from the index date: 227 of 204,454 (see REUSE_AUDIT.md).

Observations: the share missing falls from 83-95% in 2010-2011Q2 to 3-19% after 2011Q3, consistent with the XBRL phase-in (FSDS contains only filings with XBRL financial data). Quarters with a higher share missing than their neighbours: 2012Q3 (19.0%), 2016Q3 (13.0%, the gap below) and each first quarter from 2015 (11-13%). For non-candidate issuers the cause of missing filings was not investigated; for the candidate issuers every missing filing was looked up (below).

Low-coverage spans (business days with at least 5 index originals of which under 25% are in FSDS; at least 3 such days within 2 business days of each other; data/gap_spans.csv): 2010-01-04..2010-07-26 (140 days, 1010 of 18268 in FSDS); 2010-08-09..2010-09-01 (18 days, 256 of 4455 in FSDS); 2010-09-07..2010-10-20 (29 days, 106 of 1377 in FSDS); 2010-11-09..2010-11-22 (9 days, 211 of 4208 in FSDS); 2010-11-26..2010-12-06 (5 days, 34 of 177 in FSDS); 2010-12-09..2011-01-04 (17 days, 61 of 772 in FSDS); 2011-01-10..2011-02-01 (15 days, 61 of 658 in FSDS); 2011-02-07..2011-02-15 (5 days, 159 of 1085 in FSDS); 2011-03-02..2011-04-19 (35 days, 198 of 5178 in FSDS); 2011-05-10..2011-06-02 (15 days, 336 of 4471 in FSDS); 2011-06-09..2011-07-20 (27 days, 108 of 1131 in FSDS); 2011-09-26..2011-09-28 (3 days, 28 of 175 in FSDS); 2016-08-29..2016-09-27 (21 days, 6 of 647 in FSDS). Before 2011-07-21 these are the XBRL phase-in; after it the only spans are 2011-09-26..2011-09-28 (3 days) and 2016-08-29..2016-09-27.

## Per archive quarter (all issuers; then the 807 candidate issuers)

| quarter | index orig 10-Q/10-K | missing from FSDS | share missing | candidate index | candidate missing | repaired from XBRL | unresolved |
|---|---|---|---|---|---|---|---|
| 2010q1 | 8,378 | 7,867 | 0.939 | 582 | 491 | 0 | 491 |
| 2010q2 | 9,708 | 9,188 | 0.946 | 664 | 568 | 0 | 568 |
| 2010q3 | 8,720 | 7,411 | 0.850 | 622 | 404 | 1 | 403 |
| 2010q4 | 8,909 | 7,399 | 0.831 | 638 | 391 | 0 | 391 |
| 2011q1 | 8,168 | 6,664 | 0.816 | 598 | 354 | 0 | 354 |
| 2011q2 | 9,350 | 7,665 | 0.820 | 687 | 414 | 0 | 414 |
| 2011q3 | 8,534 | 2,635 | 0.309 | 658 | 74 | 0 | 74 |
| 2011q4 | 8,464 | 1,442 | 0.170 | 675 | 52 | 31 | 21 |
| 2012q1 | 7,738 | 868 | 0.112 | 615 | 15 | 1 | 14 |
| 2012q2 | 8,827 | 567 | 0.064 | 708 | 6 | 1 | 5 |
| 2012q3 | 8,011 | 1,525 | 0.190 | 649 | 36 | 0 | 36 |
| 2012q4 | 8,003 | 661 | 0.083 | 665 | 11 | 0 | 11 |
| 2013q1 | 7,002 | 772 | 0.110 | 563 | 7 | 0 | 7 |
| 2013q2 | 8,864 | 866 | 0.098 | 719 | 11 | 4 | 7 |
| 2013q3 | 7,795 | 437 | 0.056 | 643 | 3 | 1 | 2 |
| 2013q4 | 7,694 | 450 | 0.059 | 663 | 8 | 0 | 8 |
| 2014q1 | 7,501 | 880 | 0.117 | 593 | 10 | 0 | 10 |
| 2014q2 | 8,236 | 561 | 0.068 | 693 | 3 | 0 | 3 |
| 2014q3 | 7,587 | 357 | 0.047 | 629 | 3 | 0 | 3 |
| 2014q4 | 7,636 | 404 | 0.053 | 641 | 4 | 0 | 4 |
| 2015q1 | 7,498 | 941 | 0.126 | 578 | 4 | 0 | 4 |
| 2015q2 | 7,991 | 427 | 0.053 | 662 | 2 | 0 | 2 |
| 2015q3 | 7,398 | 344 | 0.046 | 629 | 1 | 0 | 1 |
| 2015q4 | 7,264 | 317 | 0.044 | 622 | 1 | 0 | 1 |
| 2016q1 | 7,114 | 896 | 0.126 | 575 | 1 | 0 | 1 |
| 2016q2 | 7,416 | 406 | 0.055 | 619 | 0 | 0 | 0 |
| 2016q3 | 6,870 | 895 | 0.130 | 607 | 82 | 82 | 0 |
| 2016q4 | 6,798 | 295 | 0.043 | 588 | 0 | 0 | 0 |
| 2017q1 | 6,819 | 886 | 0.130 | 545 | 2 | 0 | 2 |
| 2017q2 | 7,129 | 354 | 0.050 | 583 | 0 | 0 | 0 |
| 2017q3 | 6,549 | 248 | 0.038 | 556 | 0 | 0 | 0 |
| 2017q4 | 6,561 | 250 | 0.038 | 555 | 0 | 0 | 0 |
| 2018q1 | 6,267 | 819 | 0.131 | 490 | 1 | 0 | 1 |
| 2018q2 | 7,286 | 499 | 0.069 | 569 | 0 | 0 | 0 |
| 2018q3 | 6,389 | 265 | 0.042 | 518 | 0 | 0 | 0 |
| 2018q4 | 6,366 | 219 | 0.034 | 517 | 1 | 0 | 1 |
| total | 276,840 | 66,680 | 0.241 | 22,118 | 2,960 | 121 | 2,839 |

## The 2016 gap (2016-08-29 .. 2016-09-27)

* Index original 10-Q/10-K filed 2016-08-29..2016-09-27: 649; absent from FSDS: 643 (99.1%). FSDS holds only 6 original 10-Q/10-K filed in that window (all in the 2016q3 archive).
* Candidate issuers (807 ciks): 84 index filings in the window, 82 absent from FSDS, 82 repaired from original XBRL, 0 unresolved.
* Boundaries: 2016-08-26 and 2016-09-28 have normal coverage (see daily table); every business day in 2016-08-29..2016-09-27 has 0-1 filings in FSDS.

| filed | index orig | in FSDS | missing | candidate index | candidate missing |
|---|---|---|---|---|---|
| 2016-08-24 | 20 | 19 | 1 | 2 | 0 |
| 2016-08-25 | 39 | 38 | 1 | 10 | 0 |
| 2016-08-26 | 29 | 26 | 3 | 9 | 0 |
| 2016-08-29 | 47 | 0 | 47 | 4 | 4 |
| 2016-08-30 | 26 | 1 | 25 | 2 | 2 |
| 2016-08-31 | 30 | 1 | 29 | 6 | 5 |
| 2016-09-01 | 34 | 0 | 34 | 10 | 10 |
| 2016-09-02 | 34 | 0 | 34 | 10 | 10 |
| 2016-09-06 | 23 | 0 | 23 | 6 | 6 |
| 2016-09-07 | 40 | 0 | 40 | 8 | 8 |
| 2016-09-08 | 58 | 1 | 57 | 18 | 18 |
| 2016-09-09 | 54 | 0 | 54 | 5 | 5 |
| 2016-09-12 | 19 | 1 | 18 | 2 | 2 |
| 2016-09-13 | 50 | 0 | 50 | 2 | 2 |
| 2016-09-14 | 58 | 1 | 57 | 2 | 2 |
| 2016-09-15 | 21 | 0 | 21 | 0 | 0 |
| 2016-09-16 | 12 | 0 | 12 | 1 | 1 |
| 2016-09-19 | 36 | 0 | 36 | 2 | 2 |
| 2016-09-20 | 14 | 0 | 14 | 2 | 2 |
| 2016-09-21 | 10 | 0 | 10 | 0 | 0 |
| 2016-09-22 | 12 | 0 | 12 | 0 | 0 |
| 2016-09-23 | 26 | 0 | 26 | 1 | 1 |
| 2016-09-26 | 20 | 1 | 19 | 2 | 1 |
| 2016-09-27 | 25 | 0 | 25 | 1 | 1 |
| 2016-09-28 | 59 | 55 | 4 | 2 | 0 |
| 2016-09-29 | 20 | 20 | 0 | 0 | 0 |
| 2016-09-30 | 22 | 18 | 4 | 3 | 0 |
| 2016-10-03 | 17 | 13 | 4 | 0 | 0 |

## Repair of candidate-issuer filings

* Missing candidate original 10-Q/10-K accessions (index but not FSDS; 2010Q1..2018Q4): 2960. Each was looked up in its EDGAR filing index page (https://www.sec.gov/Archives/edgar/data/<cik>/<accession>/<accession>-index.htm) and, where the page lists an XBRL instance (EX-101.INS), the original instance was downloaded (raw/edgar/xbrl/<accession>/) and parsed with the same tags and rules (code/xbrl_lib.py): OperatingIncomeLoss and the six revenue tags in priority order, USD, consolidated context only (no segment/scenario, entity = filer), durations of 1, 3 or 4 quarters ending on the period of report, identical duplicate values kept, conflicting duplicates -> conflict.
* Repaired (instance parsed): **121**. Unresolved: **2839** ({'no_xbrl_instance': 2839}).
* Unresolved filed before 2011-07-01 (the filing page lists no XBRL instance document in any of them): 2621 filings, 580 issuers.
* Unresolved filed 2011-07-01 or later: 218 filings, 162 issuers (the filing page lists no XBRL instance document; the reason was not investigated). These are unresolved holes, logged in repaired_filings.csv (status no_xbrl_instance).
* Repaired filings by form: {'10-Q': 107, '10-K': 14}; by quarter: {'2010q3': 1, '2011q4': 31, '2012q1': 1, '2012q2': 1, '2013q2': 4, '2013q3': 1, '2016q3': 82}.
* Candidate issuers with at least one repaired filing: 110; with at least one unresolved filing 2011-07-01 or later: 162.
* Effect on the panel: panel rows from repairs = 121 of 18,988. Origins using a repaired filing as origin or input: 514; eligible origins among them: 300; labels whose q+2 filing is a repaired filing: 84 (scored: 76).
* Effect of unresolved holes: origin rows (T in 2012-04-01..2018-03-31) with a missing link next to an unresolved hole filed in the expected interval: 1235; labels with status missing because of an unresolved hole inside the label window: 32.
* The comparison also revealed filings that FSDS contains but with a different `filed` date (see REUSE_AUDIT.md), and that FSDS `period` is rounded to month-end.

## Unresolved holes since 2011-07-01 (candidate issuers)

| cik | name | form | filed | accession | status |
|---|---|---|---|---|---|
| 3570 | CHENIERE ENERGY INC | 10-K | 2012-02-24 | 0000003570-12-000016 | no_xbrl_instance |
| 4457 | AMERCO /NV/ | 10-K | 2013-06-05 | 0000004457-13-000016 | no_xbrl_instance |
| 12040 | FLANIGANS ENTERPRISES INC | 10-Q | 2011-08-16 | 0000914317-11-001131 | no_xbrl_instance |
| 15847 | BUTLER NATIONAL CORP | 10-K | 2011-07-28 | 0000015847-11-000027 | no_xbrl_instance |
| 16099 | LUBYS INC | 10-K | 2011-11-14 | 0001193125-11-309873 | no_xbrl_instance |
| 16099 | LUBYS INC | 10-Q | 2011-12-27 | 0001193125-11-352755 | no_xbrl_instance |
| 16099 | LUBYS INC | 10-K | 2013-11-12 | 0001437749-13-014511 | no_xbrl_instance |
| 17485 | LIBERATOR MEDICAL HOLDINGS, INC. | 10-Q | 2011-08-15 | 0001144204-11-047275 | no_xbrl_instance |
| 17485 | LIBERATOR MEDICAL HOLDINGS, INC. | 10-Q | 2012-08-14 | 0001144204-12-045594 | no_xbrl_instance |
| 18255 | CATO CORP | 10-K | 2012-03-27 | 0000018255-12-000005 | no_xbrl_instance |
| 18498 | GENESCO INC | 10-Q | 2011-09-08 | 0000950123-11-083483 | no_xbrl_instance |
| 18498 | GENESCO INC | 10-K | 2012-03-28 | 0001193125-12-137534 | no_xbrl_instance |
| 18498 | GENESCO INC | 10-K | 2014-04-02 | 0000018498-14-000012 | no_xbrl_instance |
| 20520 | FRONTIER COMMUNICATIONS CORP | 10-Q | 2012-05-09 | 0000020520-12-000036 | no_xbrl_instance |
| 39047 | FRISCHS RESTAURANTS INC | 10-K | 2011-07-29 | 0001193125-11-202678 | no_xbrl_instance |
| 39648 | G&K SERVICES INC | 10-K | 2011-08-26 | 0001193125-11-233431 | no_xbrl_instance |
| 50493 | INGLES MARKETS INC | 10-Q | 2011-08-09 | 0001193125-11-216715 | no_xbrl_instance |
| 62234 | MARCUS CORP | 10-K | 2011-08-09 | 0001144204-11-044975 | no_xbrl_instance |
| 62234 | MARCUS CORP | 10-Q | 2012-10-09 | 0001144204-12-055212 | no_xbrl_instance |
| 65312 | EnviroStar, Inc. | 10-K | 2011-09-27 | 0000910680-11-000376 | no_xbrl_instance |
| 68145 | MORGANS FOODS INC | 10-Q | 2011-07-06 | 0001193125-11-182907 | no_xbrl_instance |
| 68270 | RUBY TUESDAY INC | 10-K | 2011-08-01 | 0000068270-11-000026 | no_xbrl_instance |
| 68270 | RUBY TUESDAY INC | 10-Q | 2011-10-06 | 0000068270-11-000041 | no_xbrl_instance |
| 72741 | NORTHEAST UTILITIES | 10-Q | 2012-08-07 | 0000072741-12-000062 | no_xbrl_instance |
| 75679 | GCI INC | 10-K | 2012-03-09 | 0000808461-12-000013 | no_xbrl_instance |
| 93859 | BIGLARI HOLDINGS INC. | 10-Q | 2011-08-12 | 0000921895-11-001604 | no_xbrl_instance |
| 96793 | SUNLINK HEALTH SYSTEMS INC | 10-K | 2011-09-27 | 0001193125-11-256513 | no_xbrl_instance |
| 103595 | VILLAGE SUPER MARKET INC | 10-K | 2011-10-12 | 0001096906-11-002364 | no_xbrl_instance |
| 103595 | VILLAGE SUPER MARKET INC | 10-K | 2012-10-09 | 0001096906-12-002512 | no_xbrl_instance |
| 109156 | ZALE CORP | 10-K | 2011-09-20 | 0001047469-11-008140 | no_xbrl_instance |
| 216539 | MEDIA GENERAL INC | 10-Q | 2012-08-03 | 0001437749-12-007656 | no_xbrl_instance |
| 277058 | NEVADA GOLD & CASINOS INC | 10-K | 2011-07-14 | 0001144204-11-040437 | no_xbrl_instance |
| 277058 | NEVADA GOLD & CASINOS INC | 10-Q | 2012-09-12 | 0001144204-12-050764 | no_xbrl_instance |
| 277595 | ENERGEN CORP | 10-Q | 2011-08-01 | 0001445305-11-002277 | no_xbrl_instance |
| 312065 | FLORIDA GAMING CORP | 10-K | 2012-03-30 | 0001144204-12-018969 | no_xbrl_instance |
| 312065 | FLORIDA GAMING CORP | 10-Q | 2012-08-14 | 0001144204-12-045591 | no_xbrl_instance |
| 350698 | AUTONATION, INC. | 10-Q | 2011-07-27 | 0001193125-11-199069 | no_xbrl_instance |
| 354963 | SHENANDOAH TELECOMMUNICATIONS CO/VA/ | 10-Q | 2011-08-08 | 0001140361-11-040240 | no_xbrl_instance |
| 704415 | HEALTHWAYS, INC | 10-Q | 2013-11-05 | 0000704415-13-000037 | no_xbrl_instance |
| 716634 | READING INTERNATIONAL INC | 10-Q | 2011-08-05 | 0000716634-11-000017 | no_xbrl_instance |
| 716634 | READING INTERNATIONAL INC | 10-Q | 2012-08-09 | 0000716634-12-000016 | no_xbrl_instance |
| 717954 | UNIFIRST CORP | 10-K | 2011-10-26 | 0001284084-11-000040 | no_xbrl_instance |
| 722723 | HANGER, INC. | 10-K | 2013-03-18 | 0001047469-13-002994 | no_xbrl_instance |
| 724571 | FREDS INC | 10-Q | 2018-12-13 | 0001615774-18-014401 | no_xbrl_instance |
| 724742 | SYMS CORP | 10-Q | 2011-07-07 | 0001144204-11-039601 | no_xbrl_instance |
| 724742 | SYMS CORP | 10-Q | 2011-10-06 | 0001144204-11-056824 | no_xbrl_instance |
| 724742 | Trinity Place Holdings Inc. | 10-Q | 2012-10-09 | 0001144204-12-055239 | no_xbrl_instance |
| 726513 | TRIBUNE MEDIA CO | 10-K | 2015-03-06 | 0000726513-15-000011 | no_xbrl_instance |
| 729156 | PEOPLES EDUCATIONAL HOLDINGS | 10-K | 2011-08-15 | 0001144204-11-047092 | no_xbrl_instance |
| 732412 | MULTIBAND CORP | 10-Q | 2011-08-15 | 0001144204-11-047487 | no_xbrl_instance |
| 771950 | DIAL GLOBAL, INC. /DE/ | 10-Q | 2012-08-14 | 0000771950-12-000023 | no_xbrl_instance |
| 789570 | MGM Resorts International | 10-Q | 2011-08-09 | 0001193125-11-214750 | no_xbrl_instance |
| 796764 | PREMIER EXHIBITIONS, INC. | 10-Q | 2011-07-13 | 0000950123-11-065361 | no_xbrl_instance |
| 799288 | LANDS END INC | 10-K | 2014-03-25 | 0001193125-14-114621 | no_xbrl_instance |
| 808461 | GENERAL COMMUNICATION INC | 10-K | 2012-03-09 | 0000808461-12-000012 | no_xbrl_instance |
| 825324 | GOOD TIMES RESTAURANTS INC | 10-K | 2014-12-29 | 0000825324-14-000040 | no_xbrl_instance |
| 826326 | ARC Group Worldwide, Inc. | 10-Q | 2013-02-13 | 0001387131-13-000386 | no_xbrl_instance |
| 826773 | UniTek Global Services, Inc. | 10-Q | 2012-08-08 | 0001144204-12-043680 | no_xbrl_instance |
| 878726 | TUESDAY MORNING CORP/DE | 10-K | 2011-08-31 | 0001047469-11-007754 | no_xbrl_instance |
| 880460 | Perfumania Holdings, Inc. | 10-Q | 2012-09-11 | 0000880460-12-000075 | no_xbrl_instance |
| 883943 | CHRISTOPHER & BANKS CORP | 10-Q | 2011-07-07 | 0001104659-11-038212 | no_xbrl_instance |
| 885307 | JEWETT CAMERON TRADING CO LTD | 10-Q | 2011-07-13 | 0001217160-11-000137 | no_xbrl_instance |
| 885307 | JEWETT CAMERON TRADING CO LTD | 10-K | 2011-11-14 | 0001217160-11-000205 | no_xbrl_instance |
| 885307 | JEWETT CAMERON TRADING CO LTD | 10-Q | 2012-01-17 | 0001217160-12-000017 | no_xbrl_instance |
| 885307 | JEWETT CAMERON TRADING CO LTD | 10-K | 2012-11-07 | 0001217160-12-000352 | no_xbrl_instance |
| 885307 | JEWETT CAMERON TRADING CO LTD | 10-Q | 2013-01-14 | 0001217160-13-000010 | no_xbrl_instance |
| 885978 | U S PHYSICAL THERAPY INC /NV | 10-Q | 2012-08-09 | 0001193125-12-346424 | no_xbrl_instance |
| 895930 | AMSURG CORP | 10-Q | 2014-05-01 | 0000895930-14-000017 | no_xbrl_instance |
| 900075 | COPART INC | 10-K | 2011-09-28 | 0001145443-11-000951 | no_xbrl_instance |
| 911147 | CENTURY CASINOS INC /CO/ | 10-K | 2012-03-29 | 0000911147-12-000003 | no_xbrl_instance |
| 912766 | LAUREATE EDUCATION, INC. | 10-K | 2017-03-29 | 0001047469-17-002108 | no_xbrl_instance |
| 928659 | TELETOUCH COMMUNICATIONS INC | 10-K | 2011-08-29 | 0001144204-11-050331 | no_xbrl_instance |
| 931058 | LIN TELEVISION CORP | 10-Q | 2012-08-01 | 0001104659-12-053227 | no_xbrl_instance |
| 935703 | DOLLAR TREE INC | 10-K | 2012-03-15 | 0000935703-12-000007 | no_xbrl_instance |
| 945114 | SYSTEMAX INC | 10-Q | 2011-08-11 | 0000945114-11-000004 | no_xbrl_instance |
| 1005731 | IDT CORP | 10-K | 2011-10-11 | 0001193125-11-268519 | no_xbrl_instance |
| 1005731 | IDT CORP | 10-Q | 2011-12-12 | 0001213900-11-006584 | no_xbrl_instance |
| 1005731 | IDT CORP | 10-K | 2012-10-15 | 0001193125-12-423374 | no_xbrl_instance |
| 1009379 | METROPOLITAN HEALTH NETWORKS INC | 10-Q | 2011-08-02 | 0001157523-11-004574 | no_xbrl_instance |
| 1018946 | STEINER LEISURE Ltd | 10-Q | 2011-11-08 | 0001018946-11-000044 | no_xbrl_instance |
| 1024729 | AMSCAN HOLDINGS INC | 10-Q | 2011-08-15 | 0000950123-11-077657 | no_xbrl_instance |
| 1030896 | BLUEFLY INC | 10-Q | 2011-08-12 | 0001133796-11-000277 | no_xbrl_instance |
| 1030896 | BLUEFLY INC | 10-Q | 2012-08-14 | 0001133796-12-000154 | no_xbrl_instance |
| 1039889 | P F CHANGS CHINA BISTRO INC | 10-Q | 2011-07-27 | 0001039889-11-000005 | no_xbrl_instance |
| 1043156 | STAR BUFFET INC | 10-Q | 2013-11-08 | 0001437749-13-014304 | no_xbrl_instance |
| 1043156 | STAR BUFFET INC | 10-Q | 2013-11-08 | 0001437749-13-014305 | no_xbrl_instance |
| 1051488 | Integrated Healthcare Holdings Inc | 10-Q | 2012-08-10 | 0001019687-12-002721 | no_xbrl_instance |
| 1071411 | FUSION TELECOMMUNICATIONS INTERNATIONAL INC | 10-Q | 2011-08-15 | 0001071411-11-000039 | no_xbrl_instance |
| 1071411 | FUSION TELECOMMUNICATIONS INTERNATIONAL INC | 10-Q | 2011-11-15 | 0001071411-11-000061 | no_xbrl_instance |
| 1083446 | Apollo Medical Holdings, Inc. | 10-Q | 2015-08-19 | 0001144204-15-050797 | no_xbrl_instance |
| 1083446 | Apollo Medical Holdings, Inc. | 10-Q | 2015-11-16 | 0001144204-15-066090 | no_xbrl_instance |
| 1084384 | ELEPHANT TALK COMMUNICATIONS INC | 10-Q | 2011-08-15 | 0001144204-11-047483 | no_xbrl_instance |
| 1084384 | ELEPHANT TALK COMMUNICATIONS CORP | 10-Q | 2012-08-02 | 0001144204-12-042412 | no_xbrl_instance |
| 1084384 | ELEPHANT TALK COMMUNICATIONS CORP | 10-Q | 2014-11-17 | 0001144204-14-069321 | no_xbrl_instance |
| 1084384 | ELEPHANT TALK COMMUNICATIONS CORP | 10-K | 2015-04-01 | 0001144204-15-020658 | no_xbrl_instance |
| 1084752 | EON COMMUNICATIONS CORP | 10-K | 2011-10-28 | 0001193125-11-285844 | no_xbrl_instance |
| 1084869 | 1 800 FLOWERS COM INC | 10-K | 2011-09-16 | 0001140361-11-046233 | no_xbrl_instance |
| 1086745 | WPCS INTERNATIONAL INC | 10-K | 2011-07-29 | 0001013762-11-002001 | no_xbrl_instance |
| 1086745 | WPCS INTERNATIONAL INC | 10-Q | 2011-09-14 | 0001013762-11-002499 | no_xbrl_instance |
| 1086745 | WPCS INTERNATIONAL INC | 10-Q | 2012-09-14 | 0001013762-12-001824 | no_xbrl_instance |
| 1086745 | WPCS INTERNATIONAL INC | 10-Q | 2014-12-22 | 0001144204-14-075397 | no_xbrl_instance |
| 1089872 | GAIAM, INC | 10-Q | 2011-08-09 | 0001193125-11-216615 | no_xbrl_instance |
| 1106838 | Chanticleer Holdings, Inc. | 10-Q | 2012-12-21 | 0001144204-12-069228 | no_xbrl_instance |
| 1122063 | BEACON ENTERPRISE SOLUTIONS GROUP INC | 10-Q | 2012-08-14 | 0001144204-12-045765 | no_xbrl_instance |
| 1130888 | Lightyear Network Solutions, Inc. | 10-Q | 2011-08-15 | 0001144204-11-047236 | no_xbrl_instance |
| 1142412 | MISSION BROADCASTING INC | 10-Q | 2012-08-08 | 0001142417-12-000046 | no_xbrl_instance |
| 1142417 | NEXSTAR BROADCASTING GROUP INC | 10-K | 2012-03-15 | 0001142417-12-000010 | no_xbrl_instance |
| 1142417 | NEXSTAR BROADCASTING GROUP INC | 10-Q | 2012-08-08 | 0001142417-12-000044 | no_xbrl_instance |
| 1142417 | NEXSTAR BROADCASTING GROUP INC | 10-Q | 2012-11-08 | 0001142417-12-000075 | no_xbrl_instance |
| 1156388 | BIG 5 SPORTING GOODS CORP | 10-Q | 2012-08-01 | 0001193125-12-329091 | no_xbrl_instance |
| 1157408 | K12 INC | 10-K | 2011-10-07 | 0001193125-11-266919 | no_xbrl_instance |
| 1157408 | K12 INC | 10-Q | 2011-11-14 | 0001193125-11-311540 | no_xbrl_instance |
| 1166291 | PINNACLE AIRLINES CORP | 10-Q | 2011-08-04 | 0001166291-11-000054 | no_xbrl_instance |
| 1166789 | LIN TV CORP. | 10-Q | 2012-08-01 | 0001104659-12-053227 | no_xbrl_instance |
| 1195734 | POTBELLY CORP | 10-Q | 2013-11-13 | 0001193125-13-440232 | no_xbrl_instance |
| 1294250 | Rand Logistics, Inc. | 10-Q | 2012-08-07 | 0001294250-12-000004 | no_xbrl_instance |
| 1294538 | Great Wolf Resorts, Inc. | 10-Q | 2012-08-14 | 0001193125-12-354772 | no_xbrl_instance |
| 1296205 | Zagg INC | 10-Q | 2011-08-15 | 0001013762-11-002217 | no_xbrl_instance |
| 1316644 | AeroGrow International, Inc. | 10-K | 2011-08-15 | 0001185185-11-001341 | no_xbrl_instance |
| 1318742 | NCL CORP Ltd. | 10-K | 2013-02-20 | 0001193125-13-067379 | no_xbrl_instance |
| 1320729 | Universal Bioenergy, Inc. | 10-K | 2011-07-26 | 0001144204-11-041998 | no_xbrl_instance |
| 1320729 | Universal Bioenergy, Inc. | 10-Q | 2011-08-26 | 0001264931-11-000446 | no_xbrl_instance |
| 1320729 | Universal Bioenergy, Inc. | 10-Q | 2011-09-02 | 0001264931-11-000482 | no_xbrl_instance |
| 1320729 | Universal Bioenergy, Inc. | 10-K | 2012-04-16 | 0001264931-12-000235 | no_xbrl_instance |
| 1324482 | COMMERCIAL BARGE LINE CO | 10-Q | 2011-08-15 | 0000950123-11-077468 | no_xbrl_instance |
| 1326380 | GameStop Corp. | 10-Q | 2011-09-08 | 0001193125-11-243526 | no_xbrl_instance |
| 1335982 | Goodman Networks Inc | 10-K | 2014-03-31 | 0001564590-14-001228 | no_xbrl_instance |
| 1335982 | Goodman Networks Inc | 10-Q | 2014-05-15 | 0001564590-14-002261 | no_xbrl_instance |
| 1342287 | General Finance CORP | 10-K | 2011-09-23 | 0000950123-11-086375 | no_xbrl_instance |
| 1346973 | PAWS Pet Company, Inc. | 10-Q | 2011-08-15 | 0001144204-11-046386 | no_xbrl_instance |
| 1346973 | PAWS Pet Company, Inc. | 10-Q | 2013-04-12 | 0001493152-13-000636 | no_xbrl_instance |
| 1346973 | PAWS Pet Company, Inc. | 10-K | 2013-06-28 | 0001493152-13-001272 | no_xbrl_instance |
| 1346973 | PAWS Pet Company, Inc. | 10-Q | 2013-10-29 | 0001493152-13-002096 | no_xbrl_instance |
| 1358651 | Neiman Marcus, Inc. | 10-K | 2011-09-21 | 0001104659-11-052585 | no_xbrl_instance |
| 1362468 | Allegiant Travel CO | 10-Q | 2011-11-04 | 0001437749-11-008067 | no_xbrl_instance |
| 1364954 | CHEGG, INC | 10-K | 2014-03-06 | 0001193125-14-086390 | no_xbrl_instance |
| 1366868 | Globalstar, Inc. | 10-Q | 2011-08-05 | 0001144204-11-044167 | no_xbrl_instance |
| 1366868 | Globalstar, Inc. | 10-Q | 2012-08-09 | 0001144204-12-044140 | no_xbrl_instance |
| 1368365 | HSW International, Inc. | 10-Q | 2011-08-15 | 0001368365-11-000027 | no_xbrl_instance |
| 1368365 | HSW International, Inc. | 10-Q | 2011-11-21 | 0001368365-11-000044 | no_xbrl_instance |
| 1383875 | LRI HOLDINGS, INC. | 10-K | 2011-10-04 | 0001383875-11-000009 | no_xbrl_instance |
| 1383960 | UNIVERSITY GENERAL HEALTH SYSTEM, INC. | 10-Q | 2011-08-15 | 0000950123-11-077686 | no_xbrl_instance |
| 1383960 | UNIVERSITY GENERAL HEALTH SYSTEM, INC. | 10-Q | 2012-08-14 | 0001193125-12-355230 | no_xbrl_instance |
| 1387713 | NEULION, INC. | 10-Q | 2011-08-11 | 0001214659-11-002638 | no_xbrl_instance |
| 1388686 | Premier Power Renewable Energy, Inc. | 10-Q | 2011-08-15 | 0001144204-11-047262 | no_xbrl_instance |
| 1388686 | Premier Power Renewable Energy, Inc. | 10-Q | 2012-08-14 | 0001144204-12-045946 | no_xbrl_instance |
| 1388686 | Premier Power Renewable Energy, Inc. | 10-Q | 2012-11-19 | 0001144204-12-063978 | no_xbrl_instance |
| 1396633 | Castwell Precast Corp | 10-Q | 2011-08-15 | 0001078782-11-002227 | no_xbrl_instance |
| 1399855 | National American University Holdings, Inc. | 10-K | 2011-08-05 | 0000950123-11-073614 | no_xbrl_instance |
| 1401688 | Vitacost.com, Inc. | 10-Q | 2011-08-09 | 0001144204-11-044868 | no_xbrl_instance |
| 1402057 | CDW Corp | 10-Q | 2011-08-15 | 0001193125-11-222961 | no_xbrl_instance |
| 1403085 | Computer Vision Systems Laboratories Corp. | 10-Q | 2011-08-19 | 0001108017-11-000307 | no_xbrl_instance |
| 1403085 | Computer Vision Systems Laboratories Corp. | 10-Q | 2011-11-14 | 0001477932-11-002448 | no_xbrl_instance |
| 1410428 | Vringo Inc | 10-Q | 2011-08-15 | 0001144204-11-047172 | no_xbrl_instance |
| 1411574 | Surgical Care Affiliates, Inc. | 10-Q | 2013-11-15 | 0001193125-13-442668 | no_xbrl_instance |
| 1411579 | AMC ENTERTAINMENT HOLDINGS, INC. | 10-K | 2014-03-04 | 0001047469-14-001769 | no_xbrl_instance |
| 1412270 | Care.com Inc | 10-K | 2014-03-06 | 0001412270-14-000021 | no_xbrl_instance |
| 1415301 | Del Frisco's Restaurant Group, Inc. | 10-Q | 2012-08-21 | 0001193125-12-363677 | no_xbrl_instance |
| 1418372 | Salamander Innisbrook, LLC | 10-Q | 2011-08-15 | 0001144204-11-047119 | no_xbrl_instance |
| 1418372 | Salamander Innisbrook, LLC | 10-Q | 2011-11-23 | 0001144204-11-066879 | no_xbrl_instance |
| 1418372 | Salamander Innisbrook, LLC | 10-Q | 2012-08-20 | 0001144204-12-046898 | no_xbrl_instance |
| 1419852 | MATTRESS FIRM HOLDING CORP. | 10-Q | 2011-12-22 | 0001104659-11-070898 | no_xbrl_instance |
| 1426703 | MATCHES, INC. | 10-Q | 2011-08-15 | 0001002334-11-000324 | no_xbrl_instance |
| 1437106 | Ascent Capital Group, Inc. | 10-K | 2012-02-29 | 0001104659-12-014641 | no_xbrl_instance |
| 1437578 | BRIGHT HORIZONS FAMILY SOLUTIONS INC. | 10-K | 2013-03-26 | 0001193125-13-126728 | no_xbrl_instance |
| 1476719 | Crumbs Bake Shop, Inc. | 10-Q | 2012-08-14 | 0001144204-12-045732 | no_xbrl_instance |
| 1478484 | zulily, inc. | 10-K | 2014-02-28 | 0001445305-14-000741 | no_xbrl_instance |
| 1487447 | United Maritime Group, LLC | 10-Q | 2011-08-11 | 0001193125-11-219008 | no_xbrl_instance |
| 1498021 | ExamWorks Group, Inc. | 10-Q | 2011-08-10 | 0001188112-11-002200 | no_xbrl_instance |
| 1498021 | ExamWorks Group, Inc. | 10-K | 2012-02-29 | 0001437749-12-001895 | no_xbrl_instance |
| 1499200 | Sabine Pass Liquefaction, LLC | 10-K | 2014-02-21 | 0001445305-14-000511 | no_xbrl_instance |
| 1499717 | GOLDEN FORK CORP | 10-K | 2011-08-17 | 0001264931-11-000408 | no_xbrl_instance |
| 1499717 | Staffing 360 Solutions, Inc. | 10-K | 2012-09-13 | 0001144204-12-051238 | no_xbrl_instance |
| 1499717 | Staffing 360 Solutions, Inc. | 10-Q | 2012-10-15 | 0001144204-12-056163 | no_xbrl_instance |
| 1499717 | Staffing 360 Solutions, Inc. | 10-Q | 2013-04-15 | 0001144204-13-021928 | no_xbrl_instance |
| 1502756 | Zayo Group LLC | 10-K | 2011-09-09 | 0000950123-11-083592 | no_xbrl_instance |
| 1503579 | Station Casinos LLC | 10-Q | 2011-08-15 | 0001047469-11-007431 | no_xbrl_instance |
| 1507881 | USMD Holdings, Inc. | 10-Q | 2011-09-08 | 0001193125-11-243439 | no_xbrl_instance |
| 1510326 | Digital Cinema Destinations Corp. | 10-K | 2012-09-24 | 0001193805-12-001599 | no_xbrl_instance |
| 1512077 | Global Eagle Acquisition Corp. | 10-Q | 2011-08-15 | 0001144204-11-047006 | no_xbrl_instance |
| 1513761 | Norwegian Cruise Line Holdings Ltd. | 10-K | 2013-02-20 | 0001193125-13-067341 | no_xbrl_instance |
| 1514682 | Selway Capital Acquisition Corp. | 10-Q | 2011-12-22 | 0001144204-11-071148 | no_xbrl_instance |
| 1514991 | AMC Networks Inc. | 10-Q | 2011-08-11 | 0001193125-11-219647 | no_xbrl_instance |
| 1515382 | ClubCorp Club Operations, Inc. | 10-Q | 2011-07-25 | 0001104659-11-040465 | no_xbrl_instance |
| 1524931 | CHUY'S HOLDINGS, INC. | 10-Q | 2012-08-30 | 0001193125-12-375800 | no_xbrl_instance |
| 1528930 | JTH Holding, Inc. | 10-K | 2012-07-09 | 0001047469-12-007089 | no_xbrl_instance |
| 1528930 | JTH Holding, Inc. | 10-Q | 2012-08-29 | 0001104659-12-060682 | no_xbrl_instance |
| 1531537 | BREF HR, LLC | 10-K | 2013-06-03 | 0001193125-13-244251 | no_xbrl_instance |
| 1533758 | Hughes Satellite Systems Corp | 10-K | 2012-03-30 | 0001104659-12-022872 | no_xbrl_instance |
| 1534814 | Seven Seas Cruises S. DE R.L. | 10-Q | 2012-05-18 | 0001445305-12-001822 | no_xbrl_instance |
| 1534814 | Seven Seas Cruises S. DE R.L. | 10-Q | 2012-08-09 | 0001534814-12-000020 | no_xbrl_instance |
| 1535013 | ACL I Corp | 10-Q | 2012-06-25 | 0001193125-12-282474 | no_xbrl_instance |
| 1535013 | ACL I Corp | 10-Q | 2012-08-14 | 0001193125-12-355203 | no_xbrl_instance |
| 1536035 | Roundy's, Inc. | 10-K | 2012-03-28 | 0001193125-12-137643 | no_xbrl_instance |
| 1537054 | Gogo Inc. | 10-Q | 2013-08-07 | 0001193125-13-324476 | no_xbrl_instance |
| 1547459 | Natural Grocers by Vitamin Cottage, Inc. | 10-K | 2012-12-13 | 0001104659-12-083954 | no_xbrl_instance |
| 1548106 | Kinbasha Gaming International, Inc. | 10-Q | 2012-11-26 | 0001091818-12-000477 | no_xbrl_instance |
| 1548309 | Sears Hometown & Outlet Stores, Inc. | 10-Q | 2012-09-10 | 0001193125-12-386569 | no_xbrl_instance |
| 1548621 | NPC Acquisition Holdings, LLC | 10-Q | 2012-05-11 | 0001193125-12-228752 | no_xbrl_instance |
| 1553588 | SFX Entertainment, INC | 10-Q | 2013-11-22 | 0001104659-13-086635 | no_xbrl_instance |
| 1555492 | Fairway Group Holdings Corp | 10-K | 2013-06-06 | 0001104659-13-047295 | no_xbrl_instance |
| 1559270 | Starz, LLC | 10-K | 2013-02-27 | 0001559270-13-000005 | no_xbrl_instance |
| 1561880 | Priced In Corp. | 10-Q | 2014-02-14 | 0001213900-14-000900 | no_xbrl_instance |
| 1567345 | HEMISPHERE MEDIA GROUP, INC. | 10-Q | 2013-05-15 | 0001104659-13-041978 | no_xbrl_instance |
| 1574815 | STOCK BUILDING SUPPLY HOLDINGS, INC. | 10-Q | 2013-09-06 | 0001574815-13-000005 | no_xbrl_instance |
| 1574815 | BMC STOCK HOLDINGS, INC. | 10-K | 2016-03-15 | 0001574815-16-000120 | no_xbrl_instance |
| 1585583 | Levy Acquisition Corp | 10-K | 2014-03-31 | 0001144204-14-019351 | no_xbrl_instance |
| 1585689 | Hilton Worldwide Holdings Inc. | 10-K | 2014-02-27 | 0001585689-14-000006 | no_xbrl_instance |
| 1599947 | TerraForm Power, Inc. | 10-Q | 2014-09-02 | 0001599947-14-000010 | no_xbrl_instance |
| 1606366 | El Pollo Loco Holdings, Inc. | 10-Q | 2014-09-05 | 0001193125-14-332367 | no_xbrl_instance |
| 1606965 | Stockbridge/SBE Investment Company, LLC | 10-Q | 2014-08-21 | 0001193125-14-317197 | no_xbrl_instance |
| 1610092 | Diplomat Pharmacy, Inc. | 10-Q | 2014-11-10 | 0001104659-14-078990 | no_xbrl_instance |
| 1614436 | Virgin America Inc. | 10-K | 2015-03-03 | 0001193125-15-073939 | no_xbrl_instance |
| 1617406 | Park Hotels & Resorts Inc. | 10-K | 2017-03-02 | 0001564590-17-003210 | no_xbrl_instance |
| 1617977 | Habit Restaurants, Inc. | 10-K | 2015-03-12 | 0001193125-15-087772 | no_xbrl_instance |
| 1617977 | Habit Restaurants, Inc. | 10-Q | 2015-05-01 | 0001193125-15-166340 | no_xbrl_instance |
| 1620533 | Shake Shack Inc. | 10-K | 2015-03-27 | 0001620533-15-000003 | no_xbrl_instance |
| 1669600 | Liberty Expedia Holdings, Inc. | 10-K | 2018-02-14 | 0001558370-18-000709 | no_xbrl_instance |
