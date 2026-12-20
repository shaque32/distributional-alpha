# Critique 01: Cross-sectional equity factor researcher

## Verdict
Round 3 is the first round that did what the spec promises: it powered a design before touching outcomes, ran it once, and reported a clean null that an independent audit reproduced. But it is a claim-level-3 macro null, and it tells us nothing about prices. The proposed AI direction is the right thesis, but the coordinator's power argument is wrong for returns. "Thousands of stocks" does not give thousands of independent observations, because a sort's evidence is the time series of one long-short spread, and a 6 to 12 month forward window has close to zero power for any plausible premium. Round 4 is worth running only if it (a) tests a distributional channel that is not the published one, (b) chooses outcomes whose power comes from many roughly independent events rather than from calendar months, and (c) treats every 2023 to 2026 equity outcome as contaminated.

## What Round 3 got right
- Power gate before outcome load, enforced by code; one trial spent.
- R3-state-02 (power 0.81 against 0.82) was not redesigned to pass. This is the discipline an anomaly lab most needs.
- R3-state-03 (AI) was rejected rather than run on ten post-shock months.

## Top flaws or risks

**1. Panel power logic will not transfer to returns.** SPEC_R3 4.3 counted state-months, with an assumed common-shock share of 0.15. Stock returns have a strong common factor structure. For a sort, the Fama-MacBeth t-stat is mean(λ)/sd(λ)·√T, so power depends on T, not on N. As an illustration (my assumptions, not lab output): a long-short industry spread with 3.5% monthly volatility and a true premium of 0.5% per month needs about 300 months for 80% power at one-sided 5%, and about 720 months at the lab's z > 3 bar. Twelve forward months give an expected t of about 0.5.
Fix:
> "For any return-based card, the power simulation's unit of evidence is the time series of the registered long-short (or Fama-MacBeth slope) return. Simulate it with a cross-sectional covariance estimated from second moments only: industry or firm return covariances computed without applying the exposure sort, recorded as a data read but not a trial. Report the months needed for 80% power at the registered threshold. A return card whose required months exceed the forward window is labelled untestable in that window and is not run."

**2. The plausible effect is a judgement, not an anchor.** Both state cards used 0.01 "as a judgement" (R3-state-01 card, line 43). For equities there is a disciplined anchor. McLean and Pontiff (JF 2016) document that anomaly returns fall after publication (their roughly 26% out-of-sample and 58% post-publication declines are as I recall them, unverified).
Fix:
> "A return card's plausible effect equals the closest published estimate, multiplied by (1 minus 0.58) when that estimate was published before the registration date, and halved again for costs at the registered capacity. Cite the source and verify it."

**3. Spanning is under-specified for equities.** Spec v4 5.3 spans predictors against a macro baseline. An AI-exposure sort loads on technology, growth/duration, profitability, size and momentum.
Fix:
> "Every equity card reports alphas and Fama-MacBeth slopes against: CAPM; FF5 plus UMD (Ken French library); the q-factor model if its data terms clear; an industry-momentum control; and an equity-duration proxy, which is the portfolio's beta to 10-year Treasury yield changes. If an industry sort is registered, it must also show that the alpha does not come from one industry: report leave-one-industry-out results and drop the top-weight industry. A firm sort must be industry-neutral (demeaned within industry)."

**4. "Market error" is not defined for stocks.** The v3 market-error definition is written for rates. A sort premium can be compensation for risk.
Fix:
> "An equity card claims mispricing (level 4+) only if the return concentrates around information events (earnings announcements or dated AI-capability events) or shows post-event drift. A spread that is uniform across days is reported as a premium, which may be risk, and is capped at level 3."

Template: Engelberg, McLean and Pontiff ("Anomalies and News", JF 2018).

**5. Data clearance gap.** Round 1 cleared no free price source, and v4 line 89 still caps equity at level 3. The Ken French library offers daily and monthly 49-industry portfolios, FF5 and momentum. Its page says the data is for academic-style use and states: "We do not allow redistribution of the data in any form, including in software that is distributed."
Fix:
> "Wave R2 rules on the Ken French library before any download: store files outside git (hash only in the catalog), and do not redistribute them in reports beyond summary statistics. No single-stock price source is used unless its terms explicitly allow storage, automated download and AI processing; Yahoo-style terms count as not cleared."

## On the proposed AI / cross-sectional direction

**Agree:**
- AI exposure is the first shock with many treated units.
- Data from after the registration date is the only clean evidence.
- Do not spend the 2024 holdout. The holdout is not clean for any AI equity test, because every model in the lab knows the 2023 to 2025 AI rally. Declare it contaminated for this family.

**Disagree:**
- "Stock returns are the strongest channel." For returns, power is bounded by T (flaw 1).
- "6 to 12 months may build power." A monthly long-short test cannot; only event-based or fundamentals-based outcomes can.
- The analog. Robots and routine-task exposure are useful only to calibrate variances and the code path. Zhang ("Labor-Technology Substitution", JF 2019) already prices routine-labour exposure, so the analog is a known anomaly and not a fresh test.

**Change the hypothesis to fit the lab's thesis.** Eisfeldt, Schubert and Zhang (NBER w31222) built an "Artificial-Minus-Human" portfolio from firm workforce exposure that earned about 5% in the two weeks after ChatGPT's release. That is the labour-cost channel, so it is published and priced. The distributional question is the demand side: firms whose customers work in exposed occupations, or have lower incomes, lose revenue if AI depresses those workers' earnings. This could be built at industry level from free sources by mapping CE microdata spending by occupation and income to industries through BEA PCE bridge tables. The CE terms are unverified, and novelty must be checked by a literature search before registration.

**Register at most two cards:**
1. **Forward event-drift test.** Daily French industry returns of customer-exposed minus unexposed industries, from day 2 to day 20 after mechanically defined frontier-model release events. A dated, rule-based event list starts at registration. Power comes from the event count. Illustratively, a 0.5% effect with 0.8% daily spread volatility needs about 30 events (my arithmetic, unverified).
2. **Mechanism test (level 3).** Industry exposure predicting changes in BEA industry compensation share or gross operating surplus. This is free.

**Industry vs firm.** An industry sort with a static exposure score is one fixed portfolio bet. It cannot be separated from an industry risk premium unless exposure interacts with dated events. Never call it a firm signal. A firm-level exposure score needs licensed workforce data, which the no-spend rule forbids. Defer firm level, and do not break the no-spend limit to get it.

**Tradeability.** Industry portfolios trade only through ETFs; report tracking error and short-leg borrow cost.

## Must-have clauses for the Round 4 prompt
- "Freeze the exposure measure by rule. Use only scores published before the registration date, pick a version hash by rule, and choose no score by looking at post-2022 returns. The models' knowledge of 2023 to 2026 outcomes makes any retrospective AI-equity result contaminated. No such result is evidence."
- "The 2024+ holdout is not used for any AI-exposure equity card; forward data after the registration commit is the only test set."
- "Power for return cards is computed on the time series of the long-short or Fama-MacBeth slope (T, not N×T). Cards that cannot reach 80% power within the registered forward window are not run."
- "Forward test protocol: commit the registration (exposure file hash, breakpoints, weighting, rebalance dates, event rule, spanning set, threshold, review date) before the first forward observation. Interim looks are permitted only under a registered O'Brien-Fleming alpha-spending schedule. Every look is logged, and no rule may be edited after the commit."
- "One sort per card: one breakpoint scheme, one weighting (value-weighted), one rebalance frequency, one lag. Every alternative tried counts as a trial in round2/trial_ledger.csv, and the deflated Sharpe uses the total ledger count."
- "Equity spanning set and z > 3 bar as in flaw 3."
- "The published AMH/labour-cost exposure factor is a control, not a hypothesis. A card that does not add a distributional (customer-income or worker-income) channel beyond it is rejected at card review."
- "Level 4+ requires event concentration or post-event drift. A uniform spread is reported as a premium, at level 3."
- "Costs: report the edge after ETF-proxy tracking error, at 1x and 2x round-trip costs and with short-borrow fees. Exclude stocks below the 20th NYSE size percentile."

Sources checked: [NBER w31222](https://www.nber.org/papers/w31222); [Ken French data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html); [Anomalies and News](https://ideas.repec.org/a/bla/jfinan/v73y2018i5p1971-2001.html); [Zhang 2019 JF](https://ideas.repec.org/a/bla/jfinan/v74y2019i4p1793-1839.html); [McLean-Pontiff 2016](https://rpc.cfainstitute.org/research/cfa-digest/2016/06/does-academic-research-destroy-stock-return-predictability-digest-summary). The licences of the Felten AIOE and Eloundou exposure data are unverified.
