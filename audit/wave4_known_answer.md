<!-- template: code_auditor v1 -->
# Audit wave4_known_answer: code and leakage audit of audit/diff_wave4_known_answer.patch

- Role: code and leakage auditor (templates/code_auditor.md v1). Date: 2026-12-16.
- Diff: audit/diff_wave4_known_answer.patch (712 lines, read in full).
- Test output: audit/test_wave4_known_answer.log.
- Run directories: none (no experiment has run).
- Context read: src/run.py (the parts cited below), tests/test_known_answer_published.py and
  tests/test_schema_contracts.py (line counts and markers checked against the diff), src/ingestion/bls_cps_earnings.py
  (in full), tests/data/known_answer/README.md, audit/wave4_live_ingestion.md, pyproject.toml, and line 28 of
  research/decisions/wave4.md (decision 18, named in the brief).

## Verdict: FAIL

No defect was found in the published-value tests, in the Hodrick substitute, or in the logic of the run-time gates.
The verdict is fail because three things the first counted run rests on are not shown by the material I was given.
All three are cheap to clear. Findings 1 and 3 need evidence only. Finding 2 needs either a pointer to an existing
test or one small new test.

| # | Finding | Before first counted run? |
|---|---------|---------------------------|
| 1 | The test log predates the move; the audited tree and the strict gate have never been shown running | Blocks (evidence, not code) |
| 2 | Clark-West as the run computes it (HAC lags, through the walk-forward) is not reached by the published test | Blocks until confirmed or a test is added |
| 3 | The cited documents are not stored, so the expected constants cannot be traced; the Clark-West source is unknown to me | Blocks (evidence, not code) |
| 4 | Strict gate: no positive check, blind to xfail, deselection and collect-only, output discarded, refusal untested | No in a default environment; harden |
| 5 | The filled-in tests sit outside the protected set and depend on unprotected helpers | No, if the counted commit carries the audited blobs; needs action by Arsh |
| 6 | Hodrick 1B substitute is sound, with stated limits | No |
| 7 | rz2013 fixture is flagged for human review; only a director ruling exists | No; needs a ruling by Arsh |
| 8 | Stale text and unused code in the new files and the README | No |
| 9 | Finding 1 of audit/wave4_live_ingestion.md: closed in code; residual points | No (every residual fails closed) |

## Answers to the four questions in the brief

(a) Do the published-value tests pin the engine to the cited numbers?

- Newey-West and HC0: yes. The test passes its own design matrix and OLS residuals to `inf.newey_west_cov` and
  compares standard errors and z values with the printed table at half a unit of the last printed digit
  (tests/test_known_answer_published.py:142-147, :158-160, :166-168, :190, :208).
- Tightness, by hand arithmetic (mine, not from code): for HC0 the tolerance is about a tenth of a percent of each
  standard error, while the HC1 correction for this sample is about three percent, so HC1, HC2, HC3 and classical
  standard errors all fail. For Newey-West the four-decimal tolerance is a few parts per million on the intercept
  standard error, so a wrong lag, a different Bartlett weight, prewhitening or a small-sample factor all fail.
- The estimate rows test the data reader and numpy, not the engine. That is fine: they prove the fixture was read
  correctly.
- Clark-West: the test pins `inf.clark_west(..., lags=0)` and `inf.oos_r2` on five predictors at three decimals
  (:175-176, :245-251). The conversion by sqrt((P - 1) / P) at :248 is an exact identity between the two variance
  conventions, not a fitted factor. By hand it moves the largest statistic by about twice the tolerance, so the
  comparison does discriminate between the conventions.
- Are the constants plausibly copied? For the sandwich vignette: yes, they agree with my recollection of the tables in
  Zeileis (2004) at the printed precision and with how R prints such a table. Recollection is not verification. For
  the forecastdom vignette: I cannot say. The package is dated 2026-11-01 (:169) and I have no independent knowledge
  of it. The numbers are internally consistent (each p-value is the upper normal tail of its statistic), and the need
  for a convention conversion argues against numbers back-filled from the engine. See finding 3.
- Limit: the run does not use Clark-West with lags = 0. See finding 2.

(b) Is the Hodrick 1B check a sound substitute?

- Yes, as a check that the engine implements the stated formula. I checked the algebra by hand: the h = 1 identity
  with HC0, the closed form for the constant regressor, and that interior rows of the brute-force weights are Hodrick's
  backward sums of the regressors. The brute force covers the run's own setting (h = 4, null residual "demean":
  src/run.py:842, :857, :874; tests/test_known_answer_published.py:322, :334-339).
- It is not a published answer. For h above 1 nothing outside the builder's own reading of the formula anchors the
  result. Limits and a suggested independent check are in finding 6. Decision 18 records the substitution as a
  deviation from spec section 7.

(c) Does src/run.py refuse a counted run if a filled-in test fails or skips?

- Yes for failures, errors, collection errors, a missing file, no test collected, and skips, as the code reads
  (src/run.py:1387-1391). The gate sits after preflight and before prepare() and the trial counter (:1410-1412).
- Format robustness: `-o addopts=` leaves one `-q`, so the summary line prints. `-rs` adds a `SKIPPED` line per skip
  that does not depend on verbosity. Either marker is enough, and a false match can only refuse.
- Not robust in four ways (finding 4): nothing positive is checked, xfail and deselection pass, the environment's
  PYTEST_ADDOPTS is inherited, and the refusal itself has no test. None applies to the files as they are today in a
  default environment.
- No log shows this gate executing (finding 1).

(d) Do the fixes in cdf3797 close finding 1 of audit/wave4_live_ingestion.md?

- In code, yes. The gate no longer trusts the flag. It requires the report's windows to equal those of the current
  sources.yaml, re-verifies each applied window and each flagged mismatch (window holding the period, page named by
  `documented_by`, MANIFEST listing by exact token, sha256, whitespace-normalised quote), and requires the report to
  record the window as applied with that page and hash (src/ingestion/bls_cps_earnings.py:160-222, :246-279). The run
  calls it with the current settings and treats a failure as unverified (src/run.py:780-793). The report now records
  the window, page hash and quote hash (bls_cps_earnings.py:472-473, :549-550).
- Two parts of the earlier request were also done: coverage (:225-243, :477-510) and the row-count cross-check
  (src/run.py:139-150).
- Not verified: the requested test in which a flag without a verifiable page fails the gate. It would be in
  tests/test_first_print_documented.py, which is outside what I may read. Residual points are in finding 9.

## Findings

### 1. The test log predates the move (blocks the first counted run; evidence, not code)

- audit/test_wave4_known_answer.log:1-2 and :8: 241 passed, no skip, at cdf3797 plus uncommitted changes, taken while
  the new tests were inside the protected files (brief; research/decisions/wave4.md:28).
- The tree under audit is different. The tests are in two new modules, the protected placeholders skip again, and
  tests/test_schema_contracts.py:310-314 is a test that cannot have been in that run, since the constants it reads
  were added with the move (src/run.py:1280-1282).
- So nothing shows that the new modules collect and pass where they now are, that the full suite is green, or that the
  command at src/run.py:1387-1388 exits 0 without `SKIPPED` or ` skipped` in its output.
- A failure here would refuse the run rather than count a bad one. The gap is in the evidence.
- I could not check that "moved verbatim" holds, since the earlier version inside the protected files is not in my
  material, nor that the protected files were restored byte for byte. The diff does not touch them, which is consistent
  with a restore.
- Asked for, from the committed tree that the counted run will use: (i) `uv run pytest -q -rs -o addopts=` with its
  summary line and skip reasons; (ii) the output and exit status of the exact strict command; (iii)
  `uv run lab check-paths` for the builder role, to confirm the protected files equal the wave start commit. Decision
  18 says the deny rules did not load in the builder's session, so (iii) is the only check of that.
- The new test files must be committed. I did not read `tree_is_dirty` and do not know whether it counts untracked
  files.

### 2. Clark-West with HAC lags is not reached by the published test (blocks until confirmed or tested)

- tests/test_known_answer_published.py:245 calls `inf.clark_west(yo, f_bench, f_model, lags=0)`: one-step forecasts,
  no autocovariance term.
- The run's headline statistic is different. `cw_lags` defaults to 6 (src/run.py:507) and is passed to
  `wf.walk_forward` (:612, also :629 and :1069), which returns the Clark-West result (:615). The target overlaps
  (twelve months, quarterly origins), so the lagged terms carry weight.
- Two links are therefore unpinned by this file: that the walk-forward result is `inf.clark_west` on its own
  forecasts, and the lags > 0 branch of that function.
- They may be covered elsewhere (tests/test_engine_inference.py, tests/test_engine_walkforward.py, the protected
  tests/test_known_answer.py). Those are outside what I may read.
- Mitigation that exists: the decision uses a size-adjusted p from a simulated null of the same statistic
  (src/run.py:746-759, :1081-1085). That absorbs a scaling error but not every error.
- Asked for: point to an existing test, or add one to tests/test_known_answer_published.py, that shows for lags = 6
  (a) `clark_west` t equals mean(adj) / sqrt(`newey_west_cov`(ones, adj - mean, lags)[0, 0]), which chains it to the
  published lag-4 case, and (b) the walk-forward's `clark_west` equals `inf.clark_west` on the predictions it stores.
- Related observation: `inf.oos_r2(y, model, bench)` and `inf.clark_west(y, bench, model)` take the two forecasts in
  opposite order (:245, :249). The published values pin both orders here. Any other call site deserves the same care.

### 3. The cited documents are not stored (blocks; evidence, not code)

- tests/data/known_answer/ holds the three data files and the README only. The two documents the constants were
  copied from are cited by URL and sha256 (tests/test_known_answer_published.py:150-153, :169-171;
  tests/data/known_answer/README.md:18-30) but are not in the repository.
- An auditor without network access cannot compare the constants at :158-160, :166-168 and :175-176 with their
  sources. For the sandwich tables my recollection agrees. For forecastdom 0.1.1 I have nothing: I cannot confirm from
  my own knowledge that the package or its vignette exists.
- This matters most for Clark-West. That table is the only outside anchor for the estimator, and the source is, in the
  test's own words, the printed output of an independent implementation rather than a peer-reviewed value (:173-174).
  Two implementations agreeing at three decimals on five predictors is strong evidence, provided the numbers really
  are the vignette's.
- Asked for: fetch the two files at the pinned commit URLs, confirm their sha256 equals the values already written in
  the test comments, and store them beside the data (or have Arsh open the two tables and confirm the constants). The
  committed hashes make this a real check: a file fetched now that matches them was the file read then.
- Better, not required: let the Clark-West case read its expected values from the stored HTML, so no constant is typed.
- Licence note for whoever stores them: the README gives sandwich as GPL-2 or GPL-3 and forecastdom as MIT (:14-16).

### 4. Strict gate: what it does not catch (harden; does not block in a default environment)

- src/run.py:1389. The test is the exit status plus two substrings. Nothing positive is required: not a count of
  passed tests, not the names of the tests that must have run.
- Outcomes that exit 0 without either substring: a test marked xfail (reported as xfailed or xpassed), tests
  deselected by `-k`, `-m` or `--deselect`, and a collect-only run. `-o addopts=` clears the ini options only. The
  child inherits PYTEST_ADDOPTS from the environment, and a future conftest.py could do the same. There is no
  conftest.py today and no xfail marker in either file.
- A test removed from either file is not noticed (see finding 5).
- src/run.py:1387-1388 captures the output and :1390 prints one line. On a refusal the operator does not see which
  test failed or skipped.
- tests/test_schema_contracts.py:310-314 asserts the two tuples only. It does not show that main() uses them or that a
  skip refuses. Nothing exercises :1389.
- src/run.py:1382 (the protected files) still accepts skips. That is decision 18's design. Note that the engine tests
  in the protected known-answer file skip when the engine fails to import (the same pattern is at
  tests/test_known_answer_published.py:21-26, unused there). The strict file fails in that case, so the hole is
  covered as long as the strict gate holds.
- Suggested: clear PYTEST_ADDOPTS in the child environment; read outcomes from `--junitxml` and require zero failures,
  errors and skips and at least the expected number of tests, or require a summary line that is exactly "N passed";
  print the captured output on refusal; move the predicate into a function and test it with canned outputs for skip,
  xfail, deselection and no tests run.

### 5. The filled-in tests are outside the protected set (not blocking if the audited blobs are the ones run)

- The published-value and schema-contract tests are now the ones that carry spec section 7, but they live in files a
  builder may edit. The protected files keep the skipped placeholders (research/decisions/wave4.md:28). Both new files
  still say "Protected file." (tests/test_known_answer_published.py:4, tests/test_schema_contracts.py:4), which is not
  true of them as far as I can tell. I did not read the governance or path rules.
- The contract tests also import their fixtures from tests/test_pipeline_synthetic.py and
  tests/test_pipeline_live_formats.py (tests/test_schema_contracts.py:93, :98, :116, :123, :181, :265). A change to
  those helpers changes what the contracts test.
- For the first counted run this is contained if the commit that runs carries the audited files. Their git blob ids in
  the diff are 1ec5d21 (tests/test_known_answer_published.py) and 16a99c8 (tests/test_schema_contracts.py), and f79e21d
  for src/run.py (audit/diff_wave4_known_answer.patch:2, :47, :395).
- Needs action by Arsh, since agents may not edit the protection rules: add the two files to the protected set, or
  have the run record their sha256 in run_meta.json so every counted run shows which tests gated it.

### 6. Hodrick 1B substitute: sound, with limits (not blocking)

- Check 1 (tests/test_known_answer_published.py:293-297) is a true identity and reuses the published HC0 table. It
  runs with `null_resid="ols"`. The run uses "demean" (src/run.py:842), so the published anchor does not touch the
  run's setting. Checks 2 and 3 do.
- Check 2 (:299-311) is exact and I re-derived the sum by hand. Two limits. Every squared residual is 1, so it cannot
  see a misalignment between residuals and weights (check 3 can). The expected coefficient at :307 has a 1/n branch
  that is never taken: with T = 48, n is even whenever h is odd, so the expected value is 0 in all five cases.
- Check 3 (:313-340) is independent of the engine's cumulative sums and uses a persistent regressor, unequal
  residuals, both null residuals and h in 1, 4, 12. It shares the builder's reading of the formula, which I confirmed
  for interior rows.
- Edge convention: the brute force includes the partial sums at both ends of the sample. Hodrick's sum runs over
  complete windows. The extra terms are positive semi-definite, so the standard errors are weakly larger. That is the
  conservative direction, and it is exact under independent shocks, but it is a convention and should be written into
  the `hodrick_series` interpretation or the limitations.
- Suggested independent anchor, since no published value exists: a seeded Monte Carlo under the null with a persistent
  regressor and h = 4, asserting that the mean 1B variance is close to the simulated variance of the coefficient, or
  that the rejection rate is near nominal.
- The search record in the docstring (:267-274) is specific and invents nothing. I did not verify it.

### 7. rz2013 fixture and the data-ethics rule (not blocking; needs a ruling by Arsh)

- tests/data/known_answer/README.md:16 flags the file for human review under spec section 11: the Goyal-Welch data
  carry no stated licence and the equity premium is derived from CRSP index returns.
- research/decisions/wave4.md:28 keeps it as a test fixture in the private repository. That is a director ruling. I
  found no record that the human review took place.
- Consistency: the Wei and Wright route for Hodrick was rejected because CRSP data are licensed
  (tests/test_known_answer_published.py:271-274), and this fixture is CRSP-derived too.
- The file is test data only. It ends in 2010 (:239) and never reaches the store, so the holdout is not involved.

### 8. Stale text and leftovers (not blocking)

- "Protected file." and the Wave 0 paragraph about skipped engine tests: tests/test_known_answer_published.py:4-8,
  tests/test_schema_contracts.py:4.
- Unused after the move: `needs_engine` and `_ar1` (tests/test_known_answer_published.py:26, :29-35); `_store`, the
  `src.asof` import and `numpy` (tests/test_schema_contracts.py:7, :11, :15-23). An unused skip marker in a file where
  a skip is a failure is better removed.
- tests/data/known_answer/README.md:1, :3 and :7 still name tests/test_known_answer.py as the home of
  `test_published_reference_values`.
- The contract comment at src/run.py:4-5 is accurate.

### 9. Finding 1 of audit/wave4_live_ingestion.md: closed in code, residual points (not blocking)

- The requested test was not verified (answer (d)). Please name it in the reply to this audit.
- src/ingestion/bls_cps_earnings.py:119-120 requires a non-empty quote, with no minimum length. A very short quote
  would be found in any page of the release. The quote is a reviewed setting, so this is hardening, as in finding 2 of
  that audit.
- The gate verifies the mismatches the report lists. It does not rebuild the list from the store rows. The compared
  count is cross-checked (src/run.py:139-150), the mismatch periods are not. Recomputing them from the
  archived_first_print rows and the current values would make the report's list redundant.
- I did not open the live ingest report. If it was not rebuilt after cdf3797 it lacks `documented_windows` and
  `coverage`, and the gate refuses with "rebuild the source" (bls_cps_earnings.py:169-170, :230-231).
- I rely on the docstring at bls_cps_earnings.py:136-138 for `RawStore.versions` reading the MANIFEST and
  `RawStore.read` verifying the sha256. src/ingestion/common.py was not read.
- Hand review of the 19 mismatches (finding 2 of that audit) is still a flag, not a record
  (bls_cps_earnings.py:270, :563-566).

## Checks that passed

| Check | Result | Evidence |
|-------|--------|----------|
| As-of correctness | Not affected | The diff changes no feature, ingestion or model code. The Clark-West fixture forecasts use data before each target only (tests/test_known_answer_published.py:213-223) |
| Train/test embargo | Not affected | No change to the walk-forward or its settings |
| Vintage handling | Not affected | No change. The drift tests assert that a drifted response leaves the store byte-identical (tests/test_schema_contracts.py:284-288) |
| Holdout dates untouched | Pass | New fixtures are test-only and end in 2010 at the latest. The drift tests work in temporary roots from synthetic fixtures, use no network, and read data/catalog.yaml without writing (tests/test_schema_contracts.py:120-129, :224-232, :273-274) |
| Trial counter | Pass | Still only src/run.py:1410-1412, after both test gates. The new tests read two constants of src.run and call nothing else |
| Statistics match known-answer tests | Partly | Newey-West and Hodrick 1B as the run calls them (src/run.py:836, :863, :874) are the functions the tests pin. Clark-West is not shown (finding 2) |
| Hard-coded results | None | The constants are cited reference values. The closed-form variance is computed in the test, not typed |
| Weakened tests | None in the diff | Only additions. src/run.py:1382 runs the same two files as before. The restore of the protected files is not shown by my material (finding 1) |
| Schema-contract tests | Sound as read | Each ingestor must have drift cases or the test fails (tests/test_schema_contracts.py:87-88, :267-269). An empty case list would be reported as a skip and refused |
| Secrets | None | Public URLs, commit ids and file hashes only |
| Protected paths | Not touched by the diff | The diff touches src/run.py and two new test files |

## Scope and limits

- Tools: Read, Write, Glob and Grep. I ran no command and no test, and fetched nothing.
- Not read: src/evaluation/inference.py, src/models/walkforward.py, src/ingestion/common.py, src/conductor/, the
  protected test files, every other test file, data/, governance/, the cards, and decisions other than decision 18.
- One file beyond the brief's list was opened: pyproject.toml, for the pytest options (addopts is `-q`). The tests and
  audit directories were listed by name.
- Statements about pytest's exit codes and output are from my knowledge of pytest 8, not from a run. Item (ii) of
  finding 1 would confirm them.
- Arithmetic marked "by hand" is mine and approximate. Every other number here is copied from the diff, the log or
  the code at the cited lines.
- No user memory was consulted.
