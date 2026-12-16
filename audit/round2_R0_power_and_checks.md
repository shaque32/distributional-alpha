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
