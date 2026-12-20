# Rebuttal, Design C: code-first pipeline, LLMs only at the edges

## Where A, B and D are weakest

**A lets authors rank themselves.** Cards reach reviewers by "priority score, computed from the cards," but the authoring agents write the fields that score is built from. A's holdout defence is a loader filter plus a hook that matches Bash commands for `HOLDOUT_UNLOCK`. Any agent with a shell can read 2024+ rows straight from the raw parquet, or set the variable through Python. Agents in A also write their own `logs/<agent>.jsonl`, so a log can only record what the agent chose to report.

**B's pricing argument fails on B's own numbers.** "Haiku input is 1/40 of Opus" holds only below 100K tokens. B's agent averages about 112K of context per turn (4.5M cache reads over 40 turns), so it pays $0.50, which is 1/8 of Opus. B gives ToS fetch-and-extract to Haiku, which puts a licensing input on the cheapest model. Three adversaries at 500K input each means tool-looping readers over about 21 small cards; a single call with about 60K tokens would do the job. Pass 2, where agents read each other's cards, is herding: it makes the hypotheses correlated before Gate 1. Ranking the top 8 by adversary is an LLM doing code's job.

**D spends Fable where it fits worst.** The replicator ($22 per hypothesis) does long-horizon spec-to-code work. On a model with multi-minute turns, that means hours of wall clock for faithful implementation, not frontier judgment. Making Fable both adversary and replicator also uses up the "different tier" independence D argues for. D runs Opus on web-fetch loops when the judgment is in drafting, not in reading pages.

## What they got right, and what I got wrong

- **D, holdout encryption.** I claimed "models have no environment access." That is false for the Claude Code session that builds my pipeline and for my replicator: both have shells, and `data/raw` would contain 2024+ rows. I adopt D's design: holdout rows are encrypted outside the workspace, and only the user's passphrase at Gate 3 decrypts them.
- **D, known-answer tests.** An LLM writes my "deterministic" engine. A planted coefficient, a planted leak, and textbook Newey-West and Clark-West cases must pass before `src.run` records a trial.
- **D, hook-written logs.** These cover every Claude Code session, in place of self-reports.
- **B, shadow replicator.** A fresh Opus clone on the development sample during Waves 4-5 catches engine bugs before Gate 2, not at Wave 6.
- **My own math.** Haiku catalog extraction at 300K-token prompts is billed at $0.50/$2.50, so the cost is about $0.40, not $0.08. I also priced Fable at 5K output per card, which ignores always-on thinking at high effort. About 20K output per card is more realistic: roughly $9 for 20 cards (Batch, if Fable supports it; I will check in Wave 0), not $2.60.

## Revised Design C

| Change | Model |
|---|---|
| Catalog/ToS extractor | **Haiku → Sonnet 5.5, medium (Batch)**, about $1.60 per wave; the human still approves |
| Card adversary, results adversary | Fable 5.2, high, single-shot, no tools (unchanged) |
| Replicator, Wave 6 | Opus 5.5, high (kept, so it stays a different tier from the Fable adversaries) |
| Shadow replicator, Waves 4-5 | Opus 5.5, medium, clean clone (new) |
| Holdout | Encrypted, decrypted only with the user's passphrase (new) |
| Engine gate | Known-answer suite in CI (new) |

**Revised estimates (ESTIMATES):** Wave 1 goes from about $8 to about **$16**: scout $4, Sonnet catalog $1.60, Opus drafting $1.30, Fable review about $9, narrative $0.40. A test cycle is about **$6 per hypothesis**: Fable results read about $1.10, report $0.50, shadow replicator about $4.

My core claim stands: no LLM chooses experiments, counts trials or writes numbers. My opening overstated it, though. Without D's encryption, my design was also relying on agents not opening a file.
