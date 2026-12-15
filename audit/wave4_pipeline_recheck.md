# Code and leakage audit: wave4_pipeline_recheck

Template: code_auditor v1. Inputs: `audit/diff_wave4_fixes2.patch`, `audit/test_wave4_fixes2.log`. Run directories: none (no data loaded, no runs). This is a re-check of `audit/wave4_pipeline.md`.

## Verdict: pass

No blocking findings. Both blocking findings of `audit/wave4_pipeline.md` (1 and 2) are fixed and tested. I found no look-ahead, no path to the holdout, no hard-coded result, no weakened test and no secret in the diff. Eleven non-blocking findings follow; R1, R2, R5 and R6 should be settled before the first counted run.

## Scope and limits

- Read: the whole diff (16 files, 2424 lines) and the test log. As the launching brief allowed, also on disk: `src/run.py` (lines 100-125, 255-610, 690-730, 818-1000, 1100-1268), `src/features/design.py`, `src/features/labor.py`, `src/features/prices.py`, `src/regimes/core_cpi.py`, `src/ingestion/common.py` (100-177, 395-852), `src/ingestion/bls_labstat.py` (150-519), `src/ingestion/bls_cps_earnings.py`, `src/ingestion/bls_ce_quintiles.py`, `tests/test_pipeline_synthetic.py` (60-441), both frozen cards, `experiments/C1/config.yaml`, and `research/decisions/wave4.md`.
- Line numbers are on-disk file lines. The on-disk files matched the diff everywhere I compared them.
- Nothing was executed (no shell). I did not recompute the `text_sha256` prefixes in the configs' `card_map`. A wrong prefix stops the run (`src/run.py:276-277`), so an error there cannot let a run through.
- The test log lists counts, not test names: 156 passed, 2 skipped. The earlier log had 127 passed. The diff adds 29 tests by my count (20 in `tests/test_pipeline_failclosed.py`, 8 in `tests/test_pipeline_preconditions.py`, 1 in `tests/test_pipeline_experiment.py`), and 127 + 29 = 156. The two skips are the same protected placeholders as before (`audit/test_wave4_fixes2.log:6-7`).
- The diff is cumulative against the state audited in `audit/wave4_pipeline.md`. The two test edits that followed decision 7 therefore appear as added lines, not as changes. I checked their final form; I did not see the form before the edit.
- All fixtures are synthetic and written to the layouts the ingestors expect. They prove the code paths, not the match to the live Board and BLS files.
- No user memory was used.

## Status of the findings in audit/wave4_pipeline.md

| # | Earlier finding | Status | Evidence |
|---|---|---|---|
| 1 | GSW holdout cut fails open (blocking) | Fixed | `src/ingestion/common.py:771-845`: after the header every non-blank line must carry a date the parser recognises; lines before the header must not look like data; no data line, or nothing dropped while sealed, refuses; the bytes to store are re-read and must give the kept lines, all before the cut. `src/ingestion/frb_gsw.py:124-127`: strict `parse_csv` on the cut bytes, then the largest parsed date must be before the cut, all before `raw.save` (`:129`). Flat-file mode: `src/ingestion/bls_labstat.py:206-218`, `:323-334`. Tests: five malformed GSW layouts, including another date format on one line and on every line, each asserting no raw file, no MANIFEST row and no store; four malformed flat-file lines. |
| 2 | Card preconditions recorded, not enforced (blocking) | Fixed | `src/run.py:255-316`, `:424-484`, `:505-510`, `:569-570`, `:1224-1239`; `experiments/C1/config.yaml:79-87`; `experiments/C2/config.yaml:73-81`. Details in "Checks of the fixes", B. |
| 3 | Known-answer and schema-contract placeholders | Not fixed | `audit/test_wave4_fixes2.log:6-7`. The files are protected and outside the builder's paths. The skip reasons still say "Wave 4". |
| 4 | Decision 1 not implemented | Fixed | `src/ingestion/common.py:245-283` (`publication_info`), `:342-356` (`request_full` keeps headers); `src/ingestion/frb_gsw.py:128`; `src/ingestion/frb_h15.py:113-116`; `src/ingestion/bls_labstat.py:281-291`. Last-Modified, Date, ETag and preamble release dates go into the MANIFEST note. Residual: while the holdout is sealed no publication lag can be derived, because the newest lines are holdout lines and their dates are not recorded, so the 14-day and 7-day placeholders stand. |
| 5 | Revised series look like unrevised ones | Fixed | `src/run.py:1055-1085`, `:421-422`; `src/ingestion/sources.yaml:117-122`, `:136-141`. Per-series flag and a `limitations` list in every `metrics.json`, including stopped runs. The "harder to pass" claim is now worded as an assumption. See R8. |
| 6 | First-print check passes with up to half mismatching | Not fixed | `src/ingestion/bls_cps_earnings.py:165-172` is unchanged. See R6. |
| 7 | Unrecorded interpretation choices | Fixed as records | C rule: decision 7 and `features.C.rounding` in both confirmatory configs. Hodrick series, subperiod specification, W standardisation, Stambaugh and IVX: `experiments/C1/config.yaml:94-150`, `experiments/C2/config.yaml:86-128`, required for confirmatory configs (`src/run.py:108-111`) and copied into `metrics.json` (`:420`). I compared the subperiod, W, Stambaugh and IVX texts with the code (`src/run.py:849-908`, `src/features/labor.py:39-50`) and they agree. See R7. |
| 8 | Undated periods one period late; CE lag in the 1980s | Partly | Recorded as readings in both configs. Behaviour unchanged; the CE lag for early years is still not confirmed. |
| 9 | 14-day GSW lag weakens the baseline | Partly | Recorded (`curve_baseline_lag`), with the direction stated correctly. Behaviour unchanged. |
| 10 | No uncounted shake-out on live data | Partly | `prepare()` (`src/run.py:359-484`) runs steps 1 to 4 before the counter and any error there is recorded without a trial (`:1226-1234`). The Svensson contract (`:526-527`) and the Hodrick contiguity check still run after the counter has moved. |
| 11 | BLS API responses not checked for completeness | Partly | Year, period and holdout are now checked before storage (`src/ingestion/bls_labstat.py:186-203`, `:352-355`). A series with no data or fewer years than asked is still accepted. |
| 12 | Empty or unparsed calendar degrades silently | Partly | A link date or calendar row that cannot be parsed now stops (`src/ingestion/release_calendar.py:92-96`, `:116-118`). An empty calendar still falls to the lag rule (`src/ingestion/bls_labstat.py:384-399`). |
| 13 | API daily limit and resume window | Not fixed | Not in the diff. |
| 14 | Full-sample CP column travels with the walk-forward frame | Not fixed | `src/run.py:535`, `:540-542`. |
| 15 | Holm recomputation | Not fixed | Not in the diff. A run stopped by a precondition is stored outside `runs/`, so it enters the family as p = 1, which is the safe direction. |
| 16 | C1 pre-registered reading not in code | Not fixed | Only the C2 reading is emitted (`src/run.py:984-985`). |
| 17 | Smaller items | Partly | The older-quarter rule for W and the five-day target fallback are now recorded readings. `src/ingestion/common.py:125-129` (fallback to the guard constant) and `src/run.py:986` (`_unweighted` catches every exception) are unchanged. |

## Checks of the fixes

**A. Fail-closed date parsing, every ingestor.**
- Board curve: fixed as in row 1. The cut, the strict parse and the date check all run before `raw.save` (`src/ingestion/frb_gsw.py:107-130`).
- H.15: only YYYY-MM-DD or YYYY-MM is accepted and any other value stops (`src/ingestion/frb_h15.py:36-51`); a row with values and an empty date is no longer dropped silently (`:64`); an empty response, a response past the requested end, and a response into the holdout all refuse before storage (`:107-112`).
- LABSTAT (CPI, payrolls, unemployment, CE quintiles, weekly earnings share this code): flat-file lines and API data points are dated by the end of their period (`src/ingestion/common.py:752-768`), so an annual or quarterly code that touches the holdout is dropped or refused. An unrecognised year or period stops.
- Release calendars: `src/ingestion/release_calendar.py:92-96`, `:116-118`; `src/ingestion/bls_cps_earnings.py:98-103`.
- Store rows: `drop_holdout_rows` raises on a missing or unparseable date, also when the holdout is open (`src/ingestion/common.py:159-173`).
- I looked for a remaining path that keeps a line whose date was not read and found none. The checks can stop a legitimate first live fetch if a preamble line looks like data or the header is not as expected; that is the safe failure.

**B. Confirmatory runs and card preconditions.**
- Every card precondition is matched to checks by index and text hash. Unmapped, hash mismatch, check not run, failed or unverified all give a stop for a confirmatory config, whatever `on_unverified` says (`src/run.py:255-316`).
- `main` calls `prepare()` before `load_state` (`src/run.py:1224-1244`). A stop is written under `experiments/<id>/precondition_checks/` with `trial_counted: false` and no `threshold` key. The counter line is reached only when `ctx["stop"]` is None.
- A direct call of `run_experiment` returns before any target is built (`:505-508`), and two further guards refuse to continue or to evaluate the threshold (`:509-510`, `:569-570`).
- C2: a failed CE check gives `downgraded_exploratory` before any target value, logged, uncounted, as the card says (`src/run.py:721-728`, `:300-304`).
- The MDE precondition is evaluated in `prepare()` and `mde.json` is written before `build_targets` (`:516`, `:521`).
- Tests cover: unverified and parser-unreliable first prints give no threshold; `main` neither reads nor writes the counter on a stop; `main` writes the counter exactly once after preconditions pass, in the order prepare, load, save (`tests/test_pipeline_preconditions.py:121-176`).
- `prepare()` reads no target value. It uses features, curve observation dates (`src/features/design.py:91-106`) and the simulated MDE.

**C. Publication timestamps.**
- Both uses can only move `available_at` later. The observed lag replaces the rule lag only when larger (`src/ingestion/common.py:559-561`; exception in R4). The first-seen floor applies only when the reconstructed time is not after an earlier snapshot that covered the date, and moves it to the later publication or ingest time (`:643-651`). Documented availability is never changed.
- Coverage is claimed only for complete snapshots (`src/ingestion/bls_labstat.py:444-477`), so a partial API fetch cannot trigger the floor.
- The MANIFEST note holds nothing about dropped holdout lines beyond their count, and page dates are read from preamble lines only (`src/ingestion/frb_gsw.py:53-56`, `:128`).

**D. C rule (decision 7) and the two test edits.**
- `src/features/design.py:56-59` rounds the 12-month change half up to one decimal and then applies `> 3.0`. `core_g12` is a simple percent change from published index levels (`src/features/labor.py:53-60`), which is how the published figure is formed. This is the only place C is computed for the design; K, the first-origin rule and the MDE mask all read that column.
- Both confirmatory configs set `rounding: one_decimal` and declare it; a declared value that differs from the setting stops the run before the counter (`src/run.py:327-332`).
- `tests/test_pipeline_experiment.py:112` and `tests/test_pipeline_preconditions.py:102-113` assert the decision-7 value. The mismatch case (setting `none` against the declared `one_decimal`) and the unknown-value case both still expect a refusal, and the band count of 1 for 3.04, 3.06, 2.9, 3.0 is the same under either reading. I checked that arithmetic by hand. No line is removed from any test file in the diff. The edits are consistent with the decision and are not a weakening. Gaps in R1.

## New findings (all non-blocking)

R1. **No test separates the two C readings in the design.** `src/features/design.py:56-59`; `src/run.py:344`; `tests/test_pipeline_synthetic.py:392`. The band-count test exercises a second copy of the rounding formula in `interpretation_record`, not `build_features`. The synthetic fixture still plants its effect on the unrounded C. If `build_features` ignored the setting, no test would fail. No test asserts the applied rounding for the C2 config. Add a test that a core change of 3.04 gives C = 0 and 3.06 gives C = 1 through `build_features`, for both configs, and compute the fixture's C with the same rule.

R2. **The code default is the reading decision 7 rejected.** `src/features/design.py:76`; `src/run.py:109`, `:327-332`; `experiments/C1x_h15/config.yaml:22`; `experiments/C2x_residual_core/config.yaml:78-79`. A config that omits `features.C.rounding` gets `none`. Preflight checks only that a `c_rule_rounding` entry exists, not that it names a setting and value, so a confirmatory config could drop both and run unrounded (visible in `metrics.json`, not refused). The two exploratory variants run unrounded today, so each differs from its confirmatory test in the C rule as well as in its stated variation. Require `one_decimal` for confirmatory configs in code, and have the director say which rule the exploratory variants use.

R3. **Half-up rounding is done in binary floating point.** `src/features/design.py:58`. A change that is exactly x.x5 in decimal can land on either side. By my arithmetic an exact 3.05 needs a base index that is a multiple of 200.0 (one-decimal era) or of 2.000 (three-decimal era), so it is rare. Record any decision date within 1e-9 of a tie, or round in decimal arithmetic.

R4. **An observed lag can replace a refusal.** `src/ingestion/common.py:559-561`. When no catalog lag, calendar lag or labelled assumption exists, the code used to refuse to guess; now a lag observed at one fetch fills the gap. One fetch measures how stale the newest line was at that moment, which is not an upper bound on the publication lag over history. It is unreachable today (both Board sources have a labelled assumption, and no lag is observed while sealed). Keep the refusal when no rule lag exists.

R5. **The C1 precondition gate reads a mutable sidecar.** `src/run.py:703-715`; `src/ingestion/common.py:474-479`; `experiments/C1/config.yaml:10-16`. The first-print status comes from `data/store/reports/.../ingest_report.json`, which is rewritten on every rebuild, is not in the MANIFEST and is not among the config's hashed inputs. Its sha256 is recorded in `preconditions.json`, so a pass is auditable afterwards, but nothing ties the report to the store the run uses. Add the report to `inputs` and record the store hash in it.

R6. **Earlier finding 6 now carries the gate.** `src/ingestion/bls_cps_earnings.py:165-172`; `src/run.py:711-713`. With ten or more comparisons and at least half matching, the status is `revisions_found_first_prints_archived`, which the gate counts as a pass. A 10 to 50 percent mismatch rate is more likely a parsing error than real revisions. Tighten the rule or require a hand review of the mismatch list before the first counted run, as the earlier audit asked.

R7. **Interpretation records.** `src/run.py:333-337`; `research/decisions/wave4.md`. The `code_constants` facts are literals written next to the code they describe, not values read from it, so they can drift. Only the C rule has a director decision; the other readings are builder choices recorded in the configs. A decision line confirming them before the first counted run would close earlier finding 7.

R8. **The limitations list covers only sources that carry a note.** `src/run.py:1069-1073`; `tests/test_pipeline_experiment.py:120`. The flag is driven by `vintage_limitation` text in `sources.yaml`, not by facts in the store. The Board curve, which is re-fitted without an archive and enters features at its latest vintage, is not listed.

R9. **Time-zone mix in the first-seen floor.** `src/ingestion/common.py:647-651`. `published_at_utc` and fetch times are UTC; `available_at` is Eastern wall-clock. The comparison and the assigned value therefore err four to five hours late, which is the safe direction. State it in the docstring.

R10. **A downgrade can hide an unverified precondition in the status.** `src/run.py:300-304`. If one card precondition fails with a downgrade and another is unverified, the status is `downgraded_exploratory` and the exit code is 0. No config has both today (C2 has one precondition).

R11. **Fixture detail.** `tests/test_pipeline_failclosed.py:371` names 16 December 2026 a Monday; by the fixture's own "Tue, 08 Dec 2026" it is a Wednesday. The parser ignores the day name, so the test is unaffected.

## Template checklist

- As-of correctness: pass. The new availability logic only moves `available_at` later; C is a function of an as-of feature.
- Train/test embargo: pass (not touched by the diff).
- Vintage handling: pass; earlier finding 5 is fixed, R6 is open.
- Holdout dates untouched: pass. The earlier fail-open path is closed and tested.
- Trial counter only in src.run: pass. One write, `src/run.py:1242-1244`, now after `prepare()`.
- Statistics match known-answer tests: unchanged from the earlier audit (Newey-West and Clark-West attested; Hodrick, IVX and Stambaugh not; earlier finding 3 open).
- No hard-coded results: pass. The new literals describe code, not outcomes (R7).
- No weakened tests: pass. Protected test files are not in the diff; no test line is removed; 29 tests added.
- No secrets: pass. Only Last-Modified, Date and ETag are stored from response headers.
