# Adversarial review: H-housing-02

- Card: hypotheses/H-housing-02.yaml, version 1, claim level 3
- Reviewer: card adversary (templates/card_adversary.md v1), model fable (claude-fable-5-2)
- Date: 2026-12-15
- Read for this card: the card, reviews/H-housing-02.citations.md, SPEC.md sections 1 to 3. No research notes, no
  other reviews, no director prose. No data were loaded and no page was fetched.
- Citation caveat: the citation review passed all nine quotes, but it checked them through a summarizing fetch,
  not against raw page text. "quote_found: yes" is a reader model's report, not a byte-level match. Two details
  were not confirmed at all: the author affiliations in item 1 and the 14.8 and 3.8 percent chart values in item 5,
  which sit in the card text "per the fetch summary".
- Statements marked "recollection" are the referee's memory and are unverified.
- Cross-card note: the same referee session was assigned H-rates_front_end-01. One inconsistency between the two
  cards is reported under attack 6 and labelled as such.

## Attacks

**1. Is the target a market forecasting error net of premia and carry?**
The outcome leg is not, and the card says so. Its benchmark is an autoregression, not a market or survey forecast
of shelter inflation: the inflation fixings and swaps are "not obtained" and the survey-error target is "not
registered while BEA is excluded". A pass on the outcome leg therefore shows that shelter CPI is forecastable,
which is published Fed doctrine (evidence items 3 and 4), and shows nothing about what was priced. The rates leg
is the only market-facing part. It uses a Treasury proxy, and the card's own stated expectation is a zero
coefficient ("That is the expected result"; "probably not overlooked").

**2. Does the baseline already contain the signal?**
(a) The baseline is imported by reference ("Everything in the baseline of H-rates_front_end-01") and the regime
variable is imported from H-rates_front_end-04. A card that cannot be read on its own cannot be frozen on its own.
(b) The information the card says the market and the Committee actually use, private new-lease rent indexes, is
absent from the baseline. Beating an autoregression is the spec's "beating a random walk is not evidence" problem
in a different form.
(c) Shared term. The asking-rent gap subtracts current 12-month CPI rent growth; the target subtracts current
12-month shelter inflation. Noise or mean reversion in the current reading moves both the same way. The baseline
says "lagged" shelter and rent inflation. Unless the identical current 12-month rent rate, from the same release
used inside the predictor, is in the baseline, the outcome leg can pass mechanically.
(d) The FHFA purchase-only index is revised through its history as repeat sales accrue (recollection). A
three-month lag does not make it point-in-time.

**3. Stock vs flow.**
The rental vacancy rate is a stock ratio. Its four-quarter change is a net change in a stock, moved by
completions, household formation and tenure switching, and the card labels it "flow". It is not the
valuation-driven stock the spec warns about, but it is also none of the flows the spec lists, and nothing in it
is by group. The label should read "change in a stock ratio". The asking-rent gap is a growth differential and is
acceptable as a flow.

**4. Construct validity of the distributional split.**
There is no split. All four predictor entries carry split_unit: aggregate. The distributional content is a
budget-share fact for one year (item 5), which is a constant and cannot forecast anything. The Census median
asking rent is for vacant units, not constant quality (the card says so), and in a completions surge the median
vacant unit is a new unit near the top of the market, so it is a doubtful measure of the rent faced at the bottom.
The one variable that would be distributional, the "rent-to-wage squeeze" named in sign-flip condition (1) and in
the competing sign, is not in the predictor list, so the competing sign cannot be run as registered. The level 3
evidence (item 2) concerns the BLS constant-quality new-tenant index; no cited source tests either registered
predictor (the card's first speculation item concedes this). The card's own current reading, a vacancy rate "not
statistically different" from a year earlier, shows that the four-quarter change is often inside the survey's
sampling error, so the standardized predictor will be mostly noise in many quarters. As written the card answers
"does rental tightness predict shelter CPI", not the spec's central question.

**5. Effective sample size and testability.**
The rates leg has n_eff_estimate 3 and min_detectable_oos_r2 null. It is worse than that. With the SEP-based
regime variable there is one C = 1 episode, so g2 is identified from that episode alone. The falsification rule
rejects the leg if g2 is negative "only because of 2021 to 2023 (leave-one-cycle-out)". Leaving out the only
episode leaves g2 unidentified, so a negative g2 is always "only because of" it. The rates leg cannot pass its own
rule. Its possible outcomes are "rejected" and "not different from zero", and the second, from about three
observations, is not the valid negative result of spec section 1; it is an uninformative one and must not be
reported as "priced". The outcome leg is testable in principle (about 35 years), but its "about five rent cycles"
are counted from memory and the cycle dates must be fixed before any run.

**6. Regime dependence and unpredicted sign flips.**
Every sign has a home: g2 below zero is the claim, g2 equal to zero is "the expected result", g1 above zero is
"the competing sign", and only g2 above zero rejects. With three observations that last outcome is close to a
coin toss. Three regime definitions are in play (the core PCE rule, the SEP substitute, a CPI rule) and the card
states they disagree today. None is frozen.
Cross-card inconsistency: this card says C "as registered in H-rates_front_end-04" needs real-time core PCE from
excluded sources. H-rates_front_end-01 version 2, reviewed in the same session, describes the same variable as
12-month core CPI above 3.0 percent or the SEP median above 2.5 percent, which needs no excluded source. I did not
read card 04. One description is stale, probably this one (Wave 2 against Wave 2b). The two cards also disagree on
what the 3.3 percent figure is: here it is core PCE from FACTS.yaml, with the December SEP projection "not
recorded"; there it is the SEP median read on 2026-12-09. The director should reconcile both from FACTS.yaml.
A further unpriced flip: when C = 1 the Committee may weight inflation outside shelter more heavily than shelter
(recollection of the speech the card cites, unverified), in which case a shelter surprise leaves the path alone.

**7. Look-ahead and vintage.**
The Census historical tables are current vintage; rebuilding release vintages from dated press releases is
"probably" possible and "not checked". The Q4 2025 quarter rests on two months and the 2026 re-basing is
unexamined. The 28-day lag is one observation. The BLS new-tenant index is revised without limit, so any
validation against it is final-vintage and proves nothing about real time. CPI rent and owners' equivalent rent
methodology changes are "not checked". The only C = 1 episode is inside the author model's knowledge.

**8. Licensing and feasibility.**
The predictors are free federal series with catalog entries pending. No market-implied object is obtained for
either leg, and no survey target exists. The regime variable, as this card describes it, depends on excluded data,
so the rates leg is not runnable without a substitute that nobody has approved.

**9. Competing explanations.**
The card's five are fair and the second (priced through private indexes) is the most likely. Add: the asking-rent
median tracks the mix of completions rather than rents; and a negative g2 in the one C = 1 episode is
indistinguishable from "inflation was persistent and the Fed tightened", which any inflation predictor delivers.

## Verdict

**revise.** Single strongest reason: the card has no distributional predictor, and its only market-facing leg
rests on one regime episode and cannot pass its own leave-one-cycle-out rule, so as written it cannot produce
evidence for or against a market forecasting error.

What is worth keeping is the sign discipline: bottom-end stress that arrives through rent should carry no
"below the path" sign, which is the "test both signs" duty of spec section 1.

## Registered test acceptable for freezing

None as a confirmatory hypothesis. Reasons: the outcome leg is level 3 and not an alpha claim; the rates leg is
untestable as defined; no predictor measures distributional stress; no market or survey expectation is available
for either leg.

An exploratory registration I would accept, outside the three confirmatory slots and never reported as alpha:

- Predictor: v as defined in the card (equal-weight sum of the two recursively standardized pipeline series). To
  count toward the central question a version 2 must add one distributional predictor, defined before any run,
  for example 12-month growth of CPI rent of primary residence minus four-quarter growth of first-decile usual
  weekly earnings.
- Target: change over the next four quarters in 12-month CPI shelter inflation, not seasonally adjusted.
- Horizon: 12 months, annual non-overlapping origins for inference.
- Sign: h above zero.
- Baseline: current and lagged 12-month and 3-month annualized CPI rent, owners' equivalent rent and shelter
  inflation taken from the same release the predictor uses; core CPI; unemployment rate; payroll growth. FHFA
  only if real-time vintages are obtained.
- Test: expanding walk-forward, one-sided Clark-West against the nested baseline.
- Threshold: out-of-sample R-squared above zero, Clark-West p below 0.05, and survival of leave-one-rent-cycle-out
  with cycle dates written down before the run.
- Rates leg: not run unless a single lab-wide real-time definition of C is frozen and code confirms, before any
  target data are examined, at least two separate C = 1 episodes and at least ten non-overlapping C = 1 origins.

verdict: revise
