# Critique 08: Agent-system architect

## Verdict
The research content is strong, but as an orchestration spec it does not work. It describes a 12-agent lab with peer debate, persistent per-agent state and seven phases, all run from a single "do not stop" instruction. It never says what any agent writes, when a run ends, or when a human looks at it. In Claude Code the likely result is 12 expensive literature reviews in prose, compaction losing the director's thread, and no gate before data and backtesting work begins.

## Flaws

**1. 12 parallel agents in Phase I** ("Launch the research agents in parallel", §7). Each subagent starts with a fresh context and runs web research, so 12 at once multiplies token spend about 12x. The director also receives 12 long final messages, which floods its context. Agents 10 and 11 have nothing to work on yet.
> Replace: "Phase I launches at most 4 domain agents concurrently (waves of ≤4). Agents 10 (infrastructure) and 11 (adversarial) are not launched in Phase I."

**2. Agents critiquing one another** ("Have agents critique one another's findings", §7 Phase II). Subagents cannot message each other. Only the director can launch an agent and pass it files. "Agent teams" may exist in some builds, but do not depend on them.
> Replace: "Cross-examination is file-mediated: the director launches a fresh reviewer subagent with paths to hypothesis cards, and it writes `reviews/<card_id>.review.md`. No agent reads another agent's raw notes, only cards."

**3. Agents keep their own state** ("Each agent should maintain its own research files…", §1). A subagent ends when it returns, so it cannot "maintain" anything over time. Persistence lives only on disk.
> Replace: "Agents are stateless. Every agent starts by reading `research/<domain>/STATE.md` and ends by rewriting it (≤300 words: done, open questions, next step)."

**4. No handoff schema** (§3 lists 16 fields but gives no format). Prose cards from different agents can't be compared, deduplicated or scored automatically.
> Replace: "Every hypothesis is one file `hypotheses/H-<domain>-<nn>.yaml` matching `hypotheses/SCHEMA.yaml`. The return message to the director is ≤150 words plus the list of card paths written. Findings go in files, not in the return message."

**5. No budget or stop condition** ("Do not stop after producing a plan", §9). An open-ended autonomous run with ingestion, modeling and backtests in scope will run until context or quota runs out and then stop mid-phase.
> Replace: "Run budget: ≤1 wave per session, ≤4 subagents per wave, ≤25 web fetches per agent. Stop and write `reports/CHECKPOINT_<n>.md` when a wave finishes, a budget is hit, or any agent returns `status: blocked`."

**6. No human gates** (Phases I-VII run continuously). Picking hypotheses (Phase III) and accepting backtests (Phase V) are the decisions a human must own. The current text lets the model approve its own work.
> Replace: "Phases end at a HUMAN GATE. Do not start Phase III, V or VII until the user has replied 'approve' to the checkpoint file listing the proposed shortlist."

**7. Compaction risk to the director** (§1: the director "synthesizes"). After several waves the director's context will compact, and rankings or rejections will be lost.
> Replace: "The director's memory is `research/LOG.md` (append-only) and `hypotheses/INDEX.csv` (id, domain, status, scores). Re-read both after every wave. Put the phase plan and gate rules in CLAUDE.md."

**8. Scope too big for one run** (§4 asks for the repo and dashboard, §7 for all seven phases). Data acquisition and backtesting are engineering projects lasting weeks.
> Replace: "This session's deliverable is Phase I wave 1 plus repo skeleton plus SCHEMA.yaml. Do not build `dashboard/` or `src/backtesting/` until Phase IV is approved."

## Proposed staged orchestration

- **Wave 0 (director only):** scaffold the repo, CLAUDE.md, SCHEMA.yaml, INDEX.csv and LOG.md. Check which subagent tools actually exist and log the result. **GATE 0** (human approves the schema).
- **Wave 1 (4 agents):** Rates (1), Credit (2), Equities/K-shape (3) and Alt-data (8). Agent 8 runs first in the wave because the others need its data-feasibility notes. Each agent writes ≤5 cards plus STATE.md.
- **Wave 2 (4 agents):** Housing (4), International (5), Fiscal (6) and Automation/Historical (7+9 merged). Same contract.
- **Wave 3 (≤3 agents):** Adversarial (11) reviews the top 8 cards by `priority_score`, one fresh reviewer per 4 cards. Discovery (12) is optional and gets 3 cards maximum. **GATE 1** (human picks ≤5 cards for data acquisition).
- **Wave 4 (sequential):** Infrastructure (10) builds ingestion and baselines for the approved cards only. **GATE 2** after preliminary tests. Phases V-VI follow, with a fresh replicator agent that gets only the raw data and the card.

**Hypothesis card (`hypotheses/H-rates-03.yaml`):**
```yaml
id: H-rates-03
author_agent: rates
status: proposed   # proposed|challenged|shortlisted|testing|rejected|validated
claim_level: market_error   # trend|mechanism|outcome|market_error|strategy|net_profitable
mechanism: "..."
causal_chain: ["...", "..."]
market_implied_expectation: {instrument: "SOFR futures Z26", source: "...", obtained: false}
alt_forecast: "..."
leading_indicators: [{name: "...", source: "FRED:XXXX", lag_days: 30, vintages: true}]
horizon_months: 6
instrument: "..."
evidence: [{type: observed|speculation, text: "...", citation: "url"}]
competing_explanations: ["..."]
falsification: "Reject if out-of-sample error-forecast R2 <= baseline over 2015-2022"
data_feasibility: {free: true, history_start: 1990, notes: "..."}
scores: {plausibility: 0, mispricing_evidence: 0, novelty: 0, data_access: 0}
open_risks: ["..."]
```

**Stop/checkpoint rule (paste into CLAUDE.md):**
> After each wave, or when any budget limit is hit, the director must: (1) update INDEX.csv and LOG.md, (2) write `reports/CHECKPOINT_<n>.md` with cards added, cards rejected (with reasons), spend estimate and proposed next wave, then (3) STOP and wait for the user. Never start the next wave, acquire bulk data or run backtests without an explicit user 'approve'. If an agent's output does not match SCHEMA.yaml, re-run that agent once. If it fails again, mark the card `blocked` and continue.
