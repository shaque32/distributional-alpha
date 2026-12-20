# Rebuttal, Design B: fully parallel specialist team

## Where the others are weakest

**A: a deterministic ranking that launders author bias.** A sends "the top 8 by priority score, computed from the cards" to reviewers. The authors wrote those priority scores themselves. Code that sorts self-scored cards is not neutral; it just carries the authors' optimism through. A also never answers the sequencing problem. The rates cards are frozen in Wave 1 before the housing agent has looked at mortgage fixity (channel iv), and A offers no way to revise them before Gate 1. A's cost math does check out (Sonnet researcher about $1.47, director about $2.12).

**C: one cost error, and a design that cannot see across domains.** C prices Haiku catalog extraction at $0.08 using the $0.10 input rate. The jobs are 300K tokens each, so they fall under the over-100K rate of $0.50/$2.50. With batch pricing that comes to about $0.40. The amount is small, but the error is real. The larger problem is that every card drafter is "a single call" fed one domain's verified sources. No drafter ever reads another domain's cards, so cross-domain discovery is designed out. C also leaves the $40-150 pipeline build out of its headline figure, then sets that figure against an "agentic $20-100 per cycle" that no design here proposes. Finally, C says "models have no environment access," but its own Sonnet coding assistant has a shell in the repository where the holdout lives.

**D: three domain agents where the spec calls for four, and an untested Fable replicator.** D's Wave 1 runs only Rates, Credit and K-shape. That is fewer domains than the brief's four. D's arithmetic is correct: the Opus agent comes to $3.04 and the Fable replicator to $22. But D assigns Fable to long-horizon agentic coding without checking that it works there. The table says Fable has "long turns on hard tasks (minutes)." A replication that runs for hundreds of turns could take hours. D should verify that before making Fable the last line of defence. D also undercuts its own tiering when it says "All-Opus would add only about $2."

## What I concede

1. **The spec forbids my shape.** It says "at most 4 concurrent subagents per wave, at most one wave per session." My opening ran 8 agents at once. I missed that line, and A and D did not.
2. **Haiku on licensing was a mistake.** D is right that Haiku should never make ToS or MNPI judgments, and it has no server-side refusal fallback.
3. **The adversary needs a fixed launcher.** I adopt D's conductor, a deterministic state machine that launches the adversary and replicator from fixed templates. Otherwise the director frames the review.
4. **Citations should be checked by code.** I adopt C's citation verifier and its `llm_call()` ledger for any SDK or Batch calls.
5. **Approvals need a hard block.** I adopt A and D's approvals directory, written only by the user and protected by a hook. I am not certain the permission rules and hook coverage work inside subagents, so Wave 0 should verify that.

## Revised position

My core claim survives: cards should see evidence from other domains before Gate 1. The way B delivers that changes.

- **Run sequential waves of 4, with a shared blackboard.** Wave 2 agents read Wave 1's cards (never its notes) and answer the questions in each ASKS_OUT.md. Then a short Wave 2b of at most 4 fresh agents, running at most 4 at a time, amends the Wave 1 cards against Wave 2's evidence. I estimate this at about $4 as a Sonnet Batch job through the SDK, or $8 interactively. That is the only premium over A.
- **Rank with independent scores.** Code sorts cards using scores from a cheap, fresh scorer, not the authors' own scores. The adversary then reviews the top 8.
- **Model reassignments:**
  - Data feasibility moves to Sonnet 5.5 at high effort.
  - Haiku 5.5 handles only quote matching and log digests, and stays under 100K tokens per prompt.
  - The shadow replicator moves to Opus 5.5 at high effort.
  - The Wave 6 replicator stays on Opus at high effort until Wave 0 shows that Fable can finish an agentic coding run in reasonable wall-clock time.
  - The results adversary moves to Fable 5.2 at high effort, run through Batch with no tools. The input is small and the judgment is dense, so this is where Fable pays.
- **Revised cost estimate:** about $30-35 for Waves 1 to 3 and about $10 per test cycle.

What remains distinctive about B is the cross-domain amendment pass and the shadow replicator in Waves 4 and 5. The shadow replicator finds bugs before Gate 2 rather than at Wave 6.
