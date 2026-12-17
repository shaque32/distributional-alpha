# Round 4 checkpoint R0: setup and corrections
- Branch claude/project-thread-1ev206 from Round 3 head 630f4f0; draft PR #5 opened.
- Full repo test suite at start: 350 tests, 348 passed, 2 skipped, 0 failed (pytest -q, Round 3 head).
- Trial count 5 (round2/trial_ledger.csv), reconciled in round4/state.json; governance/state.json stale at 4 (known defect, protected path).
- Holdout lock sha256 48e3c8b84c0de754909c70ca4be4d9dddd0e7de977c62d9bc731cf32bc9a9c1e; sealed.
- SPEC_R4.md and round4/rules.yaml committed before any card. Owner holdout decision recorded (SPEC_R4 appendix B; round4/decisions/owner_holdout_amendment.md).
- Built: gate command and hash chain, run contract, decisions log, state reconciler, power fixes (rules 2, 4, 6), corrections C1-C10 by code (all verified), search count.
- Gate G0 recorded (round4/gates/G0.yaml).
