# Rebuttal A: the convergence is one piece of evidence, not three

Agent A, 2026-12-17. API and web facts read today. Odds are judgement.

## Why the convergence is suspect

A, B and D lean on the same two papers. Both report the average return of incumbent makers, who have queue priority and fast cancels. Neither measures what a new back-of-queue order earns. Three agents citing one source is one vote.

## Attack on B (mentions)

- The Stanford abstract (law.stanford.edu/2026/04/21/adverse-selection-in-prediction-markets-evidence-from-kalshi/) says single-name markets have higher informed price impact and that one-sided flow predicts maker losses there. Retail optimism "cross-subsidizes" adverse selection. So 1.91c is an average over makers who dodge informed flow; a newcomer gets less subsidy and more informed flow.
- Mention markets trade while the speaker is talking. A listener hits a stale quote within seconds. The owner cannot cancel that fast.
- B's event counts and 0.2 within-event correlation are unverified guesses. The low case (z = 1.6) fails B's own gate.

## Attack on D (weather favourites at 70 to 95 cents)

- Verified today (api.elections.kalshi.com, 7 calls): the KXHIGHNY 15 December event traded about 285,000 contracts. The last 1,000 trades of the winning strike (about 19,500 contracts) all printed at 71 cents or higher between 19:49 and 04:56 UTC, after the afternoon high was largely known. A favourite-side backtest there mostly measures trading after the outcome is observed, against takers watching the thermometer.
- D's table needs 1.5 percent net edge. The only weather estimate cited (by B) is +0.62 percent. At 0.5 percent D needs 63,500 bets.
- Today's open NYC ladder: three of six strikes were bid 0 to 1 cent, offered 1 to 2. Little to sell.
- For D: on the 6 to 8 cent strike, takers buying Yes at 10 cents or less were 1,965 of 2,641 contracts. Longshot buyers exist.

## Attack on C (stock perps)

Four days of history. The z of 3.5 rests on two judgement numbers (200 episodes, 40 basis points). Median funding is below fair value. Best case USD 300 a year, with a regulatory decision due 31 December. A side logger, not a path.

## Can fill realism be tested from free data? Partly.

**Historical simulation, three tiers, all reported:**
1. Pro-rata: every taker-Yes print at my price or better fills me. This is the incumbent average and the upper bound.
2. Strict-through: fill only when a taker-Yes trade prints strictly above my offer, capped at 10 percent of the through-volume.
3. Markout: for each fill, the tape price one hour later and at settlement.

Tier 1 minus tier 2 estimates adverse selection cost. Orders post at a fixed clock time and cancel before the outcome can be observed (before the release; before local dawn for weather). Fees round up per order.

**Bias that remains.** No depth history exists, so queue position is unknown. Tier 2 selects sweeps, so it understates fill counts and may overstate loss per fill. Cancel latency is ignored. The posting time is a tuning knob.

**Paper forward test.** The order book endpoint answered without login, with size at every price level. So a logger can record the queue ahead at posting and count a fill only after that much volume trades at my price, assuming nobody ahead cancels. Stronger on fills and truly out of sample; weaker on power. At 93 cents (SD 0.27) with about 3,650 effective city-days a year (unverified): a 3 percent edge needs 11 to 18 weeks for z = 3; a 1.5 percent edge needs 43 to 70 weeks. Use it for 6 to 8 weeks to check the fill model, alongside the historical holdout. It cannot show how others react to a real order. Storing book data may breach the Developer Agreement; the owner must read it.

## Concessions on my own idea

D is right. Economic releases give about 60 to 100 independent clusters a year, not 300. Redone: about 400 holdout tail bets, 20 null hits against 12, z about 1.8. My main series pay maker fees, and one inflation surprise hits several ladders. Economic tails cannot be the proof vehicle.

## Revised position

Back D's path: replicate on the untouched tape after April 2025. Change the rule to resting No on tail strikes at 3 to 10 cents Yes, filled only before the observation window, scored at tier 2. Weather first, because it has the most units, objective settlement, no insiders and no maker fee. Mentions second on the same code, because the effect is largest. Economic tails third.

**Odds (judgement):** clear answer from free data 75 percent; tier-2 z above 3 in any family 12 percent; survives paper and live fills 5 percent; over USD 500 a year 2 to 3 percent.
