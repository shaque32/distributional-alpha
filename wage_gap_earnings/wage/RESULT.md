# Wage researcher RESULT

## 1. SHA-256 vs MANIFEST.json (M2008-M2017)
All 10 files match the manifest (no discrepancies). Full hashes in hashes.txt.
    M2008 22ddc12c33f18973fe104ffe12f61e622884fc43cf09180eaa9be175feee4df7 manifest=MATCH
    M2009 4d0cd3017f2d31724af19710520c7043016a39be2824a701406d1c4dea022b42 manifest=MATCH
    M2010 f3d18d7179bdf45e17087cc822e58aaf1e4bcb36a1047a81c2a5b05136257e4a manifest=MATCH
    M2011 1798b732a238453d58654277dfee2c9f7a00b7a70f0eccabb9231eb69eeaeb3e manifest=MATCH
    M2012 490f319271b0da51ee7e9466360da9930c1737946c6b8ae92a2e827124c30599 manifest=MATCH
    M2013 d85e126e4f3b85ee36c1ad5724684b4e6779d0a6a73dac73a65f55b76f407bb0 manifest=MATCH
    M2014 3c5e7f0d2da3365ed7c8de2faf913eb508c2d574682a05c5f6b9b43f7e966f3b manifest=MATCH
    M2015 d017d5b90d62048cc705239a281a030d4531c851238527c5eb0527a15a56f953 manifest=MATCH
    M2016 e5dd26350a88809239875c22ddbc803ee8d32597a9bdca47df9c134145bee771 manifest=MATCH
    M2017 21ba87e2b86b5eaaf429e8b91ad563c247458b26c53bf547350faea680d3c03e manifest=MATCH

## 2. Independent recompute (M2011-M2017)
D=ln(P50/P10), W=ln(P50), G=D(v)-mean(D(v-1..v-3)) with codes linked via chain_codes (oldest>...>current).
Max tolerance 1e-6: 0 mismatches in D, W, or G across all eligible cells. 
Eligible cells: M2011 291, M2012 279, M2013 277, M2014 276, M2015 287, M2016 289, M2017 229 = 1,928 (matches prior report). Every eligible cell has non-missing G; no ineligible cell carries a G. M2008-M2010 have no G (eligible=0), used only as history.

## 3. Raw BLS verification (722500 Restaurants and Other Eating Places, M2015)
Source: bls.gov/oes/special-requests/oesm{12,13,14,15}in4.zip (curl, HTTP 200 for all four), nat4d files, occ_code 00-0000, h_pct10 and h_median.
| May | P10 | P50 | D=ln(P50/P10) |
|---|---|---|---|
| 2012 | 7.86 | 9.06 | 0.142083 |
| 2013 | 7.90 | 9.10 | 0.141412 |
| 2014 | 7.99 | 9.17 | 0.137747 |
| 2015 | 8.12 | 9.35 | 0.141046 |
G = 0.141046 - mean(0.142083, 0.141412, 0.137747) = 0.000633; file value 0.000633 (match). Raw P10/P50 for 2012-2015 equal the file values exactly. Only one industry was checked against raw data.

## 4. Release timestamps
release_timestamps.csv. All release_time_et = 10:00 in the files; first_usable_et is assumed to be release date 10:00 ET (the files' own stamp), not an observed publication time.

## 5. Dev cells
wage_dev_cells.csv: 1,928 rows, 292 distinct codes. Level column: all 1,928 are true 4-digit codes (end in "00", not "000"); no 3-digit aggregates or 5/6-digit codes in the eligible set.

## Coverage by vintage / NAICS version
M2011 291 (NAICS2007); M2012 279, M2013 277, M2014 276, M2015 287, M2016 289 (NAICS2012); M2017 229 (NAICS2017, fewest cells, chain across the 2012 to 2017 revision).

## Problems
None found. Notes: sealed vintages M2018+ and grid.csv were not touched. xlrd was pip-installed to read the .xls files.
