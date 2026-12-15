# Adversarial review: H-automation_history-03 (version 1)

- Reviewer: card adversary, model fable (claude-fable-5-2)
- Date: 2026-12-15
- Read: hypotheses/H-automation_history-03.yaml, reviews/H-automation_history-03.citations.md, SPEC.md sections 1 to 3. Nothing else.
- Independence: the card's author is the same model as this reviewer. Treat agreement between us as weak evidence.
- Items marked "recollection" are my memory of the historical record. I ran no code and loaded no data. They are leads for the code to confirm, not findings.

## Attacks

### 1. Is the target a market forecasting error net of premia and carry?
The target has the right form (2-year over 1-year Treasury excess return, proxy for futures) and the card reports the unconditional mean separately. But the card predicts that nothing will be found. It asserts no market error, so the question is whether the test can support the null it predicts. See attack 5: it cannot.

### 2. Does the baseline already contain the signal?
- The baseline includes productivity growth and CPI inflation. Unit labour cost growth is hourly compensation growth minus productivity growth, so once those terms are in, what is left of the labour-share change is mostly hourly compensation growth and the gap between the business-sector deflator and the CPI. Model A is then a test of the noisiest and most revised wage measure in the national data, not of the labour share as a concept.
- The baseline is thinner than the spec baseline: no survey forecasts, no macro factors, no policy-path term, and no regime intercept. For a card whose prediction is "no increment" a thin baseline is conservative, so this does not help the author, but it means a rejection would also be hard to read.

### 3. Stock vs flow
This is a rule problem. Spec section 2 classes income shares as stocks, to be used only as regime or conditioning variables. The labour share is an income share. The card relabels its four-quarter change as a flow. The spec's flows are things like group income growth, delinquency transitions and spending by group; the first difference of a slow, modelled, revised ratio is not on that list. So the spec has already made the decision this card wants to test. If the test rejected the null, the card says the labour share "should then get a proper flow card", which would run against the spec's definition and is not something a card can decide.

### 4. Construct validity of the distributional split
None of the three ideas in the title is measured.
- Not automation: the card says no usable real-time series isolates it.
- Not household distribution: labour against capital is a functional split. Labour compensation includes the highest-paid employees and (recollection) exercised stock options, which lifted the measured labour share around 2000. A rise in the labour share can be a rise in top incomes.
- Not lower-income stress: the card's own competing explanation 3 says so.
The card therefore cannot inform the central question whichever way the test comes out.

### 5. Effective sample and testability
This is the decisive attack.
- The card predicts a null and states a minimum detectable out-of-sample R-squared near 0.13 on 47 annual observations before any walk-forward burn-in. Almost any true effect that could plausibly exist at the front end is smaller than that. The test will fail to reject under nearly every state of the world, so "the prediction held" carries almost no information.
- The bar for overturning the author's prediction is a conjunction: positive out-of-sample R-squared, Clark-West p below 0.05, the same sign in all four subperiods, and survival when any cycle is left out. In a card that claims an effect, that conjunction guards against false positives. Here it guards the author's own prediction. The asymmetry runs the wrong way.
- The card does say it will report a confidence interval and that failing to reject is not proof. That is the right instinct but it is not a test. A proper version would be an equivalence test against a bound fixed in advance, and with this sample the bound could not be set below roughly the stated minimum detectable effect, which would make the conclusion "effects larger than any in the literature are absent". That is not worth a trial.
- Model B's prediction is a disjunction ("both coefficients at or below zero, or both indistinguishable from zero") that covers most outcomes.
- The test is described as cheap. It is not free: it is one or two more looks at the family's target series, and the family's multiple-testing budget pays for them.

### 6. Regime dependence and unpredicted flips
The ambiguity argument (weak pay is disinflationary, prices outrunning costs is inflationary) is a sharp, regime-dependent prediction: opposite signs in low-inflation and high-inflation states. The card does not register that. It registers the pooled null, which is the least informative consequence of its own argument. I am not asking for the regime version to be added; it would be more trials on a low-priority card.

### 7. Look-ahead and vintage
- Productivity and Costs data are revised heavily, including at annual benchmark revisions. First-print values exist only as far back as the archive (card: unverified, recollection mid-1990s). Before that the test would use final-vintage data.
- The two vintage regimes bias in opposite directions for this card. Real-time data are noisy, which pushes toward the predicted null. Final-vintage data contain later information, which pushes toward a false rejection. Neither half of the sample gives a clean reading.
- First-print values would have to be hand-extracted from about thirty years of archived text releases, since the labour share is not a table column. That is real work for a test with no decision value.
- The release layout was read from an August 2026 release. The card states no values were read. I accept that but the release text does report recent labour-share figures, so the claim of no holdout exposure rests on the author's word.
- The regime statement rests on research/regime/FACTS.yaml, which I may not read; spec section 1 treats that description as an assumption until verified. The card makes no directional forecast from it.

### 8. Licensing and feasibility
Free federal data, catalog approval pending. Feasible in principle; the vintage extraction in attack 7 is the cost.

### 9. Competing explanations
The card's list covers the main ones. I add only that the predicted null and its main rival (measurement noise and low power) cannot be told apart by this test, which the card half-admits in its first competing explanation and its first open risk.

## Citations
All seven items pass, checked through a summarizing reader and not against raw page text, with some fetches from a stored copy. Item 7 is "partially": the quote shows real earnings fell, not why, and not the rates outcome. The automation evidence proper (the four-decade wage-structure paper) is a paraphrase with no verified quote, filed as speculation. The evidence supports the view that automation is a slow structural trend. It was never meant to support a predictive claim, and none is made.

## Registered test I would accept for freezing
None. Reasons: (1) the card's prediction is a null that the available sample cannot distinguish from low power, so the test has no outcome that would change a decision; (2) spec section 2 already assigns income shares to the conditioning role, so the status the card wants to defend is the default; (3) the predictor measures neither automation nor household distributional stress; (4) the card itself says it should not take a confirmatory slot.

The legitimate purpose, guarding against a later exploratory labour-share result being presented as a discovery, does not need a test. A dated note recording that the labour share was not tested, that the prior was a null, and that any later labour-share result counts as an additional exploratory trial in the front-end rates family would do the same job without touching target data.

## Verdict
Single strongest reason: a predicted null on a sample whose minimum detectable effect exceeds any plausible effect is not testable in practice, and the fail conditions are stacked to protect the prediction; the predictor is in any case an income share that the spec already confines to conditioning use.

verdict: reject
