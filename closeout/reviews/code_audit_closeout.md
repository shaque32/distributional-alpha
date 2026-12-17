# Code audit: close-out diff 957b8da..329cad1 (auditor, Sonnet)

Scope: src/closeout/, tests/closeout/, edits to src/round4/{contract,search_count,r4m_years}.py and r4l/power_run.py, and facts files under closeout/. Only creations by the auditor: src/closeout/credit_leg.py and closeout/facts/credit_leg.json.

## Re-derivation (independent script, stored records only)

- E2: SD 0.009817892; 3.8416 x SD = 0.037716 (1.886 x plausible 0.02). Power Phi(effect/SD - 3): 0.16780 at 0.020, 0.18639 at 0.020703. CR2 MDE 0.10234 (5.12x), binding clause naics3 (t 7.811, df 3.418). AGREE with closeout/facts/power_facts.json.
- E3: block_bootstrap_predictor: eff_units_median 27.4715, df_twoway_median 12.2755, power 0.039, gating true. AGREE.
- E4: cards 26 + 10 + 5 + 2 = 43 (R4-F stub excluded); card tests 4 + 14 + 5 + 1 = 24 (round2 log 14 rows, no header; round3 5 rows after header; round4 1 distinct (card, version) from 2 timestamped rows); trials 5 (round2/trial_ledger.csv). AGREE with search_count.json and round4/report_facts.json (43 / 24 / 5).
- Facts file effective_units.json: AGREE. Normal floor and t-bar spot-checked at N = 10, 34, 150 and all three sigmas. Quarters: 2027Q2 to 2029Q3 = 10 (2027Q1 starts before the assumed 2027-01-15 registration; 2029Q4 publishes after the horizon end 2030-01-15). Months: 2027-02 to 2029-11 = 34. Anchor N = (3.8416 sigma / 0.0071)^2 = 468.4, 1053.9, 1434.5. All correct by hand.

## E13 (credit leg), closeout/facts/credit_leg.json

Round 1 credit cards: H-consumer_credit-01 to -05 (five files; -02 and -04 are marked rejected in INDEX.csv). No Round 1 test (C1, C1x_h15, C2, C2x_residual_core) is a credit card. Round 2: R2-credit-01 (power 0.177 at plausible OOS R2 0.03, MDE median OOS R2 0.152) and R2-credit-02 (power 0.165 at 0.02, MDE 0.124); required power 0.8208; both fail. Neither passed a gate. Rounds 3 and 4: no credit card. Credit trials in ledger: none. Spec wording ("two Round 2 credit cards reached a power gate and did not pass") confirmed. Note the Round 1 credit cards are listed in the ranking as "pass" at the schema level only; none reached a power gate.

## Findings

1. MEDIUM. power_facts.json per-clause MDEs are not the clause MDEs the spec (s4 item 2) asks for. The record stores no per-clause SE, so the code gives null plus an approximation (critical t + 0.8416) x SD. For the binding clause that gives 0.0850, while the recorded CR2 MDE is 0.1023, so the approximation understates by about 17 percent. It is labelled as approximate, but the report must not present 0.0850 as the naics3 MDE; cite 0.1023 (recorded) and say the other clauses are not recoverable.
2. MEDIUM. contact_scan covers HEAD-tree files, logs/ and commit metadata and messages, but not file contents in history (a contact removed from a tracked file earlier is missed), and it cannot check the LAB_CONTACT value because that variable is unset in this session. Spec item 8 requires the value check. The report should say the scan is partial. The 4 unprotected hits I inspected (patterns only, no address printed) are a published university address in two files, and one `.invalid` test address in tests/round4/conftest.py; none looks like a lab contact, but the count of 4 plus 1 commit-metadata match should be classified by the director, not reported as "contacts found".
3. MEDIUM. Facts files record `commit` 957b8da (the base) and were written on a dirty tree. They are code-written but not tied to the final commit; regenerate after commit or state the base commit. ce_spending_share.json is honest: not computed, 3 percent stays unverified.
4. MEDIUM. manifest.py hashes data/MANIFEST.csv (raw-file hash table), not raw files themselves, and covers gates only under round*/gates. Acceptable given gitignored raw files, but the spec line "raw-file sha256" is met only indirectly; MANIFEST must say so (it does in replication_note).
5. LOW. Round 1 test count relies on `experiments/*/runs/*/mde.json`; Round 4 count excludes the R4-M years-needed read (consistent with report_facts: 1 Round 4 power test). Both give 24, but the Round 4 rule is implicit. The sum is correct; document the rule.
6. LOW. search_count desk_rejected_themes is null until closeout/desk_rejected.yaml exists; pre_screens counts prescreens.jsonl lines (1). Fine, but regenerate after the clerk writes the desk-rejected file.
7. LOW. src/round4/search_count.py main now exits 2 and writes nothing (intended). The old round4/facts/search_count.json (26 / 44) is still on disk and is stale; mark it superseded in the report.
8. LOW. launch.py refuses notes containing "retrospective", but the check is a substring match only; harmless.
9. INFO. contract.refuse_unless_clean is called before gate-record computation in power_run (non-dev) and r4m_years. In dev_synthetic mode power_run stores the status but does not refuse; dev records carry DEV_SYNTHETIC_PREDICTOR, so acceptable.

Checks with no finding: no network call, no requests/urllib/socket in src/closeout (the only subprocess is git in contact_scan); no loader of returns, prices or outcomes (credit_leg and power_facts read stored JSON/YAML/TSV only); contact_scan never writes matched strings; no header row counted (utc, test_id, card filtered; round2 log has no header and 14 rows all counted); no existing record rewritten (launch appends via declog.add and verifies the chain first); no protected path appears in the diff (checked with git diff --name-only) and none was touched by the auditor.

## Test run

`OMP_NUM_THREADS=1 uv run pytest tests/closeout tests/round4`: 87 passed, 1 skipped, 13.35 s. (An earlier background run showed the same dots with no failures.)
