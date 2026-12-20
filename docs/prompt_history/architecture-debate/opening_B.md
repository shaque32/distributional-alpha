# Opening argument, Design B: fully parallel specialist team

## Thesis
The hard problems sit where domains meet. H1 needs housing (mortgage fixity is channel iv), fiscal policy (the inflationary sign of inequality) and data feasibility (whether futures curves are free at all). Waves of 4 make the rates agent write its cards in Wave 1, before the housing and fiscal agents exist in Wave 2, so each card is written twice or carries an error into Gate 1. Design B runs every specialist that has work to do at the same time, connects them through a file blackboard, and keeps every human gate. Discovery is parallel; decisions are still gated.

## Roles
Parallelism is limited only by data dependency, never by a fixed cap. Up to 10 agents run at once during the research sprint.

| Role | Runs in | Reads | Writes | Model, effort |
|---|---|---|---|---|
| Director | all | status digest, INDEX.csv, LOG.md, CHECKPOINT files | LOG.md, CHECKPOINT, launch manifests | Opus 5.5, medium |
| Rates, Credit, Equities/K-shape, Housing, Fiscal/inflation, International, Automation/history (7) | sprint | own STATE.md, regime facts file, others' cards (pass 2 only) | own research/<domain>/, ≤3 cards, ASKS_OUT.md | Sonnet 5.5, medium |
| Data feasibility | sprint | catalog skeleton, ASKS_OUT.md files | catalog.yaml drafts, MARKET_DATA_GAP.md | Haiku 5.5 for fetch-and-extract; Sonnet 5.5 for the gap memo |
| Adversary (×3, fresh) | end of sprint, test cycles | cards and run outputs only, never notes | reviews/<id>.review.md | Opus 5.5, high |
| Shadow replicator | test cycles | registry entry and raw data paths only | replication/<id>/ deltas | Opus 5.5, medium |
| Risk | test cycles | metrics.json, predictions.parquet | risk/<id>.md | Sonnet 5.5, medium |
| Report writer | checkpoints | run directories, reviews, INDEX | reports/ drafts | Sonnet 5.5, low |
| Quant engine, validators, status digest | always | everything | registry, tests, digest | No LLM, deterministic code |

The sprint has two passes. In pass 1, all 8 domain and data agents run concurrently. Each writes up to 3 cards and posts cross-domain questions to its own ASKS_OUT.md (for example, rates asks housing for the fixed-rate mortgage share by income group). In pass 2, fresh short runs of the same roles read the other agents' cards (never their notes) and the questions aimed at them, then amend their own cards. Subagents stay stateless and never message each other; every exchange goes through files. Each agent writes only under its own directory, and that ownership rule is the blackboard's lock.

## Answering critique 08
**"12 parallel agents multiply spend about 12x."** That compares 12 agents with 4, not parallel with sequential. The spec's Waves 1 to 3 already launch 11 agents. Running them at once changes wall-clock time and session count, not token totals. The only real additions are pass 2 and a shadow replicator, priced below. Model choice drives cost far more than concurrency: Haiku 5.5 input is 1/40 the price of Opus 5.5 input.

**"The director is flooded."** Only if it reads prose. Return messages stay at 150 words or less (10 × ~200 tokens = 2K). After each pass, a deterministic script turns logs/*.jsonl, validated cards and INDEX.csv into a digest of about 1,000 tokens, and the director reads that. Its context grows with the number of gates, not the number of agents.

**"Agents 10 and 11 have nothing to do."** Agreed. The adversary starts when cards exist; the replicator and risk agents start when runs exist.

## Cost estimates (all ESTIMATES)
Assumptions for a research agent: 25 fetches at about 8K tokens each; about 40 tool turns; 300K uncached input, 4.5M cache-read input, 60K output. Haiku is billed at its over-100K rate, and its cache-read rate is not in the table, so I assume 10% of input (unverified). Cache-write premiums are not listed and are ignored.

| Item | Model | Est. cost |
|---|---|---|
| One research agent | Sonnet 5.5 | 0.60 + 0.45 + 0.60 ≈ $1.65, call it $2 |
| Same agent | Haiku 5.5 | ≈ $0.55 |
| Spec's Wave 1 (4 agents plus director) | Sonnet, Opus | ≈ $9 |
| B research sprint, pass 1 (7 domain on Sonnet, data on Haiku) | | ≈ $15 |
| Pass 2 (8 × 150K in, 10K out) | Sonnet | ≈ $4, or ≈ $2 if run as a Batch API job from the Agent SDK |
| 3 adversaries (500K in, 60K out each) | Opus high | ≈ $10 |
| Director, digest, report writer | | ≈ $4 |
| **B total, Waves 1 to 3 equivalent** | | **≈ $33** vs ≈ $29 sequential |
| Test cycle per hypothesis (builder $2, shadow replicator $3.5, adversary $2, risk $1, report and director $1.5) | | ≈ $10; ≈ $30 for 3 frozen hypotheses |

The parallel premium is roughly $4 to $8. In exchange, three sessions collapse into one, and every card has seen cross-domain evidence before Gate 1.

## Deterministic code instead of agents
Schema validation with one automatic re-run; INDEX.csv rebuild; card deduplication by predictor, target and horizon; registry append with git SHA; trial counting; holdout lock and loader filter; leakage tests; the digest; a fetch-budget counter (via PreToolUse hooks, if Wave 0 confirms they fire inside subagents; unverified). All statistics (Clark-West, Hodrick, IVX, Romano-Wolf, deflated Sharpe) and backtests run in the quant engine, never in an agent.

## Observability, governance, reproducibility
- **Observability:** each agent appends to logs/<agent>.jsonl. The digest shows fetches used, cards written, schema failures and blocked items per agent. Failed runs are kept.
- **Gates:** Gates 0 to 4 unchanged, plus a stop after pass 1 so the user can cancel pass 2. Research agents get web fetch and file write only: no credentials, no ingestion.
- **Data ethics and MNPI:** the data agent marks unclear sources BLOCKED-PENDING-HUMAN. A deterministic pre-ingest check refuses any source whose catalog entry lacks license, tos_url or redistribution fields.
- **Holdout:** enforced in the loader, not by any agent.
- **Reproducibility:** results come only from `python -m src.run` run directories. The shadow replicator runs on the development sample during Waves 4 and 5 and never sees the original code, so bugs surface before Gate 2 instead of at Wave 6. The formal Wave 6 replication is still done by a fresh agent.

## Platform honesty
Claude Code can launch several subagents in one turn. I do not know whether a concurrency cap applies; if one does, launches queue and B degrades to large waves without redesign. B does not depend on the Managed Agents beta or on agent teams.

## Strongest objection: breadth feeds the garden of forking paths
Critique 10 calls this a search program: ten agents could bury one human in cards. First, pass 1 is capped at 3 cards per agent, code deduplicates them, and the adversary ranks a top 8 for Gate 1. Second, trials are counted from the registry, which opens at Gate 1 with at most 3 frozen hypotheses. Breadth before the freeze costs about $5 and no degrees of freedom; breadth after it is the danger, and B adds none. Third, sequential search does not remove bias. It hides it in the order of the waves, because whoever runs first sets the framing.
