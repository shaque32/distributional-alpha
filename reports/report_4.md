<!-- template: report v1 -->
> Exploratory research produced with AI agents. Not investment advice or a recommendation to buy or sell any security. Results are hypothetical, may contain errors, are not validated for trading, and the AI models that produced them were trained on data covering part of the period studied. Past or simulated performance does not predict future returns.

# Distributional Alpha Research Lab: Round 4 terminal report (AI incidence family)

Status: final for Round 4. Spec: `SPEC_R4.md` (spec v5 verbatim plus carry-over table and the owner's holdout decision). Numbers in braces resolve from code-written files (`round4/report_facts.json` and the records it reads); the rendered copy is `reports/rendered/report_4.md`. Gate records: `round4/gates/` (hash-chained in `chain.jsonl`, all `approval_strength: director-auto`, none is owner approval).

## Outcome reached

**Outcome 2 (SPEC_R4 section 0): no design passed its gate, so nothing was frozen or registered.** Free public data cannot test the AI-incidence question at market level, and cannot test even the labour-market incidence leg with power within the programme's `36-month` horizon. Market-level tests run with power to date: 0 (the Round 1 rates trials were underpowered, per `SPEC_R4.md` section 3 and `reports/report_2.md`; Rounds 2 and 3 ran no market test). Round 4 was the last search round under the current hard limits; the programme now stops unless the owner instructs otherwise (section 7).

## What Round 4 tried

One family, three seeded cards (SPEC_R4 §5.1):

| Card | Group contrast | Outcome unit | Market stage | Claim level | Result |
|---|---|---|---|---|---|
| R4-L | `ages 22-24 vs 35-54` in the same industry and state | QWI NAICS4 x state cell, 8-quarter forward change | no | 3 | Failed power gate (design version 1); not frozen |
| R4-F | households in the affected group as customers | listed consumer firms, forward revenue (EDGAR) | no | 3 | Not buildable: EDGAR has no owner-approved contact; BEA bridge barred by robots.txt |
| R4-M | industries selling to young vs older households | French `49` industry monthly spread | yes | 4 | Dropped at card review: cannot pass any `36-month` horizon |

**Exposure.** The only score that cleared its licence was the language-modelling AI occupational exposure of Felten, Raj and Seamans (2023, `arXiv 2303.01157`, `CC BY 4.0`), built without labour-market outcomes. It was aggregated to {{run:round4/report_facts.json#exposure.naics4_units}} NAICS 4-digit industries with OEWS May 2022 staffing weights (coverage {{run:round4/report_facts.json#exposure.coverage}}, variance kept {{run:round4/report_facts.json#exposure.variance_kept}}). This is an industry characteristic, not a worker or firm signal. Exposure rises with wage. It is strongly collinear with routine-task intensity (correlation {{run:round4/report_facts.json#controls.corr_rti}}), and sector effects absorb most of it (R-squared {{run:round4/report_facts.json#controls.sector_r2}}). No substitution versus augmentation split exists in cleared data. The Eloundou et al. scores sit on GitHub, which this environment cannot read, so they were excluded.

## Why R4-L failed

The card adversary (Fable, one pass, no outcome data) required `13` changes before any power run, including a smallest effect of interest of `-0.02` log points per SD of exposure (derived from a 5 percent top-to-bottom-quartile gap), clustering on the exposure unit with small-sample (CR2, Satterthwaite) critical values, and a leave-top-five-industries-out clause. The power simulation used the real exposure vector, the real 2017 cell set as a proxy for the 2027 universe, and real residual noise from a target-free calibration read of QWI 2005-2019 (no exposure used in calibration).

| Item | Value |
|---|---|
| Power at the plausible effect (`-0.02`) | {{run:round4/report_facts.json#r4l.power_at_plausible}} (required {{run:round4/report_facts.json#r4l.required_power}}) |
| Power at `-0.03` / `-0.015` | {{run:round4/report_facts.json#r4l.power_at_0_03}} / {{run:round4/report_facts.json#r4l.power_at_0_015}} |
| Minimum detectable effect | {{run:round4/report_facts.json#r4l.mde}} log points per SD ({{run:round4/report_facts.json#r4l.mde_ratio}} times the plausible effect) |
| SD of the estimate | {{run:round4/report_facts.json#r4l.sd_effect}} |
| Effective independent industries | {{run:round4/report_facts.json#r4l.effective_units}} (of {{run:round4/report_facts.json#r4l.units}} units, {{run:round4/report_facts.json#r4l.n_cells}} cells, {{run:round4/report_facts.json#r4l.states}} states) |
| Largest single industry share of identifying variation | {{run:round4/report_facts.json#r4l.top_unit_title}}, {{run:round4/report_facts.json#r4l.top_unit_share}} |
| Satterthwaite df (two-way / unit / NAICS3) | {{run:round4/report_facts.json#r4l.df_twoway}} / {{run:round4/report_facts.json#r4l.df_unit}} / {{run:round4/report_facts.json#r4l.df_naics3}} |
| Sensitivity power (t4 / predictor bootstrap / persistent baseline / sign flip) | {{run:round4/report_facts.json#r4l.sensitivity.student_t4}} / {{run:round4/report_facts.json#r4l.sensitivity.block_bootstrap_predictor}} / {{run:round4/report_facts.json#r4l.sensitivity.persistent_baseline}} / {{run:round4/report_facts.json#r4l.sensitivity.sign_flip_third}} |
| Forward periods needed, verdict date if registered | 8 quarters (2027Q1 to 2029Q1), {{run:round4/report_facts.json#r4l.verdict_date}} |

The binding problem is not the number of cells. After the controls the adversary required (sector effects, routine-task intensity, wage), the remaining exposure variation sits in a handful of industries, led by business support services (call centres). The forward test would effectively compare about eight industries, and with that few effective clusters an honest critical value is far beyond what a 2 percent effect can reach. The director did not spend the two remaining design versions: dropping the controls would raise power only by letting sector and routine-task trends stand in for AI, which the placebo design exists to prevent, and a near miss would still be a miss (section 7). No placebo-date run was made, so no exploratory trial was spent.

What this null covers: it is a statement about power, not about the world. No R4-L outcome was tested. It says nothing about whether AI is hurting young workers.

## Why R4-M cannot work on free data

A return spread is one time series. From the exposure-free covariance of {{run:round4/report_facts.json#r4m.n_spreads}} three-against-three spreads among consumer industries (French `49`, 1963-2022), a `2 percent` annual spread needs between {{run:round4/report_facts.json#r4m.full_sample.gross_2pct.min.years_needed}} and {{run:round4/report_facts.json#r4m.full_sample.gross_2pct.max.years_needed}} years to reach `80 percent` power at z above 3 (median {{run:round4/report_facts.json#r4m.full_sample.gross_2pct.median.years_needed}}). After the required decay and cost haircuts the median is {{run:round4/report_facts.json#r4m.full_sample.after_decay_and_cost.median.years_needed}} years. Within `36 months` the spread would need a Sharpe ratio of {{run:round4/report_facts.json#r4m.sharpe_needed_within_cap}}.

## Round 3, corrected

Corrections `C1 to C10` were re-derived by code (`round4/facts/r3_corrections.json`); all hold. `R3-state-01`'s pass stands but was power at population incremental R-squared `0.005`, not at the plausible `0.010`. The realised one-sided `95 percent` bound, computed by code from stored outputs as a replication (not a trial), is {{run:round4/report_facts.json#r3_bound.values.realised_bound.bounds.driscoll_kraay_from_stored_z.upper_bound_effect}} incremental R-squared under the Driscoll-Kraay SE and {{run:round4/report_facts.json#r3_bound.values.realised_bound.bounds.non_overlapping_from_audit_prose_t.upper_bound_effect}} under the non-overlapping SE (that SE was never stored; the audit's prose t was used). Both sit below the plausible effect, so "well-powered null" holds for that concept and unit only: a sector-mix indicator does not lead relative state unemployment at three months.

## Ledger and search count

Trials: {{run:round4/report_facts.json#trial_count_total}} (none added in Round 4). Alpha slots: three of five spent (C1, C2, `R3-state-01`); slots 4 and 5 unused. Cumulative search: {{run:round4/report_facts.json#search_corrected.pre_round4_cards}} cards and {{run:round4/report_facts.json#search_corrected.pre_round4_card_tests}} card tests reaching a power gate before Round 4. Round 4 adds {{run:round4/report_facts.json#search_corrected.round4_cards}} cards written (R4-L, R4-M; R4-F is a stub that was never built) and {{run:round4/report_facts.json#search_corrected.round4_power_tests}} power test on a real predictor (R4-L version 1, run twice with the same seed and identical results, once at a clean commit), giving {{run:round4/report_facts.json#search_corrected.cards_total}} cards and {{run:round4/report_facts.json#search_corrected.card_tests_total}} card tests. The deflated-Sharpe trial count is the larger of the ledger count and the card-test count: {{run:round4/report_facts.json#search_corrected.deflated_sharpe_trial_count}}. The search-count script over-counts Round 4 (it reads a header row and non-power files as tests); the corrected figures come from `src/round4/report_facts.py`. Holdout: sealed; nothing dated `2024-01-01` or later was ingested (QWI was cut at `2019Q4` while streaming; French returns at `2022-10`).

## Costed proposal (owner decision)

The lab did not contact any vendor. Prices are from public pages where shown, else "price not public".

1. **Firm-level workforce data by age or tenure** (e.g. Revelio Labs, Lightcast). Price not public. Enables R4-L at firm or establishment level with thousands of effective units instead of about eight industries, which is the binding constraint. Does not fix the sealed 2024-to-registration window or the forward wait.
2. **Survivorship-free US daily stock prices with delisted securities** (e.g. Norgate Data US packages (source: `round4/proposal/sources.md`), `12-month subscription USD 270 to 787.50` on its public pricing page, retrieved `2026-12-17`; tier contents and licence terms for AI processing unverified). Plus a fundamentals feed with earnings dates. Enables a short-window earnings-announcement test on consumer firms, where events, not one spread, are the unit. Power not estimated: it needs a gate with real event-window volatility. Does not create a group-incidence link by itself.
3. **SEC EDGAR contact approval** (free). Approving a contact for sec.gov would make R4-F buildable on fundamentals. It would still need a cleared industry customer-mix mapping, since the BEA bridge is blocked by robots.txt.

## Owner actions the lab cannot take

- Remove excluded domains from `governance/fetch_allowlist.yaml`.
- Round 4 commits are authored as "Claude (lab agent)" (see `git log`), which is not an approver, but `governance/approvers.yaml` still lists the account that earlier agent commits used; decide whether that stays.
- Amend `governance/holdout.lock` wording: your `Dec 16` decision is recorded in `SPEC_R4.md` appendix B, but nothing was registered, so the amendment had no effect this round.
- Update `governance/state.json` (stale at trial 4; `round4/state.json` is reconciled at 5).
- Confirm repository visibility.
- Decide on the costed proposal, or give a written instruction naming a new theme or lifting a hard limit. Without one, the lab stops here.

## Process notes

Model routing: Opus for the director and three builder launches; Fable once (card adversary, `1 of 3` allowed launches); Sonnet for the licence clerk and the code audit; Haiku for the final report fact check (launch records in `logs/decisions.jsonl`). The freeze-package adversary, second card reader and shadow replicator were not launched because nothing reached a freeze. Every agent launch, fetch and gate is in `logs/decisions.jsonl` (hash-chained).

Deviations from SPEC_R4, all disclosed:
- The power gate used a target-free QWI calibration read (2005 to 2019, no exposure input) for the noise structure before the gate, rather than reading QWI only after the gate. This made the gate use real noise instead of assumed noise; it tested nothing.
- The R4-L record's `run_contract` field and the power-log note are static text from the builder's code that still says "dirty tree"; the contract-clean evidence is `round4/power/R4-L/v1_run_manifest.json` and decision D1.
- The code audit (`round4/reviews/code_audit.md`) found no blocker. It noted that the simulation has no null-size check, that its noise windows include `2008-09` (conservative), and that the `5 percent` weight cap bounds weights but not leverage.
- C11: the QWI site keeps no archive of earlier releases, so any QWI forward test would score latest-vintage data.
- QWI `2029Q1` would arrive in the `R2029Q4` release, which Census posts on a rolling basis with completion expected by `2029-12-31`, after the `2029-12-10` verdict date. Even with power, R4-L would have been on the edge of the `36-month` horizon.
