<!-- template: code_auditor v1 -->
# Audit wave4_live_ingestion: code and leakage audit of audit/diff_wave4_live.patch

- Role: code and leakage auditor (templates/code_auditor.md v1). Date: 2026-12-16.
- Diff: audit/diff_wave4_live.patch (2575 lines, read in full).
- Test output: audit/test_wave4_live.log.
- Run directories: none (no experiment has run).
- Context read: the src and tests files the diff touches, experiments/C1/config.yaml, governance/holdout.lock,
  data/MANIFEST.csv (131 rows), the seven ingest reports under data/store/reports/.

## Verdict: FAIL

One finding must be fixed before the first counted run of C1 (finding 1). Nothing else blocks.

No holdout observation was found in any store-bound path or in the data lines of any stored raw file, and no
look-ahead was found. The failure is about the first-print gate, which on the live data passes only through the
documented-revision exemption, and the run-time gate accepts that exemption from a flag in a JSON report.

| # | Finding | Before first counted run? |
|---|---------|---------------------------|
| 1 | Run-time gate takes the documented-revision exemption from a report flag, unverified | Must fix (C1) |
| 2 | At ingestion the exemption is scoped by config dates only; no size bound, loose page match | No (harden) |
| 3 | Revised decile values of the window enter at ingest time; not recorded as a limitation | Record before counting; no code fix required |
| 4 | Gate ignores first-print coverage; fetch-stage fields missing from the stored report | No (live coverage is complete) |
| 5 | Every wkyeng reference quarter is inferred from the release date | No (verified on live data from 2000) |
| 6 | Stored index pages hold release-list entries dated in the holdout | Needs a ruling |
| 7 | One test assertion loosened | No |
| 8 | Test log has no summary line; two skipped tests are not identified | Confirm before counting (evidence, not code) |
| 9 | Test coverage gaps after the fixture change | No |
| 10 | Any rebuild rewrites the hashed ingest report | No |
| 11 | R11 and the decision texts could not be traced | No |
| 12 | Observation outside the diff: decile history starts in 2000 | Director to check against the card |

## Answers to the four questions in the brief

1. Can a change let holdout lines reach data/raw or the store? Not for observations. Every flat file and the H.15
   package are cut before storage and fail closed; every archived release page is a release dated before the holdout;
   store writes still drop and then refuse holdout rows. Release-list entries dated in the holdout are stored inside
   the index pages (finding 6); they are filtered before use.
2. Do archived first prints get available_at no earlier than their release date? Yes. available_at is the release
   date at 10:00 ET, taken from the file name of the same archive link the page was fetched from
   (src/ingestion/bls_cps_earnings.py:311-315, :228-234), and build_vintages never changes explicit availability
   (src/ingestion/common.py:655). The revised value follows at the ingest time (common.py:674-680).
3. Can the documented-revision rule be satisfied by anything other than the verified stored quote? Yes, in two ways.
   At run time a flag in the report is enough (finding 1). At ingestion the quote is verified, but the window dates
   and the page key are free settings and any mismatch inside the window is exempt whatever its size (finding 2).
4. Was any test assertion weakened? One (finding 7). The other removed assertions were replaced by equal or
   stronger ones (table below).

## Findings

### 1. Run-time gate takes the documented-revision exemption from a report flag (must fix before C1 is counted)

- src/ingestion/bls_cps_earnings.py:73-77. first_print_gate counts the `documented_revision` flags in `mismatched`
  and checks only that the count equals `documented_revisions`. It does not check the period against a configured
  window, the `documented_by` page, the MANIFEST, or the quote.
- src/run.py:756-762. The C1 precondition is that gate plus report_store_match. The store hash binds the store
  rows, not the first_print_check block.
- tests/test_first_print_documented.py:9-12 and :24-25. A report whose mismatches carry only `period` and
  `documented_revision: true` passes the gate. The test confirms the behaviour.
- bls_cps_earnings.py:316-321. The report records `documented_revision` and `documented_by` only, not the window,
  release key or quote that were applied. A report written under one sources.yaml window therefore keeps passing
  after that window is edited or removed, as long as the store rows are unchanged. That needs no bad intent.
- Why it matters now: the live gate passes only through this exemption.
  data/store/reports/BLS_CPS_WEEKLY_EARNINGS_DECILES/ingest_report.json:14-23 and :219-220 record 190 compared,
  171 matched, 19 documented, mismatch_share 0.1. Without the exemption that is parse_suspect
  (bls_cps_earnings.py:57; tests/test_first_print_documented.py:16).
- This is the same class as the earlier R6 point ("a status string alone cannot pass").
- Existing mitigation: a reproduction rebuilds the flags from the quote and would show a status difference, but
  only after the trial is counted.
- Fix asked for: verify at run time. For each mismatch flagged documented, require a sources.yaml window that
  contains its period, and re-check that the window's quote (whitespace-normalised) is in the MANIFEST-listed page
  named by `documented_by`, sha256 verified. Write the window (from, through, release key, quote hash, page sha256)
  into the report. Add a test in which a flag without a verifiable page fails the gate.
- Optional: cross-check the counts against the hashed store rows. The live report is consistent on this:
  rules.archived_first_print 190 equals compared, rules.observed_revision 19 equals the mismatches
  (ingest_report.json:247-252).

### 2. At ingestion the exemption is scoped by config dates only (harden; not blocking)

- bls_cps_earnings.py:268-278. The quote proves that a sentence exists in a stored page. The extent of the window
  (`from`, `through`) is a setting in src/ingestion/sources.yaml:120-124 that nothing checks against the quote or
  against the date of the documenting release.
- bls_cps_earnings.py:272. `key in rf.path` is a substring test over every stored file of the source. An empty or
  short release_key would match any file, including the index page and le.series. The current key
  (wkyeng_04172003) matches one page.
- bls_cps_earnings.py:316-321 and :57. Every mismatch whose period is in the window is exempt, whatever its size
  or series, and there is no cap on the exempt share. A parse error inside a window would be exempt.
- Live evidence, from the report only (ingest_report.json:24-215): the 19 exempt mismatches differ by 1 to 3
  dollars, in both directions; 5 of the 24 comparisons in the window match; there is no mismatch outside the
  window. That fits a reweighting revision and does not fit a wrong-row parse. I did not open the pages.
- Timing: the exemption was added after the first live ingestion returned exactly the parse_suspect bound
  (19 of 190). No target value existed and this is a data-quality gate, but the order of events should be recorded
  with decision 16.
- Suggested: require the page's logical name to be archive_<code>_<MMDDYYYY> with a release date after `through`;
  count an in-window mismatch as undocumented above a stated size; add an end-to-end test (a synthetic mismatch
  inside a window, with and without the quote in the stored page).
- Decision 12 asks for each mismatch to be listed for hand review. The gate checks the listing, not that a review
  happened (bls_cps_earnings.py:83). A recorded review of the 19 before C1 is counted would close this.

### 3. Revised decile values of the window enter at ingest time (record before counting)

- common.py:674-680 and ingest_report.json:246-252 (observed_revision 19). For 2000Q1 to 2002Q4 the store holds the
  first print from its release date and the current value from 2026-12-16.
- No look-ahead: for every decision date before the holdout, as_of returns the older vintage.
- Cost: the revised values were published on 2003-04-17, so from then on a real-time reader had them. W_raw for the
  four quarters of 2003 compares new-basis levels with old-basis year-earlier levels (src/features/labor.py:31-37).
  The live first-decile history starts 2000-01-01 (ingest_report.json:222-225), so these quarters sit at the very
  start of the W sample and of its standardizing history.
- Not listed by limitations() (src/run.py:1137-1151) and not among the config interpretations
  (experiments/C1/config.yaml:97-153).
- Suggested: record it as an interpretation or limitation before C1 is counted; changing the reading afterwards is
  a new trial. Do not backdate the current values to 2003-04-17: LABSTAT values may include later revisions, so
  that would risk look-ahead.

### 4. Gate ignores first-print coverage (not blocking; live coverage is complete)

- bls_cps_earnings.py:229-232 (PDF-only releases skipped), :235-236 (fetch errors), :290-293 (unparsed pages
  dropped). The gate (:62-85) needs only min_compared, which is 10 (sources.yaml:136).
- With status revisions_found_first_prints_archived, a quarter without a parsed first print keeps its current
  value at first-release availability (common.py:645-648). Inside a documented window that would be a value known
  to be revised.
- The stored report has no `first_print_pages` or fetch-error block: those are written only in fetch_extra
  (:237-239) and the report was produced by a rebuild. The hashed input cannot show skipped or failed pages.
- Live check: data/MANIFEST.csv:32-126 holds one archived copy for each of the 95 quarterly releases from
  2000-04-19 to 2023-10-18. The report has pages_stored 95, pages_parsed 95, pages_unparsed empty, compared 190.
  Every quarter from 2000Q1 to 2023Q3 has a first print for both series.
- Suggested: compute in extra_versions the calendar releases without a parsed first print, write the list into the
  report, and have the gate refuse any inside a documented window.

### 5. Every wkyeng reference quarter is inferred from the release date (not blocking)

- src/ingestion/release_calendar.py:116-120 and :83-95; ingest_report.json:226-233 (n_period_from_text 0,
  n_period_inferred 123). The live list items carry no year.
- Risk in principle: a release issued after the end of the following quarter would be assigned to the next
  quarter and, as the earliest date for it (release_calendar.py:128), would date that quarter too early.
- Live check: every stored release from 2000 is dated in the quarter after its inferred period, including the
  delayed one of 2013-11-01 (MANIFEST.csv:86), and the first-print comparison confirms the values. The 16 median
  rows of 1996 to 1999 dated by the calendar are not verified; W does not use them.
- Suggested: check the quarter word in the item text against the inferred quarter and fail closed on a
  disagreement; write the calendar table into the report so it can be audited.
- Same request for the CE calendar, which is new here: the BLS_CE_QUINTILE_SHARES ingest_report.json shows a
  largest lag of 647 days (:6-8) and 32 periods read from text (:29-36). I could not check the 29 kept pairs
  without the table.

### 6. Stored index pages hold release-list entries dated in the holdout (needs a ruling)

- src/ingestion/bls_labstat.py:324-330 stores the archive index unmodified (release_calendar.py:16-17).
  sources.yaml:185 is new: for CE the page is the archive home page, which lists every release code.
- Pages: MANIFEST.csv:16, :22, :30, :127, :129. The reports show entries released in the holdout were parsed and
  then filtered: wkyeng 123 parsed, 111 kept; cpi 393 and 359; empsit 394 and 359; cesan 32 and 29.
- The filter runs before any use and fails closed (bls_labstat.py:430, bls_cps_earnings.py:190-193).
- By the fixture layouts these lines are titles and link dates, not observations, and holdout.lock speaks of
  series observations. I did not open the raw pages, so I cannot confirm they hold no values.
- Related: the archived release pages are stored unmodified with no content scan (bls_cps_earnings.py:234). All 95
  are releases dated before the holdout.
- Suggested: a ruling on whether release-list metadata counts as "dated in the holdout"; then either a test that
  scans stored pages for holdout-year period labels, or a cut of index items dated on or after the holdout before
  storage.

### 7. One test assertion loosened (not blocking)

- tests/test_pipeline_experiment.py:120-121. `lim == {CES, UR}` became an equality on the non-GSW names plus
  `any(s.startswith("GSW_"))`. It no longer pins which curve series are listed or their kind.
- Suggested: assert the exact set (the two BLS series plus every GSW series of the store).

### 8. Test log is incomplete (confirm before counting)

- audit/test_wave4_live.log:2-4 shows 186 outcomes: 184 passes, 2 skips, no failure or error. There is no summary
  line and no skip reason.
- The diff adds no skip marker, so the skips come from untouched test code. I could not identify them.
- src/run.py:1286-1289 runs the leakage and known-answer tests before counting and accepts a skip as success.
- Asked for: the same run with `-rs`, attached, showing that neither skip is in tests/test_leakage.py or
  tests/test_known_answer.py.

### 9. Test coverage gaps after the fixture change (not blocking)

- No end-to-end test takes a mismatch through extra_versions into a documented window. The documented path is
  tested by unit only (tests/test_first_print_documented.py).
- The resume test now runs in API mode (tests/test_pipeline_ingestion.py:140-163). A failed fetch of one of
  several flat files followed by a resume is not tested.
- The synthetic CE midyear release moved to code cesmy, so release_skip_regex is no longer exercised at ingest
  level; the unit test remains (tests/test_pipeline_ingestion.py:246-250).
- tests/test_pipeline_preconditions.py:88 and :125 call R.preflight(cfg, REPO). With this diff that reads the live
  store and the live report (src/run.py:154-158), read-only and without targets. Test outcomes now depend on the
  state of live data.

### 10. Any rebuild rewrites the hashed ingest report (not blocking)

- bls_labstat.py:560-566 with common.py:478-483: rebuild(store_file) writes ingest_report.json to the one canonical
  path, with `store.path` naming whichever file was written. The docstring of the new test says as much
  (tests/test_pipeline_ingestion.py:345-349).
- The row hash still binds report and store. The file hash recorded in run_meta.json will differ after a
  reproduction rebuild. I did not read registry.rebuild_store.
- Suggested: write reproduction reports next to the reproduction store.

### 11. Traceability (not blocking)

- R1 to R10 are labelled in the diff. R11 is not; I could not map it.
- I took director decisions 7 to 16 from the brief and the code comments. I did not read their text.

### 12. Observation outside the diff

- src/run.py:758: decile_history_start passes whenever both series have any history.
- Live: the first decile starts 2000-01-01 (ingest_report.json:222-225), so W starts about 2003, while
  experiments/C1/config.yaml:64 names a subperiod from 1990. Director to check against the card text.

## Checks that passed

| Check | Result | Evidence |
|-------|--------|----------|
| Flat files cut at the holdout before storage | Pass | bls_labstat.py:344-357; common.py:851-894. All nine stored data files: holdout_cut 2024-01-01, lines dropped above zero, last kept date 2023-12-31 (MANIFEST.csv:23-28, :31, :128, :130) |
| Several files per source | Pass | Closure binds classifier and file name per file (bls_labstat.py:349); a missing series or conflicting values stop the rebuild (:473-483) |
| Old cu.data.0.Current | Pass | Stored cut (MANIFEST.csv:24); no longer read (bls_labstat.py:387-395) |
| H.15 package | Pass | src/ingestion/frb_h15.py:67-99, :172-191; fails closed on a stray line, a bad date, no dropped line. Stored: 771 lines dropped, last kept 2023-12-29 (MANIFEST.csv:131) |
| Archived release pages | Pass | Only releases dated before the holdout are fetched (bls_cps_earnings.py:190-193); 95 stored, latest 2023-10-18 |
| Six-digit and history links | Pass | release_calendar.py:45-56 reads 19YY only; anything else raises before storage; now checked before the skip filter (:105-108) |
| Store | Pass | Holdout rows dropped, then refused (common.py:742, :756-757); first-print rows dropped too (bls_cps_earnings.py:336) |
| As-of in features | Pass | core_g12_published uses the same as-of series and month as core_g12 (src/features/prices.py:30-42); W moments use history at ts only (labor.py:41-51) |
| Embargo and target holdout rule | Unchanged | Tolerances became named constants with the same values (src/features/curve.py:43-44); `end < holdout_start` kept (curve.py:148, :154; curve_h15) |
| Vintages | Pass with finding 3 | Explicit first prints first, revised value at ingest time; observed lag no longer stands in for a missing rule (common.py:563) |
| Trial counter | Pass | Only src/run.py:1308-1310; not touched by the diff. New tests pass trial_number None |
| Statistics | Pass | published_pct_change checked by hand against the five test values (src/regimes/core_cpi.py:17-26). Hodrick null residual passed explicitly equals the default, so no change (src/evaluation/inference.py:178) |
| Hard-coded results | None | Thresholds and the revision window are settings. Tests reuse the live counts 190, 171, 19 as rule examples only |
| Secrets | None | No key in the diff, MANIFEST or reports. The H.15 package id is public |
| Protected paths | Not touched | Diff touches experiments configs, src/features, src/ingestion, src/regimes, src/run.py, tests/test_pipeline_*.py and one new test file |

## Removed and added assertions

| Test | Removed | Added in its place | Net |
|------|---------|--------------------|-----|
| test_pipeline_experiment.py:120 | exact set of limitation series | filtered equality plus any GSW | Weaker (finding 7) |
| test_pipeline_ingestion.py holdout test | `tr.bodies and all(endyear < holdout)` | same without the non-empty guard, plus per-file line checks on every stored flat file | Stronger for flat files; API guard moved to the refused-response test |
| test_pipeline_ingestion.py resolution test | no API request | no API and no data-file request | Stronger |
| test_pipeline_ingestion.py first-print test | status and two mismatches | same, plus hand-review flag, page path, gate | Stronger |
| test_pipeline_ingestion.py refused-response test | `len(rows) > 0` | plus rows before holdout and API end years | Stronger |
| test_pipeline_preconditions.py end-to-end | two statuses | three (parse_suspect added) | Stronger |

No test was deleted. Four API-path tests now set API mode explicitly, which keeps them on the path they test.

## Scope and limits

- Only Read and Write were available; there was no listing or search tool and I ran no command. I could not list
  the tests directory or search for skip markers outside the diff.
- Not read: data/raw, the parquet store, earlier audit files, the decisions file, the frozen cards, tests the diff
  does not touch. I did not check that the current store file matches the hash in the report; preflight does that
  at run time.
- One file outside the listed scope was opened: src/evaluation/inference.py lines 1 to 284, to confirm the default
  of hodrick_1b.
- Numbers in this file are copied from data/MANIFEST.csv and the ingest reports at the cited lines.
