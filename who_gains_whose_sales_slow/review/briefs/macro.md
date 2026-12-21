ROLE: Macro researcher (requested model Opus, high effort). Folder: /home/user/wgs/macro (raw downloads in
/home/user/wgs/raw/bls_pc).

Task: reconstruct, release by release, what BLS Productivity and Costs (P&C) published about the
NONFINANCIAL CORPORATE sector, so that D can be dated as published.

1. Enumerate every P&C news release dated 2010-01-01 to 2018-12-31 (preliminary and revised; about 8 per year).
   Archive copies exist as https://www.bls.gov/news.release/archives/prod2_MMDDYYYY.htm and .pdf (e.g.
   prod2_03032016.htm, verified to work). Find the list from BLS release archive/schedule pages (e.g.
   https://www.bls.gov/bls/news-release/prod2.htm, https://www.bls.gov/schedule/...), not by guessing only; if
   you must probe dates, record every probe. Save each release (htm, and pdf if htm fails).
2. Parse in every release the table "Nonfinancial corporate sector: Productivity, hourly compensation, unit
   labor costs, unit profits, and prices, seasonally adjusted" (historically Table 6). Check heading, sector and
   units in each release; log any release where the number, heading or columns differ. Extract the section
   "Percent change from corresponding quarter of previous year": every quarterly row (not ANNUAL rows) with
   columns output per employee hour, output, employee hours, hourly compensation, real hourly compensation, unit
   labor costs, unit nonlabor costs, total unit cost, unit profits, implicit price deflator, and the r flags.
   Output macro/release_rows.csv: release_date, release_url, table_number, reference_quarter (YYYYQn), column
   values (percent as published), revised flags, row_text (raw line), sha256 of the release file.
3. Output macro/vintage_D.csv: one row per release: release_date, latest reference quarter (top row of the YoY
   section), p, w (decimals), D = 100*(ln(1+p) - ln(1+w)), and controls as 100*ln(1+x/100) for output per hour,
   employee hours, real hourly compensation, implicit price deflator; plus raw percents, revision flag of that
   row, whether this reference quarter was published before (first print vs revision), URL and row text.
   Also labor share growth = (1+ulc)/(1+deflator) - 1 (interpretation only).
   Verify the known example: March 3, 2016 release, 2015 Q3 YoY row: unit profits -7.1, ULC 1.8, D = about -9.15.
4. Find a second worked example with positive D, and trace one revision that changed a previously reported value
   for the same reference quarter (show both releases, both values).
5. Descriptive tables (no modeling): for each release used, classify positive-D episodes: rising productivity
   (output per hour YoY > 0 and real hourly compensation YoY >= 0), falling compensation (real hourly comp < 0),
   profit rebound (unit profits YoY > 0 after a release whose top row had unit profits < 0). Count how often D
   rose (vs previous release's D) while labor share growth also rose.
6. Rights log: BLS terms for automated retrieval, reuse, AI processing, storage (bls.gov linking/copyright info
   pages). Write macro/SOURCES_AND_RIGHTS.md and macro/RELEASE_CHRONOLOGY.md (date, reference quarter, D, notes).
Code in macro/code/; make it rerunnable from saved files (python3 -I macro/code/parse.py ...).
Report counts: releases found, parsed, distinct reference quarters, revisions observed.
