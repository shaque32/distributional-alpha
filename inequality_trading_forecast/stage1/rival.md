# Stage 1: Rival researcher. Simpler explanations, Model B and Model C

Scope: this note uses only literature and documentation. I looked at no price, return or earnings outcome data. No numbers here are estimates. Coefficients, thresholds and costs must come from code.

## 1. Strongest simpler explanations

1. **Earnings-announcement premium.** Stocks earn abnormally high returns in announcement windows (Frazzini and Lamont [1]). Savor and Wilson tie this premium to systematic risk resolved at announcements [2], and Barber et al. report it internationally [3]. Implication: the unconditional mean of the target is plausibly positive. "Always long" is therefore the hardest baseline to beat, and C's tendency to stay in cash more often has a direct cost in premium forgone. Model B carries this in its intercept.
2. **Trade-down, which flips the sign.** When middle- and upper-income households are stressed, they shift spending toward dollar stores. Recent press coverage describes DG gaining higher-income shoppers while core customers strain [4]. This is press evidence, not academic evidence. If a widening D coincides with broad stress, sales and surprises could *rise*, giving β_D > 0. Because D is low-income minus high-income, it partly measures high-income stress with a negative sign. That makes its sign theoretically ambiguous.
3. **Aggregate conditions.** U, gasoline prices, sentiment and real wages move together with D. Low-income respondents probably react more to aggregate shocks, so ΔD may simply be a levered ΔU. B must therefore contain ΔU in the same window.
4. **Analyst revisions and pre-announcement drift.** Bad news tends to leak through revisions and prices before the announcement. A D signal that "works" may only be reproducing price drift already visible by decision time.
5. **Short-term reversal and momentum.** One-month reversal is documented by Jegadeesh [5]. The pre-decision return enters B with an unrestricted sign.
6. **Peer information transfer.** Earlier announcements by related firms move both prices and analyst forecasts for later reporters (Ramnath [6]). Walmart, and whichever dollar store reports first in a cycle, publish comparable-sales news before many DG/DLTR decisions.
7. **Earnings seasonality.** Announcement returns are predictable from a firm's historical same-quarter earnings pattern (Chang, Hartzmark, Solomon and Soltes [7]). The holiday quarter matters for dollar stores.
8. **SNAP and stimulus timing** (control only). Economic Impact Payments in 2020–21 and the end of SNAP emergency allotments in 2023 shifted low-income spending. These are confounds for D in those windows and belong in a robustness check, not in B.

**Inference caveat.** There are about 80 events, but DG and DLTR usually report within days of each other. In practice that gives about 42 macro states. Standard errors must be clustered by fiscal-quarter cycle.

## 2. Model B (frozen)

**Target.** y = log(close on announcement day / close two trading days before). Both closes are adjusted for splits and dividends.

**Method.** OLS with a small ridge penalty (λ chosen by leave-one-cycle-out CV inside the training window only). Features are standardised with training-window moments. Fit is on an expanding window, pooled across DG and DLTR, and refit before each test event using only events whose exit date precedes that decision date.

**Decision.** Go long iff ŷ_B > c, where c is the round-trip cost hurdle for a $3,500 account computed by code. Otherwise hold cash.

All features are measured as of the close of the decision day (t−2). Δ means the change between the latest value known at this decision and the latest value known at the same firm's previous decision.

| # | Feature | Formula | Source / timestamp | Why |
|---|---|---|---|---|
| 0 | Intercept | 1 | none | Earnings-announcement premium [1][2][3] |
| 1 | DLTR dummy | 1 if DLTR | none | Firm-level differences (the Family Dollar segment changes DLTR's customer mix) |
| 2 | ΔU | Change in all-respondent SCE probability of missing a minimum debt payment | NY Fed SCE chart data [8]. Use the latest survey month whose press release date [9] is before the decision date. | Required aggregate control; separates D from aggregate stress |
| 3 | ΔGas | log change in the EIA weekly U.S. regular retail gasoline price | EIA weekly series; use the last release before the decision | Most direct real-income shock to the core customer; named in dollar-store risk disclosures |
| 4 | Peer | Walmart abnormal return (WMT minus SPY) over its own announcement day [−1,0], plus the same for the other dollar store if it announced this cycle. Set to 0 if no peer announced before the decision close. | Daily prices; Item 2.02 8-K timestamps on EDGAR | Information transfer [6]; captures public comparable-sales news |
| 5 | Drift | 20-trading-day return of the stock minus SPY, ending at the decision close | Daily prices | Free substitute for analyst revisions; reversal and momentum [5] |
| 6 | ΔSent | Change in University of Michigan consumer sentiment, using the final value released before the decision | UMich / ALFRED vintages | Broad consumer-conditions control, distinct from debt stress |

Total: six non-intercept features. Seasonality [7] and a holiday-quarter dummy are excluded because of the feature budget. Running B+Q4 as a robustness variant is recommended. B must not be pruned after test outcomes are seen.

## 3. Model C (frozen)

**Model C = B + β_D·ΔD.** ΔD is defined over the same window and with the same release-date rule as ΔU, where D = SCE(income < $50k) − SCE(income > $100k).

**Why a main effect and not an interaction.** The hypothesis is "U fixed, D widens". In a regression that already contains ΔU, the partial effect of ΔD *is* that conditional statement. An interaction such as ΔD×ΔU would test a different claim (that D matters only in aggregate downturns) and would cost a degree of freedom. All B main effects stay in C.

**Expected sign: β_D < 0.** A widening low-minus-high debt-stress gap means a lower announcement return.

**Opposite case: β_D > 0.** This is trade-down, or D widening because high-income stress is falling. A positive estimate is evidence against hypothesis C.

**Recommendation (to freeze):** estimate β_D with a sign restriction β_D ≤ 0. If the unrestricted estimate is positive, set β_D = 0, so that C collapses to B rather than trading on the opposite mechanism. Report the unrestricted estimate separately.

## 4. Data availability before 2024

**Free, with documented timestamps:**
- SCE U and D. The core survey launched in June 2013 [10]. The chart workbook lists "Probability of Debt Delinquency (Mean and by Demographics)" [8]. That the income-group split is in the workbook is **to be verified in code**. Press releases give the timing, e.g. March 2024 data released 2024-04-08 [9].
  - Risk: the workbook is the current vintage and may have been reweighted. Income-group series are noisy small-subsample means.
  - Microdata is published with a 9-month lag [10]. It can rebuild D but must not be treated as known in real time.
- EIA gasoline prices.
- EDGAR 8-K filing timestamps.
- ALFRED vintages for sentiment.
- Daily prices, provided the source's terms allow use.

**Not free:**
- Analyst consensus and revisions (I/B/E/S, Zacks, FactSet) are paid and point-in-time data is unavailable. Best free substitute: Drift (feature 5) plus Peer (feature 4).
- Company guidance changes in 8-Ks are free but need hand-coding, so they are excluded.
- Card-spending panels are paid and excluded.
- Scheduled announcement dates must be the pre-announced dates. EDGAR or press-release archives provide them, but they must be verified as known before t−2.

## 5. When B and C agree, and the flip value of D

Write the C forecast as ŷ_C = x′γ + β_D·ΔD, where γ is C's own refitted B-block.

- **Flip value:** ΔD\* = (c − x′γ)/β_D.
- **Approximation:** if ΔD is near-orthogonal to x (so γ ≈ B's coefficients), then ΔD\* ≈ (c − ŷ_B)/β_D.

With β_D < 0:
- **B long (ŷ_B > c).** C goes to cash iff ΔD > (ŷ_B − c)/|β_D|.
- **B in cash (ŷ_B ≤ c).** C goes long iff ΔD < −(c − ŷ_B)/|β_D|. C can therefore also be long *more* often. "Cash more often" holds only if ΔD is mostly positive.

**B and C take the same positions when any of these holds:**
1. β_D = 0, for example under the sign restriction.
2. ΔD = 0, which happens when no new SCE release arrives between the two decisions.
3. |β_D·ΔD| < |ŷ_B − c| for every event. This is likely if the intercept (the earnings-announcement premium) dominates and both models are always long.
4. ΔD is close to collinear with ΔU and ΔGas, so γ absorbs it.

**Consequence.** The test of C has power only on events near B's margin. The number of disagreeing events, not 80, is the effective sample. Report it first.

## Sources
1. Frazzini & Lamont, The Earnings Announcement Premium and Trading Volume, NBER w13090. https://www.nber.org/papers/w13090
2. Savor & Wilson, Earnings Announcements and Systematic Risk (Journal of Finance). https://faculty.wharton.upenn.edu/wp-content/uploads/2012/04/Draft20111215p_edited.pdf
3. Barber, De George, Lehavy & Trueman, The earnings announcement premium around the globe (JFE 2013). https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:1:p:118-138
4. eMarketer, Dollar General's value push pulls in higher-income shoppers as core customers strain. https://www.emarketer.com/content/dollar-general-high-income-shoppers-value-growth
5. Jegadeesh (1990), Evidence of Predictable Behavior of Security Returns, JF 45(3). https://econpapers.repec.org/RePEc:bla:jfinan:v:45:y:1990:i:3:p:881-98
6. Ramnath (2002), Investor and Analyst Reactions to Earnings Announcements of Related Firms, JAR 40(5). https://ideas.repec.org/a/bla/joares/v40y2002i5p1351-1376.html
7. Chang, Hartzmark, Solomon & Soltes, Being Surprised by the Unsurprising: Earnings Seasonality and Stock Returns. https://img.nber.org/conferences/2014/BEf14/Chang_Hartzmark_Solomon_Soltes.pdf
8. NY Fed Center for Microeconomic Data, data bank (SCE chart data and microdata). https://www.newyorkfed.org/microeconomics/databank
9. NY Fed press release, SCE March 2024 (released 2024-04-08). https://www.newyorkfed.org/newsevents/news/research/2024/20240408
10. NY Fed SCE FAQ (June 2013 launch; microdata lags). https://www.newyorkfed.org/microeconomics/sce/sce-faq
