# Audit: Round 2 Wave R0 code: power gate, pre-target checks, trial ledger

Auditor: code and leakage auditor (independent, adversarial). Date: 2026-12-16.
Scope: `src/round2/power.py`, `src/round2/checks.py`, `src/round2/ledger.py`, `tests/test_round2_power.py`,
`tests/test_round2_checks.py`. I compared them with spec v4 sections 4, 5.1, 5.3, 5.5 and 5.6, SPEC.md section 7, `src/run.py`
(`evaluate_threshold`, `coefficient_inference`, `subperiod_signs`, `loco_table`, `loco_cw_size_checks`) and
`src/evaluation/inference.py`. I did not edit any code. My probe scripts are in `/tmp/aud/` (p1 to p5).

Test run: `.venv/bin/python -m pytest -p no:cacheprovider tests/test_round2_power.py tests/test_round2_checks.py`. All 17 tests
pass.

## Verdict: FAIL. Re-audit after the fixes.

The core of the simulator is correct and well built:
- The DGP is a one-period form, so each h-period target is an exact sum of one-period returns.
- The training rule is s <= t - h - 1, the same as run.py's `target_end(s) + embargo < t` with embargo 0.
- The vectorised OLS, Newey-West, Hodrick 1B and non-overlapping algebra match the audited functions replication by
  replication.
- The effect map recovers a planted incremental R-squared.
- power.py reads no data at all.

But the gate does not yet simulate the threshold the lab will actually apply. In one case it overstates power by a factor
of about 5. The contamination check misses Treasury target windows that Round 1 code did load. These must be fixed before
any card is labelled testable or untestable.

## Findings

### 1. BLOCKING: the non-overlapping regression in the simulator is not the one the real test runs (power.py:191-197)

- **Simulator:** selects every h-th origin (`sel = np.arange(d.nonoverlap_offset, N, h)`), so a monthly h = 3 design gets
  about N/3 observations.
- **Real test:** the only implementation is `src/run.py:887` with `inference.nonoverlap_ols` (inference.py:250ff). It uses
  ONE origin per calendar year in a registered month (`REGISTERED_METHODS` has `"nonoverlap_january"`), so it gets about
  N/12 observations.
- **Effect:** the "most conservative p" is the maximum over the methods, so the simulated `coef_t3` clause is far easier
  than the real one.

Evidence (`/tmp/aud/p2.py`): N = 480 monthly, h = 3, rho_x = 0.8, three baseline terms, spanning 0.3, two cycles, two
subperiods, family 3, 600 simulations. I re-ran the same draws with the annual selection.

| incremental population R2 | coef_t3, every 3rd origin | coef_t3, one per year | all clauses, every 3rd | all clauses, one per year |
|---|---|---|---|---|
| 0.06 | 0.44 | 0.052 | 0.40 | 0.048 |
| 0.10 | 0.79 | 0.14 | 0.76 | 0.135 |

**Fix:** decide which non-overlapping rule Round 2 registers, and make the simulator and the runner share it:
- Add `nonoverlap_step` to `R2Design`, with no default. It must equal the runner's rule (12 for the January regression,
  or h if the Round 2 runner switches to every h-th origin).
- Add a test that runs `inference.nonoverlap_ols` on one simulated replication with monthly dates and asserts the same p.

### 2. BLOCKING: the full-baseline clause is not simulated (power.py:15-27, 252-284)

- **Spec:** v4 section 5.4 makes promotion require "passing against the core baseline and keeping the registered sign,
  with out-of-sample R-squared not below zero, against the full baseline". Section 5.1 item 2 requires the power code to
  simulate "every clause".
- **Simulator:** `R2Design` has only the core baseline (capped at three terms) and `clauses()` has no full-baseline
  walk-forward.
- **Effect:** the Round 1 control set has eight to nine terms. With it, the extra estimation noise lowers the OOS
  R-squared of the augmented model, so this clause can only lower power. Leaving it out makes the gate more lenient than
  the threshold.

**Fix:**
- Add `n_full_baseline` and `full_baseline_ar1` / `full_baseline_r2` to the design. Leave the core cap of three in place;
  the full baseline has no cap.
- Simulate the second nested walk-forward (full vs full + x). Require OOS R2 >= 0 there, plus the sign of b in the
  full-sample OLS with the full baseline.
- Include both in `all`.

### 3. BLOCKING: `touched_target_windows` misses Treasury targets that Round 1 code loaded (checks.py:138-180)

The function reports `earliest_window_start = 1993-01-31` (`/tmp/tw.py`). It only reads target-named columns in the
CSV and parquet files that runs saved. Round 1 code computed and used Treasury excess returns over longer spans and then
dropped them before saving:

- **Final C1 replication.** `replication/final_H-rates_front_end-01/features.py:34,58,100-119` builds decision dates from
  1985 (`decision_dates(first_year=1985)`). It computes `rx12` and `rxbar` (the 12-month excess returns of 2- to 5-year
  zeros) for every date with a realized target, so from 1985. Only `panel.dropna(...)` (line 232) cuts the saved panel to
  2003+.
- **Shadow C1 replication.**
  - `replication/shadow_H-rates_front_end-01/shadow_replication.py:358-371,402-430` computes `rx12`, `arx_2to5` and
    `lag_rx12` for every quarter from 1990.
  - The registered sensitivity `cp_estimated_on_all_decision_dates_since_1990` (`cp_variant="long_history"`, lines
    616-618, 652-665, 938) regresses `arx_2to5` on forwards from 1990, so Treasury excess returns were used as a
    dependent variable from 1990.
  - Its result is in `replication/shadow_H-rates_front_end-01/metrics.json`.

So a card whose "untouched" segment ends in 1985 to 1992 passes `untouched_segment_ok` although those target windows
were loaded (and, from 1990, used). Spec v4 section 5.6 asks code to verify "from run logs" that segment (b) was never
loaded. A scan of saved panels is not that check.

The column heuristics are also wrong:
- **Maturity read as horizon.** `rx2`..`rx5` in the C1/C2 `features.parquet` are 12-month returns at maturities 2 to 5.
  They are read as 2- to 5-month horizons.
- **Lag column missed.** `rx_lag` (final C2 panel) is a lagged target but is not recognised as one (only the prefix
  `lag_` is checked), so its window start is 12 months late.
- **Target columns not matched.** `arx_2to5`, `avg_rx_2_5`, the return legs `d1..d4` / `e1..e4` and the `y` column of
  `oos_forecasts.csv` are not matched at all.

**Fix:**
- Add a static, hand-verified register `round2/round1_target_loads.yaml` covering every Round 1 script and run. Give
  file, line, series and date span: 1985-01 onward for final C1, 1990-Q1 onward for shadow C1. Take the minimum over
  that register and the file scan.
- Match target columns by an explicit list per file, not by the `rx` prefix.
- Have `test_round1_touched_windows_found` assert `earliest_window_start <= 1985-03-29` (the first 1985 decision date)
  rather than only "not None".
- Consider also treating the zero-curve yield panels (y1, y2 and the forwards from 1990 in shadow C1, from 1994 in
  final C2) as target-revealing, because a Round 2 h-month excess return on those maturities is a function of them.

### 4. BLOCKING: the spanning check reads targets when the core baseline holds the lagged target (checks.py:1, 78-92)

- **The check:** spec v4 section 5.4's default core baseline contains the lagged target. `spanning()` regresses the
  predictor on whatever core and full baselines it is given, and the module docstring states that none of these
  functions reads target values.
- **Why that is a target read:** the lagged target over the development dates is the realized h-month return series. For
  pre-2001 dates that is the untouched segment. `touched_target_windows` itself counts `lag_rx*` columns as touching the
  window.
- **What it leaks:** the R-squared of a persistent predictor on the lagged return already reveals the predictor-return
  co-movement in the untouched segment before the test.
- **Same issue in the power gate:** `baseline_r2` and `baseline_ar1` must not be estimated on the lagged-target column
  over that segment.

**Fix:** either drop target-derived baseline columns from `spanning()`, or refuse them (pass a list of target-derived
names and raise). Report the spanning R-squared on the non-target baseline terms, plus a separate value computed only on
the author-known 2001 to 2023 segment if one is wanted. Say so in the docstring and the card record.

### 5. BLOCKING: a re-parameterisation through a listed related concept is not refused (checks.py:46-59)

`round2/closed_hypotheses.yaml` lists `low_wage_earnings_growth_gap` and `low_wage_wage_growth_gap` as related to C1's
concept, and `income_weighted_inflation_gap` as related to C2's. A card with a related predictor concept, the same target
concept and the same horizon is exactly "same predictor concept, same target, same horizon, with changed details". The
code only flags it. Any non-empty `reparameterisation_statement` lets it through.

Evidence (`/tmp/aud/p5.py`): `low_wage_earnings_growth_gap` / `treasury_zero_excess_return_2y_over_1y` / 12 with
statement "x" returns `refused: False`.

**Fix:** treat `pc == c.predictor_concept or pc in c.related_predictor_concepts` as the same concept for the refusal
triple. Keep the statement-plus-adversary route for the softer cases (same concept with a different target or horizon;
same target and horizon with a different concept).

Related NON-BLOCKING defect: the triple check also refuses the reversed-sign version of C1 that spec section 4 allows as
an exploratory author-informed card. Evidence: the same triple with `reversed_sign_of` and `author_informed=True` gives
"refused". Exempt `reversed_sign_of == c["id"]` from the triple refusal, and keep the `author_informed` and exploratory
caps.

### 6. BLOCKING (one-line fix): the Holm family size defaults to 3 (power.py:54)

- **Spec:** section 5.5 says the family starts at two (C1 and C2 at their recorded p-values) and grows with each Round 2
  confirmatory test, up to three. The largest family Round 2 will face is therefore 5. Section 5.1 item 2 requires the
  simulation "at the family size Round 2 will face".
- **Code:** the default of 3 is lenient. Probe p2 shows `wf_cw` power falls by 4 to 6 points between family 3 and 5.
- **Fix:** make `family_size` a required field, or default it to 2 + `MAX_CONFIRMATORY_R2` = 5. Record in the output how
  it was chosen.
- **Wiring gap outside the reviewed files:** `src/run.py:677-680` (`_family_size`) still counts only
  `hypotheses/registry.csv`. Round 2 tests go to `hypotheses/registry_r2.csv` (ledger.py:19), so the real Holm step would
  not grow either.

### 7. NON-BLOCKING: the size adjustment conditions on OOS R2 > 0; the real p does not (power.py:287-299)

- **Real p:** `inference.size_adjusted_cw_p` (inference.py:929-949) uses p_sim = (1 + #{t0 >= t}) / (1 + n) over ALL null
  draws, and compares max(p_normal, p_sim) with alpha.
- **Simulator:** raises the critical value only if the JOINT size (t0 > nominal and r0 > 0) exceeds alpha, and takes the
  quantile among draws with r0 > 0. There is also an off-by-one: floor(alpha n) against the real (1 + #)/(1 + n).
- **Size in practice:** both are lenient in principle. In four designs (probe p1, 2000 simulations) the gap was at most
  0.5 percentage points of power, because t0 above about 2 almost always comes with r0 > 0.
- **Fix:** compute the critical value exactly as the real rule does: crit = max(nominal, the smallest t with
  (1 + #{t0 >= t}) / (1 + n) < alpha), with no conditioning.

### 8. NON-BLOCKING: the Stambaugh-corrected sign clause is omitted (power.py:198-200)

When persistence is required (AR(1) > 0.9), `evaluate_threshold` (run.py:953-957, 1105-1110) also requires the
Stambaugh-corrected sign. The simulator adds IVX only.

Under b > 0 with t > 3 this rarely binds, but it is a clause of the threshold. Add `stambaugh_bias_correction` on the
same r1 and x when `use_ivx` is true.

### 9. NON-BLOCKING: the leave-one-cycle-out deletion is by origin, not by target window, and keeps first_test (power.py:52, 221-226, 133-135)

- **Deletion:** the real default `drop="window"` (run.py:1024-1027) deletes every origin whose target window overlaps the
  cycle, which is h more origins before the cycle. The simulator deletes [a, b) as given. Effect in probe p2: about 1 to
  2 points of `loco` power.
- **first_test:** the real reduced design recomputes `first_test` through `design_from_dates`. The simulator keeps it, so
  a cycle inside the early training window leaves near-singular training sets (the solve is regularised by 1e-10 only).
- **Fix:** take cycles as dates and convert them with the same `drop` rule and the same `design_from_dates`, or at least
  extend `a` by h-1 and validate the minimum training size per scored origin.

### 10. NON-BLOCKING: the pass decision ignores the Monte Carlo margin that the MDE uses (power.py:371, 419)

The MDE needs simulated power >= 0.8 + z * SE (0.833 at 400 simulations), but `passes_power_gate` uses the raw
point estimate >= 0.8. A card can therefore "pass" while its reported MDE lies above its plausible effect.

**Fix:** use the same `target` for the pass decision, or require `plausible >= mde` in population terms. Report both.

### 11. NON-BLOCKING: mapping a literature OOS R-squared to this design's median OOS R-squared can flatter the card (power.py:405-418)

- **How it maps:** the plausible OOS R2 is matched to the population effect whose median simulated OOS R2 IN THIS DESIGN
  equals it. The shrinkage from population to OOS R-squared depends on the design (sample length, first origin, number
  of terms).
- **Why that flatters:** when the source study had a longer or cleaner design than the card, the mapped population
  effect is too large, and power is overstated.
- **Fix:** also report power at population incremental R2 = plausible OOS R2. That conservative bound needs no design
  translation. Gate on the smaller of the two, or require the card to state which reading its source supports.
- **Small point:** the bisection returns the upper end `c` (slightly lenient, about 1e-4).

### 12. NON-BLOCKING: other spec items in section 5.1 are not enforced in code

- **Newey-West and Clark-West lags** are fixed at ceil(1.5 h) (power.py:84-85). The real run uses the registered
  `inference.nw_lags` and `walk_forward.cw_lags`. Make them design fields taken from the card config.
- **Item 1:** a plausible effect above 0.05 at h <= 3 needs explicit justification. Not flagged.
- **Design versions:** at most five per card, each logged with its power result. Not implemented anywhere
  (`grep design_version` finds nothing). A power-run log with the cap belongs next to the ledger.
- **Untouched-segment sign (section 5.6):** must be a registered subperiod. `R2Design` does not require it. Add an
  `untouched_segment` field that is always included in `subperiods`.
- **Grid top:** for h > 1 the DGP cannot reach a population R2 of 0.9 (`max_incremental_r2`, e.g. 0.557 in probe p3), so
  the grid stops there. The output records `grid_top` and `mde_reached` but not why it stopped. Add a
  `grid_stop_reason`.
- **Two-stage design:** Stage B runs only if Stage A passes. Stage B's effective power is P(A passes and B passes). The
  report should say whether the gate is per stage or joint.

### 13. NON-BLOCKING: checks.py, smaller issues

- **`untouched_segment_ok` (183-187)** compares the card's segment end with the earliest touched window start. It should
  compare the segment's last TARGET END (last origin + horizon).
- **`regime_support` (117-118)** counts every one-period switch as an episode, so a flickering regime gets many
  "episodes". Require a minimum episode length or gap, or count episodes on dates rather than positions (the dropna can
  also join non-adjacent dates).
- **`composition` and `timing_check`** do what the spec says. `timing_check` compares lags after the period end without
  the reference period's length (a quarterly predictor against a monthly aggregate). Record the reference frequency in
  the row.

### 14. NON-BLOCKING: ledger.py

- **Seeding is correct:** it seeds from the four counted Round 1 run directories, and `round2/trial_ledger.csv` holds
  trials 1 to 4.
- **`kind` is not validated (line 76).** Any kind other than the literal "exploratory" (e.g. "exploratory_variant")
  bypasses the 3-per-card and 12-in-total caps. Validate against an enum (stage_a, stage_b, exploratory, diagnostic).
- **`register` checks the confirmatory cap with `r["confirmatory"] == "True"` (lines 104-105).** A row written as "true"
  or 1 escapes it. Normalise to bool on write and read.
- **Missing checks:**
  - `add_trial` does not check that a confirmatory trial's test is in `registry_r2.csv`.
  - Exploratory runs are not checked against a per-card list made before any target load (spec section 5.5).
- **No lock:** read-then-append has no file lock. That is acceptable for one runner; note it.

### 15. NON-BLOCKING: the tests are partly tautological

Real known-answer tests (good):
- `test_vectorized_matches_loop_implementation` checks the vectorised CW t, OOS R2, Newey-West, Hodrick 1B (by zero
  padding into `hodrick_1b`) and the non-overlapping p against the audited functions and per-origin OLS.
- `test_target_is_exact_sum_of_one_period_outcomes`.
- `test_effect_map_recovers_planted_incremental_r2`.
- `test_planted_effect_detected_at_simulated_rate`. It covers only the `wf_cw` clause, and the critical value comes from
  the simulator itself.

Tautological:
- **`test_null_size_of_full_threshold` (test_round2_power.py:128-134).** The critical value is size-adjusted on the same
  null draws, so `wf_cw` <= level holds by construction. `all` <= `wf_cw` always. Test size on FRESH draws with the
  stored critical value.
- **`test_power_gate_reports_mde_and_equivalence_bound` (137-143)** only restates the code's own definitions
  (passes == power >= 0.8; bound == MDE). It should check the MDE against an independent loop simulation at the reported
  MDE (power within MC error of the target) and the MC-margin rule.

Missing tests:
- the `coef_t3` rate on fresh draws;
- the IVX path (every test sets `ivx=False`);
- the LOCO critical values and the sign of the reduced data;
- the plausible-effect mapping;
- grid extension to the top.

`test_round2_checks.py`:
- the closed-hypothesis tests do not cover the related-concept case of finding 5 or the reversed-sign C1 case;
- `test_round1_touched_windows_found` (lines 84-88) would pass with the 1993 answer that finding 3 shows is wrong.

## What I checked and found correct

- **DGP:** r_s = (b/h) x_s + eps_s with Var(eps) = 1/h. y_t = sum of r_t..r_{t+h-1} = b z_t + e_t with Var(e) = 1. The
  innovation correlation is placed correctly: eps_s goes with the innovation of x_{s+1}. Verified by the exact-sum test
  and by reading the code.
- **Training window:** `last = pos - h - 1` uses only origins whose h-period target is realized by t - 1, the same as
  run.py with embargo 0. Excluded origins carry zero weight in training and are not scored. The HAC pairs forecasts by
  grid position.
- **Algebra:** Newey-West (Bartlett, no small-sample factor), Hodrick 1B (demeaned null, edge weights, bread from the
  overlapping regression) and the classic non-overlapping SE with Student t match `inference.py`.
- **IVX:** the call uses the one-period, univariate form, as Round 1's persistence spec does.
- **coef_t3:** the normal-equivalent t of the largest p > 3 implies the Holm level for the sign p for any family of 37
  or fewer.
- **The Holm step on Clark-West:** alpha / family size is the first, strictest step. It is sufficient, and the right
  conservative choice while C1 and C2 carry large recorded p-values.
- **effect_map / incremental_r2 / beta_for:** the projection algebra is correct, including the cross moments when
  innov_corr is not 0. `max_incremental_r2` is the right ceiling.
- **The MDE search** (grid, then bisection, with the MC-adjusted target) is correct given the clauses.
- **No target reads in power.py:** it does no file I/O. checks.py reads Round 1 target columns only to find their
  non-missing dates in author-known files.

## Re-audit (R0, commit 98396bd)

Auditor: code and leakage auditor (independent). Date: 2026-12-16. Scope: `git diff 195770f 98396bd -- src/round2 tests
round2`, plus `src/run.py`, `src/features/{design,curve}.py`, `src/models/walkforward.py`, `src/evaluation/inference.py`
and the Round 1 replication scripts, read to check the register. I did not edit code. Probes are in `/tmp/aud2/` (q1 to q4).
I computed no target values. In particular, I did not rebuild any pre-1984 curve feature.

Test run: `.venv/bin/python -m pytest -p no:cacheprovider tests/test_round2_power.py tests/test_round2_checks.py`.
All 23 tests pass.

### Verdict: FAIL (4 blocking findings; the power simulator itself now passes)

The power-gate fixes are correct. Six things were checked and hold:
- the registered non-overlap step;
- the full-baseline clause;
- the critical value. It matches `size_adjusted_cw_p` exactly (probe q1).
- the Stambaugh sign;
- the Holm family default of 5 for a design with three tests;
- the Monte Carlo margin on the pass decision.

Four problems remain blocking. Each is in the governance code, or in a default that the governance code contradicts:
- **R-B1.** The untouched-segment register misses the Round 1 main pipeline.
- **R-B2.** The reversed-sign exemption lets a sign flip of C2 through.
- **R-B3.** The Holm family default does not match what the registry allows.
- **R-B4.** The cap on design versions can be evaded.

### Status of the prior findings

| # | Prior finding | Status | Evidence |
|---|---|---|---|
| 1 | non-overlap rule | RESOLVED in the simulator; the runner still owes it | `nonoverlap_step` is a required field (power.py:49), validated `>= horizon` (73-74), and used at 230. The Round 2 runner does not exist yet, so the requested equivalence test against the runner's function cannot exist yet. `inference.nonoverlap_ols` only does one origin per year. See R-N1. |
| 2 | full-baseline clause | RESOLVED, but off by default | power.py:139-151, 278-279, 331-337. OOS R2 >= 0 and the full-sample sign with core + extra terms are included in `all`, and the test shows the clause binds. But `n_full_extra` defaults to 0, which silently turns the clause off (R-N3). |
| 3 | missed Treasury target loads | PARTLY RESOLVED; new gap | The register now has final C1 (1985) and shadow C1 (1990), and the test asserts <= 1984-01-31. The Round 1 main pipeline is missing (R-B1). Columns are still matched by prefix: `r1q`, `d1..d4`, `e1..e4`, `piece1..4` and `y` are not matched. Those fall inside spans already covered, so they do not change the minimum. |
| 4 | spanning read the lagged target | RESOLVED for listed names | checks.py:80-91 refuses columns whose names start with `lag_target`, `lag_rx`, `rx` or `lag_y`. This is a deny-list: a CP-type factor fitted on realized returns passes (R-N6). |
| 5 | related-concept re-parameterisation not refused | RESOLVED; new hole | checks.py:47-53. Related concepts now count as the same concept. The new reversed-sign exemption admits a sign flip of C2 and never checks that the sign is reversed (R-B2). |
| 6 | Holm family default 3 | RESOLVED as specified, but see R-B3 | power.py:57 defaults to 5 and validates >= 2. `src/run.py:_family_size` still counts only `hypotheses/registry.csv`; the Round 2 runner must count `registry_r2.csv`. |
| 7 | size adjustment conditional, off by one | RESOLVED | power.py:341-354. Probe q1: for n in {99, 400, 800, 999, 1000, 1500} and alpha in {0.05, 0.01}, the simulated critical value equals the smallest t that `size_adjusted_cw_p` rejects, with no null draw between them. With n = 50 at alpha = 0.01 it gives inf, which is correct: (1 + 0)/(51) > 0.01. One residual difference: non-finite null t's count in n here but are dropped by the real p. That is lenient, and only matters if `_cw_t` returns NaN. |
| 8 | Stambaugh sign | RESOLVED | power.py:239-241: corrected slope of the h-period target on x alone, p = 0 if > 0, else 1. This is the same univariate form and sign convention as run.py:953-961. Probe q4: share passing is 1.0 at b = 0.5, 0.0 at b = -0.5, and 0.60 at b = 0 (OLS: 0.65). Not covered by any test (every test sets `ivx=False`). |
| 9 | LOCO by origin, first_test kept | PARTLY RESOLVED | Window deletion and the re-applied first-origin rule now exist. The deletion is still one origin short of run.py (R-N2). The first-origin rule counts raw included origins, not the registered rule (R-N2). |
| 10 | Monte Carlo margin on pass | RESOLVED | power.py:476. |
| 11 | plausible-effect mapping | PARTLY RESOLVED | The conservative bound (power at population R2 = plausible OOS R2) is reported (477, 486). The gate does not use it, and no field records which reading the card's source supports. Bisection still returns the upper end. |
| 12 | other section 5.1 items | MOSTLY OPEN | See the list below the table. |
| 13 | checks.py small issues | OPEN | `untouched_segment_ok` still compares the segment END date, not its last target end (checks.py:195-199). `regime_support` and `timing_check` are unchanged. |
| 14 | ledger | PARTLY RESOLVED | See the list below the table. |
| 15 | tautological tests | PARTLY RESOLVED | See the list below the table. |

Detail for 12:
- **Design versions:** now logged by `lab2 power`, but see R-B4.
- **Newey-West and Clark-West lags:** still fixed at ceil(1.5 h) (power.py:95-97).
- **Plausible effect above 0.05 at h <= 3:** not flagged.
- **Untouched-segment subperiod:** not a required field.
- **`grid_stop_reason`:** not added.
- **Two-stage power (per stage or joint):** not stated.

Detail for 14:
- **Resolved:** `kind` is checked against an enum (ledger.py:75-78). `confirmatory` is lower-cased on read (110-111).
- **Still open:**
  - "1" is not read as true.
  - `kind="exploratory"` with `confirmatory=True` is accepted.
  - `add_trial` still does not check `registry_r2.csv`.
  - There is still no per-card exploratory pre-list.
  - Diagnostics have their own cap of 3. Spec section 6 calls them exploratory, so whether they also count toward the total of 12 should be ruled.

Detail for 15:
- **Fixed:** null size is now tested on fresh draws. There is a real-p critical-value test and an MDE crossing test.
- **Still missing:** tests for the IVX and Stambaugh path, `coef_t3` on fresh draws, the plausible-effect mapping, and grid extension.
- **Encodes the off-by-one:** `test_loco_deletes_target_windows...` asserts `m[a - h]` is kept, which is the off-by-one of R-N2.

### Judgment on the design choice: non-overlapping regression on every h-th origin

**Acceptable under v3 section 7.** v3 section 7 requires "a non-overlapping regression" next to Newey-West and Hodrick,
and reporting the most conservative. Sampling every h-th origin is the textbook non-overlapping regression:
- consecutive targets (t, t+h] and (t+h, t+2h] are disjoint;
- the classic OLS standard error and Student-t reference are valid under the null in that sample.

The Round 1 annual-January rule was a C1/C2 design choice, not a requirement of v3. Round 2 cards are new tests, so
changing the rule re-opens no closed test. The step also gives about N/h observations rather than N/12. That is a gain
in honest power, not a loophole, because the max over NW, Hodrick 1B and IVX still applies.

Conditions:
- **(a)** `nonoverlap_offset` is a researcher degree of freedom (h choices). It must be registered in the card and the
  registry row before any target load. Today it silently defaults to 0 (power.py:66) and is not a registry field
  (ledger.py:22-25).
- **(b)** The runner must check non-overlap on calendar target ends, as `nonoverlap_ols` does. It must also have the
  equivalence test the prior audit asked for: one simulated replication with monthly dates, the same p from the
  simulator and from the runner's function.
- **(c)** `nonoverlap_step` > h must be refused unless registered, so that the step cannot be tuned.

### Findings

#### R-B1. BLOCKING: the register misses the Round 1 main pipeline, which computed realized 12-month excess returns from about 1961

Files: round2/round1_target_loads.yaml:4-19; checks.py:187-189. Evidence (static reading):

- **Every Round 1 run built features from 1960.** All four counted runs (C1, C2, C1x_h15, C2x_residual_core) have
  `sample_start: null`. So `src/run.py:469-471` builds features for every quarterly decision date from `1960-01-01`
  through `build_features` (src/features/design.py:38-43).
- **That includes the lagged target.** For GSW runs, `curve.features_at` (src/features/curve.py:112-128) computes
  `lag_rx12 = 2 y2(s) - y1(e) - y1(s)`, the REALIZED 12-month excess return ending at the decision date, whenever a curve
  row exists 12 months earlier. C1x_h15 does the same from H.15 (src/features/curve_h15.py:38).
- **Pre-1960s history is available as of the decision date.** GSW history is reconstructed with
  available_at = obs date + 14 days + 1 (src/ingestion/frb_gsw.py:11, sources.yaml:222). So the point-in-time series
  returns 1961 data at 1962 decision dates.
- **The span.** `lag_rx12` was therefore computed for decision dates from about 1962-07. Its windows start at about
  1961-07, the start of GSW, and (for H.15) at the first 2-year CMT date.
- **The trim.** The values were discarded when the sample was cut to the first complete date (2003-01 or 2001-04;
  run.py:479-485, log.txt "sample 2003-01-31 to ...").

By the register's own convention, this counts:
- it counts the final C1 replication's computed-then-dropna'd rx12 from 1985;
- it counts lagged-target columns;
- its footnote treats GSW yields at decision dates as target-revealing, while claiming "the spans above already cover
  them". That claim is false: the main pipeline read GSW yields at every decision date from 1961.

Under that convention the earliest touched window is about 1961, and no GSW-based untouched segment exists.
`touched_target_windows` reports 1984-01-31, and `test_round1_touched_windows_found` asserts that
`untouched_segment_ok("1960-12-31")` passes.

Fix:
- **The director rules on one standard, in writing.** Either:
  - **(i)** "computed in memory" counts. Then add the main pipeline to the register (run.py `prepare` ->
    `build_features` -> `curve.features_at` / `curve_h15.features_at`; span from the first GSW or H.15 row), and record
    that no GSW-era untouched segment exists for 2-year-over-1-year returns. Or:
  - **(ii)** only values that entered an estimation, a saved file or a log count. Then re-derive every register entry
    under that rule. Shadow C1's long-history CP regression from 1990 stays. Final C1's 1985 rx12 probably drops out.
    Check whether its CP or MDE code used pre-2003 rows.
- **Either way, make the register complete** for every Round 1 code path, including `src/run.py` and every
  `prepare()` caller (preflight and MDE runs).
- **Fix the test.** Change the assertion that 1960-12-31 is untouched to follow the ruling.

Smaller register points:
- The final C1 entry says 1984-01-31 "lagged target reaches back one year". In fact `lag_rx` at 1985-01 is NaN, because
  rx12 exists only from 1985-01-31 (features.py:100-119), so the true start is 1985-01-31.
- Shadow C1's `lag_rx12` at 1990 is also NaN, so 1990-01-31, not 1989-01-31.
- Both are conservative but mislabelled.
- The shadow C2 (1994-01 onward, lag from 1993-01) and final C2 entries check out: build_panel.py:345-362 keeps only
  t > first CE date, and the saved panels hold every computed row.

#### R-B2. BLOCKING: the reversed-sign exemption admits a sign flip of C2 and never checks that the sign is reversed (checks.py:49-50, 62-68)

**Spec section 4:** no sign flip of any closed test. A reversed-sign version is allowed for C1 ONLY.

**Code:** exempts the refusal triple for any closed id named in `reversed_sign_of`, and nothing compares the card's sign
with the closed test's sign (`closed_hypotheses.yaml` has no `sign` field).

Evidence (`/tmp/aud2/q2.py`):
- **C2 flip:** C2's exact triple with `reversed_sign_of: H-fiscal_inflation-02` and `author_informed: True` gives
  `refused: False`.
- **C1 same sign:** C1's exact triple, same sign, labelled `reversed_sign_of: H-rates_front_end-01`,
  `confirmatory_candidate: True` and `tested_on_unseen_data_only: True` (self-declared) gives `refused: False`.

Fix:
- **Limit the exemption to C1:** allow it only for the C1 entries (`H-rates_front_end-01` and its C1x_h15 row).
- **Check the sign:** add `sign` to each closed entry, and require `round2.sign` to be the opposite.
- **Check unseen-only in code:** derive `tested_on_unseen_data_only` from the card's registered sample end against
  `touched_target_windows` (after R-B1), not from a self-declared flag.
- **Tests:** add a test for each case above.

#### R-B3. BLOCKING (one line or a ruling): the Holm family default of 5 contradicts the registry, which allows several confirmatory tests per card (power.py:57; ledger.py:110-111)

- **Registry:** `register` caps distinct confirmatory CARD ids at 3, and the registry has a `stage` column.
- **Two-stage design:** spec section 5.2 makes the rates design two-stage, with both stages registered.
- **Holm family:** spec section 5.5 counts every confirmatory TEST.
- **So:** three two-stage cards give a family of 2 + 6 = 8, not 5. The default makes the gate's Holm level alpha/5 =
  0.010 where the runner would face 0.00625.

Fix, one of:
- **(a)** Cap registered confirmatory TESTS at 3 in `register`.
- **(b)** Make `family_size` required and compute it as 2 + the confirmatory tests the frozen plan allows (up to 8).
- **(c)** The director rules a documented gatekeeping procedure for Stage A -> Stage B with its own FWER argument.
  Record which rule applies in the power record.

#### R-B4. BLOCKING (small): the design-version cap is per test id, not per card, and can be evaded (cli.py:36-42)

- **Spec section 5.1:** caps design versions "per card" at five.
- **`run_power`:** counts versions by `test_id` within the card directory. A new `test_id` string restarts the count and
  skips the `--lever` requirement.
- **Records:** they are plain files. Deleting one lowers the count, and `v{n}` with n = len(prior) + 1 can then
  overwrite an existing record.

Fix:
- Count all versions under the card, or 5 per registered stage if the director so rules, with stage ids from a fixed
  list.
- Require `--lever` for every version after the first of the card.
- Refuse to overwrite an existing file.
- Append each record's hash to an append-only log, such as the ledger or a committed index.

#### R-N1. NON-BLOCKING: the runner must share the non-overlap rule, and the offset must be registered (power.py:49, 66; ledger.py:22-25)

See the judgment above. When the Round 2 runner is written:
- implement the every-h-th-origin regression with calendar non-overlap checks;
- add the simulator-runner equivalence test;
- make `nonoverlap_offset` (and `nonoverlap_step`) registry columns.

The power.py comment refers to `src/round2/engine.py`, and cli.py:5 to `src/round2/design.py`. Neither file exists.
Until `design.py` exists, `predictor_ar1`, `baseline_ar1`, `baseline_r2` and the cycle positions are hand-entered JSON
with self-declared provenance. Spec section 5.1 says "computed by code".

#### R-N2. NON-BLOCKING: the window deletion is one origin short of run.py, and the first-origin rule is approximated (power.py:155-163, 264)

- **run.py's rule:** deletes t with `idx <= end and target_end(t) >= start`, i.e. positions [a - h, b - 1].
- **The simulator:** deletes [a - h + 1, b). Origin a - h ends its target exactly at date a, inside the cycle, and is
  kept.
- **Probe q3:** monthly h = 3, cycle 2005-01-01 to 2005-12-31. Real: 15 origins deleted from position 57. Simulator: 14,
  from 58.
- **The test encodes it:** `test_loco_deletes_target_windows...` asserts `m[a - h]` is kept.

Fix:
- `m[max(0, a - h):b] = False`;
- better, take cycles as dates and apply `wf.target_end_dates` exactly as `leave_one_cycle_out` does.

`first_scored` uses a raw count of included training origins. The registered rule (e.g. `min_nonoverlapping_rule`)
counts non-overlapping origins, and possibly conditional ones. Compute the reduced designs' first scored origins with
`wf.design_from_dates(exclude=...)`, as `run.py:loco_cw_size_checks` does, and pass them in.

#### R-N3. NON-BLOCKING: the full-baseline clause is off unless asked for, and validation ignores its size (power.py:58, 81-82)

- **Default:** `n_full_extra = 0` silently drops the clause.
- **Fix for the default:** make it required, like `nonoverlap_step`, or refuse 0 unless the card states that it has no
  full baseline.
- **Validation:** `validate` checks training size only against the core (`n_baseline + 3`). Probe q4 passes validation
  with 7 training origins and 12 full-baseline regressors (the solve is regularised only by 1e-10).
- **Fix for validation:** add `n_full_extra` to the minimum-training check.

#### R-N4. NON-BLOCKING: the gate's null comes from a different simulator than the runner's

The real `size_adjusted_cw_p` will use `inference.cw_null_t(WalkForwardDesign)`. The gate's critical values come from
the R2 DGP. The Round 2 runner should draw its simulated null from `FullThresholdSim` at b = 0 with the registered
design and seed (or show the two agree), so that the gate and the test use one null.

#### R-N5. NON-BLOCKING: the conservative bound is reported but not gated (power.py:474-486)

Finding 11's fix asked to gate on the smaller of the mapped and conservative power, or to record which reading the
source supports. Add a `plausible_reading` field and gate on it.

#### R-N6. NON-BLOCKING: the spanning refusal is a name deny-list (checks.py:80-91)

- **What it misses:** a Cochrane-Piazzesi-type factor whose loadings are fitted on realized excess returns. That factor
  is in the Round 1 control set (`cp`) and is a default core-baseline term.
- **Name collisions:** names like `rx` prefixes collide with any non-target column of that name.
- **Fix:** require the caller to pass each baseline column with a declared provenance (target-free, or fixed-loading
  CP), and refuse anything else.
- **Record the reduced set:** when the full baseline is checked with `lag_rx12` and `cp` removed, record the set of terms
  actually used in the card record.

#### R-N7. NON-BLOCKING: ledger edge cases (ledger.py:75-81, 110)

- `kind="exploratory"` or `"diagnostic"` with `confirmatory=True` is accepted.
- `confirmatory` values such as "1" escape the cap.
- Diagnostics are not counted toward the exploratory total of 12. Rule on it, since spec section 6 calls them
  exploratory.
- There is still no file lock (acceptable with one runner).

## Third audit (R0, commit 91172d4)

Auditor: code and leakage auditor (independent). Date: 2026-12-16. Scope: `git diff 98396bd 91172d4`, the rulings
round2/decisions/R0_untouched_segment_ruling.md and R0_family_and_versions.md, src/run.py `prepare`,
src/models/walkforward.py `leave_one_cycle_out`, and the Round 1 replication scripts, read again to check the register.
I did not edit code or change git state. I computed no target values.

Test run: `.venv/bin/python -m pytest -p no:cacheprovider tests/test_round2_power.py tests/test_round2_checks.py`.
All 24 tests pass.

### Verdict: PASS WITH FIXES (3 small blocking fixes; no new bug in the power simulator, the ledger or the register)

| # | Re-audit finding | Status |
|---|---|---|
| R-B1 | register misses the Round 1 main pipeline | RESOLVED by ruling R0-1, and the code enforces it. The main pipeline is in the register as `computed_in_memory_only` from 1959-01-31. `touched_target_windows` leaves it out of the minimum (still 1984-01-31) and reports it as `computed_in_memory_only_from`. I checked the register against the scripts. run.py:468-485 trims `feats` to the first complete date before any estimate, and `preconditions` and the MDE get `sample`, not `feats`. The final C2 replication grid starts in 1988, but its rows and saved panel start in 1994-01 (rx_lag from 1993-01), and the file scan covers that. No missing load found. |
| R-B2 | reversed-sign exemption admits a C2 flip and never checks the sign | MOSTLY RESOLVED. The exemption is limited to C1, and the sign is compared. A C2 flip is refused, and so is a C1 card with the same sign. Two holes remain: T-B1 and T-B2. |
| R-B3 | Holm family of 5 vs the registry | RESOLVED by ruling R0-2. ledger.py:110-114 caps confirmatory TESTS at 3, so the family is at most 5, which equals `R2Design.family_size`. |
| R-B4 | design-version cap evadable | PARTLY RESOLVED. The new code counts versions per card, requires `--lever` after a card's first version, refuses to overwrite a record, and appends hashes to a log. Two problems remain: the cap is double the spec's, and the per-test sub-cap can be evaded (T-B3). |

Checks of the fixes:
- **LOCO window deletion (power.py:264): correct.** Cycles are half-open grid positions [a, b). run.py and
  `wf.leave_one_cycle_out(drop="window")` delete t with `t <= end` and `target_end(t) >= start`, i.e. positions
  a - h to b - 1. `m[max(0, a - h):b] = False` is exactly that. The test now asserts that `m[a - h]` is deleted and
  `m[a - h - 1]` is kept.
- **Chained comparison (checks.py:49-50): correct.** `x == "H-rates_front_end-01" == id` matches both C1 rows, since
  the C1x_h15 id splits to the same string.
- **Ledger cap: correct.**
- **Append-only log: fails closed.** If the append fails after the record is written, the counts disagree and
  `lab2 power` stops.

### Findings

#### T-B1. BLOCKING (one line plus a ruling sentence): the "unseen data only" check for a confirmatory reversed-sign card compares the sample END date, not the last target window, and treats "estimation-untouched" as "unseen" (checks.py:70-76, 207-211)

- **The date test.** `untouched_segment_ok(sample_end)` passes when `sample_end` < 1984-01-31. Probe: a confirmatory
  reversed-sign C1 card with h = 12 and `sample_end = "1983-12-31"` passes (`refused: False`). Its last target window,
  1983-12 to 1984-12, overlaps the estimation-touched windows that start 1984-01-31.
- **This finding is now load-bearing.** It was finding 13 and was non-blocking. Since 91172d4, this check decides
  whether a reversed-sign card may be confirmatory.
- **The ruling.** Ruling R0-1 itself says the pre-1984 segment is "untouched by any Round 1 estimate, not 'unseen'".
  Spec section 4 lets a reversed-sign card be confirmatory only on "data the lab has not seen".
- **The mismatch.** The code uses the untouched segment as that unseen data. The ruling does not say that this is
  allowed.

Fix:
- In `untouched_segment_ok`, compare the last target end, `sample_end + horizon_months` (or the calendar target end of
  the last origin), with `earliest_window_start`. Pass `horizon_months` from the card.
- Add a test: h = 12 and `sample_end` = 1983-12-31 must be refused.
- The director adds one sentence to R0-1. The sentence either:
  - (a) states that "not seen" in spec section 4 means the estimation-untouched segment; or
  - (b) restricts confirmatory reversed-sign cards to forward data only.
  The code then follows the sentence.

#### T-B2. BLOCKING (small): the sign comparison is a raw string inequality, so the same sign spelled differently counts as reversed (checks.py:49-50)

- **Evidence.** Probe with C1's exact triple and `reversed_sign_of: H-rates_front_end-01`:
  - `sign: "Positive"` gives `refused: False`;
  - `sign: "zero"` gives `refused: False`.
- **Result.** The R-B2 sign check can be passed by a spelling change.

Fix:
- Normalise `sign` (strip and lower-case it) and accept only `{positive, negative}` for both the card and the closed
  entry.
- Require the card's sign to be the other member of that set.
- Add tests for both probes.

#### T-B3. BLOCKING (small, or an explicit amendment): the design-version cap is 10 per card, against spec section 5.1's five per card, and the five-per-test sub-cap is keyed on a free-text test_id (cli.py:42-46; R0_family_and_versions.md)

- **The spec.** Spec section 5.1: "the number of design versions tried per card is capped at five".
- **The ruling.** R0-3 sets five per test and ten per card. It does not say that this departs from the spec.
- **The sub-cap.** `test_id` is any string in the design file. A researcher can therefore spend all ten versions on
  one test under two names. The re-audit asked for stage ids from a fixed list, and that was not done.
- **Why this is more than a policy reading.** A director ruling can settle what the spec leaves open. It cannot
  silently double an explicit numeric cap whose purpose is to limit design search.

Fix, one of:
- (a) Set the cap to five per card (`len(prior) >= MAX_DESIGN_VERSIONS`).
- (b) Have R0-3 state explicitly that it amends section 5.1 to "five per registered stage", and record that the spec
  owner approved the amendment. Then refuse any `test_id` that is not `<card_id>` or `<card_id>-A` / `<card_id>-B`
  (or the card's declared stage list).

#### T-N1. NON-BLOCKING: the power log is checked by count, not by hash (cli.py:39-41)

- **What goes undetected.** Editing a record's contents. So does deleting a record together with its log line.
- **What is needed.** Ruling R0-3 says a "mismatch between the records and the log stops `lab2 power`".
  `round2/power_log.tsv` does not exist yet.

Fix:
- Recompute each record's sha256 and compare it with its log line.
- Commit `power_log.tsv` with every record, so that git history makes it append-only.
- Add a test for the cap, the refusal to overwrite and the log mismatch. There is no cli test today.

#### T-N2. NON-BLOCKING: stale comment (power.py:54-55)

The comment still describes the target window as `[t, t + h)`. The deletion now treats it as closed, `[t, t + h]`,
which matches run.py. Update the comment.

#### T-N3. NON-BLOCKING: carried over

R-N1, R-N3 to R-N7 and finding 13's other items are unchanged by this commit. The ledger issues also remain:
- "1" is not read as true;
- `kind="exploratory"` with `confirmatory=True` is accepted;
- whether diagnostics count toward the 12 exploratory runs is still unruled.

Register labels:
- final C1 is 1984-01-31 and shadow C1 is 1989-01-31;
- they are now marked "conservative", which is acceptable.
