# Debate brief: agent architecture for the Distributional Alpha Research Lab

## The system being designed
Read /mnt/project-files/research-lab-prompt/revised_prompt.md (the v2 spec) in full. Skim the critiques in /mnt/project-files/research-lab-prompt/critiques/ (especially 07_mlops_engineer.md, 08_agent_architect.md, 02_quant_skeptic.md, 09_rai_compliance.md, 10_hostile_referee.md). These are READ-ONLY; do not write anything under /mnt/project-files/.

In short: a staged research program that tests whether household distributional-stress FLOW data predicts market pricing errors (front-end rates excess returns, consumer credit, K-shape equities) beyond a strong baseline. Waves 0 to 6 with human gates. Workload types: (a) literature and source research with web fetch, (b) writing structured hypothesis cards (YAML schema), (c) adversarial review, (d) data ingestion with bitemporal vintage store and as_of() access, (e) statistical testing (Clark-West, Newey-West/Hodrick, IVX, Romano-Wolf, deflated Sharpe), (f) backtests with carry, risk and stress, (g) independent replication, (h) reports. User is a single senior data/AI executive acting as independent researcher; budget-conscious but values rigor. Runs in Claude Code (subagents are stateless, cannot talk to each other, return one final message; persistence via files; each subagent can be pinned to a model in its agent definition frontmatter). Claude Agent SDK and the Claude API (Messages, Batches at 50% off, prompt caching, Managed Agents beta with multiagent workflows) are also available if a design wants them.

## Current Claude models and pricing (verified from the claude-api skill, cached 2026-11-03; USD per million tokens)
| Model | ID | Context | Input | Output | Notes |
|---|---|---|---|---|---|
| Claude Fable 5.2 | claude-fable-5-2 | 1M | 8.00 | 40.00 | Most capable widely released model. Thinking always on, effort low..max. Long turns on hard tasks (minutes). Cache reads 0.20. 30-day retention required. Forced tool_choice not supported. |
| Claude Opus 5.5 | claude-opus-5-5 | 1M | 4.00 | 20.00 | Current Opus and default. Thinking cannot be disabled; effort default medium. Cache reads 0.20. 128K output. |
| Claude Sonnet 5.5 | claude-sonnet-5-5 | 1M | 2.00 | 10.00 | Everyday coding/agent work. Cache reads 0.10. Can run thinking-off via between_tools. |
| Claude Haiku 5.5 | claude-haiku-5-5 | 1M | 0.10 | 0.50 | Prompts over 100K tokens billed 0.50 / 2.50. Cheapest by far. No server-side refusal fallback. |
Batch API: 50% off for non-latency-sensitive work. Effort guidance from Anthropic: lower effort on a newer top model often matches older models at high effort; measure cost per completed task, not per request; caches are model-scoped so multi-model cascades lose cache reuse.

## Prior suggestion under test (do NOT simply confirm it)
"Orchestrator-worker design: one director session; waves of 4 to 5 research subagents; one deterministic quant engine (code); an independent adversary and an independent replicator; gates written in code."

## Debate rules
- Argue hard for your assigned design. Be concrete: name each role, what it reads and writes, which model and effort it runs on, and why.
- Every role must be assigned a specific Claude model from the table (or "no LLM, deterministic code").
- Estimate cost per research wave (Wave 1: 4 domain agents with up to 25 web fetches each, plus director work) and per test cycle (Wave 4-5). Show token assumptions. Mark estimates as estimates.
- Cover: observability, governance (human gates, data ethics, MNPI, holdout control), reproducibility, and where deterministic code should replace agents.
- Name the strongest objection to your own design and answer it.
- No invented facts about Claude Code features; if unsure whether a feature exists, say so.
- Keep it under about 1,100 words. Plain prose and tables, no fluff.
