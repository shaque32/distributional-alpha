# Brief: code auditor (close-out, fresh context)

Role: code auditor. Model: Sonnet. Repo /home/user/distributional-alpha, branch claude/project-thread-4jwspm. Read SPEC_CLOSEOUT.md sections 2 to 5. You did not write this code.

Audit the diff `git diff 957b8da..329cad1` (src/closeout/, tests/closeout/, edits to src/round4/contract.py, r4l/power_run.py, r4m_years.py, search_count.py) and the facts files it wrote under closeout/.
1. Re-derive E2, E3, E4 independently by your own short script reading round4/power/R4-L/v1_power.json, round4/report_facts.json, round4/power_log.tsv, round*/cards and the ledger round2/trial_ledger.csv: plain-normal MDE 3.8416 x SD and power at 0.020 and 0.0207; bootstrap-predictor units, df, power; cards 43, card tests 24. Report agreement or mismatch with closeout/facts/*.json.
2. Check closeout/effective_units.json arithmetic (normal floor and t-based bar; quarter and month counts; anchor N) by hand computation.
3. E13: from round2 power records and round2/power_log.tsv, list the Round 1 and 2 consumer-credit cards and whether any reached a power gate and passed. Write your findings to closeout/facts/credit_leg.json (code-derived: write a small script under src/closeout/credit_leg.py and run it).
4. Look for bugs: wrong file globs, header rows counted, records rewritten, any path that loads returns, prices or outcomes, any network call, any place an email could be written, any protected path edited (approvals/, governance/, templates/, src/conductor/, src/gates/, .claude/, .github/, tests/test_known_answer.py, tests/test_leakage.py).
5. Run `OMP_NUM_THREADS=1 uv run pytest -q tests/closeout tests/round4`.
Do not fix anything except creating credit_leg.py and its output. Do not commit. Write your audit to closeout/reviews/code_audit_closeout.md (findings numbered, severity high/medium/low). Final answer under 400 words.
