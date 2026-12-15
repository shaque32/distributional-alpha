# Wave 4 builder brief A (director): evaluation engine

Repository root: /home/claude/distributional-alpha. Python via `uv run`. Read SPEC.md sections 6, 7 and 10,
hypotheses/frozen/*.yaml, src/asof.py, src/run.py, tests/test_known_answer.py, tests/test_leakage.py.

Rules: write only src/evaluation/**, src/models/**, tests/test_engine_*.py. Do NOT modify tests/test_known_answer.py
or tests/test_leakage.py (protected) or anything under governance/, approvals/, templates/, src/conductor/, src/gates/,
.claude/, .github/. Do not fetch data or use the network except PyPI. No number goes into prose; results come from code.
Commit nothing (the director commits). Never weaken a test; if a protected test looks wrong, say so in your final message.

Build, from first principles with numpy/scipy (statsmodels allowed only inside tests as a reference):
1. src/evaluation/inference.py exposing exactly what tests/test_known_answer.py imports: newey_west_cov(X, resid, lags)
   (Bartlett, no small-sample correction) and clark_west(y, f_restricted, f_unrestricted, lags) returning a dict with
   keys stat, t_stat, p_value (one-sided). Also: oos_r2(y, f_model, f_bench) (Campbell-Thompson); hodrick_1b_se for
   overlapping long-horizon regressions (Hodrick 1992 standard errors, 1B variant); nonoverlap_ols (one origin per
   year); stambaugh_bias_correction for a single persistent predictor; ivx_wald (Kostakis-Magdalinos-Stamatogiannis
   IVX, single predictor, with documented choice of the c_z and beta parameters); holm(pvalues);
   min_detectable_oos_r2_by_simulation(design, power=0.8, alpha=0.05, n_sims) that simulates the actual walk-forward
   design (number of origins, overlap, predictor persistence) and returns the smallest population effect detected
   with the given power.
2. src/models/walkforward.py: expanding-window OLS walk-forward with nested baseline vs baseline+predictor terms,
   enforcing src.asof.assert_embargo (train end + horizon before each test origin), a first-origin rule given as a
   callable, and leave-one-cycle-out (cycles from governance/policy_cycles.yaml) that returns per-cycle results.
3. tests/test_engine_*.py: your own tests (planted-coefficient recovery through the walk-forward; Hodrick and NW
   agreement in large samples with no overlap; IVX size under a persistent null by small Monte Carlo; Holm on a
   textbook example you can verify by hand; MDE function monotone in sample size). Keep Monte Carlo test run time
   under about 60 seconds total.
4. Run `uv run pytest`. The previously skipped engine tests in tests/test_known_answer.py must now run and pass.

Final message: 200 words or less: what you built, pytest summary line, any doubts about a protected test, files written.
