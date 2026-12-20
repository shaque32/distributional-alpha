# Critique 10: Hostile Referee (empirical finance)

## Verdict
Round 4 did what an honest round should do once the arithmetic turns against it. It stopped. The gate failed by a clear margin, no slot was spent, and the director did not use versions 2 and 3 to shop for power. The report overclaims in two places: it says "free public data" cannot test the question when the real blocker for R4-F is an owner approval, and it says the MDE is "5.1 times the plausible effect" when most of that factor is a small-sample penalty. It underclaims in one place that matters more: it leaves out the arithmetic showing that even a passing R4-L could never have become a tradeable consumer-market effect. My direct answer to the main question is **none**. Every argument I can build for a Round 5 on free, licence-clean data either fails the power gate on effective units or runs on sunk cost. The programme should close and file a close-out report. Whether to buy data is the owner's call, and it is a new programme, not a fifth round.

## What Round 4 got right
- The power gate ran on the real exposure vector with real, target-free residual noise, and it reported effective units (8.1) next to cell counts (8,788). (`round4/power/R4-L/v1_power.json`).
- D1 refused versions 2 and 3 because the only levers left were removing the confound controls (`round4/decisions/D1_no_further_design_versions.md`). That is the right reason.
- R4-M was killed using the covariance alone, with no return outcome read (`round4/power/R4-M/years_needed.json`).
- The ledger held at 5 trials and 3 of 5 alpha slots. Nothing dated after 2024-01-01 was ingested.

## Top flaws or risks in Round 4

**1. Overclaim: "Free public data cannot test the AI-incidence question at market level."** (report_4.md, "Outcome reached"). EDGAR is free. R4-F failed for two reasons: the lab has no approved contact for sec.gov, and the BEA bridge is blocked by robots.txt. The first is a permission gap, not a data gap, and `governance/fetch_allowlist.yaml` line 16 already lists sec.gov. The accurate sentence is: "free data reachable under current approvals and robots rules cannot test it."
**2. Overclaim of how big the gap is.** v1_power.json gives the estimate's SD as 0.00982 at the plausible effect of 0.0207. Under a plain normal z > 3 rule, power ≈ Φ(0.0207/0.0098 − 3) = Φ(2.11 − 3) = Φ(−0.89) ≈ 0.19, and the MDE ≈ (3 + 0.84) × 0.0098 ≈ 0.038. That is about 1.9 times the plausible effect, not 5.1. The rest comes from CR2/Satterthwaite critical values (df 3.4 to 7.7). The fail stands either way (0.19 is far below 0.82), but the report should print both, or an advocate will call R4-L "only twice off" and ask for more cells. More cells cannot help: the SD comes from about 8 effective industries, and the extra quarters needed are capped by the 36-month horizon.

**3. Underclaim: the mission chain fails even if R4-L had passed.** The card adversary showed that households headed by someone under 25 make up about 3 percent of consumer spending (recalled from CE 2022, unverified). A loss of a few tenths of a percent of under-25 labour income is therefore about 0.02 percent of sales even in the most young-skewed industry (`round4/reviews/card_adversary.md`, R4-L anchor paragraph). This is the strongest finding of the round. It says that the AI-incidence-to-consumer-equity channel is about two orders of magnitude too small to show up in prices. The report gives R4-M's 2.2 Sharpe requirement but never states why the effect itself is tiny. A close-out report must state it.

**4. Costed proposal item 1 overclaims.** "Thousands of effective units" from Revelio or Lightcast is asserted, not computed. After controls, firm-level residual exposure may again sit in a few industries, and it is still a level-3 test with no market leg.

**5. Process risk: this review is itself a soft Round 5.** SPEC v5 section 7 says a further search round "requires a written owner instruction that either names the theme ... or changes a hard limit. The director does not propose themes on its own." Ten personas naming themes are a theme generator. Without that written instruction, nothing here goes into a Round 5 spec, and every theme considered here belongs in the Gate 0 search count.

## Sunk-cost arguments, and why each fails
- "Two alpha slots are unused." The budget is a ceiling, not a target. An underpowered test only adds to the trial count.
- "The pipeline is built." Infrastructure cannot create independent units. Felten LM-AIOE still has 8 to 14 effective industries after controls.
- "Register something now so forward data accrues." That only has option value if the test can pass the gate.
- "The owner amended the holdout." It was a permission, not an instruction.

## Candidate free-data themes considered

**A. R4-L redone on CPS microdata (occupation by age).** About 500 occupations, but exposure is collinear with routine-task intensity and wage (r = −0.81 at industry level), so after controls the effective units are probably tens (unverified). CPS cells for ages 22 to 24 in one occupation are small, and sampling noise swamps a 2 percent effect. Licence: Census public-use (unverified). Trade path: none (level 3). **Fail.**

**B. Any French-library spread sorted on an inequality characteristic** (customer income, wage share, minimum-wage exposure). One time series. R4-M's covariance read gives a median spread volatility of about 11.6 percent (2 percent / √(492.7 years) × 3.84 ≈ 0.173 Sharpe). Within 36 months that needs a Sharpe of 2.2. **Fail.**

**C. State minimum-wage or transfer-timing events → state outcomes.** Most changes take effect on January 1, so about one event date a year. Effective units are dates, not states, and they share macro shocks. With 2 or 3 dates inside 36 months the test cannot pass. There is no free price data for the market leg. **Fail.**

**D. County inequality → municipal bond yields (MSRB EMMA).** Thousands of issuers, the only theme with real cross-sectional units. But EMMA's bulk-download terms are unverified, there is no external effect anchor, and retail muni round-trip costs are large (unverified). **Fail** on licence and trade path. Power is untested because no anchor exists.

**E. Regional house prices by local inequality (Zillow, FHFA).** Thousands of ZIPs or metros, but an independent researcher cannot trade them, and Zillow's terms are unverified. **Fail** on trade path.

None survives. The one structural reason runs through every theme: where the cross-section is large (states, occupations, ZIPs, issuers), there is no cheap tradeable instrument; where there is a tradeable instrument (industry spreads), it is one time series.

## If none: the smallest paid or approval-only option that changes the answer
1. **SEC EDGAR contact approval (USD 0, owner action).** It buys firm revenue, but customer mix stays an industry attribute, so effective units stay at about the number of industries, and there is still no market leg. I expect it **not** to change the answer.
2. **Norgate US daily prices with delistings (USD 270 to 787.50 a year on its public page, retrieved 2026-12-17; which tier holds delisted stocks, and the AI-processing licence, are unverified) plus EDGAR approval for announcement dates.** This is the cheapest option that creates a market outcome with event units. Back-of-envelope, with assumed numbers: about 20 effective customer-mix industries × 8 quarters = 160 industry-quarter units. If the noise in the industry-quarter mean 3-day announcement return is about 1.5 percent (assumption, unverified), the slope SE ≈ 1.5/√160 ≈ 0.12 percent, and the MDE at z > 3 with 80 percent power ≈ 3.84 × 0.12 ≈ 0.46 percent per SD per announcement. I know of no external anchor near that size for an inequality characteristic. So buying it reopens the question but does not answer it. The owner should treat it as a new programme with a fresh Gate 0, not as Round 5.

## Must-have clauses for a programme close-out report (paste-ready)
- "Outcome: no inequality-related mispricing was tested with power in four rounds. Market-level tests run with power to date: 0. This is a statement about feasibility under the lab's limits, not about markets."
- "R4-F was blocked by a missing owner approval for sec.gov and by robots.txt on the BEA bridge, not by a lack of free data."
- "R4-L power: 0.000 under CR2/Satterthwaite; about 0.19 under a plain normal z > 3 rule (SD 0.0098, effect 0.0207). Fails under both. The constraint is about 8 effective industries, which more cells or states cannot fix."
- "Even a passing R4-L could not have produced a consumer-market effect: under-25 households are about 3 percent of spending (recalled, unverified), so the sales effect is about 0.02 percent."
- "Unused alpha slots 4 and 5 lapse with the family. They are not carried forward as a reason to search."
- "Every theme proposed in the Round 5 review, passing or failing, is added to the Gate 0 search count (cumulative 43 cards and 24 card tests before it)."
- "Any further work requires a written owner instruction that changes a hard limit (paid prices, an EDGAR contact) and starts a new programme with its own Gate 0. No director-initiated Round 5."
