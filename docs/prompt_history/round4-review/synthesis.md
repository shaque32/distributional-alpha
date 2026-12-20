# Round 4 synthesis: ten critiques into spec v5

## Where the ten agreed

- Round 3 was honest and narrow. It bounds a sector-mix indicator against state unemployment. It says nothing about prices, AI or low-wage incomes. Market-level tests run with power so far: zero.
- The coordinator's "power in 6 to 12 months" is wrong for returns. A spread is one time series (01, 02, 05, 06, 10). At the lab's z above 3 bar, a Sharpe of 0.5 needs about 59 years.
- The employer-side exposure factor is published (NBER w31222). It is a control.
- Only data after an externally witnessed registration time is clean. The 2024+ holdout is model-seen for AI.
- Firm-level returns are out: no free price source clears. Industry level only (Ken French library, no redistribution). Paid data is a proposal for the owner, never a step.

## What I verified in the repository

- The "power at plausible 0.975" bug is real: `at_plausible` in stage_a_v2.json carries a note and holds the 0.005 grid point. It is conservative; the pass stands. R3-state-02's 0.810 was computed correctly.
- state.json is stale (trial count 4); CHECKPOINT_R3.md is Round 2's; the run gate is a substring test; agent commits use an approver identity; the allowlist still lists excluded domains.
- Not reproduced: the auditor's realised bound (my back-of-envelope from result.json gives a different scale), reviewer 07's first-print archive, and all licence claims. These are marked unverified in v5.

## Disagreements and how I decided

| Issue | Positions | Decision |
|---|---|---|
| What gets tested | Event-drift on industry returns (01); earnings-announcement returns (10); young-worker labour test first (03); fundamentals first (05, 06); demand incidence required (04) | One family, three possible cards: R4-L (young-worker incidence, QWI), R4-F (customer-exposed firm revenue, EDGAR), R4-M (customer-exposed industry returns). R4-L is mandatory; slot 2 goes to M if it passes its gate, else F. Referee 10's design needs firm prices, so it becomes the costed proposal. |
| Level-3 test with no market leg | 10: market-level only or stop. 03, 05, 06: mechanism first | Allow R4-L alone, labelled "not a market test". Forward data only accrues from a registration date, so registering now preserves the option at the cost of one slot. The report must still declare the market leg untestable. |
| Trial ceiling | Three (02), two (05, 06), one (10) | Two. SPEC_R3 fixed a family of five at alpha 0.01; three are spent. Round 4 uses the last two and the family closes. This also implements 02's fixed alpha budget. |
| Sensitivity gate | Pass in worst case (02); 0.70 under fat tails and bootstrap (06) | 06's rule. A sign-flip scenario fails any test by construction, so it is reported, not gating. |
| Interim looks | Single date or alpha-spending (01, 02); kill at month six (06) | One verdict date plus one futility-only look. Futility looks cannot inflate false positives and keep 06's kill rule. |
| Owner ratification of a changed question | Required (10) | Not needed. The mission test keeps the question on inequality; exposure-only sorts are out of mission. |
| Gate records | Conductor command (08); fix the approvals hook (09) | Agents cannot change permission settings. Structured YAML under round4/gates/, written by a gate command, hash-chained, with frozen files protected by hashes plus an external witness. |
| External witness | Commit timestamp via API (09); release note and message to owner (08) | Commit dates are client-set. T_reg is the server-set time of a PR comment (release as fallback). No mid-round owner message. |
| Plausible effect | Published estimate with decay haircut (01, 02); pre-2024 sources only (09) | Both, plus a smallest effect of interest from the mission chain when no clean anchor exists. No author judgement. |
| Holdout for AI | One contaminated secondary look (03); never (01, 10) | Never. It is a hard limit and adds no clean evidence. |

## Rejected, and why

- Re-running R3-state-01 on a first-print panel (07). It reopens a closed test and cannot change a decision. The archive check is kept for future series.
- "Anything not restated is void" (08). Rewriting all v3 rules in one round risks dropping the MNPI and data rules. v5 sets an order of precedence and a carry-over table.
- A bot commit identity and allowlist edits as lab steps (09). Both sit under protected paths. Listed as owner actions.
- GitHub Actions cron for forward runs (08). .github/ is protected. A free session trigger if available, else dated commands in the report.
- Reviewer 01's "about 30 events" for the event design. It used daily, not window, volatility; the true number is far larger. The gate will compute it.
- Post-2022 usage measures as secondary exposure (03). They are outcome-contaminated.

## What each critique contributed

| Critique | Adopted in v5 |
|---|---|
| 01 Equity factor quant | Calendar-time power on the spread; covariance-only read; published factor as control; demand-side channel; event concentration for level 4; French library rules |
| 02 Quant skeptic | Separate MDE and plausible searches; fixed alpha slots; ledger stores statistics; design versions include adversary runs; realised bound; 36-month cap |
| 03 AI labour economist | R4-L design (age contrast, QWI); placebo-date gate; variance kept after crosswalk; routine-task control; two exposure scores; licence statuses |
| 04 Inequality economist | Mission test and chain; `distributional_content` block; placebo sort; narrow nulls; mission-coherence table; demand-incidence card |
| 05 Execution PM | Implementation tiers; costs at 1x, 2x, 3x; borrow schedule; gross-proxy label; fundamentals before returns |
| 06 Risk officer | Programme stop; Gate 0 search count; 0.70 sensitivity rule; factor-variance and crowding limits; kill rules; deflated Sharpe count |
| 07 Data engineer | Industry-only ruling; crosswalk chain; first-available scoring of revised sources; streaming date filter; frozen universes; forward data window |
| 08 Agent architect | Gates as code with hash chain; run contract; dry run before freeze; role separation; freeze package and tag; round-named checkpoints; hash-chained forward log |
| 09 RAI and compliance | Knowledge seal and T_reg; contamination register; licence records; decisions log; claims language and extended disclaimer; owner-action list |
| 10 Hostile referee | Last search round; no Round 5 without owner instruction; "market-level tests to date" line; realised bound by committed code; earnings-announcement design as the costed proposal |
