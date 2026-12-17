# Close-out adversary review (Fable, one pass, SPEC_CLOSEOUT s12)

Read: SPEC_CLOSEOUT.md s0 to s11; reports/rendered/report_closeout.md (and its source); reports/rendered/decision_memo.md (and its source); closeout/REOPEN.md. Checked against closeout/facts/*.json, closeout/effective_units.json, closeout/state.json, closeout/desk_rejected.yaml, closeout/decisions/, closeout/reviews/code_audit_closeout.md, round4/report_facts.json, reports/report_4.md and its rendered copy, round2 and round3 power records, round2/trial_ledger.csv. No file other than this one was written. State reviewed: HEAD e5bed15.

What checked out (no finding): headline matches the s6 form and carries the design list; trials 5, slots 3 of 5, cards 43, card tests 24, deflated-Sharpe 24, desk-rejected 27, pre-screens 1 all match the facts files; all 14 Round 2 power records and the two credit records show `passes_power_gate: false` (0.177, 0.165 against 0.821); Round 3 has one pass (R3-state-01) and four fails; E2 and E3 numbers match power_facts.json; forward quarters 10 and the 1.255 percent ABS floor match effective_units.json; lock sha256 matches state.json; both documents open with the s11 disclaimer; no ticker, sizing or trade wording found; the four contact-scan hits are two third-party institutional addresses (three files) and one `.invalid` fixture, as the report says; REOPEN.md carries every s8 pre-screen field.

Severity: must-fix / should-fix / note.

## Must-fix

**1. Memo repeats the E1 overclaim, unlabelled (check 1; s6 items 1 and 2).**
Text (memo, "The question and the answer so far"): "The reason is structural: free data with many independent units has no traded price, and free traded prices are single time series, too short to prove anything in a lifetime."
Problem: this is a universal statement about free data, stated as fact, with no design list and no "reasoning, not a tested finding" label. It is the same overclaim the errata (E1) withdraws from report_4. R4-F was blocked by a missing contact approval, not by free data, and the memo's own option 1 is a free-data step.
Fix: "The lab's reading, from the designs tried and the review (reasoning, not a tested finding): in those designs, free data with many independent units had no traded price as its outcome, and the free traded prices used were single time series needing far longer than 36 months. One free route (sec.gov filings) was never tried because no contact was approved; see option 1."

**2. Memo option 3 now reads as if supply exceeds need; the 4,200 figure was dropped (checks 1 and 2).**
Text (memo, option 3): "the normal floor needs about 468.412 to 1434.510 independent units at assumed noise of `4 to 7 percent`; reviewers expect about `3,000` events in ten quarters (unverified)."
Problem: the spec table said "about 3,000 nearly independent events in ten quarters, against about 4,200 needed". The memo replaced 4,200 by 468 to 1,435, so a reader sees 3,000 available against at most 1,435 needed, the opposite of "Marginal even then". closeout/desk_rejected.yaml DR04 still says "about 4,200 independent events at the haircut anchor against about 3,000 supply", so the two owner-facing records disagree. The reviewer's 4,200 is at 6 percent volatility under that reviewer's own rule; the lab's normal floor at 6 percent is 1,054. The factor of four is unexplained. Also the unrounded rendering (468.412, 1434.510) is false precision.
Fix: "At the one anchor offered (0.71 percent after haircuts, unverified), the lab's normal floor needs about 470, 1,050 and 1,430 independent units at assumed noise of 4, 6 and 7 percent; the t-based bar needs more. The reviewer who offered the anchor put the need at about 4,200 at 6 percent, about four times the lab's floor; the lab could not reconcile the two (unverified). Supply is a reviewer estimate of about 3,000 events (unverified), and events in one quarter are not independent units. Whether supply exceeds need is not established." Round the placeholders.

**3. The per-candidate table required by s5 is missing from the memo (check 5).**
Spec s5: "one table in the memo with, per candidate: level at which exposure varies; effective units (computed, or 'not computable without X'); floor b at the three assumed sigmas; whether an external anchor for the effect exists; and the verdict."
Problem: the memo has only the options table. Candidates (c) state earnings-shock dispersion and (f) FDIC branch footprints are not mentioned at all; no t-based bar is printed anywhere; floors at 6 and 7 percent are not shown; no candidate has a stated verdict (they exist only in closeout/decisions/D-C2).
Fix: add a seven-row table (a) to (g) from effective_units.json and D-C2: level, effective units or "not computed / not computable without X", normal floor and t-bar at 4, 6, 7 percent where N exists ((b): 4.9 / 7.3 / 8.5 percent normal, 6.3 / 9.4 / 11.0 percent t-based at N = 10; (e): 1.25 / 1.88 / 2.20 percent at N = 150, unverified N), anchor yes or no, verdict.

**4. Dangling reference to a file that does not exist (checks 2 and 5; s4 last line).**
Text (report s10): "Test suite results before and after are in `reports/closeout/CHECKPOINT_C0.md` and `CHECKPOINT_C4.md`."
Problem: CHECKPOINT_C4.md does not exist at e5bed15. C0 holds no result either: it says the result is "in CHECKPOINT_C4" and discloses that the "before" run overlapped the builder's first edits, so there is no clean baseline. The report, marked "Status: final", cites test evidence that is not on file.
Fix: write C4 with the pass, fail and skip counts before the report is filed, and state in s10: the after-run counts, and "the before-run is not a pure baseline of 10f5608 (it overlapped the first close-out edits); disclosed deviation". If the suite does not finish, say "not recorded".

## Should-fix

**5. Option 1's pre-screen fails by the lab's own rule unless an anchor is found; the memo does not say so (check 1, softening).**
Text (memo): option 1 odds "About `1 in 5` that the pre-screen clears the bar with an anchored effect"; recommendation "ends in a yes or no within one session"; and under "What no option fixes": "the missing external anchor for a public inequality signal at announcements". REOPEN.md field 4: "No anchor means fail."
Problem: read together, option 1 ends in "no" unless an anchor or a written smallest-effect derivation exists, and none is on file today. Fields 5 (noise from a cleared source) and 9 (cost estimate for a named instrument) also have no cleared source without option 2.
Fix: add to option 1: "Under the re-open rules the pre-screen fails automatically without an external anchor or a written smallest-effect derivation; none is known today. The likeliest result is a measured no." Keep the 1 in 5 only if labelled as conditional on that.

**6. "licence-clean" and "clean" overstate the record (check 1).**
Text (memo): "After four rounds on free, licence-clean data" and "The record is clean and closed".
Problem: report s6 lists three sources used with unverified licence flags (one against the lab's own rule); s10 and s12 list stale governance files, seven retrospective log rows and a partial contact scan.
Fix: "After four rounds on free data (three licence deviations disclosed in the close-out report)" and "The record is closed, with its deviations disclosed".

**7. Contact scan described as complete (check 1; audit finding 2).**
Text (report s10): "A scan of 701 tracked files and 123 commits found no lab contact in any file."
Problem: the scan matched address patterns only. It could not test the LAB_CONTACT value (unset in the session) and did not scan file contents in history. s4 item 8 required the value check.
Fix: append "The scan is partial: it could not test the LAB_CONTACT value (unset in this session) and did not scan file contents in history."

**8. E11 fix overstated (check 1).**
Text (report s10): "Computations that feed a gate record now refuse on a dirty tree and store the real check result."
Problem: D-C1 records that src/round4/gate.py was not given the refusal; only power_run and r4m_years have it.
Fix: "The power run and the R4-M years-needed read now refuse on a dirty tree and store the real check result; `src/round4/gate.py` does not (disclosed in D-C1)."

**9. "Alpha slots" without a qualifier (check 4; s11).**
Text (report s8 table): "Alpha slots spent".
Problem: here "alpha" means the error budget, but s11 bars the word without a qualifier and an owner can misread it.
Fix: "Error-budget slots spent (significance level, not returns)". Same in any other use.

**10. Wrong or falsely precise numbers (check 2).**
- Report s2: "8.100 effective ones". The record value is 8.076 (power_facts `design_effective_units_in_record` 8.07587); 8.100 is the already-rounded 8.1 from report_facts re-rendered to three decimals. Fix: "about 8.1" or "8.076".
- Report E2, "report_4 said" column: "5.117 times the plausible effect". Rendered report_4 line 32 says "5.100 times". Fix: quote "5.100" on the left; give 5.117 on the right as the unrounded value.
- Report E2: "recorded SD 0.010". The value is 0.009818; at 0.010 the stated MDE (0.038) and ratio (1.886) do not reproduce. Fix: "0.00982".
- Memo: "the bar at `4 percent` noise is 0.049". Mixed units beside "0.71 percent". Fix: "4.9 percent (6.3 percent on the t-based bar), about seven times the one anchored effect".

**11. Prices and check dates not traceable to a lab file (check 2).**
Text (memo, option 2): "EODHD 'Historian' `USD 199` a year (checked `2026-12-16` ...). Norgate Platinum `USD 630` a year or `USD 346.50` for six months (checked `2026-12-17` ...)".
Problem: round4/proposal/sources.md records only the Norgate 12-month row (270 / 360 / 630 / 787.50). USD 199, USD 346.50, "delisted from 1990" and the tier contents exist only in the spec, checked by the review synthesizer, not by the lab. "checked" reads as a lab check.
Fix: "as checked by the review synthesizer on the dates shown; the lab did not re-fetch (unverified by the lab)", or re-fetch the public page and record it. More generally, most memo numbers are hand-typed literals, against s11 "Every number resolves to a code-written file"; say so in the memo's method line.

**12. A live candidate theme is on no count line (check 3).**
Text (report s5 and s8): "The post-Round 4 review raised 27 further themes"; counts table lists 27 desk-rejected and 1 pre-screen.
Problem: the store-footprint design (memo option 1, effective_units candidate (d)) was raised in the same review, is not among DR01 to DR27, and is carried forward as the one re-open candidate. Candidates (c) and (f) are likewise evaluated in D-C2. A reader would take 27 as every theme raised.
Fix: add to s8: "Themes raised in review and not rejected: 1 (retailer store footprint by state; unscreened; it counts on the pre-screens line when run). The single pre-screen entry covers seven candidates (a) to (g)."

**13. s6 licence table lacks the required "what was read" column (check 5).**
Spec s6 item 6: "what was read, what was published from it, and the current ruling".
Fix: add the column from licence_deviations.json (one zip, monthly section to 2022-10; 102 QWI state files, 2005 to 2019 rows; three concordance files, existence check only). Also say the QWI terms quoted are the Census API terms while bulk files were read.

**14. Desk-rejected themes and the ledger are pointed to, not listed (check 5).**
Spec s3: "List them, deduplicated, in the close-out ... with the reason for each". Spec s6 item 8: "The full ledger."
Text: Appendix A and s8 only name files.
Fix: put the 27 names with a one-line reason each in Appendix A, and the five ledger rows in s8.

**15. Why (a) and the 3 percent were not measured is misdescribed (checks 1 and 5).**
Text (memo, option 2): "not computed: the BLS tables could not be fetched this session". Report s4 repeats the status string twice: "(not computed: LAB_CONTACT unset in this session; no BLS request made)".
Problem: no fetch was attempted; the contact variable was absent from the environment. The gap is environmental, not a data limit, and two spec-required measurements (s4 item 6, s5 (a)) are missing because of it. "the adversary's estimate, unverified ... This figure is unverified" leaves unclear which figure.
Fix: memo: "not computed: no request was made because the approved BLS contact was not present in the session environment". Report s4: state once; give the adversary's number as "at most about 0.02 percent of sales"; say both the 3 percent and the 0.02 percent are unverified. Add an owner-action line that these two measurements remain open for that reason.

**16. Option 2 misstates what option 1 measures (check 2).**
Text (memo): "Inequality units stay what option 1 measures: about 10 forward quarters for a national signal; `10 to 20` spending categories".
Problem: option 1's pre-screen measures store-footprint firm units (guessed tens to 200), not quarters or categories.
Fix: "Prices add no inequality units. Those stay at whatever the option 1 pre-screen measures for store footprints (unknown; guessed tens to 200, unverified), or about 10 forward quarters for a national signal, or a guessed 10 to 20 for category exposure."

**17. REOPEN.md does not bar writing the contact into the trigger file (check 5; s1 hard limit).**
Text: "(a) `contact_for_host`, naming the host".
Problem: an owner filling this in may write the contact itself; s1 says it "is never written into any file".
Fix: add "Name the host only. The contact value is supplied through the environment and is never written in this or any file." Also add one line: "Every other hard limit in SPEC_CLOSEOUT section 1 stays in force (no trades, no brokerage, no purchases or vendor contact by the lab)."

**18. Manifest and witness status absent (check 5; s9).**
closeout/MANIFEST.yaml does not exist yet and neither document states whether the hash was posted. Text (report s12): "Post the close-out manifest hash ... if the lab could not."
Fix: generate the manifest after all fixes above (it hashes the three documents), then state in s11 whether the hash was posted or is an owner action.

## Notes

19. Report s8 does not mention that the R4-M years-needed read computed volatilities for 9,240 industry spreads from return data (pre-2022-11, exposure-free, not a trial) and sits on no count line (audit finding 5). One sentence would close it.
20. Report s3 E2 omits the power at 0.0207 (0.186) that the spec lists; harmless.
21. Report s8: "was never opened" is not a code-checked fact; state.json says "sealed; no forward test registered". Prefer that wording.
22. Report s1 names Round 1 as rates, fiscal, equity and credit; search_count.json also lists housing, international and automation-history cards (26 cards). The statement "covers these designs and no others" would be safer with "26 Round 1 cards across eight themes, of which only rates and fiscal reached a test".
23. Memo option 3: "The only option that adds inequality variation at firm level" sits oddly with option 1's firm-level footprint exposure; add "purchased" or "customer-income".
24. Report s2 bullet 2: "it is one time series" for 49 industry portfolios; "each spread is one time series" is exact.
25. REOPEN.md does not say whether a desk-rejected theme or R4-F may be named under trigger (c) or (a); the spec is silent too. Worth one line so it is not argued later.
26. prescreens.jsonl records commit 957b8da while effective_units.json was regenerated at 5a808c8; one line logged for several runs of the same arithmetic. Consistent with the rule, but say "re-run, same inputs".
27. "Buy nothing unless that pre-screen passes" (memo) refers to data; "Buy no data" removes any other reading.
28. The lab's name contains "Alpha" (report title, REOPEN line 3). It is a proper name; no change needed.
