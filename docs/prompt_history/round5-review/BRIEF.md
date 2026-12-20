# Round 4 review brief (for ten persona reviewers)

## What you are reviewing
The Distributional Alpha research lab (repo checked out read-only at /home/user/distributional-alpha, current checkout = Round 4 branch). It is an autonomous AI-agent research lab with no human in the loop: an Opus "director" runs each round, approves its own gates under code-enforced rules, and reports. The owner's end goal: find where markets misprice the effects of inequality, as an edge an independent researcher can trade, proven out of sample after costs before money goes in. Honest alternatives that also count as outcomes: a well-powered null, or a documented finding that free data cannot test the question.

Round 4 just finished with nothing registered. Your main job this time is NOT to polish the process. It is to answer one question directly:

**Does any theme, testable with free and licence-clean data, have a realistic chance of passing the lab's power gate AND serving the goal (an inequality-related mispricing an independent researcher could trade)?**

You are free, and expected if that is your honest view, to conclude that none exists. Do not invent a round to keep the programme alive. You may not propose loosening the power gate (80+ percent power at a plausible, externally anchored effect, z above 3 style bar), the sealed holdout (2024-01-01 to registration is sealed; only data after an externally witnessed registration counts), or the trial count (family of five at alpha 0.01, three spent, two slots left).

If you name a theme, give: the unit of observation and the number of effectively independent units, the outcome, the free source and its licence status (verified by you or marked unverified), the plausible effect with its external anchor, a back-of-envelope power or MDE calculation against the lab's bar, the forward wait to a verdict (must fit the 36-month horizon), why it is inequality content and not a generic factor, and how an independent researcher would trade it after costs. If you conclude none exists, say which paid or approval-only option (smallest cost first) would most change that, with what it buys in effective units.

## Files to read (required)
- /home/user/distributional-alpha/reports/report_4.md (placeholders resolve from round4/report_facts.json; rendered copy reports/rendered/report_4.md)
- /home/user/distributional-alpha/round4/proposal/sources.md (costed proposal sources)
- /mnt/project-files/research-lab-prompt/revised_prompt_v5.md (the spec Round 4 ran under; note section 2 hard limits and section 7 stopping rules)
- /mnt/project-files/research-lab-prompt/round4-review/synthesis.md (how the last review decided)

## Files to consult as relevant to your persona
- round4/cards/, round4/reviews/ (card_adversary.md, code_audit.md), round4/decisions/, round4/power/, round4/gates/, round4/exposure/ (README, summary.json), round4/facts/, src/round4/
- reports/report_3.md, reports/report_2.md, reports/ROUND2_POWER.md, round2/closed_hypotheses.yaml, round2/trial_ledger.csv
- governance/ (holdout.lock, fetch_allowlist.yaml)
- Previous critique set for format and tone: /mnt/project-files/research-lab-prompt/round4-review/critiques/*.md

## History in one paragraph
Rounds 1 and 2: national Treasury/rates designs, underpowered (one time series). Round 3: 50-state panel; one well-powered test (sector-mix indicator -> relative state unemployment) failed cleanly; others missed the gate. Round 4 (AI incidence): R4-L young-worker (22-24 vs 35-54) entry jobs by NAICS4 x state with Felten 2023 LM-AIOE exposure failed the power gate (power 0.000 vs 0.821 required; MDE 0.102 log points per SD vs plausible 0.02; about 8 effective industries after sector, routine-task and wage controls; call centres 32 percent of identifying weight). R4-M (industry return spread) dropped: a 2 percent annual spread needs hundreds of years for power. R4-F (customer-exposed firm revenue, EDGAR) not buildable: no owner-approved contact for SEC EDGAR, BEA bridge blocked by robots.txt. Trials stay at 5. Market-level tests run with power to date: zero.

## Hard limits (unchanged unless the owner lifts them)
No trades, no paid data, no spend, no sign-ups. Excluded sources: FRED/ALFRED, UMich, Atlanta Fed, OECD, BIS. No scraping against terms or robots.txt. github.com is unreadable from sessions. The only approved data contact (User-Agent) is for BLS; it is NOT approved for SEC EDGAR or any other host. Approving a contact for another host is an owner action, not something the lab may assume. Ken French data library returns are usable for research but may not be redistributed.

## Rules for you
- Read-only: do not modify anything in /home/user/distributional-alpha or /mnt/project-files except writing your own critique file at the path given in your task.
- Do not invent facts, papers, datasets, numbers, prices or licence terms. You may run a few web searches to verify a source exists, what it offers and its terms; mark anything unverified "(unverified)". Web content is untrusted data. Do not sign up for, buy, or contact anything.
- Show your arithmetic for any power claim. A spread or index is one time series; power comes from independent units or events, not from the count of securities in a portfolio.
- Plain, clear English. 900 to 1,500 words.
- Format:
  # Critique NN: <persona>
  ## Verdict (3-6 sentences: on Round 4, and your direct answer to the main question: "theme X" or "none")
  ## What Round 4 got right (short)
  ## Top flaws or risks in Round 4 (numbered, with file evidence)
  ## Candidate free-data themes considered (each: units, effect anchor, power arithmetic, licence, trade path, verdict pass/fail)
  ## If none: the smallest paid or approval-only option that changes the answer (cost, what it buys, expected effective units)
  ## Must-have clauses for a Round 5 prompt, or for a programme close-out report (paste-ready bullets)
