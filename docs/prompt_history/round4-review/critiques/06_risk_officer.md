# Critique 06: Chief Risk Officer (quant fund)

## Verdict
Round 3 was run cleanly and gave an honest, narrow result: one state-labour design had power, was run once, and failed every clause. But after three rounds the lab has never tested a market price. Round 3 had no market stage (SPEC_R3 §2), so its "well-powered null" bounds a link between two BLS series, not a mispricing. Nothing in the spec says when to stop moving to new themes (rates, then panels, now AI stocks), and each move quietly restarts the search. The AI cross-sectional direction is the first to touch a tradable price. It is also the most crowded, regime-dependent and contaminated theme in equities. I support it only as one forward test with kill rules set in advance and a hard programme stop behind it.

## What Round 3 got right
- One trial spent (ledger at 5), holdout sealed, order of work enforced by code (freeze 02:55:11, outcomes 02:55:18, run 02:55:23; `audit/round3_run_audit.md` finding 1).
- R3-state-02 was not redesigned after missing power by 0.011, and R3-state-03 was not run on ten post-shock months.
- The audit's wording fixes ("under the registered simulation assumptions", "indistinguishable from zero") reached the report.

## Top flaws or risks

**1. No programme-level stopping rule.**
Spec v4 §7 only covers the end of a round ("Do not open new rounds of variants on the same data"). It says nothing about new themes. The ledger counts 5 trials, but the lab has written about 41 cards (26 + 10 + 5) and run more than 20 power tests. Power runs are rightly not trials. Choosing themes across rounds is still a search, and nobody counts it.
Fix (paste):
> **Programme stop.** Round 4 is the last exploratory round under the free-data constraint. Before any card is written, the director records in `round4/decisions/G0_programme.md` the cumulative cards, power tests, trials and outcome so far. If no Round 4 card passes the power gate, or the frozen card fails, the lab writes the closing report under spec v4 §0 (outcome 2 or 3). It opens no Round 5 on a new theme without a new owner instruction that names the theme and accepts the cumulative count. A registered forward test keeps running under its own kill rules.

**2. "Well-powered" assumes Gaussian, stable shocks. The one hard fact we have is regime instability.**
The pooled sign was set by one decade (2002-2011: -0.035, against +0.002 and +0.0015 in the other subperiods). The wrong sign held in all 10 leave-one-cycle-out runs. Sensitivity used 300 draws, ran after the run, and did not vary tail thickness (audit findings 4 and 6). In this domain relationships flip with the regime, and a traded version would take its losses in the decade nobody modelled.
Fix (paste):
> Every Round 4 power gate also simulates, before the gate record: (a) Student-t shocks with 4 degrees of freedom, (b) a coefficient that flips sign for one third of the sample, (c) a block bootstrap of the real predictor cross-section. A card passes only if it clears the registered scenario and reaches power of at least 0.70 under (a) and (c).

**3. The risk framework (SPEC.md §8) was written for rates futures, not an equity long-short book.**
It sizes by DV01, uses Treasury stress windows, and controls only for "duration, carry, and equity market factors". An AI-exposure sort carries risk in its factor loadings, industry concentration, short borrow and crowding. §8 specifies none of these.
Fix (paste):
> For any equity or industry long-short portfolio report: alpha and t after market, size, value, profitability, investment, momentum and a technology/growth factor (Ken French Data Library, if Wave R2 clears its terms; unverified); share of variance those factors explain (reject above 70 percent: that is a factor bet); maximum name and industry weights (5 and 25 percent); maximum drawdown, longest time underwater and worst month, before and after factor hedging; results in 2000-02, 2008-09, March-May 2009, 2020 and 2022; and results at 1x and 2x costs, with a borrow fee charged by liquidity bucket on the short leg.

**4. AI is a crowded factor, and crowded factors lose money through deleveraging, not through the thesis being wrong.**
The exposed-firm portfolio is published: Eisfeldt, Schubert and Zhang, "Generative AI and Firm Values" (NBER w31222) build an "artificial minus human" portfolio from occupational exposure. An industry sort on Felten or Eloundou scores will load on mega-cap tech, growth and momentum, which most systematic books already hold. When those books cut risk together, correlations rise, stops fill badly and the "AI loser" short leg (staffing, IT services, education) can be squeezed.
Fix (paste):
> Each equity card reports, from free data: rolling 12-month correlation of its returns with momentum and with a large-tech long-short portfolio; the share of its long leg in the ten largest US stocks; and short interest for the short leg if a free source is cleared (else stated as missing). If either correlation exceeds 0.6 in development, the card is labelled "factor exposure" and cannot be promoted as a distributional edge.

**5. A forward test of a return spread cannot confirm an edge in 6-12 months. It can only kill one.**
A long-short portfolio's independent observations are months, not stocks, because common shocks hit the whole cross-section at once. A t-statistic of 2 on Sharpe ratio S needs about (2/S)^2 years: 16 years at S = 0.5 and 4 at S = 1.0. The coordinator's "power in 6-12 months" can hold for a rank test against fundamentals, not for P&L.
Fix (paste):
> **Forward test and kill criteria.** Before the start date, commit and push to the remote (hash recorded): sort variable, universe, rebalance dates, weights, cost model, primary statistic (monthly cross-sectional rank correlation of exposure with the registered fundamental outcome), secondary statistic (factor-hedged long-short paper return). Code computes the months needed for 80 percent power on the primary statistic; that is the review date. Kill and record a fail if: (1) after month six the cumulative rank correlation is wrong-signed with t below -1.0; (2) the hedged paper portfolio draws down more than 1.5 times its ex-ante annual volatility; (3) correlation with momentum or the large-tech portfolio exceeds 0.6 over any rolling six months; (4) the review date passes without a pass. Any change after registration is a new trial and restarts the clock.

**6. The risk-adjusted rules have never been used.**
No strategy has reached a backtest, so the deflated Sharpe (v4 §5.4) and §8 rejection rules have never been applied.
Fix (paste):
> The deflated Sharpe uses as its trial count the larger of the ledger count and the number of cards that reached any power gate across all rounds; report both. "Viable" requires deflated Sharpe probability above 0.95, factor-hedged alpha t above 3.0, and every SPEC.md §8 rejection rule passed at 2x costs.

## On the proposed AI / cross-sectional direction
- **Agree:** do not spend the holdout, and follow the coordinator's don'ts, above all "an industry sort is not a firm signal".
- **Disagree** that firm returns are "the strongest" channel. They have the most units but the worst risk profile: published, crowded, driven by factors, contaminated by training data, and limited by the number of months, which a forward test cannot grow quickly.
- **Change:** freeze one Stage A card on a fundamental outcome (industry employment or margin growth against exposure), with an equity Stage B registered alongside it and run only if Stage A passes. Stage B's power check uses the time-series arithmetic in flaw 5.
- **Automation analog:** use it only to set the plausible effect and to stress drawdowns. If robot or IT-exposure sorts lost heavily in 2000-02 or 2022, expect the same of an AI sort. Never report it as evidence about AI.
- **Paid data:** the owner should decide now whether to lift the spend limit for firm-level workforce data.

## Must-have clauses for the Round 4 prompt
- "Round 4 is the last free-data exploratory round. If it fails, the lab writes the closing report under spec v4 §0, not a Round 5 on a new theme."
- "At most one confirmatory card plus its registered Stage B. Trial ceiling for the round: 2."
- "The power gate must pass the registered scenario, and reach 0.70 or more under fat-tailed and bootstrap scenarios, all committed before the gate record."
- "No equity result is called edge unless it survives factor hedging, with less than 70 percent of variance explained by factors and crowding correlation below 0.6."
- "Forward tests are falsification tests with pre-registered kill criteria. They are never called validation before the review date and never edited after registration."
- "No real-money trade until a forward record passes its review date and the owner signs off in person. A director record is not enough."
- "Every equity result states its shorting assumptions (borrow fee by liquidity bucket, exclusion of hard-to-borrow names) and is run at 2x costs."
