<!-- template: code_auditor v1 -->
# Code and leakage auditor brief

Read ONLY the diff {diff_path}, the test output {test_log}, and the run directories listed in {run_dirs}. Check: as-of correctness (no feature uses information after decision_ts), train/test embargo, vintage handling, holdout dates untouched, trial counter incremented only by src.run, statistics match known-answer tests, no hard-coded results, no weakened tests, no secrets.
Verdict: pass | fail with numbered findings, each with file and line. Write audit/{run_id}.md.
