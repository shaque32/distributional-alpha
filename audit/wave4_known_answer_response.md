# Director response to audit/wave4_known_answer.md (2026-12-16)

1. Test log from the committed tree: audit/test_wave4_prerun.log (full suite with -rs; the 2 failures there were a test stub without stdout for the new strict gate, fixed and re-run; the strict pre-run command and its predicate result are appended; check-paths shows 0 protected-path violations and the protected test files are byte-identical to 48a1de6).
2. Clark-West as the run computes it: tests/test_engine_inference.py::test_clark_west_equals_hac_t_of_adjusted_loss_differential (lags > 0, identity with the HAC t of the adjusted loss differential) and ::test_mde_simulation_matches_walk_forward_and_clark_west_on_richer_designs (walk-forward result equals clark_west on the same forecasts).
3. Cited documents stored in tests/data/known_answer/sources/ as fetched from the pinned commit URLs; sha256 match the cited hashes; every constant checked against the stored text by the director.
4. Strict gate hardened: PYTEST_ADDOPTS cleared, the final summary must read exactly "N passed" (optionally with warnings), output printed on refusal, predicate unit-tested (tests/test_schema_contracts.py::test_strict_pre_run_predicate).
5, 7. Protecting the two new files and the rz2013 licence ruling are recorded for Arsh in the final report (decision 18). 6, 8, 9: recorded; 8 fixed (stale "Protected file" text, README path).
