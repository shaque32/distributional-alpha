<!-- template: report_factcheck v1 -->
# Report fact-check: reports/report_2.md

- Reviewer: report_factcheck (claude-opus-5-5). Date: 2026-12-16.
- Read: `reports/report_2.md` (source, for the file and key behind every placeholder) and `reports/rendered/report_2.md` (values); `round2/R3/power_summary.json`, `round2/R3/report_facts.json`, `round2/R1/diagnosis.json`; `reports/ROUND1_DIAGNOSIS.md`, `reports/rendered/ROUND2_POWER.md`; the power record `round2/power/R2-fiscal_inflation-02/v1.json` in full and `round2/power_log.tsv`; the ten cards in `round2/cards/` (predictor, stage targets, horizons, plausible effects); the verdict lines of all twenty adversary reviews and the summary sections of all ten citation reviews in `reviews/round2/`; the opening of each rejecting review; `reviews/round2_R1_diagnosis.{fable,opus}.md` (verdict lines); `audit/round2_R3_power_and_ingest.md`; `round2/decisions/R0_*.md`, `R1_rulings.md`, `R2_data.md`, `R3_rulings.md`; `round2/trial_ledger.csv`, `round2/scores.csv`; `src/round2/report_facts.py` (key definitions), `src/round2/designs.py` (docstring and `main`), `src/round2/cli.py` (usage), `src/evaluation/render_report.py` (number format); `governance/approval_mode.yaml`; the Round 2 brief `revised_prompt_v4.md` sections 0 to 9; `SPEC.md` sections 1, 2, 7, 8, 11 and 13.
- Checked by code: sha256 of `governance/holdout.lock` equals the hash in the report and in `reports/CHECKPOINT_R0.md`.
- Not read: any data file holding target values (store, charge-offs, Treasury returns or curve values), project memory, any power record other than fiscal_inflation-02 beyond the summary rows.
- Numbers below are quoted from code-written files with their key paths. Suggested wording uses placeholders or words, never typed numbers. Anything marked "my inference" is not code output.

## Verdict: accept with corrections

The headline is supported: no card test passes the power gate, so the round ends in the third outcome of brief section 0, and the report says plainly that this is not evidence of absence. Every placeholder resolves to the right file and key. All fourteen power-table rows point at the matching `test_id` in `power_summary.json` (rows 0 to 13 map to credit-01, credit-02, fiscal_inflation-01 A and B, -02, -03, -04, rates-01 A and B, rates-02 A and B, rates-03 A and B, rates-04, exactly as labelled). The `report_facts.json` and `diagnosis.json` keys are the quantities the prose describes. All twenty adversary verdicts in the status table match the review files and the `adversary_fable` / `adversary_opus` fields. The trial count (four, all Round 1), zero Round 2 registry rows, zero frozen hypotheses, the unchanged holdout hash, the cap of two design versions and the thousand draws per simulation are all correct. No number is typed into the prose except those written as words (findings 6 and 13 touch on two of these).

Five findings (1 to 5) are blocking. They are not wrong numbers. They are statements of scope, of what was not done, and of what the literature says that go further than the cited files. Findings 6 to 20 are missing caveats and omissions against brief section 8 and SPEC section 13. I would fix 6 to 13 before Gate 4.

## Blocking findings

### 1. [BLOCKING] Executive summary: the question is narrowed, and the answer is stated more broadly than the evidence

- Location: "The question" and "The answer".
- Problem (a): the report rewrites the central question. Brief section 1 asks whether distributional stress predicts "errors in market pricing (rates, consumer credit, consumer equities) beyond what rates, spreads, earnings and surveys already price, in ways that are executable after costs, carry and risk". The report's version adds macro outcomes, drops equities and executability, and keeps "the pricing of ... consumer credit". No Round 2 card tested credit pricing: both credit cards target the bank card charge-off change at claim level three (`round2/cards/R2-credit-0{1,2}.yaml`, `claim_level: 3`), and no card addressed consumer equities. Those parts are untestable because no licensed price source was cleared (brief section 5.2), not because of power. The report says this only in Limitations.
- Problem (b): "With free public data, this question cannot be tested with enough statistical power." The evidence covers ten designs built on free national time series. The report itself names a free-data route not tried (Open questions: "the most promising free-data route not tried", a state-level panel), and its "Data that would help" column lists several free BLS or SEC sources (state-level wage bills, metro rent and pay panels, card trust data; my inference that these are free). So what the evidence supports is: untestable with power on the free national series the lab cleared, with the designs written in Wave R3.
- Fix: quote the section 1 question verbatim, then state which parts Round 2 could reach (Stage A macro outcomes at claim level three; front-end Treasury excess returns at level four) and which it could not (credit and equity pricing: no licensed price source). Rewrite the answer as, for example: "With the free national time series the lab cleared, none of the ten designs could test the question with enough statistical power. Credit and equity pricing could not be tested at all without a licensed price source. Free regional panels were not tried."

### 2. [BLOCKING] "What was not done": "No ... other target was loaded" is not true as written

- Location: executive summary, "What was not done, by design", second sentence; repeated in spirit by "Before any target was loaded" in "Why".
- Evidence: the Stage A outcome series (core CPI, CPI rent of primary residence, the CPS unemployment rate) were loaded into the store in Wave R2 (`round2/decisions/R2_data.md`), and their lagged values entered the spanning regressions of seven Stage A designs: rates-01, -02, -03, -04 and fiscal_inflation-01, -03, -04 (`audit/round2_R3_power_and_ingest.md`, finding 1; ruling R3-8). The design builder also loads the whole store, GSW and H.15 rows included, into memory before selecting series (audit finding 10). What holds is narrower: no Treasury return or charge-off value was computed or read, and no forward Stage A outcome was read (audit verdict paragraph). Separately, holdout-period charge-off values were seen by a domain author (R3-4); the executive summary says the holdout "was not opened" without cross-reference.
- Fix: "No Treasury return or charge-off value was computed or read, and no future value of any Stage A outcome was read. Past values of the Stage A macro outcomes entered the spanning measure of seven Stage A designs, as the core baseline allows (audit finding 1, ruling R3-8). No trial was spent ... The sealed 2024-onward holdout was not opened; one exposure of published charge-off values is recorded under Limitations (ruling R3-4)."

### 3. [BLOCKING] Simplifications: "on balance, favour passing" re-asserts a withdrawn claim and contradicts Limitations

- Location: "Evidence for and against", "Net": "Even under simplifications that, on balance, favour passing (`audit/...`, finding 4)". Limitations, third bullet: "move power by small amounts in both directions".
- Evidence: ruling R3-8, finding 4: "The claim in R3-2 that every simplification favours passing is withdrawn: the audit shows effects in both directions". Audit finding 4 table: two simplifications favour passing, one is neutral, two are not uniform, one works against passing (IVX on for credit-01). Audit finding 4 does not say "on balance". The two sentences in the report contradict each other. "Small amounts" also understates the audit: the rates-03 assumption that the residualised predictor exists from the first origin moved power from 0.378 to 0.447 (finding 3); the Stambaugh setting moved rates-03 Stage B between 0.418 and 0.527; the most favourable stacks reached 0.588 and 0.596 (finding 4), against a gate of 0.8208.
- Fix (Net): "The code audit found the design simplifications move power in both directions; its most favourable combinations still left the best tests well below the gate (`audit/round2_R3_power_and_ingest.md`, findings 3 and 4)." Fix (Limitations): replace "by small amounts" with "by up to about a tenth singly and about a fifth stacked (audit findings 3 and 4)" or cite the figures by placeholder if a code-written file is extended to carry them.

### 4. [BLOCKING] What the literature says is overstated in three places

- Locations and evidence:
  - Executive summary: "Across all cards, the cited literature supports effects no larger than {{max_plausible_oos_r2}}". The value is the largest plausible effect the card authors chose. Every citation review says the plausible value is the author's judgement, not a number in any source: fiscal_inflation-01 Stage A and B "partly supported", rates-03 Stage A "partly supported", fiscal_inflation-02 "not contradicted, but not derived from a source" (`reviews/round2/*.citations.md`, plausible_oos_r2 sections).
  - Power-table preamble: "an out-of-sample R-squared justified from published results, checked by the citation verifier". Same evidence.
  - "Against a detectable effect": "The same literature puts the incremental forecasting gain of distributional measures at or near zero for core inflation and one-month bond returns". The cited studies measure aggregate hourly earnings, activity variables and single bond predictors (rates-01 and rates-02 citation reviews: "wages add nothing out of sample", "AHE forecasts at or below the benchmark"). The cards found no published out-of-sample test of these distributional measures.
- Fix: "The card authors set plausible effects no larger than {{...max_plausible_oos_r2}}, as judgements bounded by published results for aggregate wage and activity predictors; the citation verifiers found the bounding numbers in the sources and labelled the values themselves as judgements." Against: "For aggregate wage and activity measures, the cited literature finds out-of-sample gains at or near zero for core inflation and one-month bond returns; no published out-of-sample test of the distributional measures was found."

### 5. [BLOCKING] "What would change the answer" and the "Data that would help" column are presented more firmly than the evidence, and are classified inconsistently

- Location: executive summary, last paragraph; power table, last column.
- Problem (a): nothing in the lab simulated power with any of these data. Some would change what is measured rather than power: consensus forecasts turn Stage A outcomes into surprises, which are, if anything, harder to predict (my inference), so they serve claim relevance, not detectability. The brief asks for the data "that would make it testable" (section 0) or "that would change that" (section 7); the report should say this is a judgement.
- Problem (b): the summary calls them "Data the lab may not use, because it is paid, restricted or not cleared", but the column adds metro-level rent and pay panels, metro vacancy and new-lease rent indexes, state-level wage bills and monthly trust data, which are not in the summary list and some of which are free and simply not tried (Open questions says so for the state panel). A long monthly means-tested transfer series is not a paid source; R3-3 and the fiscal_inflation-02 reviews describe it as a gap.
- Fix: retitle the column "Data that might help (director's judgement; not simulated)". Tag each entry as paid, excluded by terms, not available, or free and not tried. Change the summary to "Data that might change the answer, none of which was simulated: paid ... ; excluded by terms ... ; not available ... ; free but not tried (state and metro panels) ...". State that the free routes are the first step, since they need no rule change.

## Non-blocking findings (fix before Gate 4: 6 to 13)

### 6. "The gap is between two and several times the plausible effect, which no permitted design lever closes"

- Location: "Net".
- Evidence: `power_summary.json#rows.*.ratio_mde_oos_to_plausible` runs from 1.917 (rates-03 Stage A, `rows.11`) to 9.170 (rates-02 Stage A, `rows.9`); fiscal_inflation-02 has none. "Two" is a statistic written as a word, and it is slightly above the smallest ratio. "No permitted design lever closes" is the director's judgement in R3-6; no alternative design version was simulated for any card (`design_versions_used`, at most two, one per stage).
- Fix: have code write the min and max ratio into `report_facts.json` and cite them, or say "about two to nine times"; and "The director judged that the section 5.2 levers were already at their limits and tried no further design (ruling R3-6); this was not simulated."

### 7. "simulated the full promotion threshold"

- Location: executive summary, "Why".
- Evidence: the full-baseline clause and the Stambaugh correlation were not simulated (R3-2; the report's own Limitations); each power record lists "Gaussian homoskedastic shocks" and "baseline terms have zero true coefficients" as limitations (`round2/power/*/v*.json#result.limitations`).
- Fix: "simulated every clause of the core promotion threshold (the full-baseline robustness clause and the Stambaugh correlation were not simulated; shocks are Gaussian)". Add the shock assumption to Limitations.

### 8. Equivalence bound and MDE columns need their unit caveat

- Location: power table header and the note under it.
- Evidence: audit finding 4 and ruling R3-8: the MDE in incremental population R-squared depends on the spanning setting (credit-02: 0.142 at zero spanning against 0.086 at the measured 0.8181); the out-of-sample figure is the stable one. `reports/rendered/ROUND2_POWER.md` carries this note; the report does not. rates-03 and credit-02 were simulated with zero spanning (R3-2). The out-of-sample column is the median simulated walk-forward value (`labels.median_oos_r2` in each record).
- Fix: header "MDE as median simulated OOS R-squared"; add under the table: "The equivalence bound is in incremental population R-squared and depends on the spanning setting; the out-of-sample MDE is the stable figure (audit finding 4). rates-03 and credit-02 were simulated with zero spanning."

### 9. fiscal_inflation-02 row lacks its design caveat

- Location: power table, fiscal_inflation-02 row; status table.
- Evidence: the design is hand-written with assumed `predictor_ar1` 0.9 and `baseline_r2` 0, and the Daily Treasury Statement was not loaded (R3-3; `round2/power/R2-fiscal_inflation-02/v1.json#design_provenance.note`). The grid stopped at an incremental population R-squared of 0.8905 (`result.grid_top`), not the 0.9 named in brief section 5.1.3, where power was 0.808 (`result.scanned`, last row): above the nominal 0.8 and below the Monte Carlo adjusted gate of 0.8208.
- Fix: a footnote: "Assumed design parameters, not measurements; the transfer series was not loaded (ruling R3-3). The grid stops just short of the 0.9 named in brief section 5.1.3; power at the top of the grid is below the gate." Cite the values by placeholder.

### 10. Untouched segment lacks the wording ruling R0-1 requires

- Location: "Reproducibility and trial counts", untouched-segment bullet.
- Evidence: R0-1: "Every Round 2 result that cites it must also say that Round 1 code computed (but never used) 12-month returns there, and that every model's training data includes the post-war rate history in general. It is therefore 'untouched by any Round 1 estimate', not 'unseen'." `diagnosis.json#D9_contamination.computed_in_memory_only_from` = 1959-01-31. `ROUND1_DIAGNOSIS.md` line 41 says untouched segments "must carry the ruling's wording". Note also that the key `untouched_segment_end` holds the start of the touched window (`src/round2/report_facts.py`, line 23). The prose reads it correctly.
- Fix: add "Earlier history is untouched by any Round 1 estimate, not unseen: Round 1 code computed 12-month returns in memory from {{run:round2/R1/diagnosis.json#D9_contamination.computed_in_memory_only_from}} without using them, and every model's training data includes the post-war rate history (ruling R0-1)."

### 11. Open design issues that R3-7 says go to the final report are missing

- Location: "Evidence for and against" and "Open questions".
- Evidence: R3-7 lists, for "any future test": pre-1983 core CPI, CPI rent bias, the base-year term in 12-month-change targets, delinquency missing from the credit baseline, roll-down in Stage B, and the holdout boundary of the rates cards. The report mentions only the first two. Further future-freeze conditions are also missing: the lagged-target ruling (R3-8 finding 1: "Any future freeze must state it"), the 120-month first-origin rule not written into the cards (audit finding 4), and the month-end date error in the simulated designs (audit finding 2, fixed in code; the records stand).
- Fix: add a short "Open design issues for any future test" list under Open questions with these items and their sources.

### 12. Governance and deviations section is incomplete

- Location: "Governance and deviations".
- Evidence and fixes:
  - Ruling R3-5 (quarterly decision dates for the credit cards, against brief section 5.2) is a deviation and is not mentioned. Add it.
  - Ruling R3-3 (fiscal_inflation-02 designed by hand with assumed parameters). Add it.
  - The reviewer list omits the Wave R1 results adversaries (`reviews/round2_R1_diagnosis.fable.md`, `.opus.md`, both "accept with corrections", R1-2) and the R0 auditor (`audit/round2_R0_power_and_checks.md`). The priority scorer's output is `round2/scores.csv`, not under `reviews/round2/` or `audit/`. Correct the sentence.
  - "The code audit passed with fixes": say which fixes were applied (findings 2 and 3 in code; finding 1 by ruling; finding 4's population-unit annotation in ROUND2_POWER.md) and which were recorded as immaterial (5 to 10; the finding 8 parser hardening items are not stated as done).
  - The report is a "draft for Gate 4"; the Gate 4 record falls under the same protected-path block as Gate 1. Say it is also left for Arsh.
  - The Arsh instruction is accurate (brief section 2; `governance/approval_mode.yaml`, authorised 2026-12-15).

### 13. Items brief section 8 and SPEC section 13 require that are missing or thin

- "The full trial ledger across both rounds" (section 8): only counts are given. Add the four ledger rows (trial, run id, hypothesis, kind, confirmatory) from `round2/trial_ledger.csv`, by placeholder or as a code-written table.
- "Ranked research-priority map" (SPEC section 13): absent. `round2/scores.csv` holds the scorer's plausibility, novelty, data-access and feasibility scores for all ten cards. Add a ranked table (ordinal, not evidence; SPEC section 9).
- "Rejected hypotheses with reasons" (SPEC section 13): the status table gives verdicts only. Add each rejected card's single strongest reason from its reviews. Examples: rates-02 and rates-04 use aggregate pay rather than a distributional split; fiscal_inflation-02 is untestable by construction; fiscal_inflation-04's mechanism is contradicted by its own source and the card duplicates others; credit-02 is spanned by unemployment by construction.
- "Separate trading-viability list": one sentence in the executive summary. Make it an explicit, empty list under its own heading.
- Brief section 5.1.4 let failing cards run as exploratory. Say that none were, and why (section 7 stop; R3-9).

## Non-blocking findings (minor: 14 to 20)

### 14. Round 1 diagnosis: power figure needs its unit and scope

- Location: Round 1 diagnosis, Power bullet.
- Evidence: Round 1's grid is total population R-squared of the predictor term, and only the Clark-West and out-of-sample clauses were simulated, so the power figures are an upper bound for the full threshold (`ROUND1_DIAGNOSIS.md`, D1 row; `diagnosis.json#D1_D8_power.C1.clauses_simulated`; correction recorded in R1-2).
- Fix: "At the largest total population R-squared Round 1 simulated ... (Clark-West and out-of-sample clauses only, so an upper bound)." Optionally add one line each for D5, D6, D7 and D9. Qualify "without reading any target": the D9 scan opened saved Round 1 files only to find dated values (ruling R1-1). State the R1 adversaries' verdicts.

### 15. Citation-verifier sentence needs its caveats

- Location: "For a real but small effect": "The citation verifier confirmed every number the cards attribute to a source."
- Evidence: true for numbers (every citation review: no number missing from its source), but the reviews also record extraction caveats (Gargano et al. column mapping by position; a row-layout caveat), "partially" verdicts (two each on the credit cards), unconfirmed publication venues (fiscal_inflation-01, -03), unfetched items (fiscal_inflation-01 items 3 and 4), and a mechanism claim the source contradicts (fiscal_inflation-04).
- Fix: append "...; they recorded extraction caveats, some partial support for wording, and one mechanism claim contradicted by its source (fiscal_inflation-04)".

### 16. Data sources section omits items in `R2_data.md`

- Missing: the Round 1 sources reloaded unchanged (GSW curve, H.15, CE shares, CPS deciles); the cleared-but-not-loaded list (Board charge-offs, Daily Treasury Statement, NY Fed EFFR, SOFR and ACM); the pre-June-2003 leisure and hospitality reconstruction; the CPI rent bias reported to persist to 1985 (the report says only "early CPI rent"); GSW short maturities being extrapolations. Add them.

### 17. The reproduction recipe would not reproduce

- Location: last Reproducibility bullet.
- Evidence: `cli.py` never overwrites a record. Re-running `power <design>` on a card with records appends a new design version, which counts against the cap of five and needs a lever (`src/round2/cli.py`, lines 33 to 60). After the date fix, the builder no longer regenerates the simulated designs from scratch (`designs.py` docstring). The records embed the design actually simulated, and the auditor reproduced them in memory with seed 20261216 and a thousand simulations (audit scope and finding 3).
- Fix: "Re-run `power_gate` in memory on the design embedded in each record (seed and draws in the record); running `cli power` again would log a new design version."

### 18. Status table: one adversary verdict is conditional

- fiscal_inflation-03, Fable: "revise, and run only as exploratory. If the defect below is not fixed, reject." The table's "revise" is correct but loses the condition. Add a footnote.

### 19. Gate power value needs one clause of explanation

- "The gate needs power of at least {{gate_required_power}}": readers of brief section 5.1.4 expect 0.8. The value is `power_target_mc_adjusted` (target 0.8 plus the Monte Carlo margin at 95 percent confidence; `result.power_target`, `result.mc_confidence`). Add "(the 0.8 target plus a Monte Carlo margin)".

### 20. "A larger true effect would have been detectable"

- Location: Limitations, second bullet. An effect at or above the MDE would have been detected with at least the target power, not with certainty, and fiscal_inflation-02 has no MDE. Fix: "An effect at or above each test's MDE would have been detected with at least the target power; fiscal_inflation-02 reached no MDE on its grid."

## Checked and correct (no action)

- All fourteen power-table placeholders and the `rows.12` citation in the executive summary point at the labelled test.
- `report_facts.json`: `power_tests` 14, `power_cards` 10, `power_pass` 0, `max_power_at_plausible` 0.465 (rates-03 Stage B), `min_mde_median_oos_r2` 0.02345 (rates-03 Stage B, plausible 0.01), `max_plausible_oos_r2` 0.03, `trial_count_*` 4 / 4 / 0, `round2_registry_rows` 0, `design_versions_max_per_card` 2, `n_sims_per_test` 1000, `untouched_segment_end` 1984-01-31 (= `diagnosis.json#D9_contamination.earliest_estimation_touched_window`).
- `holdout_lock_sha256` equals `sha256sum governance/holdout.lock` and the R0 and R3 checkpoint headers.
- Round 1 diagnosis placeholders resolve to the described quantities; `power_by_design_lever.5` is the monthly 1972 to 2023, one-month row and is the smallest MDE of the six.
- Status table: each card's predictor summary, Stage A and Stage B targets and horizons match the cards; rates-04, fiscal_inflation-02 to -04 and the credit cards have no Stage B; "half the cards" = the five both panels rejected (R3-7).
- "No backtest ... no strategy listed as viable", "no hypothesis frozen or run", zero Round 2 trials, and "no 2024 or later observation written to the store" are supported (`trial_ledger.csv`, `report_facts.json`, `R2_data.md`, R3-9).
- Disclaimer present and verbatim (SPEC section 11).
