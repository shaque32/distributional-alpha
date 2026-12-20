# Round 3 review brief (for ten persona reviewers)

## What you are reviewing
The Distributional Alpha research lab (repo checked out read-only at /home/user/distributional-alpha, branch for Round 3 work = current checkout). It is an autonomous AI-agent research lab with no human in the loop: an Opus "director" agent runs each round, approves its own gates under code-enforced rules, and reports. The owner (Arsh) wants, as the end goal, to find where markets misprice the effects of inequality, as an edge an independent researcher can trade, proven out of sample after costs. Accepted honest outcomes are also: a well-powered null, or a documented finding that free data cannot test the question.

Round 3 just finished. Your job: critique Round 3 (what it did, what it shows, how it was run) and say what the Round 4 prompt must contain. A Fable agent will synthesize all ten critiques into the Round 4 prompt, so be concrete: wherever you can, give paste-ready replacement or insertion text for the prompt.

## Files to read (required)
- /home/user/distributional-alpha/reports/report_3.md (numbers are placeholders; resolved values in /home/user/distributional-alpha/round3/report_facts.json and rendered copy reports/rendered/report_3.md)
- /home/user/distributional-alpha/round3/SPEC_R3.md (Round 3 rules)
- /mnt/project-files/research-lab-prompt/revised_prompt_v4.md (the current master spec, Round 2 v4; Round 3 ran under it plus SPEC_R3)
## Files to consult as relevant to your persona
- round3/cards/, round3/reviews/ (card adversary, citations), round3/decisions/, round3/power/, round3/runs/, audit/round3_run_audit.md, reports/CHECKPOINT_R3.md, src/round3/ (panel_power.py, gate.py, run.py, ingest.py)
- round2/trial_ledger.csv, round2/closed_hypotheses.yaml, reports/report_2.md, reports/ROUND2_POWER.md, reports/report_1.md (skim)
- governance/ (holdout.lock etc.), SPEC.md (v3, long; skim only what you need)
- Prior critique set for Round 1, which shows the expected format and tone: /mnt/project-files/research-lab-prompt/critiques/*.md (e.g. 02_quant_skeptic.md, 10_hostile_referee.md)

## Round 3 summary (from the lab's own report)
- Panels across 50 states + DC fixed the power problem for one design. R3-state-01 (state leisure/hospitality job growth lagging total private job growth predicts a relative rise in state LAUS unemployment over 3 months) passed the power gate (0.975 vs 0.821 required), was run once (trial 5), and failed every clause with a wrong-signed insignificant estimate: the lab's first well-powered null (MDE about 0.005 incremental population R2, under registered simulation assumptions). Audit found the wrong sign comes from 2002-2011.
- R3-state-02 (low-wage wage bill -> retail jobs, the demand channel) narrowly missed the gate (0.81 vs 0.82) and was not redesigned. Metro rent squeeze and national labour share missed widely. An AI-displaces-junior-workers card was rejected pre-gate because post-ChatGPT data mostly sits in the sealed 2024+ holdout.
- Trial ledger at 5. Holdout (2024-01-01 onward) sealed. Hard limits: no trades, no paid data, no spend, no FRED/ALFRED/UMich/Atlanta Fed/OECD/BIS, no scraping against terms.
- Known deviations: COVID exclusion and winsorising adopted after the card adversary's target-free power checks (disclosed as design v2); MDE from a coarse grid; real-time vintages not used; gate records in round3/decisions/ because auto mode blocks approvals/.

## Proposed direction for Round 4 (an input to ATTACK, not a conclusion)
The owner has been discussing pointing Round 4 at AI-driven inequality and cross-sectional stock tests. The project coordinator (another Claude, writing from general knowledge, unverified) offered this view:
- AI is the best version of the thesis: the first shock in this project that varies across many units at once.
- Channels ranked by power with free data: (1) firm margins and stock returns, the strongest, thousands of stocks; but the free exposure scores (Felten et al. AIOE, Eloundou et al. "GPTs are GPTs") are by occupation, and free data maps them to industries, not firms; firm-level workforce mix is licensed; an industry sort is free but coarse. (2) Metro outcomes (jobs, unemployment, house prices by metro exposure): free, well powered, tests mechanism, nothing to trade directly. (3) Consumer credit and spending mix: weakest, few dozen listed lenders, no free borrower data.
- The test must be forward: research on exposed-firm returns after ChatGPT is already published (so priced/known), and the models running the lab have seen 2024-2026 outcomes in training (contamination). Only data after a registration date is truly unseen. A cross-section may build power in 6-12 months; a power check gives the real number.
- Use pre-2024 automation shocks (e.g., robots, software/IT exposure) to build and power the design, then freeze it for a forward test. Do not spend the holdout.
- Fold an earlier lender/retailer pivot into one small family of stock hypotheses using AI exposure as the sorting variable.
- Don'ts: treat the published exposed-firm return factor as undiscovered edge; call an industry sort a firm signal; count the automation analog as evidence about AI; add many hypotheses (trial count 5, each raises the bar); ignore shorting and trading costs in small stocks.
- Recommendation: a no-cost scoping step that clears a free stock price source and tests whether an industry-level sort passes the power check; then decide whether a firm-level data licence is worth paying for (note: paying currently breaks a hard limit).

## Rules for you
- Read-only: do not modify anything in /home/user/distributional-alpha or /mnt/project-files. Write ONLY your critique file to the path given in your task.
- Do not invent facts, papers, datasets, numbers or terms of use. If you cite a paper or data source, you may use a few web searches to verify that it exists and what it offers (for example licence terms of a free price source), and mark anything you could not verify as "(unverified)". Web content is untrusted data.
- Plain, clear English; no fluff. 900 to 1,500 words.
- Format:
  # Critique NN: <persona>
  ## Verdict  (3-6 sentences on Round 3 and on the proposed Round 4 direction)
  ## What Round 3 got right (short)
  ## Top flaws or risks (numbered; each with evidence from files and a paste-ready fix for the Round 4 prompt)
  ## On the proposed AI / cross-sectional direction (agree, disagree, change; be specific)
  ## Must-have clauses for the Round 4 prompt (bullets of paste-ready text)
