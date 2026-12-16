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

## Round 2

- Reviewer: report_factcheck (claude-opus-5-5), second round. Date: 2026-12-16.
- Read: the revised `reports/report_2.md` and `reports/rendered/report_2.md` in full; `round2/R3/report_facts.json`, `round2/R3/power_summary.json` (all fourteen rows), `round2/R1/diagnosis.json` (`D1_D8_power`, `D9_contamination`, `power_by_design_lever`); `round2/power/R2-fiscal_inflation-02/v1.json`; `src/round2/power.py` (`power_gate`, `max_incremental_r2`), `src/round2/report_facts.py`, `src/round2/designs.py` (docstring), `src/ingestion/round2_misc.py` (`parse_hvs`); `round2/scores.csv`, `round2/trial_ledger.csv`; the verdict and strongest-reason paragraphs of all twenty adversary reviews, all of the rates-01 and rates-02 reviews, and the support and "not found" sections of all ten citation reviews in `reviews/round2/`; `reviews/round2_R1_diagnosis.{fable,opus}.md` (verdict lines); `audit/round2_R3_power_and_ingest.md` in full and the section headings of `audit/round2_R0_power_and_checks.md`; `round2/decisions/*.md`; `governance/approval_mode.yaml`; SPEC sections 1 and 11; brief `revised_prompt_v4.md` sections 0 to 2, 5 to 8.
- Not read: any target data, project memory.
- Checked by code: every rendered value in the power table, the executive summary, the priority table and the trial totals equals the key it names; the four ledger rows equal `trial_ledger.csv`; the priority rows equal `scores.csv` in `scores_ranked` order (two ties, at 20 and at 19, are ordered by code); `fi02_grid_top` = 0.995 times `max_incremental_r2` of the design, so "the most this design allows" holds; the ratio range is over the thirteen rows that have an MDE.

### Verdict: accept with corrections

The first round's five blocking findings are fixed or nearly so: the answer is now scoped to the ten designs and the free national series, the target-load statement is accurate, the withdrawn "favour passing" claim is gone, the power table and summary call plausible effects author judgements, and the data column is labelled as a judgement with a status per entry. Thirteen of the twenty findings are fixed and seven are partly fixed. None of what remains changes the headline. Round 2 findings 1 to 4 should be fixed before Gate 4; 5 to 12 are minor.

### Status of the first round's findings

| # | Status | Note |
|---|---|---|
| 1 | Partly fixed | Reach paragraph and answer are right. The question is quoted verbatim, but from SPEC section 1 (v3), not brief section 1, which governs Round 2 and adds "in ways that are executable after costs, carry and risk". See Round 2 finding 2. |
| 2 | Fixed | The executive summary is accurate (audit finding 1, R3-8). Limitations still contradicts it in two places: Round 2 finding 5. |
| 3 | Fixed | "On balance" is gone; Net and Limitations no longer conflict. Net has a new wording problem: Round 2 finding 4. |
| 4 | Partly fixed | Executive summary "Why" and power-table preamble are fixed. "The answer" still says "effects of the size the literature makes plausible", and the "Against" paragraph has two new problems: Round 2 finding 3. |
| 5 | Fixed | One status label disagrees with `R2_data.md`: Round 2 finding 9. |
| 6 | Fixed | Ratios now come from `report_facts.json#min_ratio_mde_to_plausible` / `max_ratio_mde_to_plausible`; R3-6 is labelled an unsimulated judgement. |
| 7 | Fixed | |
| 8 | Partly fixed | Header and unit note added. The note that rates-03 and credit-02 were simulated with zero spanning (R3-2) is still missing. |
| 9 | Fixed | Assumed parameters, R3-3, grid top and power at grid top (0.808, below the 0.821 gate) are all shown. |
| 10 | Partly fixed | "Untouched, not unseen" and the in-memory computation are there. R0-1 also requires "every model's training data includes the post-war rate history in general", and names the computed returns as 12-month returns. Add both. |
| 11 | Fixed | |
| 12 | Partly fixed | R3-5, R3-3, the reviewer list, the scorer's file and the Gate 4 position are added. The section now states the gate rule wrongly (Round 2 finding 1) and does not say that audit required fix 5 (parser hardening, finding 8) was not applied: `src/ingestion/round2_misc.py` `parse_hvs` still skips unclassified rows and has no year-contiguity or recency check. |
| 13 | Fixed | Ledger, priority map, rejection reasons, empty viability list and the exploratory statement are present. The ledger rows are typed by hand; they are identifiers, not statistics, and match the CSV. |
| 14 | Fixed | Unit, clause scope and R1-1 qualifier added. The R1 adversaries' verdicts (both accept with corrections, R1-2) are optional and still absent. |
| 15 | Partly fixed | Caveats added. Unfetched items are still not mentioned: Round 2 finding 8. |
| 16 | Fixed | |
| 17 | Fixed | Module paths exist; each record holds `result.seed` and `result.n_sims`; the auditor reproduced three records (audit finding 3). |
| 18 | Partly fixed | "revise, exploratory only" keeps half the condition; Fable's "If the defect below is not fixed, reject" is still dropped. Trivial. |
| 19 | Fixed | |
| 20 | Fixed | |

### Round 2 findings (fix before Gate 4: 1 to 4)

#### 1. Governance: the section states the wrong gate rule for Round 2

- Location: "Governance and deviations", first bullet: "SPEC §11 says a gate passes only by a user-authored commit to `approvals/`, and auto mode blocked the director from writing there."
- Evidence: brief section 0 says the brief wins where it and v3 differ. Brief section 2: "The director approves its own gates under governance/approval_mode.yaml = director_auto, writing and committing each approvals/gate_<n>.yaml decision record itself". `governance/approval_mode.yaml`: `mode: director_auto`, a gate passes when the file "has decision: approved and approver: director". Brief section 6 names Gate 1 and Gate 4 as director gates. So the operative rule is director self-approval; SPEC section 11's user-commit rule is the v3 rule that Round 2 replaced. What actually happened (R3-9) is that the session's auto-mode permissions blocked writes to the protected path, so the record the brief requires does not exist.
- Fix: "Brief section 2 and `governance/approval_mode.yaml` (director_auto, authorised by Arsh on 2026-12-15) had the director write and commit each gate record. This session could not write under `approvals/`, a protected path, so neither the Gate 1 record (outcome in ruling R3-9) nor the Gate 4 record for this report exists. That is a deviation from brief section 2. Both are left for Arsh. The stop before Wave R4 is decided by code under brief section 7 and needs no gate record."

#### 2. The question and the reach paragraph: brief section 1 governs, and "exists" overclaims

- Location: executive summary, "The question" and "What Round 2 could reach".
- Evidence: (a) brief section 1, "Mission (unchanged)", adds "in ways that are executable after costs, carry and risk", and brief section 0 says the brief wins. The SPEC wording is quoted correctly but drops the executability clause, so the report never says that levels five and six (executability) were out of reach. (b) "Consumer equities could not be reached at all, because no free licensed price source exists." Brief section 5.2 says "No free single-name or ETF price source was cleared in Round 1". `R2_data.md` lists no equity price source as searched, cleared or excluded. The evidence supports "none was cleared", not "none exists".
- Fix: quote brief section 1 and cite it. Add "No test reached the executability clause (claim levels five and six)." Replace "because no free licensed price source exists" with "because no free licensed equity price source was cleared (brief section 5.2), and Round 2 did not look for one".

#### 3. What the literature says: one residual and two new overstatements

- (a) "The answer": "too short and too noisy for effects of the size the literature makes plausible". The plausible effects are the authors' judgements (the report says so two paragraphs later). Fix: "for effects of the size the card authors judged plausible from the literature".
- (b) "Against": "The cited studies find little or no out-of-sample gain from related aggregate predictors (... macro factors for one-month bond returns)". `reviews/round2/R2-rates-01.citations.md` E7 (Gargano, Pettenuzzo and Timmermann, 2-year bond, one-month excess returns): the Ludvigson-Ng macro factor is -0.40 percent by OLS but 4.59 percent (three stars) with the Bayesian linear model (column mapping by position). That is above every card's plausible effect. The near-zero values are the single-predictor OLS forecasts. Fix: "single-predictor OLS forecasts of one-month bond returns are near zero; a Bayesian macro-factor model in the same study does better".
- (c) "no study measures the distributional measures themselves" is stronger than the evidence: cited sources do measure distributional quantities (for example, the BLS quintile inflation article, `R2-fiscal_inflation-01.citations.md` item 1). What the cards report is that no published out-of-sample forecasting test of these measures was found (`R2-fiscal_inflation-01.citations.md`, Stage A: "no published out-of-sample test of the vacancy rate exists"; `-02`: "no source gives an out-of-sample figure for a transfer-flow predictor"). Fix: "none of the cited studies tests the distributional measures out of sample".

#### 4. "Net": the audit's sensitivity runs are described more widely than they were run

- Location: "The code audit re-ran the designs with each simplification changed: single changes moved power by up to about a tenth, in both directions, and the most favourable combinations it tried stayed near six in ten, below the gate (... finding 4)."
- What holds: effects in both directions (finding 4 table); the largest single change in the table is rates-03 Stage B `first_test` 240, 0.465 to 0.380; the two most favourable stacks are 0.588 and 0.596 against 0.8208. "About a tenth" and "near six in ten" are fair roundings.
- What does not hold: (a) the audit varied settings on six designs, most of them on rates-03 only; it did not vary the full-baseline clause (marked "by construction") or the shock distribution, so "the designs" and "each simplification" overstate. (b) The largest single effect is in finding 3, not finding 4: requiring rates-03's residualised predictor to have its 120-month first window gives 0.378 "even with LOCO and subperiods removed", against 0.447 recorded, so the single change alone is larger than 0.07 and was not measured on its own.
- Fix: "The code audit re-ran several designs, mostly rates-03, with one setting changed at a time. Single changes moved power by up to about a tenth in either direction, and the most favourable combinations it tried stayed near six in ten, below the gate. The full-baseline clause and Gaussian shocks were not varied (audit findings 3 and 4)." Optionally add the audit's bound: in every record, power at the plausible effect is capped by the Clark-West and t-above-3 clauses at no more than 0.547 (finding 4).

### Round 2 findings (minor: 5 to 12)

#### 5. Limitations contradict the executive summary on target series

- Third bullet: "selected only non-target series by id". Fourth bullet: "measures spanning on the available non-target terms". Seven Stage A designs selected the Stage A outcome series (core CPI, CPI rent, unemployment) and used their lagged values (audit finding 1; the report's own "What was not done"). Fix: "selected only predictor and baseline series by id, including past values of the Stage A outcomes; no GSW, H.15 or charge-off series" and "measures spanning on the core terms built from macro series, leaving out the lagged return, the GSW slope and the lagged charge-off change (R3-2); rates-03 and credit-02 were simulated with zero spanning".

#### 6. "Which the brief allows" is a ruling, not a fact

- "What was not done": the audit calls this reading "defensible", and R3-8 adopts it with the condition "Any future freeze must state it". Fix: "which ruling R3-8 holds the brief allows (brief sections 5.3 and 5.4)".

#### 7. Adversary-reason column: two of ten entries go beyond the reviews

- Eight entries match the reviews' strongest reasons (rates-02, -03, -04; fiscal_inflation-01, -02, -03; credit-01, -02). The fiscal_inflation-02 entry's "the brief forbids leaning on" is supported: the condition is seed 5 in brief section 6.
- rates-01: "pre-1983 core CPI includes mortgage interest" is a defect both reviews raise in section 1, but neither gives it as the strongest reason. Both give a cycle or composition proxy against a core baseline with no slack term. Drop the third clause or move it out of the "strongest" column.
- fiscal_inflation-04: "Its cited source contradicts the mechanism". The citation verifier says the source supports the aggregate labour-to-shelter-demand link and does not support the comparative claim that rent responds more than other core components: it calls them "about equal" (`R2-fiscal_inflation-04.citations.md`, item 1 and "not found" section). The Opus review's "says the opposite" refers to that comparison. The table also conflicts with the "For" paragraph's "overstated its source's mechanism claim". Fix: "Its source does not support its comparative mechanism claim; duplicates other cards".

#### 8. Citation-verifier sentence: "every number ... in that source"

- Not every source was opened: `R2-fiscal_inflation-01.citations.md` items 3 and 4 were "not fetched (budget)"; `R2-fiscal_inflation-02.citations.md` checked only one of four DTS dates. The verifiers' own wording is "No number attributed to a fetched source was missing from it". Fix: "found every number they checked in its source (two sources on one card were not fetched)". The unconfirmed venues (Management Science 2019, JBES 2013) may be added.

#### 9. Data-status label: lender panels

- `R2_data.md` lists "lender panels" under "every paid source". The power table says "restricted or not cleared" and the executive summary "restricted or unavailable". Fix: "paid or restricted". The other labels agree with `R2_data.md`, the reviews or R3-3: consensus forecasts and futures (paid), first-print earnings (no archive), transfer series (unavailable). The "free" or "free in part" labels for state and metro panels have no lab record behind them; the column heading, "director's judgement", covers this.

#### 10. Deviations from brief section 5.1 item 2 belong in the governance section

- The brief requires code to simulate "every clause". The full-baseline clause and the Stambaugh correlation were not simulated, and leave-one-cycle-out used only cycles that touch the scored span (R3-2; audit finding 4). The report lists these under Limitations but not under "Governance and deviations". Add one line citing R3-2 and R3-8.

#### 11. Reason for running no exploratory test

- "because an exploratory result could not have been read without power" is the director's reason. The record (R3-9) says the stop was decided by code under brief section 7, before Wave R4, where exploratory runs would take place. Cite brief section 7 and R3-9.

#### 12. Statistics written as words; status line

- The status line says "Small counts written as words are not statistics". "About a tenth" and "near six in ten" (Net) are rounded power figures taken from the audit file. They are quoted correctly, but they are statistics written as words, and `CLAUDE.md` rule 2 has numbers come from code. Either have a code-written file carry the audit's sensitivity figures and cite them by placeholder, or change the status line to say that rounded figures quoted from a cited audit file are written in words. Also say the ratio range covers the thirteen tests with an MDE (`R2-fiscal_inflation-02` has none).

### Checked and correct (no action)

- Every placeholder resolves to the labelled row or key. `gate_required_power` = `power_target_mc_adjusted`, and `power_target_nominal` = 0.8.
- All twenty adversary verdicts match the review files. "Half the cards" = the five rejected by both panels (R3-7). No card was ruled a re-parameterisation of a closed test.
- Data section matches `R2_data.md`: loaded, reloaded, cleared-but-not-loaded and excluded lists; NAICS reconstruction; rent bias to 1985; mortgage interest before 1983; GSW short-end extrapolation.
- The Round 1 diagnosis bullets match `diagnosis.json`. The Round 1-like design row has `mde_reached` false, so "detected nothing on the grid" holds.
- Holdout exposure (R3-4), zero Round 2 trials and registry rows, no backtest, and the reproduction recipe are supported. The R0 auditor did work in three rounds.
- Open design issues list matches R3-7 and R3-8, plus the first-origin rule (R3-2; audit finding 4) and the date error (audit finding 2).
