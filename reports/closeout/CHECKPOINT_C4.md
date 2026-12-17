# Close-out checkpoint C4 (final)

- Full test suite, "before" run: started in the background at the session start; collection happened at about 07:15 UTC, while the builder was already adding files, so it is not a pure baseline of 10f5608. Result: 396 passed, 3 skipped, 0 failed (exit 0).
- Full test suite, "after" run on ba80dc0 (OMP_NUM_THREADS=1): 396 passed, 3 skipped, 0 failed (exit 0). Both runs report 399 tests; the before run's collection likely already included the first close-out tests.
- Lab lint: reports/report_closeout.md and reports/decision_memo.md, 0 findings each.
- Trials 5; error-budget slots 3 of 5 spent, 4 and 5 reserved; holdout sealed and unopened; no new trial, card, theme or outcome load.
- Agents launched (rows in logs/decisions.jsonl, written before launch): builder (Sonnet), licence clerk (Sonnet), code auditor (Sonnet), desk-reject clerk (Haiku), close-out adversary (Fable, one pass).
- Deviations: builder commits refused by auto mode, director committed the same groups; no BLS request (contact not set in this session); per-clause MDEs not reproducible from stored fields; gate.py not given the dirty-tree refusal.
- Manifest: closeout/MANIFEST.yaml; its sha256 is in the final owner message and the PR description.
