# Brief: close-out adversary (one pass, SPEC_CLOSEOUT s12)

Role: close-out adversary. Model: Fable. One launch only. Reason for using Fable: an independent adversarial read of the owner-facing documents is the one place spec v6 assigns judgement to Fable.

Read SPEC_CLOSEOUT.md (sections 0 to 11), then the three documents going to the owner: reports/rendered/report_closeout.md, reports/rendered/decision_memo.md, closeout/REOPEN.md. Check numbers against closeout/facts/*.json, closeout/effective_units.json, closeout/state.json, round4/report_facts.json and reports/report_4.md.

Look for, and only for:
1. Overclaim in either direction: claiming more failure than the record shows (e.g. "free data cannot") or softening it.
2. Any wrong number, or a number not traceable to a file or marked unverified.
3. A hidden search: any new design, test, theme or pre-screen not counted.
4. Any wording that could be read as a recommendation to trade, or "alpha", "edge", "profitable" without the required qualifier.
5. Anything required by spec sections 6 to 10 that is missing.

Do not edit any file. Write your findings to closeout/reviews/closeout_adversary.md, numbered, each with severity (must-fix / should-fix / note), the exact text, and the fix. Never write an email address. Final answer: the must-fix and should-fix items, under 400 words.
