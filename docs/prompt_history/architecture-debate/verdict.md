# Verdict: agent architecture for the Distributional Alpha Research Lab

## 1. Verdict
Design D (hybrid with hard trust boundaries) wins, as amended in its rebuttal, plus C's citation verifier and logged `llm_call()` wrapper and B's cross-domain amendment pass and shadow replicator. Under the quality-first rule, Fable 5.2 does judgment-heavy authoring, checking and replication, while Opus 5.5 directs and builds code. Every check combines an isolated fresh context with a model different from the author's. Sonnet and Haiku have no role, because code does their mechanical tasks with fewer errors.

## 2. Scorecard (designs as revised after rebuttals; 1 to 5)
| Design | Rigor / independence | Governance | Reproducibility | Observability | Discovery | Operability | Rationale |
|---|---|---|---|---|---|---|---|
| A Single director | 3 | 3 | 4 | 3 | 3 | 5 | Simple, in spec; self-written logs, filter-only holdout. |
| B Parallel team | 3 | 2 | 3 | 4 | 5 | 3 | Best cross-domain discovery; broke the 4-agent cap. |
| C Code-first | 5 | 4 | 5 | 4 | 2 | 2 | Strongest numeric discipline; human runs every step. |
| D Hybrid | 5 | 5 | 4 | 5 | 4 | 3 | Real trust boundaries; needs Wave 0 platform checks. |

## 3. How the prior suggestion fared
- **Keep:** the orchestrator-worker shape, one director session, a deterministic quant engine, an independent adversary and replicator, and gates in code.
- **Change:** waves cap at 4, as the spec requires. The engine is LLM-written, so known-answer tests gate every recorded run. Gates count only if agents cannot edit them; approvals are user commits. "Independent" means fixed templates, allowlisted inputs and a different model from the author.
- **Add:** a code conductor beside the LLM director, citation verification, a cross-domain pass, a shadow replicator, a code auditor, an independent scorer, hook-written logs, a report number linter, and per-role models.

## 4. Recommended architecture
- **Conductor (Python CLI, Makefile, hooks):** owns wave state, budgets, validation, registry, trial counts, ingestion and the cost ledger; launches checkers from fixed templates.
- **Director (main Claude Code session):** synthesis and checkpoint narrative. It cannot pass gates, edit templates or write numbers.
- **Authors:** write only to their own paths, enforced by hooks.
- **Checkers:** read-only, in separate clones, allowlisted files only. Information isolation is the main source of independence; a different model is second, and a higher tier is third.
- **Boundaries:** only the user commits to `approvals/`. Holdout vintages (2024 onward) are not ingested until the user commits Gate 3. `governance/`, `templates/` and `src/gates/` are protected by deny rules and a hook. Web content is data, never instructions.

## 5. Roles and models
| Role | Model, effort | Reads, writes | Why this model |
|---|---|---|---|
| Conductor | Deterministic code | All state; writes registry, ledger | Auditable, cannot be persuaded. |
| Director | claude-opus-5-5, high | Status, cards; writes LOG, checkpoints | Interactive, so latency matters; powers are reduced. |
| Domain researchers, Wave 1 (Rates, Credit, Equities/K-shape) | claude-fable-5-2, high | STATE, web (25 fetches); writes cards | Mechanism quality drives everything. |
| Domain researchers, Wave 2 (Housing, International, Fiscal, Automation/history) | claude-fable-5-2, high | Same, plus Wave 1 cards | Same. |
| Amendment pass (Wave 2b) | claude-fable-5-2, high | Own and others' cards | Consistent with authors. |
| Data feasibility, licensing | claude-fable-5-2, high | ToS, docs; writes catalog, gap memo | Costliest errors; human approves. |
| Citation verification | Code quote match, then claude-opus-5-5 medium | Fetch cache, cards | Code catches fabrication; Opus judges support, on a non-author model. |
| Priority scorer | claude-opus-5-5, high | Cards; writes scores | Authors never rank themselves. |
| Card adversaries | Panel: claude-fable-5-2 high, claude-opus-5-5 xhigh | Cards, spec; writes reviews | Depth plus model diversity. |
| Builder | claude-opus-5-5, xhigh | Registry, src; writes code, tests | Strong interactive coder; differs from checkers. |
| Code and leakage auditor | claude-fable-5-2, high | Diffs, runs; writes audit | Strongest reviewer, non-builder model. |
| Quant engine, statistics | Deterministic code, known-answer tests | Configs, store; writes runs | No model writes a statistic. |
| Results adversary | Panel: claude-fable-5-2 high, claude-opus-5-5 xhigh | Registry, metrics, no code | Last judgment before holdout. |
| Shadow replicator | claude-fable-5-2, high | Registry row, dev data | Isolated, non-builder model; offline, so long turns are fine. |
| Final replicator | claude-fable-5-2, high | Registry row, raw data | Same; also isolated from the shadow's code. |
| Risk analyst | claude-fable-5-2, high | Code risk outputs; writes memo | Hidden-factor judgment; the panel reviews it. |
| Report writer | claude-fable-5-2, high | Runs, reviews; writes template | Code resolves every number. |
| Report fact-check | Code linter, then claude-opus-5-5 high | Report, runs | Non-writer model. |
| Hygiene, digests | Deterministic code | Logs; writes digest | Exact. |

## 6. Where deterministic code replaces agents
- Schema validation, re-runs, INDEX rebuild, deduplication and sorting
- Fetch, budget and cost counters; registry appends and trial counts
- Holdout ingestion; all statistics, backtests and promotion thresholds
- Leakage and known-answer suites; citation quote matching; digests
- Report numbers (linted) and `make reproduce`

## 7. Governance, observability, reproducibility
- **Gates:** the conductor proceeds only on user-signed commits. Ingestion refuses entries with empty license, ToS or redistribution fields, and entries marked BLOCKED-PENDING-HUMAN. Fetching is limited to an allowlist; authenticated and paywalled endpoints are blocked.
- **Observability:** hooks write JSONL for every tool call; `llm_call()` logs model, effort, prompt hash and cost; a DuckDB table records runs.
- **Reproducibility:** run directories hold SHA, lockfile and input hashes. LLM outputs are committed and immutable.

## 8. Estimated cost (estimates only; cache-write premiums ignored)
- **Fable research agent, about $9:** 40 turns at 80K average context, so 3.2M cache reads, 300K fresh input and 150K output including always-on thinking.
- **Wave 1, about $50 to $60:** four Fable agents ($36), the director ($3), citation checks ($8) and one re-run.
- **Wave 2 plus amendment pass, about $65 to $75:** four Fable agents plus four short amendments at about $4.50 each.
- **Wave 3, about $30 to $35:** 12 cards, each reviewed by both panel models at 60K in and 25K out, plus the scorer.
- **Test cycle per hypothesis, about $50 to $60:** builder $11 (9.6M cache reads, 800K fresh, 300K out), auditor $6, shadow replicator $26 (10M cache reads, 1M fresh, 400K out), results panel $4, risk $3, director $3. About $150 to $180 for three hypotheses.
- **Program total, roughly $600 to $1,000,** including build sessions and reruns: about four to five times the debaters' figures. Fable thinking tokens are the largest unknown.

## 9. Wave 0 verification list and fallbacks
1. **Can subagent frontmatter select `claude-fable-5-2`?** Fallback: run Fable roles as headless sessions or API loops; last resort Opus 5.5 xhigh, with independence marked weaker.
2. **Fable wall-clock and tokens** on pilot research and coding loops. Set timeouts; move an over-limit replicator to Opus 5.5 xhigh.
3. **Retention.** Confirm the org's retention setting permits Fable (30 days) and that data licenses allow AI processing; otherwise keep licensed rows out of model context.
4. **No forced tool_choice.** Use structured outputs, or strict tools with auto, and confirm both work.
5. **Hooks and deny rules** fire inside subagents, including WebFetch, and tool allowlists hold. Fallback: API loops with `max_uses: 25` and read-only mounts.
6. **Platform limits:** concurrency cap, no nested subagents, cost in headless output. Fallback: Usage and Cost API, one key per role.

## 10. Top residual risks
1. **Holdout contamination by model knowledge** of 2024 onward; only forward paper trading is clean.
2. **Same-family blind spots:** Fable and Opus are both Claude; isolation, known-answer tests and human gates carry most independence.
3. **Fable unproven as a subagent;** long turns could stall waves.
4. **Small effective N for H1** (about 35 observations). No architecture fixes low power.
5. **Cost overrun** if thinking runs long; the ledger shows it early.
