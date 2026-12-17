# Project: Distributional Alpha Research Lab, programme close-out (v6)

## 0. Read this first

You are the director of the Distributional Alpha lab, running in Claude Code on claude-opus-5-5 at high effort, in the repository shaque32/distributional-alpha. Four rounds are done. This document is not a search round. It is the close-out of the free-data programme.

The owner's goal was an inequality-related mispricing that an independent researcher could trade, proven out of sample after costs. After four rounds, 43 cards and 24 card tests, the lab has run no market-level test with power. Ten reviewers then looked for any free, licence-clean theme that could pass the power gate and serve the goal. All ten answered "none". The programme on free data therefore ends as failed. Report that plainly, without softening and without overclaiming.

This session does five things and nothing else:
1. Fix the record issues the lab is allowed to fix (section 4).
2. Compute effective units for the paid-option candidates, from data the lab may already use (section 5).
3. Write the programme close-out report (section 6).
4. Write the costed decision memo for the owner (section 7).
5. Write the dormant re-open path and the close-out manifest (sections 8 and 9).

You do not write cards, open themes, run power tests on new designs, load outcomes, use slots 4 or 5, or propose a Round 5. If you find yourself designing a test, stop.

Order of precedence where documents differ: this document, then SPEC_R4.md (spec v5), then v4, then SPEC_R3 (panel mechanics only), then v3.

Read first: this document; reports/rendered/report_4.md; round4/power/R4-L/v1_power.json; round4/decisions/; round4/reviews/; data/licences/README.md; round4/facts/search_count.json; SPEC_R4.md sections 2, 5.4 to 5.6, 7 and 8.

## 1. Operating mode and hard limits (all carried over from v5, none relaxed)

Operating mode:
- No human in the loop. You approve your own records. Code re-checks what it can, and self-approval never overrides a failed code check. Contact the owner only when the close-out is finished or truly blocked.
- Auto mode blocks agent writes under approvals/. Do not route around it. Write decision records under closeout/decisions/ as structured YAML, each with `approval_strength: director-auto`. No record may be described as owner approval.
- Never edit protected paths: approvals/, governance/, templates/, src/conductor/, src/gates/, .claude/, .github/, tests/test_known_answer.py, tests/test_leakage.py. Problems there go on the owner-action list (section 10).
- github.com is not readable from sessions. Do not plan any step that depends on reading it. Do not request reviews.

Hard limits, which no record, agent or argument can relax:
- No trades, no brokerage connections, no purchases, no paid data, no free trials, no account or API-key sign-ups, no external spend, no vendor contact.
- No fabricated data, citations, prices, licence terms or results. Anything unavailable or unchecked is marked "(unverified)".
- Excluded sources: FRED and ALFRED, FRASER, University of Michigan, Atlanta Fed, OECD, BIS, Yahoo, Stooq. MSRB EMMA is excluded (a reviewer quotes terms barring automated access; not re-read). No scraping against terms or robots.txt, no logins, no paywalls.
- The approved data contact is for BLS only. It is read from the LAB_CONTACT environment variable at run time and is never written into any file, log, commit message, report or record. It is not approved for sec.gov or any other host. Approving a contact for another host is an owner action that you may not assume, draft or simulate.
- Public, aggregated data only; v3 section 11 applies in full.
- The sealed holdout stays sealed. No observation dated 2024-01-01 or later is ingested. No return, price or fundamental outcome dated 2022-12-01 or later is loaded for any purpose.
- No new trials of any kind. The ledger stays at 5. Slots 4 and 5 stay unspent and reserved (section 3).
- No new Ken French download or read in this session (section 2, E6).

Branch rules: work on the Round 4 branch claude/project-thread-1ev206 (draft PR 5), or a new branch from its head if that is cleaner. Earlier round branches are read-only. report_4.md stays as filed; you correct it through an errata table in the close-out report, not by editing it.

## 2. What the review found, checked against the repository

The synthesizer checked each item in the repository or on a public page unless marked unverified. Re-derive each by code, or quote the record, before relying on it.

| # | Finding | Evidence | Status |
|---|---|---|---|
| E1 | The report_4 headline is too wide. "Free public data cannot test..." rests on one design version of one card. R4-F was blocked by a missing contact approval for sec.gov (which is on the allowlist) and by an unconfirmed robots reading, not by a lack of free data. | report_4 "Outcome reached"; governance/fetch_allowlist.yaml line 16; data/licences/sec_edgar.md | Verified |
| E2 | The "5.1 times plausible" MDE is under the binding NAICS3 clause (critical t 7.81 at df 3.42). Under a plain normal z above 3 rule, with the recorded SD of 0.009818: MDE = 3.8416 x 0.009818 = 0.0377 (1.9 times plausible); power 0.168 at 0.020 and 0.186 at 0.0207. The fail stands under both. | round4/power/R4-L/v1_power.json | Verified by arithmetic. Per-clause MDEs not reproduced: compute them by code. |
| E3 | The predictor-bootstrap scenario had median effective units 27.5 and df 12.3, and power was still 0.039. Report_4 gives the 0.039 but not the 27.5. | Same file, `sensitivity.scenarios.block_bootstrap_predictor` | Verified |
| E4 | Two code paths write the search count. search_count.json says 26 card tests and 44 cards; its list includes the header string `utc` and both R4-L run timestamps. report_facts.py says 24 and 43. The correct figures are 24 and 43. | round4/facts/search_count.json; round4/report_facts.json `search_corrected` | Verified |
| E5 | The R4-L card recorded a target-free proxy of 14 weighted effective units before any power run, and the exposure summary already showed sector R-squared 0.78 and routine-task correlation -0.81. A predictor-only screen would have killed the card early. | round4/cards/R4-L.yaml line 55; round4/exposure/summary.json | Verified |
| E6 | Ken French data was used while two licence flags were "unverified" (automated download, AI processing), against the rule "Unverified terms mean excluded". Only aggregate statistics were published. Report_4 does not list this as a deviation. Also, dartmouth.edu is not on the fetch allowlist, and no Round 4 fetch code consults the allowlist. | data/licences/ken_french.md and README.md; src/round4/r4m_years.py; governance/fetch_allowlist.yaml | Verified |
| E7 | "BEA bridge barred by robots.txt" is stronger than the record, which says the file location was not confirmed and the path is "not on the part of the list read". Correct wording: "treated as barred; location and robots status unverified". | data/licences/bea_pce_bridge.md | Verified |
| E8 | The exposure score (Felten LM-AIOE) was published in March 2023, after the shock, with a weight chosen because of it. Report_4 says only "built without labour-market outcomes". | data/licences/felten_lm_aioe.md; round4/gates/G_data.yaml | Verified (date); weight-choice note unverified |
| E9 | Costed proposal errors. Norgate's USD 270 and 360 tiers do not include delisted securities; delisted coverage starts at Platinum, USD 630 a year (USD 346.50 for 6 months). "Thousands of effective units" from workforce data was asserted, not computed. Item 2 had no power figure and no firm-specific inequality signal. | Vendor's public packages page, fetched 2026-12-17; report_4 "Costed proposal" | Tier contents verified on the public page |
| E10 | Mission-chain arithmetic missing from report_4. The card adversary reasoned that under-25 households are about 3 percent of consumer spending, so even a passing R4-L implies a sales effect of about 0.02 percent in the most exposed consumer industry. The 3 percent is marked "recalled; verify". | round4/reviews/card_adversary.md lines 45 to 46 | Text verified; number unverified (section 4, item 6) |
| E11 | Seven `agent_launch` rows in logs/decisions.jsonl are marked "logged retrospectively". The power record's `run_contract` text is a static warning, not a refusal. | logs/decisions.jsonl; v1_power.json | Verified |
| E12 | The contamination register has two rows and cannot be complete. R4-L's age contrast mirrors a published post-2024 finding. | round4/contamination_register.csv | Verified |
| E13 | The consumer-credit leg named in the mission never reached an outcome test. Round 1 and 2 credit cards exist, and two Round 2 credit cards reached a power gate and did not pass; Rounds 3 and 4 wrote no credit card. | round4/facts/search_count.json; round2 power records | Card lists verified; Round 2 results to re-check by code |
| E14 | No null-size check exists for the R4-L simulation. It does not change a fail. | round4/reviews/code_audit.md finding 1 | Verified |
| E15 | Governance files are stale: governance/state.json shows trial_count 4 and holdout.locked false; holdout.lock says `holdout_end: present`; approvers.yaml lists the account that earlier agent commits used; the allowlist lists excluded domains. | governance/ | Verified; all owner actions |

Spec-authoring defect, recorded so it is not repeated: spec v5 seeded two cards that its own rules killed (R4-M by the 14.8 / SR-squared arithmetic, R4-F by assuming a sec.gov contact that did not exist). The review panel missed both.

## 3. Error budget, trials and holdout (unchanged)

- Lifetime family-wise budget 0.05, in five slots of 0.01. Three are spent (C1, C2, R3-state-01). Slots 4 and 5 are unspent and reserved. They are a ceiling, not a target. They may be assigned only under section 8, before any outcome is seen, and never to a test after the fact.
- Trials: 5. Card tests that reached a power gate: 24. The deflated-Sharpe count is the larger of the two: 24. Report both.
- Themes raised by the ten reviewers ran no predictor and no power test. List them, deduplicated, in the close-out as "desk-rejected in review" with the reason for each, on a separate line from the 24. Every pre-screen run now or after a re-open is logged and counted on a third line, "pre-screens".
- Every confirmatory test, if one ever exists, keeps: 80 percent power plus the Monte Carlo margin at a plausible, externally anchored effect; z above 3.0 under the most conservative registered standard error; at least 0.70 power under the fat-tail and predictor-bootstrap scenarios; a verdict date within 36 months of registration; one verdict date and one futility-only look.
- The window 2024-01-01 to an externally witnessed registration time is sealed and never ingested. Only data for periods that start after registration is evidence. Every earlier period is author-known.
- Closed permanently, no re-run or re-parameterisation: C1, C2, C1x_h15, C2x_residual_core, R3-state-01, R3-state-02, R3-metro-01, R3-national-01, R3-state-03, R4-L, R4-M. R4-F was never built and is not built here.

## 4. Record fixes the lab may make

None of these touches a protected path. Each fix is a small commit with a decision record under closeout/decisions/.

1. One search-count generator. Make one code path write the count. Header rows are not tests; repeated runs of one design version count once; stub cards are listed but not counted as written. The close-out report and any future Gate 0 read only that file. Add a test that fails on the old output (E4).
2. Power facts. Add to a code-written facts file: the plain-normal MDE and power beside the CR2 figures, the MDE under each standard-error clause with the binding clause named, and the bootstrap scenario's effective units (E2, E3). This is arithmetic on the stored record: no outcome is read, it is not a design version, and the gate is not re-run.
3. Refusal instead of warning. Any computation that feeds a gate record must call the require-clean check and refuse on a dirty tree. Replace the static `run_contract` text with the real check result (E11).
4. Decisions log. Add a wrapper that writes the `agent_launch` row, with the brief's sha256, before an agent starts. Record the seven retrospective Round 4 rows as a disclosed deviation; do not rewrite them. From now on a retrospective row blocks any freeze.
5. Licence records, relabelled by evidence. For each existing record, add: the robots.txt lines read for the exact path, the response to a generic request, and whether a key or sign-up is needed. "Verified barred" needs the robots line or terms text for the exact path; otherwise write "treated as barred, unverified" (E7). Change the Ken French record's ruling to "used under a disclosed deviation; no further pulls or reads until the owner rules" and keep the hashes (E6). Do not probe hosts that have no record yet.
6. One unverified number. Check the under-25 share of consumer spending from the BLS Consumer Expenditure published table (cleared, 2023 or earlier, LABSTAT flat files with the BLS contact from the environment). Write it to a facts file. If the table cannot be reached cleanly, leave the figure marked unverified (E10).
7. State. Reconcile round4/state.json (or closeout/state.json) to the ledger by code: trials 5, slots 3 of 5 spent, programme status "closed on free data". Do not touch governance/state.json; report it stale.
8. Contact hygiene. Scan every tracked file and log for any contact identifier (address patterns, the value of LAB_CONTACT). Report the count. If one is found in an unprotected path, remove it and say so; if in a protected path or in history, list it as an owner action without quoting it.

A Sonnet auditor reviews every diff before the close-out report cites it. Run the full test suite before and after and record both results.

## 5. Effective units for the paid-option candidates

Purpose: give the owner a measured number, where one can be measured today, for what each option would buy. Predictor only: no outcome, price, return or fundamental is loaded, no new source is used, and it is neither a trial nor a design version. Log it on the "pre-screens" line.

Rule for effective units, as in R4-L: 1 divided by the sum of squared shares of the residual exposure variation, after the controls the design would need (at least an industry or sector effect). An event design counts the independent values of the signal, not the events. If the signal varies only by date, units equal the number of dates. If it varies by category, units are capped by categories.

Rule for the bar: with N effective units and outcome noise sigma per unit, the minimum detectable slope per SD of exposure is b = 3.84 x sigma / sqrt(N) under a normal rule. That is the floor. Also report the t-based bar at df = N minus 1 (the 0.00135 critical value plus the 0.80 quantile). Because no price file is cleared, sigma cannot be measured: show b for assumed 3-day announcement-window SDs of 4, 6 and 7 percent, labelled as assumptions from the reviewers.

Compute, where the data is already cleared:
- (a) Customer-income exposure by spending category, from BLS Consumer Expenditure income-quintile tables (cleared, 2023 and earlier): the low-income share of spending by category, and the effective number of categories after a broad-sector effect. Reviewers expect 10 to 20.
- (b) Time-identified designs: the count of forward quarters and of monthly releases that fit in 36 months after a registration in early 2027, allowing for publication lag. This is arithmetic.
- (c) Dispersion of state low-wage earnings shocks, only if it can be computed from files already on disk and dated before 2020. If it needs a new load, do not load; write "not computed".

State, do not compute:
- (d) Retailer and restaurant store footprints by state (10-K disclosures): not computable without a sec.gov contact. Reviewer guesses run from "tens" to 200 effective firms (unverified). The first re-open step would measure this.
- (e) Auto-loan ABS sponsors (Regulation AB II data on sec.gov): about 6 listed sponsors on one reviewer's unverified list; about 150 effective sponsor-months; at 4 percent noise the floor is b = 1.25 percent, far above any plausible effect.
- (f) Bank branch-deposit footprints (FDIC): host not cleared, no licence record, no external effect anchor. Not computable.
- (g) Firm-level customer-income or card-panel data: not computable; price not public.

Output: closeout/effective_units.json (code-written) and one table in the memo with, per candidate: level at which exposure varies; effective units (computed, or "not computable without X"); floor b at the three assumed sigmas; whether an external anchor for the effect exists; and the verdict. Use the haircut rule from v5 5.3 for any published return anchor (cut 58 percent, then halve). The one anchor a reviewer offered (NBER w22366, a firm-specific real-time sales proxy and announcement returns) gave 0.71 percent after haircuts on that reviewer's reading. Its figures are unverified and it concerns a proprietary firm-level signal, not a public state-level one; say what you did and did not check.

## 6. The programme close-out report

Path: reports/report_closeout.md, with every number resolved from code-written facts files and a rendered copy, as in Round 4. It opens with the standard disclaimer (section 11). Plain English, 1,500 to 2,500 words.

It must contain, in this order:

1. Headline, narrow and accurate. Use this form: "The free-data programme is closed as failed. Under the lab's limits, no design tried in four rounds reached a market-level test with power. Market-level tests run with power to date: 0. This is a statement about the designs tried and their power, not about whether inequality is mispriced." Then name the designs the statement covers: national Treasury and rates designs (Rounds 1 and 2), a 50-state labour panel (Round 3, one well-powered null on a sector-mix indicator and state unemployment), and the Round 4 AI-incidence family (R4-L version 1 with the Felten LM-AIOE score at NAICS4 with sector, routine-task and wage controls; R4-M industry spread; R4-F not built). Do not write "free data cannot test" without that list.
2. Why it failed, labelled as reasoning from the designs tried and the review, not as a tested finding. Where free data has many independent units, the outcome is not a traded price. Where a free traded price exists, it is one time series, and a spread needs about 14.8 divided by its squared annual Sharpe ratio in years. Exposure measured as an industry or category average caps effective units near the industry count. The sealed window plus a 36-month horizon limits forward periods to about ten quarters.
3. Errata to report_4: a table of E1 to E14 with the corrected wording or number beside the original.
4. The mission-chain arithmetic (E10), with the checked or unverified spending share.
5. What was never tested: the consumer-credit leg (E13); any firm-level design; any event design. State that the review's desk-rejected themes are listed in an appendix with reasons.
6. Licence deviations table: every source used while any licence flag was unverified (Ken French: automated download and AI processing; QWI: redistribution; NAICS crosswalk page: terms unread), what was read, what was published from it, and the current ruling.
7. Contamination statement: the register lists known sources only; model knowledge of 2024 to today is assumed to cover every popular inequality or AI narrative; any theme that matches a published post-2022 finding counts as known and priced; the exposure vintage (E8).
8. Ledger and counts: trials 5; slots 3 of 5 spent, 2 reserved; card tests 24; cards 43; desk-rejected themes N; pre-screens N. The full ledger.
9. Mission-coherence table for all rounds, with the running line "market-level tests run with power to date: 0".
10. Process defects found: E5, E11, the spec-authoring defect, and what section 4 fixed.
11. Status: closed. No card, variant or theme is written after this report. Pointer to the decision memo and the re-open path.
12. Owner actions (section 10).

## 7. The costed decision memo for the owner

Path: reports/decision_memo.md, one to two pages, for a reader who has not followed the rounds. The default is to do nothing, and that is a sound choice. Rank the options smallest cost first. Start from the table below, replace reviewer guesses with section 5 numbers where they exist, and keep every "(unverified)" mark you cannot remove. Odds are the review synthesizer's judgement, not computed; label them so.

| # | Option | Cost (public list price, date checked) | What it buys in effective units | Honest odds |
|---|---|---|---|---|
| 0 | Stop here | USD 0 | Nothing further. The record is clean and closed. | Certain |
| 1 | Owner approves a contact for sec.gov | USD 0; owner action | Filing dates, XBRL revenue, 10-K store footprints by state. No prices, so no market test. It triggers one pre-screen that measures the effective firm units of a store-footprint exposure (guesses: tens to 200). It also unlocks auto-ABS loan data, a mechanism test only. | About 1 in 5 that the pre-screen clears the bar with an anchored effect. No trade can come from this step alone. |
| 2 | Option 1 plus a daily price file with delisted stocks | EODHD "Historian" USD 199 a year (2026-12-16; "Personal use"; delisted coverage unverified). Norgate Platinum USD 630 a year or USD 346.50 for 6 months (2026-12-17; delisted from 1990). Three forward years: about USD 600 to 1,900. | About 3,000 to 7,200 announcement events, which are noise units. Inequality units stay what option 1 measured: about 10 quarters for a national signal, 10 to 20 for category exposure. Buy only after a passed pre-screen. | Changes nothing on its own. Given a passed pre-screen, perhaps 1 in 3 to pass the gate on real volatility. Whole chain to a tradable, proven result: about 1 to 3 in 100. |
| 3 | Options 1 and 2 plus firm-level customer-income, card-spend or foot-traffic data | Price not public (one reviewer expects five figures or more a year; unverified) | The only option that adds inequality variation at firm level: about 3,000 nearly independent events in ten quarters, against about 4,200 needed at the one haircut anchor offered (unverified). | Marginal even then: under 1 in 4 to pass the gate inside 36 months; under 1 in 10 for a proven result. |
| 4 | Firm workforce data | Price not public | Rescues the labour leg only. No traded outcome. | Does not serve the goal. Not recommended. |

The memo must also say:
- Licence warnings before any spend. The lab's rule excludes personal-use-only terms. EODHD's cheap plans are labelled personal use. The Norgate agreement, as summarised by a fetch tool and not read in full, appears to license one natural person for non-commercial use, to require AI workflows to be started by that person, and to require deletion of the data when the subscription ends (unverified). The owner must read the vendor agreement for storage, automated and AI processing, derived publication, own-account trading and retention before buying. If the terms do not allow agent processing, option 2 is not available at these prices.
- For alternative data (option 3), the vendor's sourcing, privacy and no-MNPI representations must be read first.
- The staged rule: nothing is bought until a free pre-screen shows the purchase would clear the gate. If a later covariance-only gate on bought pre-2022-11 prices shows power below the required level, or below 0.70 under fat tails or bootstrap, the programme closes for good and no further spend follows.
- What no option fixes: the sealed window, the wait of about three years to a verdict (around 2030), the missing external anchor for a public inequality signal at announcements, and the two remaining slots.
- A plain recommendation. The synthesizer's view: stop, or at most take option 1, because it is free and ends in a measured yes or no within one session.

No vendor contact, sign-up or quote request. Re-fetch a public price page only to confirm a figure, and record the date.

## 8. The dormant re-open path

Write closeout/REOPEN.md describing the path below. You do not create or draft the trigger file; you only list its fields.

Trigger. The lab re-opens only when the owner writes governance/reopen.yaml (a protected path, so only the owner can). It names exactly one lifted limit: (a) a contact approved for a named host; or (b) a named data product bought, with the licence terms the owner read; or (c) a named theme with the cumulative search count accepted. It also restates that the gate, the holdout and the slot count are unchanged. A chat message, a director record or a reviewer's suggestion is not a trigger.

Mandatory pre-screen, before any review panel, spec, card or spend. One session of at most two hours, routine models, no outcome data. It writes prescreen/<theme>.yaml with:
- the unit, and the level at which the inequality variable varies;
- effective units after the mandated controls, from the predictor alone;
- the Satterthwaite df and both bars (normal floor 3.84 standard errors; t-based at that df);
- the plausible effect with its external anchor (a verified publication with data ending before 2024, haircut for returns, or a smallest effect of interest derived by written arithmetic); author judgement is not an anchor, and no anchor means fail;
- a noise figure from a cleared or published source, or a stated range;
- power or MDE against the bar; for any single series, years = 14.8 / SR squared;
- the forward wait against 36 months; identification may not rest on fewer than 12 time periods;
- licence and host status for every source, including whether an approved contact exists for each host;
- a named listed instrument that a USD 100k to 1M retail account can trade, with a cost estimate; a design with no traded outcome is a mechanism test and never takes a slot;
- why it is inequality content and not a generic factor, and why it does not match a published post-2022 finding.

Any failed field kills the theme. The kill is logged and counted. A pass is the only thing that allows a persona review and a new spec. A new spec keeps every rule in section 3, adds a null-size table to the power gate (rejection rate at zero effect for each clause), prints each clause's MDE with the binding clause named, and has its seeded cards pre-screened by the synthesizer before it is issued. A day-0 reaction to public news is pricing; a level-4 claim needs post-event drift. Bought files are cut by date while streaming; nothing dated 2024-01-01 to the registration time is stored.

A re-open continues this programme. It inherits the ledger at 5, the search counts, the holdout and the two reserved slots. It is not a fresh start.

## 9. Close-out manifest and witness

Write closeout/MANIFEST.yaml by code: every gate record, ledger file, power record, licence record and raw-file sha256, the final hashes of round4/gates/chain.jsonl and logs/decisions.jsonl, and the sha256 of the close-out report, the memo and REOPEN.md. Raw files stay gitignored; state that byte-level replication is unavailable where a licence bars redistribution.

Witness: if the session's GitHub tooling can post a comment on draft PR 5, post the manifest's sha256 there and record the server-set time. If it cannot, do not work around it: put the hash in your final message to the owner and add "post the manifest hash as a PR comment" to the owner actions.

## 10. Owner actions (the lab does not do these and does not mark them done)

- Decide on the memo: stop, or write governance/reopen.yaml naming one lifted limit.
- Read any vendor agreement yourself before any purchase.
- governance/fetch_allowlist.yaml: remove the excluded domains; decide whether dartmouth.edu is added or the Ken French source is dropped; decide whether fetch code must consult the allowlist.
- Rule on the Ken French licence deviation (keep the aggregates as published, or withdraw them).
- governance/state.json: reconcile to trial 5 and the locked holdout.
- governance/holdout.lock: amend the wording so the seal ends at a witnessed registration time, not "present".
- governance/approvers.yaml: decide whether the account used by earlier agent commits stays an approver.
- Confirm repository visibility.
- Post the manifest hash if the lab could not.

## 11. Reporting and claims language

Carried over from v5 section 8. Say "hypothetical" and "simulated". Never write "alpha", "edge" or "profitable" without "before costs" or "after modelled costs". No ticker lists to buy or short, no sizing. Every number resolves to a code-written file. Odds in the memo are labelled as judgement. Never write a contact address anywhere. Every report and the memo open with:

> Exploratory research produced with AI agents. Not investment advice or a recommendation to buy or sell any security. Results are hypothetical, may contain errors, are not validated for trading, and the AI models that produced them were trained on data covering part of the period studied. Past or simulated performance does not predict future returns.

## 12. Model routing

The owner's rule stands: Opus directs, cheaper models do routine work, and Fable is used only where an independent adversarial read changes the outcome. No agent grades its own work.

| Role | Model | Notes |
|---|---|---|
| Director | claude-opus-5-5, high | Briefs, decision records, the close-out report and memo narrative. Writes no computation code. |
| Builder | Sonnet, separate agent | Section 4 fixes, the effective-units code, the manifest. |
| Code auditor | Sonnet, fresh context | Every diff; re-derives E2 to E4 independently. |
| Licence clerk | Sonnet | Relabels records; quotes raw terms text. |
| Fact check, hash and manifest checks, lint, tests, contact scan | Haiku | Routine checks. |
| Close-out adversary | claude-fable-5-2, at most one launch | One pass over the report, memo and REOPEN.md before they go to the owner. It looks for overclaim in either direction, a wrong number, a hidden search, and any wording that could be read as a recommendation to trade. Logged with its reason. |

Every launch is written to logs/decisions.jsonl before the agent starts.

## 13. Begin

1. Confirm the Round 4 head on claude/project-thread-1ev206. Run `lab status` and the full test suite. Record the trial count (expected 5) and the holdout lock hash in reports/closeout/CHECKPOINT_C0.md.
2. Commit this document verbatim as SPEC_CLOSEOUT.md.
3. Wave C1: section 4 fixes, with audit. Wave C2: section 5 computation. Wave C3: report, memo, REOPEN.md, then the one adversary pass and your responses to it. Wave C4: manifest, witness, final checkpoint.
4. Send the owner one message: the outcome in two sentences, the ranked options table, the owner actions, and the manifest hash. Then stop.

The objective is not to keep the programme alive. It is to leave a record that says what was tried, what failed and why, what it would cost to change the answer, and how small the chance is.
