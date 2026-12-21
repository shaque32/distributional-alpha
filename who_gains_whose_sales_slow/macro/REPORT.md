# Macro report: release-dated D from BLS Productivity and Costs (nonfinancial corporate sector)

## Reproduce (from /home/user/wgs; only the first two steps use the network)
    python3 -I macro/code/list_releases.py     # release list from saved archive index
    bash macro/code/fetch.sh                   # downloads; skips files already saved
    python3 -I macro/code/parse.py             # -> release_rows.csv, table_check_log.csv
    python3 -I macro/code/vintage.py           # -> vintage_D.csv, revisions.csv, episodes.csv, descriptive_summary.csv, counts.csv, RELEASE_CHRONOLOGY.md
    python3 -I macro/code/verify_examples.py   # asserts the March 3 2016 example

## Files
* release_list.csv: the 72 releases from the BLS archive index.
* fetch_log.csv: URL, status, bytes, UTC time and sha256 for each download.
* release_rows.csv: 738 quarterly rows from the year-over-year section, with values as published and r/c flags.
* table_check_log.csv: checks on each release (heading, column header variant, units section, footer date).
* vintage_D.csv: one row per release. Gives the latest reference quarter, p, w, D, the four log controls, labor
  share growth, raw percents, flags, first print or revision, the previous value, `values_public_from` and `usable`.
* revisions.csv: 1,514 changed values between consecutive releases (reference quarter, column, old and new).
* episodes.csv, descriptive_summary.csv: step 5 tables. counts.csv: the counts below.
* RELEASE_CHRONOLOGY.md, SOURCES_AND_RIGHTS.md.

## Counts (counts.csv)
* Releases found: 72 (8 a year). Saved: 72 htm. Table found and parsed: 71. Usable: 71.
* Distinct reference quarters: 47 in any row (2007Q1 to 2018Q3) and 37 as the latest row (2009Q3 to 2018Q3).
* Latest rows: 37 first prints and 34 repeats of an earlier-printed quarter. In 27 of those 34 repeats, p or w
  changed.
* Value changes: 1,514 across all columns (162 in unit profits, 156 in ULC). Every changed value carries an r or
  c flag.

## Examples (verify_examples.py)
* Known example: release of 2016-03-03, 2015Q3 row: unit profits -7.1 and ULC 1.8, giving D = -9.148646.
  Verified.
* Positive D: release of 2017-09-07, 2017Q2 first print: unit profits 3.8 and ULC -0.8, giving D = +4.533. Real
  hourly compensation was -0.8, so this counts as "falling compensation". It is also a "profit rebound": the
  2017-08-09 release had 2017Q1 unit profits at -7.8.
* Revision: for 2015Q3, the release of 2015-12-02 printed unit profits -5.3 and ULC 1.5 (D = -6.934). The release
  of 2016-02-04 printed -7.1 r and 1.8 r (D = -9.149). The 2016-03-03 release repeated -7.1 and 1.8.

## Step 5 (descriptive_summary.csv)
| releases | positive D | rising productivity | falling compensation | profit rebound | D rose and labor-share growth also rose |
|---|---|---|---|---|---|
| all 71 usable | 47 | 15 | 32 | 3 | 7 of 70 |
| 48 releases serving T from 2012-04-01 to 2018-03-31 | 26 | 8 | 18 | 2 | 4 of 48 |

## Problems and open issues (for the director)
1. **2013-08-16 has no nonfinancial corporate data.** BLS printed "Data Not Available" because BEA corrected
   source data. By §1, T from 2013-08-16 to 2013-09-04 is not input-eligible.
2. **2012-12-05: the archive holds only the reissue of 2012-12-17**, in both htm and pdf. The YoY rows are
   flagged "c". The as-published values are not recoverable, so T from 2012-12-05 to 2012-12-16 is not eligible.
   The corrected values apply from 2012-12-17 (`values_public_from`).
3. **2017-02-02: the archive copy is the reissue of 2017-02-08.** BLS says only the 2015 annual averages
   changed, so I used the quarterly rows as of 2017-02-02. The strict alternative is to treat them as public from
   2017-02-08. This needs a director decision.
4. The layout changes over time:
   * Feb to Jun 2010 tables list rows oldest first, with the flag printed before the value. In those releases
     "latest" means the maximum quarter, not the top row.
   * Columns were relabelled in 2016-05 ("Labor productivity", "Hours worked"). The order is unchanged and was
     checked by hand. All tables are numbered 6.
5. The latest NFC quarter lags the headline quarter in preliminary releases and in March releases (for example,
   March releases show Q3 of the previous year). Revised releases from June, September and December show the
   current quarter.
6. The 2013-09-05 release folds in a comprehensive NIPA revision and a rebase to 2009=100. The 2013-06-05
   corrections concern business-sector hours only.
