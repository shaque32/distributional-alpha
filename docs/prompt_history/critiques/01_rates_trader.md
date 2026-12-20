# Critique 01 — Senior STIR / rates trader

## Verdict
The skeptical stance is right ("trend ≠ error ≠ strategy"), but the rates part is not built the way a rates desk works. The core metric (realized minus implied) mixes up the risk premium with forecasting skill. The prompt never says how implied paths are extracted, what the P&L of a trade actually is, or what the distributional signal has to beat. As written, the lab will "discover" the term premium and call it inequality alpha.

## Top flaws

**1. §5, line 115: `market_error = realized_future_rate - market_implied_future_rate`**
Why: implied rates contain a risk/term premium, which is usually positive at longer horizons. The average "error" is negative by construction in easing cycles and around the ZLB. If you regress it on anything slow-moving, you pick up premium and regime, not mispricing.
Replace: "Define the target as the **excess return of a tradable contract** (SOFR/FF futures, OIS) over the holding period, net of carry and roll-down. Report separately (a) the unconditional mean, which is the premium, and (b) the conditional predictability left after the baseline in flaw 3. Only (b) counts as evidence of mispricing."

**2. Agent 1, "SOFR and federal funds futures" (no extraction method)**
Why: FF futures settle on a monthly average and SOFR 3M futures on a compounded IMM-period average. A meeting-by-meeting path needs bootstrapping, plus handling of month-end/quarter-end turns and the SOFR–FF basis. Beyond about 2 years, futures need a convexity adjustment against OIS. SOFR futures only start in 2018. Before that, Eurodollars carry LIBOR credit spread.
Add: "Build implied paths by FOMC meeting from FF futures (front) and SOFR futures/OIS (beyond). Document turn, basis and convexity treatment. Use FF futures and OIS for pre-2018 history. Do not splice Eurodollars without removing the LIBOR–OIS spread. Note that free public sources (e.g. FRED) do not appear to carry historical futures settlement curves. This is unverified, so check it, and state the data gap before modelling."

**3. §5, "relative to conventional macroeconomic models" (baseline undefined)**
Why: the bar is not "macro models". It is the known predictors of rates excess returns.
Add: "The baseline must include curve slope/forward-spread factors (Cochrane–Piazzesi type), the recent macro/data-surprise index, Fed SEP median versus market path, survey forecasts (SPF/Blue Chip where available), and lagged excess returns. Distributional variables count only through incremental out-of-sample R² or utility gain over this set, measured with Clark–West or a similar test."

**4. Missing: effective sample size**
Why: from 1990 to 2026 there are only a handful of independent easing/hiking cycles. Overlapping 12-month targets give perhaps 30–40 independent observations, dominated by 2001, 2008, 2020 and 2022.
Add: "Report effective N. Use HAC/Hodrick SEs or block bootstrap. Run leave-one-cycle-out validation. Any result that dies when one cycle is removed is rejected."

**5. Lines 5–6, Stevenson framing**
Why: the 2011 receive-front-end trade paid off because of the ZLB asymmetry. Rates were floored, the market kept pricing hikes, and carry on receivers was positive. That convex, positive-carry setup does not exist in a two-sided hiking regime with sticky inflation. (The briefing describes late 2026 as Fed hiking with CPI around 3.7%. I have not verified this, so the agent must pull current levels itself.)
Add: "Do not assume any regime. Before forming rates hypotheses, record the current policy rate, the implied path, the breakevens and the latest CPI, with source and timestamp. State explicitly whether any historical analogue's payoff asymmetry is present today."

**6. Phase V, "conservative transaction costs" (wrong cost model for STIR)**
Why: front-end bid/ask is tiny. The real costs are negative carry, mark-to-market pain while early (Stevenson was early for years), margin, and DV01 drift.
Add: "Size by DV01 and specify the expression (outright, calendar spread, pack/bundle, meeting-specific). Report carry/roll per month, maximum adverse excursion, time-to-breakeven, margin usage, and the P&L when the thesis is right but 12 months early."

**7. Agent 8 / §4, data frequency versus decision frequency**
Why: the Fed DFA is quarterly, published with a lag and revised. FOMC meets 8 times a year. A quarterly revised series cannot drive meeting-level trades unless real-time vintages are used.
Add: "For each distributional series, tabulate release lag, revision history and vintage availability. If no vintages exist, lag the series by its worst-case publication delay plus one period and flag results as vintage-contaminated."

## What I'd insist on
- **Explicit transmission channel:** distribution only moves rates pricing through (i) surprises in aggregate data the Fed reacts to, (ii) the Fed's reaction function itself, or (iii) term premium. Each hypothesis must name which one, and test it.
- **Event studies** of futures moves around CPI, payrolls, retail sales and FOMC, conditioned on distributional signals. This is cleaner than low-frequency regressions.
- **Positioning control:** CFTC TFF positioning in SOFR/Treasury futures, so that "the market was wrong" is not confused with "the market was crowded".
- **Narrow Agent 1:** US front end (0–2y) first. Curve, real rates and cross-country come only after the front-end test passes.
- **Kill criterion stated upfront:** if distributional features add no out-of-sample predictability for front-end excess returns beyond the flaw-3 baseline, rates are dropped, and that counts as a valid negative result.
