<!-- template: report v1 -->
> Exploratory research produced with AI agents. Not investment advice or a recommendation to buy or sell any security. Results are hypothetical, may contain errors, are not validated for trading, and the AI models that produced them were trained on data covering part of the period studied. Past or simulated performance does not predict future returns.

# Distributional Alpha Research Lab: programme close-out report (free data)

Status: final. Spec: `SPEC_CLOSEOUT.md` (spec `v6` verbatim). Numbers in braces resolve from code-written files under `closeout/` and `round4/`; the rendered copy is `reports/rendered/report_closeout.md`. Decision records: `closeout/decisions/`, all `approval_strength: director-auto`; none is owner approval. `reports/report_4.md` stays as filed and is corrected here.

## Headline

**The free-data programme is closed as failed. Under the lab's limits, no design tried in four rounds reached a market-level test with power. Market-level tests run with power to date: `0`. This is a statement about the designs tried and their power, not about whether inequality is mispriced.**

The statement covers these designs and no others:

- Rounds `1` and `2`: national Treasury and rates designs (front-end rates, fiscal inflation, K-shaped equity and credit cards on national series). Round `1` ran {{run:round4/state.json#trials_by_round.1}} trials, all underpowered; Round `2` ran power gates and no trial.
- Round `3`: a `50-state` labour panel. One well-powered null on a sector-mix indicator and state unemployment (`R3-state-01`, the one Round `3` trial). It is a labour-market result, not a market test.
- Round `4`, the AI-incidence family: `R4-L` version `1` (Felten LM-AIOE exposure at `NAICS4`, with sector, routine-task and wage controls) failed its power gate; `R4-M` (an industry return spread) was dropped at card review; `R4-F` was never built.

## Why it failed

This section is reasoning from the designs tried and from the post-Round `4` review. It is not a tested finding.

- Where free data has many independent units (states, industry cells, counties), the outcome is not a traded price. A state panel can test a labour-market mechanism, but it cannot show that a market misprices it.
- Where a free traded price exists (Treasury yields, Fama-French industry returns), it is one time series. A spread with annual Sharpe ratio SR needs about `14.8 / SR²` years to clear the bar; at plausible Sharpe ratios that is centuries.
- Exposure measured as an industry or category average caps effective units near the number of industries. `R4-L` had {{run:round4/report_facts.json#r4l.units}} industries but {{run:closeout/facts/power_facts.json#target_free_proxy_units.design_effective_units_in_record}} effective ones after the controls, because sector effects absorb most of the exposure (R-squared {{run:closeout/facts/power_facts.json#exposure_controls_e5.sector_r_squared}}) and it moves with routine-task intensity (correlation {{run:closeout/facts/power_facts.json#exposure_controls_e5.routine_task_correlation}}).
- The sealed window (`2024-01-01` to registration) plus a `36-month` verdict horizon leaves about {{run:closeout/effective_units.json#candidates.b.arithmetic.forward_quarters}} forward quarters for any national signal, below the `12` time periods the lab requires for identification.

## Errata to report_4

`report_4.md` is not edited. These corrections replace the wording or number shown.

| # | `report_4` said | Corrected |
|---|---|---|
| `E1` | "Free public data cannot test the AI-incidence question at market level" | Too wide. The statement rests on one design version of one card (`R4-L` `v1`). `R4-F` was blocked by a missing contact approval for sec.gov, which is on the fetch allowlist, and by an unconfirmed robots reading, not by a lack of free data. |
| `E2` | MDE {{run:round4/report_facts.json#r4l.mde}}, {{run:round4/report_facts.json#r4l.mde_ratio}} times the plausible effect | That MDE is under the binding clause (`{{run:closeout/facts/power_facts.json#binding_clause}}`, critical t {{run:closeout/facts/power_facts.json#clauses.naics3.critical_t}} at df {{run:closeout/facts/power_facts.json#clauses.naics3.df}}). Under a plain normal z above `3` rule with the recorded SD of {{run:closeout/facts/power_facts.json#recorded_sd_of_estimate_pct}} percent, the MDE is {{run:closeout/facts/power_facts.json#plain_normal.mde}} ({{run:closeout/facts/power_facts.json#plain_normal.mde_ratio_to_plausible}} times plausible); power is {{run:closeout/facts/power_facts.json#plain_normal.power_at_0_020}} at `0.020`. The fail stands under both. Per-clause MDEs cannot be reproduced from stored fields (the record stores no per-clause standard error); only the binding-clause MDE is recorded. |
| `E3` | Predictor-bootstrap power {{run:round4/report_facts.json#r4l.sensitivity.block_bootstrap_predictor}}, no unit count | That scenario had median effective units {{run:closeout/facts/power_facts.json#bootstrap_predictor_scenario.median_effective_units}} and df {{run:closeout/facts/power_facts.json#bootstrap_predictor_scenario.median_df_twoway}}, and power was still {{run:closeout/facts/power_facts.json#bootstrap_predictor_scenario.power}}. More units did not rescue the design. |
| `E4` | Search count file showed {{run:round4/facts/search_count.json#totals.card_tests_reaching_a_power_gate}} card tests and {{run:round4/facts/search_count.json#totals.cards_written}} cards | The file counted a header string and both `R4-L` run timestamps. Correct: {{run:closeout/facts/search_count.json#totals.card_tests_reaching_a_power_gate}} card tests, {{run:closeout/facts/search_count.json#totals.cards_written}} cards. One generator now writes the count (`src/closeout/search_count.py`); the old file is superseded and kept as filed. |
| `E5` | (not stated) | The `R4-L` card recorded a target-free proxy of {{run:closeout/facts/power_facts.json#target_free_proxy_units.weighted}} weighted effective units before any power run, and the exposure summary already showed the sector R-squared and routine-task correlation above. A predictor-only screen would have killed the card early. |
| `E6` | Ken French data used; not listed as a deviation | Used while two licence flags (automated download, AI processing) were unverified, against the rule "unverified terms mean excluded". dartmouth.edu is not on the fetch allowlist, and no Round `4` fetch code consults the allowlist. Only aggregate statistics were published. Now a disclosed deviation ("Licence deviations" below). |
| `E7` | "BEA bridge barred by robots.txt" | "Treated as barred; location and robots status unverified." |
| `E8` | Exposure "built without labour-market outcomes" | True of its inputs, but the score was published in March `2023`, after the shock it is meant to measure, and its weight was chosen in that light (weight-choice point unverified). The exposure vintage is post-shock. |
| `E9` | Norgate "`12-month` subscription USD `270 to 787.50`"; workforce data gives "thousands of effective units" | Norgate's lower tiers do not include delisted securities; delisted coverage starts at Platinum (see the memo for the checked price). "Thousands of effective units" was asserted, not computed. The price-data item had no power figure and no firm-level inequality signal. |
| `E10` | Mission-chain arithmetic missing | Added in "Mission-chain arithmetic" below. |
| `E11` | Decisions log presented as complete; power record's `run_contract` presented as a contract | {{run:closeout/facts/declog_audit.json#retrospective_row_count}} `agent_launch` rows were logged retrospectively. The `run_contract` field was a static warning, not a refusal. Both fixed going forward ("Process defects" below). |
| `E12` | Contamination register with two rows | Cannot be complete. R4-L's age contrast mirrors a published `post-2024` finding. See "Contamination" below. |
| `E13` | Consumer-credit leg not discussed | Never reached an outcome test. See "What was never tested" below. |
| `E14` | No null-size check for the `R4-L` simulation | Still absent. It cannot turn a fail into a pass; any future spec must add a null-size table. |

## Mission-chain arithmetic

The card adversary reasoned that households headed by someone under `25` account for {{run:closeout/facts/ce_spending_share.json#figure}} of consumer spending, so even a passing `R4-L`, at the plausible effect, implies a sales effect of a few hundredths of a percent in the most exposed consumer industry (the adversary's estimate, unverified), far below anything an earnings announcement could reveal. This figure is **unverified**. It was to be checked against the BLS Consumer Expenditure published tables, but the approved BLS contact was not set in this session's environment, so no BLS request was made. The chain from a labour-market finding to a mispriced security was always the weakest link, and it was never closed.

## What was never tested

- **The consumer-credit leg.** The Round `1` credit cards (`H-consumer_credit-01` to `-05`) never ran a test. Two Round `2` cards reached a power gate and failed (power {{run:closeout/facts/credit_leg.json#round2_credit_power_tests.0.power_at_plausible}} and {{run:closeout/facts/credit_leg.json#round2_credit_power_tests.1.power_at_plausible}} against {{run:closeout/facts/credit_leg.json#round2_credit_power_tests.0.required_power}} required). Rounds `3` and `4` wrote no credit card. No credit outcome was ever tested.
- **Any firm-level design.** No firm-level exposure was ever built; `R4-F` was the only attempt and was not buildable.
- **Any event design.** No announcement or event study was run.

The post-Round `4` review raised {{run:closeout/facts/search_count.json#desk_rejected_themes}} further themes. None ran a predictor or a power test. They are listed with reasons in `closeout/desk_rejected.yaml` (appendix A) and are counted on their own line, not as card tests.

## Licence deviations

Every source used while any licence flag was unverified (`closeout/facts/licence_deviations.json`; records relabelled in `data/licences/`):

| Source | Flags unverified when used | What was read | What was published | Current ruling |
|---|---|---|---|---|
| Ken French data library | automated download, AI processing; host not on the fetch allowlist | one automated download of the `49-industry` zip; monthly value-weighted section only, rows after `2022-10` skipped | aggregate statistics only (`R4-M` years-needed) | Used under a disclosed deviation. No further pulls or reads until the owner rules. Hashes kept. |
| Census QWI | redistribution (treated as no) | bulk state files streamed; rows outside `2005-2019` skipped; extracts gitignored | hashes and aggregates only | Cleared with conditions on the quoted API terms; listed as a deviation. |
| NAICS concordance pages | terms unread (page returned `403`) | existence check only; never read by Round `4` code | nothing | Cleared on a general Census statement only. |

Every licence record now states the evidence behind its label: "verified" only where the robots line or terms text for the exact path is quoted, otherwise "treated as barred, unverified". No host was probed in the close-out.

## Contamination

The contamination register lists known sources only and cannot be complete. The models that ran this lab were trained on text covering `2024` onward, so every popular inequality or AI-and-jobs narrative is assumed known to them. Any theme that matches a published `post-2022` finding counts as known and priced. R4-L's age contrast (young versus prime-age workers in AI-exposed jobs) mirrors such a finding. The exposure score itself is a `2023` vintage, published after the shock (`E8`).

## Ledger and counts

| Count | Value | Source |
|---|---|---|
| Trials | {{run:closeout/state.json#trials}} | `round2/trial_ledger.csv` |
| Error-budget slots spent | {{run:closeout/state.json#slots.spent_count}} of {{run:closeout/state.json#slots.total}} (`C1`, `C2`, `R3-state-01`) | `closeout/state.json` |
| Slots reserved, unspent | {{run:closeout/state.json#slots.reserved_unspent_count}} (slots `4` and `5`) | same |
| Cards written | {{run:closeout/facts/search_count.json#totals.cards_written}} | `closeout/facts/search_count.json` |
| Card tests reaching a power gate | {{run:closeout/facts/search_count.json#totals.card_tests_reaching_a_power_gate}} | same |
| Deflated-Sharpe trial count | {{run:closeout/facts/search_count.json#deflated_sharpe_trial_count}} | larger of trials and card tests |
| Desk-rejected themes (review) | {{run:closeout/facts/search_count.json#desk_rejected_themes}} | `closeout/desk_rejected.yaml` |
| Pre-screens | {{run:closeout/facts/search_count.json#pre_screens}} | `closeout/facts/prescreens.jsonl`: the predictor-only effective-units computation for candidates (a) to (g), including the store-footprint candidate (d), which overlaps desk-rejected theme `DR27` |

The holdout is sealed from `2024-01-01` and was never opened (lock `sha256` {{run:closeout/state.json#holdout.lock_file_sha256}}). The full ledger (`round2/trial_ledger.csv`) holds these trials, none added since Round `3`: `C1` and `C2` (Round `1`, confirmatory), `C1x_h15` and `C2x_residual_core` (Round `1`, exploratory), and `R3-state-01` (Round `3`, confirmatory).

## Mission coherence by round

| Round | What it tested | Market-level test with power? | Running count |
|---|---|---|---|
| `1` | National rates and fiscal designs; {{run:round4/state.json#trials_by_round.1}} trials | No: all underpowered | `0` |
| `2` | Re-designed national and credit cards; power gates only | No: none passed its power gate | `0` |
| `3` | `50-state` labour panel; one trial, a well-powered null | No: labour outcome, not a price | `0` |
| `4` | AI incidence (`R4-L`, `R4-M`, `R4-F`) | No: `R4-L` failed power, `R4-M` dropped, `R4-F` not built | `0` |
| Close-out | Record fixes, effective units, this report | No test run | **Market-level tests run with power to date: 0** |

## Process defects and what was fixed

- **`E5`, the late kill.** R4-L's own card showed too few effective units before the power run. Fix: the re-open path (`closeout/REOPEN.md`) makes a predictor-only pre-screen mandatory before any spec, card or spend.
- **`E11`, retrospective logging and a warning that did not refuse.** A launch wrapper now writes the `agent_launch` row, with the brief's `sha256`, before an agent starts, and a freeze check refuses if a later row is retrospective. The `R4-L` power run and the `R4-M` computation now refuse on a dirty tree and store the real check result; the gate-record writer (`src/round4/gate.py`) does not, because its existing tests commit records on a dirty tree by design (decision record `D-C1`). The {{run:closeout/facts/declog_audit.json#retrospective_row_count}} old rows are disclosed, not rewritten.
- **`E4`, two count writers.** One generator, with a test that fails on the old output.
- **Spec-authoring defect.** Spec `v5` seeded two cards its own rules killed (`R4-M` by the `14.8 / SR²` arithmetic; `R4-F` by assuming a sec.gov contact that did not exist), and the review panel missed both. Any future spec must pre-screen its seeded cards before issue.
- **Contact hygiene (partial).** The approved contact value was not set in this session, so the scan could not test for it directly, and it did not search file contents in history. A pattern scan of {{run:closeout/facts/contact_scan.json#files_scanned}} tracked files and {{run:closeout/facts/contact_scan.json#commits_scanned}} commits found no lab contact in any file. The unprotected-path hits are third-party institutional addresses quoted in source notes and one test fixture on an `.invalid` domain; none was removed. One commit in history has non-bot author metadata; that is an owner matter and is not quoted.
- **State.** `closeout/state.json` reconciles to the ledger by code. `governance/state.json` is stale (trial count and holdout flag) and is an owner action.
- Test suite results: `reports/closeout/CHECKPOINT_C4.md`. The "before" run overlapped the first close-out edits, so it is not a pure baseline (`CHECKPOINT_C0`).

## Status

**Closed.** No card, variant or theme is written after this report. The owner's options, with costs and honest odds, are in `reports/decision_memo.md`; the default there is to stop. The only way back in is the dormant path in `closeout/REOPEN.md`, which only the owner can trigger, and which inherits this ledger, the sealed holdout and the two reserved slots.

## Owner actions

The lab does not do these and does not mark them done.

- Decide on the memo: stop, or write `governance/reopen.yaml` naming one lifted limit.
- Read any vendor agreement yourself before any purchase.
- `governance/fetch_allowlist.yaml`: remove the excluded domains; decide whether dartmouth.edu is added or the Ken French source is dropped; decide whether fetch code must consult the allowlist.
- Rule on the Ken French licence deviation (keep the published aggregates, or withdraw them).
- `governance/state.json`: reconcile to trial `5` and the locked holdout.
- `governance/holdout.lock`: amend the wording so the seal ends at a witnessed registration time, not "present".
- `governance/approvers.yaml`: decide whether the account used by earlier agent commits stays an approver.
- Confirm repository visibility.
- Post the close-out manifest hash as a comment on draft PR `5`, if the lab could not.

## Appendix A. Desk-rejected themes

The {{run:closeout/facts/search_count.json#desk_rejected_themes}} themes raised in the post-Round `4` review, each with the reviewers who raised it and the reason it was rejected, are in `closeout/desk_rejected.yaml` (ids `DR01` to `DR27`, with reasons). None ran a predictor or a power test, and none is counted as a card test. In order: French industry spreads tilted by inequality characteristic; BLS earnings-release industry drift; earnings-season concentration in French industry returns; consumer-firm earnings reactions sorted by customer income; labour incidence with alternative industry exposure; CPS occupation-by-age young-worker design; state-level macro or labour panels; municipal bond yields against local income; bank-level exposure to low-income places; HMDA loan rate dispersion by borrower income; CFPB consumer credit originations by neighbourhood income; NY Fed, Philadelphia Fed and CFPB complaint credit aggregates; consumer spending mix by income quintile; Reg AB II auto ABS income-stratified delinquency; state minimum-wage or transfer-timing events; SNAP benefit cost-share shock to states; Medicaid work requirements; tax changes (SALT cap and state EITCs); dated policy event study; distributional national accounts; house prices by state or local inequality; country inequality against country equity returns; TIPS breakevens and Treasury auction tails; CFPB complaints or Household Pulse hardship predicting consumer-firm returns; K-shaped consumer (discounters against premium retailers); consumer lenders and dollar-store baskets; `R4-F` revived (consumer-firm revenue by income mix).
