# Opening argument, Design D: Hybrid with hard trust boundaries

## Thesis
The prior suggestion has the right shape but relies on gates and independence it cannot enforce. Agents do the open-ended work (reading, judging, writing code). Deterministic code holds state, budgets, the holdout and every number. Checkers see only what they are allowed to see. Expensive models go where judgment is concentrated and input is small.

## Five weaknesses in the prior suggestion, and fixes
1. **Gates written in code are only advisory if the agents can edit that code.** An agent can modify `src/gates`, set `HOLDOUT_UNLOCK`, or write an "approve" file. Fix: `governance/`, `approvals/`, `src/gates/` and the conductor sit behind permission deny rules plus a PreToolUse hook blocking agent writes. The user commits approvals from their own terminal. Holdout rows are kept encrypted outside the workspace; only the conductor decrypts them, after the user types a passphrase at Gate 3. An agent that cannot read the holdout cannot peek.
2. **"Independent adversary and replicator" is not defined.** If the director spawns them, it writes their prompt, picks their files and frames the question, on the authors' model. Fix: the conductor launches them from fixed templates in separate clones (adversary: cards, registry, metrics; replicator: registry entry and raw data only), on a different tier (Fable 5.2) from the authors (Opus/Sonnet 5.5).
3. **The director is a single LLM context that holds state.** Compaction loses rankings, trial counts and spend. Fix: a deterministic **conductor** (Python CLI) owns the wave state machine, budgets, schema validation, trial counts and cost ledger. The **director** (Claude Code session) does only judgment and synthesis, and calls `lab status` before acting.
4. **"Deterministic quant engine" hides who writes it.** An LLM writes it; deterministic is not correct. Fix: known-answer tests (simulated data with a planted coefficient, a planted leak that must be caught, textbook Newey-West and Clark-West cases) pass before any run is recorded. The replicator's from-scratch reimplementation is the second check.
5. **"Waves of 4 to 5" breaks the spec's cap of 4 and assigns no models.** Fix: a cap of 4, enforced by the conductor, and tiering by task (table below).

## Roles
| Role | Model / effort | Reads | Writes |
|---|---|---|---|
| Conductor | No LLM (Python + Makefile + hooks) | Everything | `state.json`, LOG.md appends, `ledger.csv`, `logs/*.jsonl` (written by hooks, not reported by the agents) |
| Director | Opus 5.5, medium | CLAUDE.md, `lab status`, cards, checkpoints | Synthesis, CHECKPOINT drafts, proposed next wave |
| Domain agents (Rates, Credit, K-shape) | Opus 5.5, medium | STATE.md, web (25 fetches max) | Cards, notes, STATE.md |
| Data-feasibility agent | Sonnet 5.5, high | Source docs and terms of service | `catalog.yaml`, MARKET_DATA_GAP.md |
| Hygiene checks | Haiku 5.5 via Batch | Cards, fetched-page cache | Citation-quote match, schema-repair suggestions, digests of logs |
| Card adversary (Wave 3) | Fable 5.2, high, Messages Batch, no tools | Cards + spec only | `reviews/*.review.md` |
| Engineer (Wave 4-5) | Sonnet 5.5, high | Registry, catalog, src | Ingestion, features, tests, configs |
| Leakage/code auditor | Opus 5.5, high, separate session | Diff + run directories | `audit/<run>.md` |
| Stats, backtests, gates | No LLM | Configs, store | `runs/`, metrics.json, pass/fail |
| Results adversary (Gate 2-3) | Fable 5.2, high | Registry, model card, metrics (no code) | `reviews/results_<id>.md` |
| Replicator (Wave 6) | Fable 5.2, high, isolated clone | Registry entry + raw data paths | Independent code, deltas report |

**Fable?** Yes, three places. The adversaries read 50K to 150K tokens and write short verdicts, so the premium costs a few dollars. The replicator is the last defence and is long-horizon coding from a spec. A different tier removes some, not all, shared blind spots.

**Haiku?** Yes, for mechanical checks only (does a quoted span appear in the fetched page, YAML repair, log digests). Never cards, terms-of-service or MNPI judgments, or result review. Its outputs are flags for a stronger model or the conductor.

## Cost estimates (ESTIMATES; cache-write premiums excluded)
**Wave 1, per Opus domain agent:** about 40 turns with an average 80K-token context gives 3.2M cache-read tokens × $0.20 = $0.64. Fresh input of 300K × $4 = $1.20. Output including thinking, 60K × $20 = $1.20. About **$3.0**. Sonnet data agent about $1.5; director (400K mostly cached input, 40K output) about $2; Haiku under $0.10. **Wave 1: about $13 to $18.** All-Opus would add only about $2; tier choice matters little here.

**Wave 3 adversary:** 3 Fable batch calls (60K in, 20K out each, at half price) give about **$2**.

**Test cycle per confirmatory hypothesis (Waves 4-5):**
- Engineer: 7M cache reads ($0.70) + 500K fresh ($1.00) + 150K output ($1.50), about $3.2.
- Auditor: about $2.
- Results adversary: 150K input ($1.20) + 40K output ($1.60), about $2.8.
- Stats engine: $0.
- **About $8 to $10 per cycle**, so about $30 for three hypotheses.

**Replication per hypothesis:** 10M cache reads ($2) + 1M fresh ($8) + 300K output ($12), about **$22**. On Opus about $12; I pay the difference for the final check.

**Programme through Wave 6: roughly $150 to $250.** Reruns dominate, so the per-agent ledger matters more than tiering. Usage comes from API usage fields or headless `claude -p` JSON output (I believe it reports cost; verify).

## Where deterministic code replaces agents
Schema validation and the re-run rule; budget and fetch counters; trial counting and registry appends with git SHA; holdout sealing; all statistics (Clark-West, Hodrick/Newey-West, IVX, Romano-Wolf, deflated Sharpe); promotion thresholds; the leakage suite; `make reproduce`; checkpoint counts and spend (the director writes only narrative); and a report linter that rejects any figure without a `runs/` reference. No agent ever writes a p-value.

## Governance and observability
Human gates are user commits to `approvals/`, verified by the conductor. The conductor refuses to ingest catalog entries with empty `tos_url` or `redistribution_allowed`, or marked BLOCKED-PENDING-HUMAN. MNPI: fetch domain allowlist and a hook blocking authenticated or paywalled endpoints; web content is untrusted data, quoted, never obeyed. Reproducibility: replication and `make reproduce` from fresh checkouts. Observability: hook-written JSONL per tool call, the ledger, a DuckDB runs table.

## Strongest objection: this is over-engineered for one person
Staging answers it. Waves 0 to 3 need only the validator, budget counter, ledger and approvals check, about 300 lines the spec mostly demands anyway. Holdout encryption and isolated clones arrive at Wave 4, when snooping first becomes possible. A second objection, that tiers of one family share errors, I concede: tiering is partial mitigation. Real independence comes from information isolation, known-answer tests and human gates.

## Verify in Wave 0
Path-level permission deny rules; tool allowlists in subagent frontmatter; hook coverage of WebFetch; cost fields in headless JSON; whether subagents can spawn subagents (I assume not, so Haiku runs as conductor batch jobs).
