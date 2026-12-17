# Close-out checkpoint C0

- Round 4 head on claude/project-thread-1ev206: 10f5608 (Round 4 gate chain: append G2). Close-out branch claude/project-thread-4jwspm starts there.
- Trial count: 5 (round4/state.json, ledger round2/trial_ledger.csv). Slots spent: C1, C2, R3-state-01; 4 and 5 unspent.
- Holdout lock sha256: 48e3c8b84c0de754909c70ca4be4d9dddd0e7de977c62d9bc731cf32bc9a9c1e
- `uv run lab status` and the full test suite were started at 07:03 UTC in one background command. lab status output was not captured (buffered behind the suite); see CHECKPOINT_C4 for the suite result.
- Deviation: the "before" suite run overlapped the builder's first edits (new files under src/closeout and tests/closeout), so it is not a pure baseline of 10f5608.
