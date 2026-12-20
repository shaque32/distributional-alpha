# Opening argument, Design C: code-first pipeline, LLMs only at the edges

## Thesis
This lab answers a statistical question. Almost every way it can fail is a failure of process: untracked trials, holdout peeking, look-ahead leakage, invented citations, and numbers in reports that no run produced. The v2 spec already asks code to block each of these (§7 registry, holdout.lock, test_leakage.py, §10 run directories). If the spec trusts code for these jobs, the lab should be code, with language models used only where language is the work: finding sources, drafting cards, critiquing, and writing prose. The prior suggestion gets the engine, the adversary and code gates right. Its weak point is the director LLM session. That session is where context compaction loses rejections (critique 08, flaw 7), and it holds the authority to launch the next experiment. Design C gives that role to a Makefile and the human.

## Roles
| Role | Implementation | Model / effort | Reads | Writes |
|---|---|---|---|---|
| Orchestrator | `make` targets / small DAG runner; human runs each wave target | No LLM | Makefile, governance/ | logs/pipeline.jsonl |
| Source scout (Wave 1-2) | Bounded tool loop through the API: web search/fetch tools (check current server-tool availability first), ≤25 fetches, JSON output only, no shell or filesystem | Sonnet 5.5, medium | Domain brief, catalog.yaml | research/<domain>/sources.json |
| Citation verifier | Code re-fetches each URL, checks it resolves and that the quoted snippet appears | No LLM, with Haiku 5.5 for fuzzy match only | sources.json | sources.verified.json |
| Catalog extractor | Batch job: pulls license, release lag and vintage mode from source docs | Haiku 5.5 (Batch) | Verified pages | catalog drafts for human approval |
| Card drafter | Single call with structured output / strict tool schema. Code then validates against SCHEMA.yaml; one retry, then `blocked` | Opus 5.5, medium (Batch) | Verified sources, catalog, spec §2-3. No target data | hypotheses/H-*.yaml |
| Adversary | Single call per card, fresh context, sees only the card | Fable 5.2, high (Batch) | One card, or one results packet | reviews/<id>.review.md |
| Ingestion, as_of, features, tests, backtests, gates, registry, holdout lock | Python | No LLM | data/raw, registry.csv | store/, experiments/<id>/runs/ |
| Report writer | Single call that fills a template. Every number is a placeholder `{{run:<id>.<metric>}}` that code resolves | Opus 5.5, medium | metrics.json, reviews, model cards | reports/*.md |
| Replicator (Wave 6) | Fresh Claude Code coding session in a clean clone that holds only the registry entry and raw paths, plus `make reproduce` | Opus 5.5, high | Registry row, data/raw | replication/<id>/ |

The code itself is written in Claude Code (Sonnet 5.5 by default) as an ordinary coding assistant: the human reviews every diff and tests run in CI.

## Why this is safer for this problem
1. **No uncounted trials.** `src.run` increments the trial counter. An LLM can't run a specification because it has no shell. The deflated Sharpe uses a count that code produced, not one an agent remembered to log.
2. **Holdout cannot leak.** The loader drops 2024+ rows. Only the human can set `HOLDOUT_UNLOCK`, and models have no environment access. In the agentic designs, the holdout is only as safe as an agent following instructions.
3. **Fabricated citations are filtered mechanically.** A card's `evidence.citation_url` must appear in sources.verified.json, or the schema validator rejects it.
4. **Every number has a source.** A lint step fails any report with a digit not tied to a run directory. That enforces §10 directly.
5. **Cards are drafted blind.** The drafter sees literature and catalog metadata, never target series. The registry commit happens before any target data is loaded, as §7 requires.

## Cost estimates (all ESTIMATES; Batch at 50% applied where noted)
**Wave 1** (4 domains):
| Item | Tokens (assumed) | Cost |
|---|---|---|
| Scout, Sonnet, 4 runs × ~25 turns; ~200K fresh tokens and ~2M cache reads per run, 30K output | 4 × (0.2M write at ~1.25× input, plus 2M × $0.10, plus 0.03M × $10) | ~$4.00 |
| Haiku catalog extraction (Batch), 4 × 300K in / 20K out | | ~$0.08 |
| Opus card drafting (Batch), 4 × 60K in / 20K out incl. thinking | | ~$1.30 |
| Fable first-pass critique (Batch), 20 cards × 8K in / 5K out | | ~$2.60 |
| Opus checkpoint narrative, 50K in / 8K out | | ~$0.36 |
| **Total** | | **~$8.40 per wave** |

**Test cycle (Waves 4-5, per hypothesis):** the statistics and backtests cost $0 in LLM tokens and run on a laptop. LLM spend is a Fable adversarial read of the results packet (80K in / 15K out, Batch, ~$0.60) plus an Opus report section (~$0.50), so about $1-2. The one-off cost is building the pipeline in Claude Code, perhaps $40-150 in Sonnet sessions (high uncertainty). That cost would appear in any design, because every design needs this code. An agentic test cycle with Opus agents iterating on specifications could plausibly cost $20-100 per cycle, and much of that spend would buy forking paths.

## Observability and reproducibility
All model calls go through one `llm_call()` wrapper. It logs model ID, effort, a hash of the versioned prompt file, input hashes, the raw response, usage and cost to logs/llm.jsonl. Responses are cached by request hash, so a rerun returns the identical artifact. LLM outputs are treated like raw data: committed, immutable, and superseded only by a new ID. Numerical results are deterministic given git SHA, lockfile and inputs.

## Governance
Human gates are `make` targets that refuse to run without a signed `governance/gate_<n>.approved` file containing a commit SHA. Ingestion only fetches URLs whose catalog entry has `approved_by` set, which enforces ToS, licensing and MNPI review in code. The scout can propose sources only into a quarantine list. Personal-data and secret scans run as pre-commit hooks. Fable's 30-day retention is acceptable because all inputs are public aggregates. I would confirm that before sending any licensed vendor data.

## Strongest objection: "too rigid for open-ended discovery"
Discovery here happens in two spaces: hypotheses and sources. Both are LLM edges, and Design C keeps them open. The scout can follow citation chains for 25 fetches, and the drafter can propose any mechanism, including the optional discovery lane. What Design C does not allow is discovery inside the data: an agent that keeps re-specifying until something clears t = 3. That is the "garden of forking paths" from critique 10, and the spec itself caps confirmatory hypotheses at three. Exploratory analysis still exists. Any card can go through `make explore ID=…`, which uses the same harness, labels the result exploratory, and counts it against the trial budget.

**Second objection:** "Writing the pipeline with Claude Code is agentic anyway." I accept the point and the line it draws. The agent writes code under review, with tests that include a deliberately leaky fixture. It does not choose experiments, read the holdout, or write conclusions.

**Concession:** Wave 6 replication does need an autonomous coding agent, because independence means a fresh implementation. I keep one, sandboxed to a clean clone, and its output is diffed by code against the original run.

## Bottom line
The spec already describes a pipeline with gates. Design C builds that pipeline and calls models only for the work that needs language, which comes to roughly $8 per research wave. The system then has no LLM that can peek at the holdout, run an uncounted trial or invent a citation.
