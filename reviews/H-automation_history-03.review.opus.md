# Card adversary review: H-automation_history-03

- Card: H-automation_history-03, version 1 (status proposed, claim level 2, expected-null card)
- Date: 2026-12-15
- Reviewer: card adversary, template card_adversary v1, model claude-opus-5-5 (did not author the card)
- Inputs read: hypotheses/H-automation_history-03.yaml, reviews/H-automation_history-03.citations.md, SPEC.md sections 1 to 3. Nothing else was opened, including AUTOMATION.md, EPISODES.md and FACTS.yaml.
- Citation caveat: the citation review checked quotes through a summarizing fetch, not against raw page text. Its "citations: pass" is provisional. None of the cited quotes is load-bearing for the test itself. They are data facts (release layout, revisions, 40-day lag) and level 2 to 3 background. The Acemoglu and Restrepo item is a paraphrase with no verbatim text and correctly marked as speculation.
- Statements marked "reviewer recollection" are unverified.

## Verdict: reject

Strongest reason: as written, the test cannot give an informative answer to its own question. The card says a labour-share effect should have opposite signs in different regimes. Yet it scores an unconditional coefficient (Model A), and it rejects the null only if that coefficient is significant out of sample and has the same sign in all four subperiods. That is exactly what its own mechanism says a real flow signal would not do. With no equivalence bound and a minimum detectable out-of-sample R-squared near 0.13, the null "survives" whether or not a regime-dependent flow signal exists. Even a clean result would be about an aggregate functional income share, not household distributional stress or automation.

## Attacks

1. Is the target a market error net of premia? It uses the same Treasury proxy as H-automation_history-01: a 2-year over 1-year excess return whose realized leg prices months 12 to 24, so it is not a futures return. For a null card the premium issue matters less. If the null were rejected, though, the labour share's cyclical swings (it rises early in downturns as productivity falls, by the card's own recollection) would make a countercyclical term premium the default reading.

2. Does the baseline already hold the signal? With productivity growth in the baseline, the increment of dLS (ULC growth minus deflator growth, where ULC growth is hourly compensation growth minus productivity growth) is hourly compensation growth minus output-price inflation. In other words, the card tests a product real wage. That overlaps the CPI and wage information the rates cards already carry, and it says nothing about automation (the card concedes this). The card therefore duplicates the real-wage question of the rates family with a noisier, heavily revised quarterly series. That adds a trial to the family without adding a distinct hypothesis.

3. Stock versus flow. Contested. Spec section 2 lists income shares as STOCKS ("slow, valuation-driven, heavily modelled and revised"), usable only as regime or conditioning variables. The nonfarm business labour share is modelled (self-employed compensation is imputed) and revised. Calling its 4-quarter change a FLOW is a reclassification the spec does not grant. Here the card's practical conclusion if the null holds ("stays a level 1 conditioning variable") is already the spec's default. So the only outcome that changes anything is a rejection, and the card has made rejection very hard (see the verdict).

4. Construct validity of the split. There is none. split_unit is aggregate, the labour versus capital split is functional, not household, and the card states it does not measure automation.

5. Effective sample and testability. n_eff 47 years, about eight cycles. The card is honest that effects below the detectable size cannot be ruled out, but its falsification rule still acts on a non-rejection ("the labour share stays a level 1 conditioning variable"). A test of a null needs an equivalence margin fixed in advance: the null is called supported only if a pre-set interval on the standardized coefficient lies inside a stated band. Otherwise the result is labelled inconclusive. As written, every inconclusive result is read as support. The initial training window is also not stated.

6. Regime dependence and unpredicted flips. This is the core flaw (see the verdict). Model B, with components entered separately, partly addresses it but is not in the falsification rule. A sign-consistent effect across 1976 to 1990, 1991 to 2007, 2008 to 2015 and 2016 to 2023 is a strange requirement for a variable the card itself expects to flip with the inflation regime.

7. Look-ahead and vintages. Severe for any rejection. Nonfarm business output, its deflator and much of compensation in the Productivity and Costs release come from the national accounts (reviewer understanding: BEA source data). Quarterly revisions and comprehensive revisions therefore flow straight into dLS, which may bring BEA-derived content in through a BLS release; whether that is acceptable under the Gate 0 data decisions should be stated. Before the archive starts (unverified; recollection mid-1990s), the card would use final-vintage data for a heavily revised ratio. The card calls this "a serious weakness", and it is.

8. Licensing and feasibility. Public and feasible. Archive depth is unverified.

9. Competing explanations. The card's list is adequate. Add: a rejection could come from the product real wage component (point 2), which is ordinary wage-price information, not automation.

## Registered test I would accept for freezing

None. Reasons:
- Freezing is reserved for at most three confirmatory hypotheses (spec section 3). This card is level 2, not distributional, and by its own account low priority and not meant for a confirmatory slot.
- As a registered null it has no equivalence bound, and its falsification rule cannot be triggered by the regime-dependent signal its own mechanism predicts. A frozen version would be uninformative.

If the lab still wants a pre-declared exploratory null to count later labour-share findings against, the minimum would be: one model containing dLS*1[regime = 0] and dLS*1[regime = 1], with the regime rule frozen jointly with the rates cards and the full rates baseline including productivity growth; a pre-set equivalence band on each standardized coefficient; three outcome labels ("null supported", "inconclusive", "null rejected"); and trial counting in the same family as the real-wage rates cards. That would be an exploratory registration, not a frozen confirmatory card.

verdict: reject
