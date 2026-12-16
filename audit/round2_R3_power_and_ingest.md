# Code audit: Round 2 Wave R3, power designs and Census HVS ingest

Auditor: code_auditor (claude-fable-5-2). Date: 2026-12-16. Head audited: 00f7588.

**Verdict: pass with fixes.**

All fourteen power verdicts (fourteen fails) stand. No simplification, alone or stacked, can move any test to the
gate. No Treasury return, GSW or H.15 value, charge-off value or forward Stage A outcome is read. One target-freedom
point (finding 1) needs a recorded ruling or a code fix before any of the seven affected Stage A tests is frozen or
run. One real bug (finding 2) must be fixed before the date function is reused.

## Scope and method

- Read: `audit/round2_R3.diff` (identical to `git diff 25f31a6 HEAD -- src tests`), `round2/r3_junit.xml`,
  `src/round2/designs.py`, `src/round2/power_summary.py`, `src/round2/power.py`, `src/round2/cli.py`,
  `src/ingestion/round2_misc.py`, the spanning guard in `src/round2/checks.py`, the ten cards, the fourteen design
  files, the fourteen power records, `round2/power_log.tsv`, `round2/policy_cycles_r2.yaml`, spec v4 section 5.
- Ran, read-only: hash and consistency checks on the records; `decision_dates()` on every card (no store);
  in-memory re-runs of `power_gate` (seed 20261216, 1000 simulations, nothing written); the changed test files;
  extra synthetic drift probes of `parse_hvs` in a temp directory.
- Store access: one metadata-only read of `data/store/store.parquet` (columns `series_id`, `obs_date`,
  `available_at`, `vintage_mode`, `available_at_rule`; no `value` column; filtered to the fourteen predictor and
  baseline series the builder uses). No target value was loaded.
- Not done: I did not recompute any AR(1) or spanning R-squared from store values, because that needs the value
  column of a file that also holds curve data. I did not read `round2/decisions/R3_rulings.md` or any checkpoint
  narrative (one line of the rulings file surfaced in a grep for a field name).

## Findings

### 1. Stage A spanning regresses the predictor on the lagged Stage A outcome, bypassing the R0 guard

- Where: `src/round2/designs.py:128, 133, 138, 142, 144, 149, 153` (terms named `lag_target`, `second_lag`), measured
  by the private `r2()` at `:184` and `:222`. The lab's spanning gate, `src/round2/checks.py:88-98`, refuses columns
  named `lag_target` by design (R0 finding 4).
- What holds: the series ids read are only `CES_{PRIVATE,LH,RETAIL}_PNS_{AHE,EMP}_SA`, `CPI_U_NSA_{RENT_PRIMARY,CORE,ALL}_R2`,
  `CPI_U_NSA_FOOD_HOME`, `CPI_U_NSA_ENERGY`, `CPS_UNEMPLOYMENT_RATE_SA_R2`, `CES_TOTAL_NONFARM_SA`,
  `HVS_RENTAL_VACANCY_US`. Every shift is backward. No value dated after the as-of reference month is used at any
  decision date. No GSW, H.15 or charge-off series is selected. `power_summary.py` reads only power records, the
  log, cards and review files.
- What does not hold in the stricter sense: over the whole sample, the set of lagged targets is the Stage A outcome
  series minus its last three months. For a persistent predictor, R-squared of x(t) on y(t-3), y(t-6) is informative
  about the forward relation the Stage A test will measure (mixed with the contemporaneous innovation correlation).
  The resulting numbers are stored in seven Stage A designs and their power records (`baseline_r2`, or
  `measured_core_spanning_r2` for rates-03): rates-01, rates-02, rates-03, rates-04, fiscal_inflation-01, -03, -04.
- Treatment is inconsistent: the same lagged-target term was dropped for Stage B and for the credit cards.
- Spec 5.3 does say "regresses the predictor on the core and full baselines", and the default core baseline holds the
  lagged target, so a ruling that lagged macro outcomes are baseline series is defensible. It is not recorded where
  I could verify it.
- Blocking: not for the R3 power verdicts (baseline_r2 does not move the gate, finding 4). Blocking for freezing or
  running any of the seven Stage A tests until either a ruling is recorded or the builder calls
  `checks.spanning` (which refuses these columns) and the designs are regenerated without them.

### 2. Month-end decision dates are wrong for about 28 percent of months

- Where: `src/round2/designs.py:176`. `normalize() + BMonthEnd(0)` rolls a month whose last calendar day is a
  weekend forward to the next month's last business day. Example: 1965-02 becomes 1965-03-31.
- Measured with the function itself: rates-01 has 200 of 705 dates in the wrong month and 186 duplicated dates;
  fiscal_inflation-03 has 225 of 786 and 208. All eleven builder-made monthly designs are affected. The two
  quarterly credit designs are not.
- Consequences in the designs: predictor values duplicated on those dates, so `predictor_ar1` and `baseline_ar1`
  are slightly overstated; subperiod and cycle boundaries are off by one index; in four fiscal designs the last
  origin (dated 2023-10-31 for sample_end 2023-09) falls outside every subperiod (`[464, 748]` of 749); provenance
  shows first date 1965-03-31 for sample_start 1965-02; first origins without an available predictor are masked.
- Also `:175`: "Second business day" returns the first business day when the 1st is a weekend (2007-09-01 gives
  2007-09-03). Unused today (fiscal_inflation-02 was not built by code). Holidays are ignored on all three rules.
- Effect on power: negligible. Lowering rates-03 `predictor_ar1` from 0.712 to 0.65 moves power at the plausible
  effect from 0.465 to 0.463 (Stage B) and 0.447 to 0.441 (Stage A). No predictor is near the 0.9 IVX threshold
  from above by a margin this bias could cross.
- Blocking: no for the power verdicts. Must be fixed before this function supplies decision dates to anything that
  touches targets.

### 3. Four design files are not the output of the committed builder

- `round2/designs/R2-credit-02__stage_a.json`, `R2-rates-03__stage_a.json`, `R2-rates-03__stage_b.json`:
  `baseline_r2` is 0 and the provenance carries `measured_core_spanning_r2` (0.8181, 0.5025, 0.096) and
  `spanning_note`. No code in the repository writes those fields (`src/round2/designs.py:232-246`). The provenance
  still says `builder: src/round2/designs.py`.
- Re-running `python -m src.round2.designs` overwrites all builder-made design files without a guard (`:265`) and
  would restore 0.8181, 0.5025 and 0.096.
- `R2-fiscal_inflation-02__stage_a.json` is hand-written by the director with assumed parameters (disclosed in its
  provenance). Its cycles `[107,149]`, `[150,181]` leave origins 149 and 181 in no cycle (end is exclusive).
- The power records embed the design they ran, so they are self-consistent: I reproduced rates-03 Stage A, rates-03
  Stage B and credit-02 exactly from the design files.
- The rates-03 design assumes the residualised predictor exists from the first origin; the card's rule needs a
  120-month first window. With 591 origins power at the plausible effect is 0.378 even with LOCO and subperiods
  removed, against 0.447 recorded. The assumption favours passing.
- Blocking: no. Fix: put the residualisation rule in the builder, refuse to overwrite, hash the design file into
  the power record.

### 4. "Every simplification favours passing" is not literally true; no verdict depends on it

Gate target is 0.8208. Highest recorded power at a plausible effect is 0.465. In every record, power at the
plausible effect is bounded by the smaller of the Clark-West clause and the t above 3 clause, at most 0.547.

| Simplification | Direction found | Evidence (power at plausible effect) |
|---|---|---|
| Dropped spanning terms, lower `baseline_r2` | Mixed, tiny | credit-01 0.0931 to 0.5: 0.177 to 0.204. rates-01 B 0.0512 to 0.3: 0.391 to 0.394. fiscal-04 0.3111 to 0: 0.287 to 0.287 |
| Residualised predictor, `baseline_r2` set to 0 | Neutral | credit-02 at 0.8181: 0.162 vs 0.165. rates-03 A at 0.5025: 0.445 vs 0.447. rates-03 B at 0.096: 0.456 vs 0.465 |
| Full-baseline clause off | Favours passing | By construction (`src/round2/power.py:331-337`) |
| `innov_corr` 0 | Not uniform | rates-03 B: -0.5 gives 0.527, +0.5 gives 0.418 |
| `first_test` 120 months | Not the favourable end | rates-03 B: 60 gives 0.511, 240 gives 0.380. rates-03 A: 0.494 and 0.377 |
| Cycles limited to the scored span | Favours passing | Removing LOCO and subperiods entirely: rates-03 B 0.512 |
| Subperiod mapping | Matches the cards | Off by one index from finding 2 |
| Quarterly horizon as one grid step | Correct | Target is one quarterly step; non-overlap step 1 |
| `baseline_ar1` | Neutral | rates-03 B at 0.5: 0.465. rates-01 B at 0.5: 0.378 vs 0.391 |
| IVX on for credit-01 (AR(1) 0.9111, measured without the card's winsorising) | Against passing if the true value is at or below 0.9 | IVX off: 0.208 vs 0.177 |

- Most favourable stacks tested: rates-03 B with `first_test` 36, no LOCO, no subperiods: 0.588.
  fiscal_inflation-01 A with `first_test` 60, no IVX, no LOCO, no subperiods: 0.596. Both far below 0.8208.
- The sentence at `src/round2/designs.py:8-9` ("Dropping terms lowers measured spanning, which raises simulated
  power") is wrong as a general statement. Power at the plausible out-of-sample effect barely depends on
  `baseline_r2`.
- The MDE quoted as incremental population R-squared does depend on it: credit-02 0.142 at 0 against 0.086 at the
  measured 0.8181; credit-01 0.184 against 0.139 at 0.5; rates-01 B 0.040 against 0.0475 at 0.3. The MDE as median
  out-of-sample R-squared is stable (credit-02 0.124 against 0.125). The population-unit column and the equivalence
  bound in `reports/ROUND2_POWER.md` should say so.
- Monthly cards register no first-origin rule; 120 months is a director rule (`:26`). It should be written into the
  cards before any freeze.
- Blocking: no.

### 5. As-of rule: correct in substance, three deviations from the cards

- `latest_ref` (`src/round2/designs.py:52-60`) takes the largest reference month with `available_at` on or before
  each date. Correct. The quarterly HVS path (`:207-212`) is correct.
- (a) Multi-input predictors and baseline terms use the minimum reference month across all inputs (`:54-60`,
  `:215-219`). Cards rates-04, credit-01 and credit-02 register each input at its own latest month. Under the
  store's lag rule (about 82 days from the first of the month for CES, about 91 for CPI, rule `lag` on the rows
  before the release-calendar period) the two differ by one month at month end for roughly the first half of the
  sample. The stage-level `inputs` lists have the same effect on baseline terms (fiscal_inflation-03, credit).
- (b) `_series` keeps the row with the latest `available_at` per observation (`:36`). With revision rows this would
  date an observation by its last revision. Today all fourteen series have exactly one row per observation, so
  there is no effect.
- (c) Decision dates are midnight timestamps, so a release on the decision day is treated as unavailable.
  Conservative.
- (d) `n_origins` counts origins with no available predictor (`:224`): rates-03 has 1, rates-04 has 2, and
  rates-01 and rates-02 very likely have one each that finding 2 masks. The card sample starts are a month or two
  early for the store's availability rule. fiscal_inflation-01 Stage B reuses 749 origins although the GSW curve
  starts 1961-06 and the lagged return needs three more months. All of this favours passing and is immaterial.
- Blocking: no.

### 6. Card and design mismatches (none can change a verdict)

- Sample start and end, origin counts, horizons, plausible effects and subperiod names match all ten cards
  (checked by code for all fourteen designs).
- `src/round2/designs.py:149`: fiscal_inflation-03 `energy_rel` is energy minus all-items inflation. The card says
  energy minus core. Affects only `baseline_r2` (0.0006) and `baseline_ar1`.
- `:108-110`: rates-01 and rates-02 lagged target omits the card's one-sided seasonal term (disclosed in a comment,
  not in the provenance).
- No design applies the cards' winsorising. Not disclosed in the provenance. Only matters for the credit-01 IVX
  threshold (finding 4).
- Blocking: no.

### 7. Power log integrity: holds

- Fourteen records, fourteen log lines. Every sha256 matches. `test_id`, version, design and provenance in each
  record match the log and the design file. All records carry git sha 7dd2850.
- Versions per card: at most two (Stage B is logged as the card's v2 with lever
  `stage_b_test_of_same_card_initial_design`). Cap of five enforced at `src/round2/cli.py:47`.
- No record was modified or deleted in git; `cli.py:59-60` refuses to overwrite.
- Limits: records and log entered git in one commit, so git cannot show attempts made before it. The pre-fix CLI
  raised on the undefined `same_test` before writing, so it could not have left a record.
- `src/round2/power_summary.py:34-38` checks record against log but not log against record; a deleted record whose
  log line remains would pass the summary (`cli.py:39-41` catches it on that card's next run).
- Blocking: no.

### 8. `parse_hvs`: stricter than before, holdout safe, three silent-degradation gaps

- No check weakened. The old `except ValueError: continue` is now a raise (`src/ingestion/round2_misc.py:57-60`).
- Holdout: rows are parsed in memory, dropped at `:97` before the raw record is saved at `:98-99`; the full
  response is never stored, only its sha256; `write_source` drops and refuses again. Confirmed with a temp-root
  ingest of the synthetic workbook: raw record and store end at 2023-10-01, 8 holdout rows dropped.
- Fails closed on the six registered drifts and on four more I tried: a blank national value, a year row carrying a
  value, a second header row, a value outside 0 to 30.
- Accepted silently (`:46-78`, unclassified non-blank rows are skipped; no year-contiguity or recency check):
  quarter labels changed only from 2020 on (series ends 2019 Q4); a whole year block missing (gap); a file
  truncated after 1999. None can leak holdout data; each would leave a stale or gapped predictor.
- The live raw record (MANIFEST line 283, fetched 20:00:52Z) was produced by the pre-hardening parser. The hardened
  parser (modified 21:00:52Z) has not been run against the live workbook, and cannot be offline because only the
  filtered CSV is kept.
- Minor: a blank national value raises with the message "quarter row before any year row" (`:64-65`); a non-float
  cell type raises `TypeError`, not `SchemaDriftError` (`:57-60`); `breaks` at `:96` is computed after
  de-duplication, so it is always empty and unused.
- Blocking: no.

### 9. Tests: no weakening; protected files untouched

- `tests/test_pipeline_live_formats.py:163-164`: not a weakening. The fixture gained `CPI_U_NSA_SHELTER` and the
  assertion subtracts it, so the asserted set is the same eight Round 1 items as before, still by exact equality.
  `BLS_CPI` returning the Round 2 item would fail the test.
- `tests/test_pipeline_synthetic.py`: fixture extensions only, drawn from a separate generator. No assertion
  changed.
- `tests/test_schema_contracts.py`: adds six HVS drift cases and routes `bls_round2` through the labstat cases. The
  generic test body is unchanged.
- One assertion line changed in the whole diff (the one above).
- `round2/r3_junit.xml`: 308 tests, 0 failures, 0 errors, 2 skips (both pre-existing, in the protected files).
  Re-ran the changed files: 27 drift cases and 14 pipeline tests pass.
- `tests/test_known_answer.py`, `tests/test_leakage.py`, `governance/`, `approvals/`, `src/conductor/`,
  `src/gates/`, `templates/`, `.claude/`, `.github/`: no change between 25f31a6 and HEAD.
- Gap: no test asserts directly that the HVS raw record excludes holdout rows (it does).
- Blocking: no.

### 10. Hard-coded results and secrets: none

- No credential or token in the diff.
- `power_summary.py` writes render placeholders, not numbers. Its adversary verdict column matches the verdict lines
  of all twenty review files.
- Constants are design rules, not results: `FIRST_TEST_MONTHLY = 120`, `n_baseline=3`, `family_size=5`.
- `src/round2/designs.py:254-255` loads the whole store, GSW and H.15 rows included, then selects by series id. A
  filtered read would make target-freedom structural.
- `src/round2/cli.py:5` names `src/round2/design.py`; the file is `designs.py`.
- Blocking: no.

## Required fixes, in order

1. Finding 1: record a ruling on lagged Stage A outcomes in the spanning measurement, or route the builder through
   `checks.spanning` and regenerate. Before any freeze or Stage A run.
2. Finding 2: fix `decision_dates` (month end, second business day, holidays). Before reuse.
3. Finding 3: make the builder produce the residualised designs; no silent overwrite; hash design files.
4. Finding 4: correct the docstring and annotate the population-unit MDE column.
5. Finding 8: reject unclassified rows, require contiguous years and a recent last quarter; re-run against the live
   workbook.
