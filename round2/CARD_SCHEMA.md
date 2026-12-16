# Round 2 hypothesis card schema (spec v4 sections 5.2 to 5.5)

One YAML file per card: round2/cards/<id>.yaml, id `R2-<domain>-<NN>` (domain: rates, credit, fiscal_inflation).
Every field is required unless marked optional. Write numbers only where they are definitions or citations of
published results; never invent data values. Cite every empirical claim with a URL you actually opened.

```yaml
id: R2-rates-01
version: 1
author_agent: <role and model>
title: <one line>
lineage: <seed number from spec v4 section 6 and/or Round 1 card id, or "new">
claim_level: 3            # 3 = predicts an outcome (Stage A only); 4 = market error (Stage B)
mechanism: <why household distributional stress would move the outcome; name the regime and why the sign could flip>
inflation_direction: <disinflationary | inflationary | regime-dependent, with the registered rule>
predictor:
  name: <short name>
  construction: <exact formula from store series ids (list below), transformations, standardisation, winsorising,
                 and the as-of rule (latest value published on or before the decision date)>
  store_series: [<series ids>]
  frequency: monthly
  stock_or_flow: flow
  composition_robust: <yes/no and why (spec 5.3: employed-only measures need a composition-robust alternative)>
  residualisation_rule: <none, or the rule applied if the spanning gate fires (full-baseline R2 > 0.5)>
decision_dates: {frequency: monthly, rule: <e.g. last business day of each month>, sample_start: <YYYY-MM>,
                 sample_end: <last origin whose target is realized before 2024-01-01>}
stage_a:                  # the macro outcome the Fed reacts to (spec 5.2); every card has one
  target: <exact outcome definition from store series, e.g. change in 3-month annualised core CPI inflation over
           the next h months>
  horizon_months: <1 or 3 primary>
  sign: <positive | negative> # direction of the predictor's coefficient
  core_baseline: [<at most three terms, exact definitions, target-free except the lagged outcome>]
  full_baseline: [<robustness controls, Round 1 style>]
  plausible_oos_r2: <incremental OOS R-squared over the core baseline you expect if the mechanism is real>
  plausible_justification: <from verified published results; anything above 0.05 needs explicit justification>
  consensus_note: "Stage A outcomes are not surprises relative to consensus, since consensus forecasts are paid."
stage_b:                  # optional; rates cards only; run only if Stage A passes
  target: <excess return of Treasury zero(s) from the GSW curve over the matching bill, maturity and horizon>
  horizon_months: <1 or 3>
  sign: <positive | negative>
  core_baseline: [...]
  full_baseline: [...]
  plausible_oos_r2: <...>
  plausible_justification: <...>
  untouched_segment: <the span before 1984-01 that the card supports, a registered subsample whose sign must match>
timing_table:             # spec 5.3; one row per predictor input
  - {series: <id>, typical_release_lag_days: <days after period end>, aggregate: <Employment Situation | CPI | ...>,
     aggregate_release_lag_days: <days>, advantage_explanation: <required if the predictor is published later>}
why_not_priced: <one paragraph with sources on why rates desks would not already use this>
regime: <none, or definition from a registered variable; interactions need >= 10 non-overlapping obs in >= 2 episodes>
subperiods: [<registered sign-stability subperiods, e.g. [1972-01, 1983-12], [1984-01, 2003-12], [2004-01, 2023-12]>]
round2:
  predictor_concept: <snake_case concept>
  target_concept: <snake_case concept>
  horizon_months: <primary horizon>
  sign: <positive | negative>
  reparameterisation_statement: <why this is not a re-parameterisation of a closed test (C1, C2 and variants)>
exploratory_runs: [<at most three, each a single named change>]
evidence:
  - {claim: <...>, citation_url: <...>, type: <published_result | data_documentation | policy_statement>}
```

Store series available (ids, history start; all monthly unless noted; latest-vintage unless noted):
- CES_PRIVATE_PNS_AHE_SA, CES_PRIVATE_PNS_EMP_SA (1964); CES_LH_PNS_AHE_SA, CES_LH_PNS_EMP_SA (leisure and
  hospitality, 1964); CES_RETAIL_PNS_AHE_SA, CES_RETAIL_PNS_EMP_SA (1972); CES_LH_ALL_EMP_SA, CES_RETAIL_ALL_EMP_SA,
  CES_TOTAL_NONFARM_SA (1939). Revised series; no first-print archive.
- CPI_U_NSA_ALL_R2 (1913), CPI_U_NSA_CORE_R2 (1957), CPI_U_NSA_SHELTER_R2 (1953), CPI_U_NSA_RENT_PRIMARY_R2 (1914),
  CPI_U_NSA_FOOD_HOME (1947), CPI_U_NSA_ENERGY (1957); NSA, not revised.
- CPS_UNEMPLOYMENT_RATE_SA_R2 (1948).
- HVS_RENTAL_VACANCY_US (Census, quarterly, 1956).
- GSW zero-coupon curve (Svensson parameters and 1-10 year zero yields, daily from 1961-06; maturities beyond 7
  years from 1971-08); H.15 constant-maturity 1, 3, 5 year (1962), 2 year (1976), 3 month (1981).
- CE income-quintile expenditure shares (annual, 1984); CPS usual weekly earnings deciles (quarterly; first decile
  from 2000, median from 1979).
Cleared but not yet loaded (loaded on demand if a card needs them): Federal Reserve Board charge-off rates
(quarterly, 1985), Treasury Daily Treasury Statement (2005-10), NY Fed ACM term premia (monthly, 1961), EFFR (2000).
Excluded: FRED/ALFRED, Philadelphia Fed real-time data and SPF, Michigan, Atlanta Fed, OECD, BIS, BEA (no allowed
automated route), any paid data (futures settlements, consensus forecasts).
