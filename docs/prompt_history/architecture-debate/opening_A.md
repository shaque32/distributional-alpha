# Opening argument, Design A: single director with staged waves

## Thesis
This program has a solo human as its scarcest resource, and roughly 35 independent observations behind its most important hypothesis (H1). The danger is not that work runs too slowly. The dangers are forking paths, a leaked holdout, and numbers nobody can trace. Design A answers all three with one accountable coordinator: a director that owns the state, waves of at most 4 stateless subagents, and a human gate after every wave. Most enforcement moves out of prompts and into code. The prior suggestion is close to right, but it uses agents where deterministic code belongs, and it leaves "gates written in code" undefined.

## Roles
| Role | Model / effort | Reads | Writes |
|---|---|---|---|
| Director (main session) | Opus 5.5, medium | CLAUDE.md, LOG.md, INDEX.csv, return messages, validator output | LOG.md, CHECKPOINT_n.md, agent briefs |
| Domain researchers (Waves 1-2, ≤4 per wave) | Sonnet 5.5, high | own STATE.md, SCHEMA.yaml, web (≤25 fetches) | H-*.yaml cards, notes, STATE.md |
| Data-feasibility / licensing agent | Opus 5.5, medium | catalog.yaml, source ToS pages | catalog entries, MARKET_DATA_GAP.md |
| Adversarial reviewers (Wave 3, fresh) | Opus 5.5, high | cards only, never notes | reviews/<id>.review.md |
| Builder (Wave 4-5, sequential) | Sonnet 5.5, medium | registry row, catalog, src/ | src/, tests/, experiments/<id>/config.yaml |
| Results critic (after each test cycle) | Opus 5.5, high | run dirs, metrics.json, model card | critique file |
| Replicator (Wave 6, fresh) | Opus 5.5, high | registry entry + raw data paths only | independent code, delta report |
| Quant engine, validators, gates | No LLM, deterministic code | everything | run dirs, INDEX.csv, registry, gate status |

Fable 5.2 is not on the default path. At $8/$40 and multi-minute turns, it is worth paying for once, as an optional referee of the Gate 1 shortlist, and only if the user asks. Haiku 5.5 is cheap, but the bill here is driven by judgment and by the cost of mistakes, not by tokens. Every subagent gets its model pinned in agent-definition frontmatter. Reviewers and the replicator use a different model from the authors, which reduces shared blind spots but is not true independence.

## Deterministic code: more than the prior suggestion
Agents produce hypotheses, code drafts, and arguments. Code decides everything else:
- `validate_cards.py` checks every card against SCHEMA.yaml and rebuilds INDEX.csv from the cards. The director never edits the index by hand. If a card fails twice, it is marked `blocked`.
- `registry.py append` writes the registry row with the git SHA and refuses to run if the target data is already present in the store.
- `src/run.py` is the whole quant engine: as_of loader, baselines, Clark-West, Hodrick and Newey-West, IVX, Romano-Wolf, deflated Sharpe, backtest accounting. No agent ever computes a statistic in prose.
- `tests/test_leakage.py` must pass before a run is recorded.
- The holdout is enforced in the loader, not in a prompt. Rows dated 2024 or later are dropped unless an approval file exists for that hypothesis id.
- Gates are files the human creates. The user runs `make approve GATE=n` from their own terminal, which writes and commits `governance/approvals/gate_n`. A Claude Code PreToolUse hook (hooks exist; the exact matcher syntax should be checked against current docs) denies agent writes to `governance/approvals/` and denies any Bash command that sets HOLDOUT_UNLOCK. The director can propose a gate but cannot pass one.
- `render_report.py` fills every number in a report from run directories. The director writes prose around those placeholders, so it cannot transcribe a number wrongly.

## Cost estimates (estimates, not measurements)
Wave 1, per Sonnet researcher: about 40 turns, average context about 80K tokens. That gives about 3.2M cached input tokens at $0.10/M ($0.32), about 300K fresh or cache-write tokens at roughly $2.50/M ($0.75), and about 40K output tokens including thinking at $10/M ($0.40). Total about $1.50. The licensing agent on Opus costs about $3. Director: about 30 turns at about 120K context gives about 3.6M cached ($0.72), about 200K fresh at $4/M ($0.80), and about 30K output at $20/M ($0.60). Total about $2.10. **Wave 1 ≈ $10, or $15 with one schema re-run.** All-Opus would roughly double that, and Fable would roughly quadruple it.

Test cycle (Waves 4-5) per hypothesis: builder about $3 (60 turns, 100K context), results critic about $2, director about $2. Compute is local and free. **About $7 per hypothesis per cycle, about $20-25 for three frozen hypotheses.** Backtests cost about the same. Replication costs about $5 per hypothesis. Claude Code subagents run on the interactive API, so the 50% Batch discount only applies if reviews are rebuilt as SDK batch jobs. I would defer that until a wave is repeated often enough to justify the work. **Program total: roughly $100-150.**

## The bottleneck objection, answered
"One director accumulates context and is a single point of failure." Both halves are mistaken.

*Context.* The director's intake each wave is capped by contract: 4 returns of at most 150 words each, INDEX.csv, validator output, and the checkpoint. That is under about 40K tokens, inside a 1M window. With one wave per session, each wave starts a fresh session that rebuilds state from CLAUDE.md, LOG.md, and INDEX.csv. "Long-lived" describes the role, not the context window. Context grows with the size of one wave, not with the length of the whole program. The director never reads raw notes. Reviewers read cards, and code reads runs.

*Single point of failure.* The state lives in git, not in the director. If a director session crashes or compacts badly, a fresh session resumes from the files, which is exactly what the protocol forces after every wave anyway. Errors of judgment are contained by three independent layers: validators that need no LLM, fresh adversaries who never see the director's framing, and a human gate. Designs with several coordinators add failure modes: concurrent writes to INDEX.csv and the registry, unclear ownership of trial counts, and more places for the holdout to leak. Trial-count integrity needs one writer. Here that writer is code, called through a single director.

*Throughput.* The real limit on pace is the user's review time at each gate, not parallelism. A fan-out of 12 agents produces 60 cards that nobody can review carefully, which is the garden of forking paths that Critique 10 rejects.

## Governance and observability
- **Gates:** human approval is required before the data list, any paid or terms-unclear source, the holdout, any "viable" label, and any sharing. Each gate is enforced by an approval file plus the hook.
- **Data ethics and MNPI:** the licensing agent writes catalog entries with ToS, robots status, and redistribution fields. A source with a blank field cannot be ingested, because the ingestor checks the catalog. Ambiguous sources are marked BLOCKED-PENDING-HUMAN. A prompt rule bans expert networks, leaked material, and individual-level data, and the director's checkpoint asks the user to confirm it.
- **Observability:** each agent appends to `logs/<agent>.jsonl`. Every run directory records the config, SHA, lockfile hash, and input hashes. Claude Code keeps session transcripts locally (I believe these are JSONL under the user's Claude directory; verify).
- **Reproducibility:** `make reproduce ID=<id>` regenerates results in a fresh clone. The replicator uses it, then also rebuilds from scratch and reports deltas.

## Strongest objection to my own design
**The director is both the synthesizer and the gatekeeper's assistant, so its biases spread everywhere. It chooses which cards reach the reviewers, frames the checkpoint, and could rationalize its way toward unlocking the holdout.** My answer is to take away its powers that matter. Cards reach reviewers by a deterministic rule: the top 8 by priority score, computed from the cards. Numbers in reports are rendered, not written. The holdout and the gates sit behind human-created files and a hook. Reviewers and the replicator never see the director's prose. What remains for the director is scheduling and writing, and the user reads that writing at every gate. Bias in the director's summary is a real residual risk. It is visible, bounded, and checked by a human every wave. Distributed designs spread the same bias across coordinators that nobody reads.
