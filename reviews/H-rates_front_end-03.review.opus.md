# Card adversary review: H-rates_front_end-03 (version 2)

- Template: card_adversary v1. Reviewer model: opus (claude-opus-5-5). Date: 2026-12-15.
- Inputs read: hypotheses/H-rates_front_end-03.yaml, reviews/H-rates_front_end-03.citations.md, SPEC.md sections 1 to 3.
- Disclosure: this review was written in the same session as the reviews of H-housing-02, H-automation_history-02 and H-rates_front_end-01, so those cards were read too. That matters here because this card exists to classify card 01's result and it imports the gradient test of H-automation_history-02. H-rates_front_end-02 and -04 were not read.
- Statements about how the ACM model is built (yield principal components as pricing factors) and about the unspanned-risk literature are reviewer knowledge. Neither the card nor its citation review supplies them.
- Citation caveat: the citation review checked quotes through a summarizing fetch, not raw text. Two points rest only on the fetch summary:
  - The Cieslak quote is cut off mid-sentence, and "survey data" is not in the quoted text.
  - "From 1961, maturities one to ten years" comes from the fetch summary. Whether a 1-year ACM term premium is actually in the data file is unconfirmed, as the card says.

## Attacks

### 1. Is the target a market forecasting error net of premia and carry?
- rxs is the H.15 1-year yield minus the average realized 3-month bill rate. It is a fair proxy for a 12-month fed funds strip or a 1-year OIS receiver, plus a Treasury-versus-bill convenience spread.
- TP_acm and ERR_acm are model objects, and the card correctly limits itself to classification at level 3.
- The "exact identity" holds only because ERR_acm is defined as a residual. It absorbs four things beyond any expectation error:
  - (a) the gap between the H.15 constant-maturity par yield and the ACM fitted zero yield;
  - (b) compounding and quoting basis (to my recollection, H.15 secondary-market bill rates are on a discount basis while constant-maturity yields are bond-equivalent; code must check);
  - (c) the spread between 3-month bills and the ACM model short rate;
  - (d) realized bill convenience yields in flight-to-quality and debt-limit windows.
- Item (d) is correlated with stress. So ERR_acm is an expectation error plus measurement wedges.
- **Target mismatch with card 01.**
  - rxs covers the short-rate path from month 0 to 12.
  - Card 01's primary rx12 = 2*y2(t) - y1(t+12m) - y1(t) concerns the 1-year rate from month 12 to 24.
  - Card 01's secondary rx6 covers months 6 to 12.
- This card therefore splits a return that card 01 does not test, and its classification cannot be applied to card 01's primary result.

### 2. Does the baseline already contain the signal? (ACM spanning)
- In the ACM model the pricing factors are principal components of the yield curve. The term premium at t is an affine function of those components, so TP_acm(t) is a fixed linear function of the yield curve on that date.
- **Regression A** asks whether W is correlated with the parts of today's yield curve that slope and the Cochrane-Piazzesi factor do not capture. That is a same-date projection. It is not a test of whether stress moves required compensation.
- **The reverse is the decisive problem.** Card 01 must show predictive content in W beyond a yield-curve baseline. Any such content that is orthogonal to the current curve is assigned to ERR_acm by construction, because the ACM model has no unspanned factors.
- Unspanned macro risk premia cannot appear in TP_acm. These are macro information that predicts excess returns without moving current yields: the Ludvigson-Ng type that spec section 2 puts in the baseline, and the unspanned macro risk documented by Joslin, Priebsch and Singleton (reviewer recollection).
- "B passes, A rejected", which the card reads as an expectation error, is therefore close to the default outcome of any card 01 pass.
- "Lagged ERR and lagged rxs" give no lag. With a 12-month horizon and quarterly dates, only values at least four quarters old are realized at t. The baseline must say "most recent fully realized".
- The spec section 2 omissions are the same as card 01's.

### 3. Stock vs flow misuse
- None. W is a flow. TP is a target, not a predictor.

### 4. Construct validity of the split
- **Spanning** (section 2): the ACM split cannot separate an unspanned premium from an expectation error.
- **Asymmetric decision rule.**
  - A is "rejected" if its coefficient is not significant under the most conservative of three error estimators, in either of two functional forms, or if it loses significance when any one cycle is left out.
  - With n_eff 26 that is easy to trigger.
  - The card's own open risk says that failing to reject zero in A "is weak evidence that no premium exists". The classification table still turns that failure into "expectation error".
  - Absence of a premium should require positive evidence, for example an equivalence bound. Otherwise the result should read "unclassified".
- **Gradient override.** The override "if the gradient test of H-automation_history-02 shows the response at 5 or 10 years at least as large as at 2 years" has three problems:
  - "Response" is ambiguous: b(m) or g(m).
  - A flat g(m) is what a persistent policy-path signal produces under the expectations hypothesis, so the override can mislabel a genuine policy-path error as duration.
  - It runs "whatever B shows" and so overrides a direct decomposition with a weaker test.
- **SEP version.** A straight-line path between the current target midpoint and the next year-end median is crude. It is also the Committee's view, not the market's. The card correctly keeps it descriptive.
- W inherits card 01's construct problems: full-time wage decile, composition in downturns, minimum-wage steps.

### 5. Effective sample size and testability
- B has n_eff 26 with a minimum detectable OOS R-squared of 0.23. A uses all dates.
- The SEP version (2012 to 2022, December dates, fewer with C = 0) is too short for anything beyond description, as the card says.
- Trials: two regressions, two functional forms for A, and three measures of expectations. The card says each run counts.
- Because of spanning, the registered ACM test is not "testable but underpowered". Its classification is close to predetermined.

### 6. Regime dependence and unpredicted sign flips
- The two-sided premium response is declared in advance, which is correct for A.
- The flight-to-quality episodes in the sample (late 2008, March 2020) fall in C = 0 periods. Through the bill convenience yield they move ERR_acm rather than TP_acm (section 1). A debt-limit window such as 2011 does the same.
- Dates for these windows that are known ex ante should be a frozen control or exclusion, not discussion after the result.
- The years at the lower bound compress rxs, TP and ERR toward zero.

### 7. Look-ahead and vintage problems
- ACM is estimated on the full sample: both the principal-component loadings and the dynamics. So ERR_acm(t) embeds parameters fitted with data after t.
- A walk-forward OOS R-squared on a target defined with future information is not fully out of sample. The card accepts this by capping its own claim at level 3.
- Card 01 uses B's pass to grant level 4, which contradicts this card's statement that it "cannot promote any claim above level 3". The two cards must be reconciled. This card cannot promote card 01.
- H.15 series are not revised. SEP release dates are known.

### 8. Data licensing and feasibility
- H.15 is in the usable set. ACM is a candidate under New York Fed terms, with undocumented re-estimation. The SPF is blocked.
- H-rates_front_end-01 records that raw capture by code was blocked for federalreserve.gov and newyorkfed.org in Wave 0, so feasibility has not been shown.
- The data that would separate policy term premium from Treasury convenience yield (OIS or futures history) are paid.

### 9. Competing explanations
The card's list (model error, marginal investor, convenience yield, r-star drift) is sound. Add three:
- (a) ACM spanning, which forces unspanned premia into ERR (section 2).
- (b) Basis and quoting wedges inside the residual ERR (section 1).
- (c) Target mismatch with card 01 (section 1).

## Verdict
**revise.**

Strongest reason: the ACM split cannot separate premium from expectation error. TP_acm is a fixed function of the current yield curve, so W's predictive content beyond the yield-curve baseline is assigned to ERR by construction. The decision rule then treats a low-powered failure to find a premium as proof of an expectation error. Any card 01 pass would be labelled an expectation error almost automatically.

## Registered test I would accept for freezing
**On usable data today, none.** A valid split needs an expectations measure that does not force spanning, and it must split the same return card 01 tests. If no such measure is cleared, card 01 stays at level 3 at most.

If the Philadelphia Fed SPF is cleared, I would accept the following:
- **Decision dates:** SPF release dates (mid-quarter). Cards 01 and 03 use the same dates.
- **Window:** the four calendar quarters after the survey quarter.
- **Return:**
  - rxq(t) = fq(t) - Rq(t), where fq(t) is the forward rate for exactly that window from the curve card 01 uses, and Rq(t) is the realized average H.15 3-month bill rate over the same quarters, converted by code to the same compounding basis.
  - Card 01 must register rxq as the target whose pass is classified. Otherwise this card classifies nothing card 01 tests.
- **Expectation:** Eq(t) = mean of the SPF median 3-month bill forecasts for those four quarters, on the same basis.
- **Split:** TP_spf(t) = fq(t) - Eq(t), known at t. ERR_spf(t) = Eq(t) - Rq(t).
- **Predictor:** W(t)*(1 - C(t)) for B and W(t) for A, frozen exactly as in card 01.
- **Horizon:** 12 months (four quarters).
- **Sign:** B positive. A two-sided.
- **Baseline:** this card's baseline_set with TP_spf in place of TP_acm. Lagged ERR and rxq enter only at their most recent fully realized values. No ACM series.
- **Test for B:** expanding walk-forward OOS R-squared against the nested baseline, one-sided Clark-West with HAC, and survival when each policy cycle is left out, with the cycles dated in the frozen file.
- **Test for A:** coefficient on W, with the most conservative of Hodrick, Newey-West (at least 6 quarters) and non-overlapping errors.
- **Threshold and classification:**
  - B must pass at Clark-West p below 0.05 with OOS R-squared above zero.
  - "Expectation error" requires a B pass and a two-sided 90 percent interval for A's coefficient lying within an equivalence band. The band must be fixed in the frozen file before any target is computed.
  - A significant A means "premium". Anything else is "unclassified".
  - The gradient override is replaced by the demotion-only curve-hedged diagnostic described in reviews/H-automation_history-02.review.opus.md.
  - The ACM and SEP versions are descriptive and change no classification.
  - TP_spf includes forecaster disagreement with the market. That must be stated with any result.
