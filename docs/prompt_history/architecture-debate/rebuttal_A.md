# Rebuttal, Design A: single director with staged waves

## Against B (parallel team)
B's arithmetic holds (my check: a Sonnet agent at 0.60 + 0.45 + 0.60 comes to about $1.65). The problems are in the design.
- **Haiku runs licensing extraction.** Getting terms of service wrong is the most expensive mistake this lab can make. D bars Haiku from that work, and D is right to.
- **"Ownership is the blackboard's lock" is only a prompt rule.** Nothing stops an agent from writing into another agent's directory unless a hook enforces it, and B does not specify one.
- **An LLM adversary picks the top 8 for Gate 1.** That puts an unaudited filter between 21 cards and the human. A deterministic priority score is better.
- **Pass 2 as "a Batch job from the Agent SDK".** Batch requests are single Messages calls with no tools. The step only works if code pre-assembles every input, and B does not price or design that.
- **The cross-domain point is real.** I concede it. In Design A, the rates cards are written before housing and fiscal exist.

## Against C (code-first)
- **"No LLM can peek at the holdout or run an uncounted trial" is overstated.** C's pipeline is written in Claude Code sessions that have shell access, and its replicator is an autonomous coding agent. Holdout safety still comes from the loader filter plus the human, which is exactly what A and D rely on.
- **The $1-2 test cycle is mostly an accounting move.** Every hypothesis needs new ingestion and feature code. C books that under a one-off cost of "$40-150, high uncertainty". The $20-100 "agentic cycle" it compares against is a strawman: A's builder implements a frozen config and does not search specifications.
- **The Fable adversary at 5K output per card looks low.** Fable's thinking is always on, and thinking is billed as output. At 15-20K tokens per card the cost is about $7-9, not $2.60. That is still cheap, but C's number is understated. C also assumes Fable is available on Batch, which is unverified.
- **The human becomes the orchestrator for every step,** not only at the gates. That spends the scarcest resource on scheduling.
- **Concessions to C.** The citation verifier is a strong idea: code re-fetches each URL and matches the quote. So is the `llm_call()` wrapper that logs the prompt hash and caches responses. I adopt both.

## Against D (hybrid)
D's cost math checks out, including the $22 Fable replication against $12 on Opus. Its weak spots are platform assumptions.
- **A Python conductor launching Claude Code sessions from templates** depends on headless `claude -p` behaving as D assumes, and D flags that itself.
- **A Fable replicator** depends on Fable being selectable in Claude Code, and on long multi-minute turns being tolerable in a long coding loop. The required 30-day retention also needs a check against any licensed raw data. Paying $10 more per hypothesis for an untested setup is the wrong place to spend.
- **Opus domain agents** cost more, and D concedes that the tier choice matters little in Wave 1.

D's best points land against me:
- My statement that the quant engine is "deterministic" hides that an LLM writes it.
- My director writes the briefs for the adversary and the replicator, so it frames their work.

## Revised Design A
1. **Known-answer tests.** These gate any recorded run: a planted coefficient, a planted leak, and textbook Newey-West and Clark-West cases. (From D.)
2. **A small `lab status` script.** It owns wave state, trial counts and a cost ledger. The director must call it at the start of every session. This is a minimal version of D's conductor, without D's session launcher.
3. **Fixed reviewer templates.** The adversary and replicator briefs are fixed, versioned template files with fixed file lists. Code fills them in, and the director cannot edit them. A hook denies writes to `templates/`.
4. **Model reassignment.** The card adversary and the results critic move from Opus 5.5 high to **Fable 5.2 high**. They take short inputs and write short verdicts, about $3-9 per wave, and the director then sits on a different model from its own reviewers. If Fable is not on Batch, run them on the interactive API.
   - The replicator stays on **Opus 5.5 high**. It is already a different tier from the Sonnet builder.
   - **Haiku 5.5** is added only for fuzzy quote matching after the code verifier (from C).
5. **Cross-domain step.** Each Wave 1 agent writes `ASKS_OUT.md`. After Wave 2, a short Sonnet amendment pass re-reads the answers and revises the cards before Gate 1, at about $3-4. (From B.)
6. **Shadow replication.** B's shadow replicator on the development sample is worth adopting at Wave 4. It costs about $4 per hypothesis and catches bugs before Gate 2, not at Wave 6.

**Revised estimates:** Wave 1 is about $12-17, and a test cycle is about $11 per hypothesis. The program total is roughly $140-200. All figures are estimates.

What stays the same: one LLM director, waves of 4 or fewer, a human gate after every wave, one writer for trial counts, and every number rendered from run directories.
