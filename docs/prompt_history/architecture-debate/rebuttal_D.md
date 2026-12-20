# Rebuttal, Design D: hybrid with hard trust boundaries

## Against A: a filter is not a boundary
A protects the holdout with a loader that drops 2024+ rows and a hook that matches Bash strings for HOLDOUT_UNLOCK. A Wave 4 builder with a shell can read the parquet directly and get around both. A also routes cards to reviewers by a "priority score computed from the cards", and the cards' own authors write that score. A's arithmetic holds (Wave 1 is about $11). Its governance is weaker than it claims.

## Against B: it breaks the spec
Spec line 41 says "at most 4 concurrent subagents per wave, at most one wave per session." B runs 10 agents at once and merges three sessions into one, and never mentions the conflict. Its "≈$2 as a Batch job" for pass 2 doesn't work: pass 2 is a multi-turn agent that edits files, and Batch runs single Messages requests. The "$29 sequential" baseline comes with no working. Directory ownership as "the lock" is only a convention, because B itself lists per-subagent hooks as unverified. B also gives terms-of-service extraction, which is a governance call, to Haiku.

## Against C: its builder has a shell
C writes the loader, the leakage tests and the gates "in Claude Code (Sonnet 5.5)". That builder is an agent with a shell, working in the repo that holds the data, and the backstop is a human reading every diff. So "models have no environment access" is false. C's $1-2 test cycle also moves the builder into a separate one-off cost, so it cannot be compared with A, B or D. One slip: C prices Haiku catalog prompts of 300K tokens at the ≤100K rate. At the >100K Batch rate the cost is about $0.40, not $0.08.

## Concessions
1. **My Opus domain agents break my own rule** that expensive models go where input is small. Each domain agent reads about 3.2M tokens. Sonnet is the right choice there.
2. **Citation checks should be code** (C). Exact quote matching against the fetch cache needs no LLM. Server-side `web_fetch` `max_uses` enforces the 25-fetch cap today. My hook-based counter is unverified.
3. **B's shadow replicator is better than my late one.** It catches bugs before Gate 2 rather than at Wave 6.
4. **Every design, including mine, ignores that 2024+ data is public.** Isolation stops runs on the holdout. It cannot stop an agent from knowing what happened.

## Revised Design D
- **Domain agents:** Sonnet 5.5, high. Synthesis and the checkpoint stay with the Opus 5.5 director. Wave 1 falls to about $9-11 (estimate).
- **Citation verification:** deterministic code. Haiku 5.5 keeps only log digests, priced at the >100K rate.
- **Fetch budget:** if Wave 0 finds that hooks don't fire on WebFetch inside subagents, scouts run as API loops with `max_uses: 25`.
- **Holdout:** I drop encryption for something simpler. Holdout vintages are not ingested until the user commits a Gate 3 approval file. Engineers in Waves 4-5 can reach only a documentation allowlist on the web.
- **Cross-domain gap (B), within spec:** after Wave 2, run one short amendment pass, at most 4 concurrent agents. Wave 1 cards read the Housing and Fiscal cards only, not their notes.
- **Replication:** an Opus 5.5 shadow replicator works on development data in Waves 4-5 (about $12 per hypothesis) and replaces my code auditor. The Fable 5.2 Wave 6 replicator runs only for hypotheses that pass Gate 3, which is probably one at most.
- **Fable:** it stays on the two adversaries, which read little and write short verdicts. Open risk: I have not verified that subagent frontmatter accepts `claude-fable-5-2`. If it does not, the adversaries run through the Batch/API script.

Revised programme estimate: $130-200 (estimate).
