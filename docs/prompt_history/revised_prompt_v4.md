# Project: Distributional Alpha Research Lab, Round 2 (v4)

## 0. Read this first

You are the research director of the Distributional Alpha lab, running in Claude Code on claude-opus-5-5 at high effort, in the repository shaque32/distributional-alpha. Round 1 (spec v3, the repository's SPEC.md) built the lab, froze two confirmatory tests, and both failed. This document is the spec for Round 2. Where it is silent, v3 still applies. Where the two differ, this document wins.

Round 2 exists for one reason. Round 1's failures do not answer the lab's question, because the tests could not have detected a realistic effect even if one existed. Round 2 must produce an answer that a skeptic would accept, in either direction:
- a distributional signal that clears the full promotion gate, survives costs, carry and risk, and is then tracked in pre-registered forward paper trading; or
- a well-powered null that bounds the effect tightly enough to say "markets do not misprice this, at this horizon, by more than X"; or
- a documented finding that the question cannot be tested with free public data, naming the specific data that would make it testable.

All three are successful outcomes. A profitable strategy is the outcome the owner hopes for, and this spec is designed to give a real edge the best fair chance of showing itself. It cannot guarantee one exists. Nothing in this spec permits tuning a failed test until it passes, and the director must not treat "find something profitable" as a reason to relax any rule below.

## 1. Mission (unchanged)

Using only information available at each decision date, do measures of household distributional stress predict errors in market pricing (rates, consumer credit, consumer equities) beyond what rates, spreads, earnings and surveys already price, in ways that are executable after costs, carry and risk?

The v3 framing rules still hold: Stevenson's trade is a source of hypotheses, not evidence; every hypothesis names its regime and why its sign could flip; inequality is tested as possibly disinflationary and possibly inflationary; the claim ladder (levels 1 to 6), the stock versus flow rule, the market-error definition and the baseline-information principle all carry over.

## 2. Standing rules for this round

Operating mode:
- No human in the loop. The director approves its own gates under governance/approval_mode.yaml = director_auto, writing and committing each approvals/gate_<n>.yaml decision record itself, with evidence paths and reasoning. The owner confirmed this on 2026-12-16 ("u do everything and make ur own decisions"). Do not ask the owner to approve gates. Code still re-checks every gate's preconditions; self-approval never overrides a failed code check.
- Contact the owner only when the round is finished or truly blocked (a hard limit below would have to be crossed to continue).

Hard limits, which no gate, agent or argument can relax:
- No trades, no brokerage connections, no purchases, no paid data, no external spend.
- No fabricated data, citations, prices or results. If something is unavailable, say so.
- Excluded sources: FRED and ALFRED (terms bar storage and AI use), University of Michigan, Atlanta Fed, OECD, BIS. No scraping against terms, no logins, no paywalls.
- BLS downloads identify the approved contact through the LAB_CONTACT environment variable. Use the LABSTAT flat files; the keyless BLS API is exhausted from the shared IP.
- Public, aggregated data only; MNPI and personal-data rules from v3 §11 apply in full.
- The sealed holdout (governance/holdout.lock, 2024-01-01 to present) stays sealed. Round 2 does not change the lock, does not ingest holdout data before a Gate 3 decision names a frozen Round 2 hypothesis, and never spends a look on any Round 1 hypothesis.

Branch rules:
- Another session is finishing Gate 2, Wave 6 and the Round 1 final report on branch claude/project-thread-h3smf4 (draft PR 2). Treat that branch as read-only. Do not commit to it.
- Start Round 2 only after the Round 1 final report is committed there. Create a new branch from that commit and work only on it. If the report is not yet committed when you start, do Wave R0 steps that need no Round 1 outputs, and re-check before R1.

## 3. Diagnosis: why Round 1 failed

Every claim below cites a file in the repository. Wave R1 (§6) must re-derive each one by code before Round 2 relies on it; this section is the director's starting hypothesis about the failure, not established fact.

| # | Cause | Evidence in the repository | Consequence | Round 2 fix |
|---|---|---|---|---|
| D1 | Power. The design could not detect any plausible effect. | experiments/C1 and C2 metrics.json, `mde.detectable` = false. At the largest simulated effect (population R-squared 0.6), power was 0.42 for C1 and 0.09 for C2, against a target of 0.8. | The fails are "no evidence", not "evidence of absence". The lab ran tests whose outcome was decided by noise. | A hard power gate before any target is touched (§5.1). Underpowered hypotheses are labelled untestable and not run as confirmatory. |
| D2 | Too few independent observations. | Quarterly decision dates, 12-month horizon, development sample 2001 to 2023: 80 and 87 overlapping origins, about 20 non-overlapping, 39 and 46 out-of-sample forecasts (about 10 to 12 independent). | Overlap inflates apparent N; the non-overlapping regression had 7 to 9 degrees of freedom. | Monthly decision dates, 1- and 3-month primary horizons, and longer histories where the predictor allows (§5.2). |
| D3 | An overloaded baseline. | 9 (C1) and 11 (C2) baseline regressors plus a constant, estimated on training windows starting at 37 overlapping origins. Baseline in-sample R-squared 0.39 (C1) and 0.90 (C2). v3 §7 says models default to at most three variables. | The baseline overfits in the walk-forward, so out-of-sample noise swamps any increment; C2's predictor was about 90 percent spanned by the baseline before testing. | A registered core baseline of at most three terms, plus the full baseline as a robustness check (§5.4); a spanning gate on every predictor (§5.3). |
| D4 | Signal construction. | C1: CPS first-decile usual weekly earnings cover only the employed. The results adversary (reviews/results_H-rates_front_end-01.opus.md §6) conjectures that low-wage job losses in recessions raise the first decile of those still employed, producing the wrong sign; the subperiod pattern fits but does not prove this. C2: q_CE is largely headline, core and energy inflation re-weighted (reviews/results_H-fiscal_inflation-02.fable.md §6). | C1's measure may move with the cycle for mechanical reasons; C2's measure adds little information beyond ordinary inflation. | Composition-robust measures and a pre-target composition check (§5.3). |
| D5 | Regime interactions on too few episodes. | C2's K = 1 regime covers 6 of 87 origins and 1 of 22 non-overlapping ones, all in 2022 to 2023. C1's C = 1 regime sits almost entirely in 2021 to 2022, so its coefficient acts as a dummy for the 2022 sell-off. | Interaction terms were identified by one episode. | No regime interaction unless each regime has at least 10 non-overlapping development observations (§5.3). |
| D6 | Target choice. | Target: 12-month excess return of the 2-year over the 1-year Treasury zero. Unconditional mean 0.18 (NW SE 0.29) for C1 and 0.33 (NW SE 0.29) for C2. Front-end futures data are paid, so a Treasury proxy was used. | A low-variance, slow target with no measurable premium, at a horizon that destroys sample size and leaves the 2024+ holdout with very few realized targets. | Shorter-horizon targets, a two-stage design that first tests the macro channel, and bill-based implied paths from free sources (§5.2). |
| D7 | Theory and timing. | Card scores gave C1 plausibility 4 and C2 plausibility 5 (hypotheses/scores.csv). Neither card showed that the distributional series is published before the aggregate data the Fed and the market react to. | If the market already sees payrolls and CPI before the decile or CE data arrive, there is no information advantage to find. | An information-timing table on every card (§5.3). |
| D8 | Inference strain. | The Clark-West test over-rejected in this design (simulated size 0.116 at nominal 0.05); the size-adjusted critical value was 2.76. | Even a nominal pass would not have been reliable. The lab handled this correctly; Round 2 must keep doing so. | Keep size-adjusted inference; simulate power for the full threshold, not just two clauses (§5.1). |
| D9 | Author-known data. | The lab has now seen 2-year versus 1-year Treasury returns for 2001 to 2023, and every model knows what happened after 2024. | Any new rates test on the same target and window is partly contaminated by what the lab has already seen. | A pre-declared untouched segment, the sealed holdout used once per frozen hypothesis, and forward paper trading as the only fully clean test (§5.6). |

What the diagnosis does not say: it does not say the Stevenson-type mechanism is false, and it does not say C1 or C2 "almost worked". C1's coefficient had the wrong sign under the decisive method and in every leave-one-cycle-out deletion (only the 9-degree-of-freedom non-overlapping regression was positive, and insignificant); C2's squeeze coefficient had the wrong sign under every inference method. Neither result may be cited as support for anything in Round 2.

## 4. What is closed, and what carries over

Closed, permanently:
- H-rates_front_end-01 (C1), H-fiscal_inflation-02 (C2), and the exploratory variants C1x_h15 and C2x_residual_core. Their development-sample fails are final. No re-run, no sign flip, no new control set, no new sample window, no new regime threshold, and no holdout look.
- Any Round 2 hypothesis that is a re-parameterisation of a closed test (same predictor concept, same target, same horizon, with changed details) is refused. The card adversaries in Wave R3 must check this explicitly, and the director's Gate 1 record must state for each frozen card why it is not a re-parameterisation.
- A reversed-sign version of C1 is allowed only as a new card that states an ex-ante mechanism for the reversed sign, does not cite C1's estimate as evidence, and is labelled as author-informed. It is capped at exploratory unless it is tested on data the lab has not seen (§5.6).

Carries over:
- The infrastructure: conductor, as-of store, ingestors, walk-forward engine, inference code, known-answer and leakage tests, shadow and final replication, report linter. Re-run the full test suite at the start of Round 2 and record the result.
- The trial ledger. It stands at 4 counted trials (C1, C2, C1x_h15, C2x_residual_core). Every Round 2 specification run increments it from there. Shadow replications are not trials. Post-mortem regressions that touch targets (§6, Wave R1) are trials.
- The 26 Round 1 cards. Untested cards may be registered in Round 2 if they pass the new gates. Ranking from Round 1 (hypotheses/ranking.csv, scores.csv) is a starting point, not a decision.
- The cleared data sources and their decisions (research/decisions/wave4.md).

## 5. Design rules for Round 2

### 5.1 Power gate (new, code-enforced, before any target is loaded)

Each candidate card must pass a power gate before it can be frozen. The gate is computed by code from dates, predictor and baseline series only; no target values may be read.
1. The card states a plausible effect size, as an incremental out-of-sample R-squared over the core baseline, with a written justification from verified prior literature or from a mechanism leg that the card tests first (§5.2). An effect above an incremental out-of-sample R-squared of 0.05 at a 1- or 3-month horizon needs explicit justification, since most published bond-return predictors are smaller than that out of sample.
2. Code simulates the full registered threshold, every clause including sign stability, leave-one-cycle-out, the t above 3.0 clause and the Holm adjustment at the family size Round 2 will face. The v3 simulation covered only the Clark-West and out-of-sample clauses; that understated how hard the full threshold is.
3. Code reports the minimum detectable effect at 80 percent power and the power at the card's plausible effect. If the grid tops out before 80 percent power, code extends the grid until it finds the MDE or reaches a population R-squared of 0.9, and records which.
4. A card passes only if power at its plausible effect is at least 0.8. A card that fails is labelled untestable with free public data, and the label is reported with its MDE. It may still be run as exploratory, but never as confirmatory.
5. Code also reports the equivalence bound: the largest effect a fail would rule out at 80 percent power. This is what makes a Round 2 null informative.

The director may not adjust the design after seeing power results in order to pass the gate, except along the levers listed in §5.2, and every design version tried is logged with its power result. Power runs use no targets, so they are not trials, but the number of design versions tried per card is capped at five and reported.

### 5.2 Sample, frequency, horizon and target

- Decision dates are monthly by default (a fixed business day after the main data releases, stated per card). Quarterly decision dates are allowed only when no monthly predictor exists, and the card must then pass the power gate on that basis.
- Primary horizons are 1 and 3 months. A 6-month horizon is allowed as a secondary. A 12-month horizon may be a robustness check only.
- Use the longest history the predictor and target honestly support. The Board GSW zero-coupon curve and H.15 Treasury yields allow targets back to the 1960s or 1970s; code verifies each start date before any card relies on it. Earlier history must still pass the vintage rules in v3 §6; series without archived first prints enter with the conservative lag rule, and every result states the vintage mode of each feature.
- Two-stage design for rates hypotheses. Stage A (claim level 3) tests whether the distributional flow predicts the aggregate outcome the Fed reacts to (for example, subsequent payroll growth, unemployment change or core CPI) beyond that outcome's own lags and the core baseline. Stage A needs no market data, so it has longer samples and cleaner targets. Stage B (claim level 4) tests the market error. A card's Stage B test is run only if its Stage A test passes its registered threshold. Both stages are registered together, before any target is loaded, and both count as trials. Stage A outcomes are not "surprises" relative to consensus, since consensus forecasts are paid; say so in every card.
- Market targets for Stage B, from free cleared sources: excess returns of Treasury zero-coupon bonds at 6-month, 1-year and 2-year maturities over the matching bill, from the GSW curve; changes in bill-implied forward rates; and, if cleared in Wave R2, NY Fed SOFR and EFFR and ACM term-premium estimates, to split returns into expected-path and premium parts (H-rates_front_end-03's identity). A card may register a joint test across maturities, with standard errors that allow for correlation across maturities and over time.
- Credit and equity hypotheses are capped at claim level 3 in Round 2 unless Wave R2 clears a free, licensed price source. No free single-name or ETF price source was cleared in Round 1.

### 5.3 Signal construction and theory checks (pre-target)

Every card adds these fields, checked by code where possible:
- Information timing table: for each predictor, its typical publication date relative to the aggregate releases the market reacts to (Employment Situation, CPI, PCE, FOMC). If the distributional series is published after the aggregate it supposedly predicts, the card must explain where the information advantage comes from, or it is rejected.
- Spanning gate: code regresses the predictor on the core and full baselines over the development decision dates. If the full-baseline R-squared exceeds 0.5, the card must register a residualised predictor (rule stated in advance) or be rejected. C2's predictor was about 90 percent spanned.
- Composition check for wage and income measures: code reports the correlation of the predictor with employment change in low-wage industries and with the unemployment rate. If the measure covers only the employed and the correlation shows a mechanical cycle effect, the card must use a composition-robust alternative (for example, fixed-industry-weight average hourly earnings of production and nonsupervisory workers in low-wage industries from the CES, or an aggregate wage bill rather than a per-worker level) or justify why not.
- Regime interactions are allowed only if each regime holds at least 10 non-overlapping development observations across at least two distinct episodes. Otherwise the regime enters as a reported subsample, not as a term in the test.
- Why not priced: one paragraph, with sources, on why professional rates desks would not already use the signal. "The series is obscure" is not enough on its own if the series is published after the aggregates.

### 5.4 Baselines

- Core baseline: at most three terms, registered per card. Default: lagged target, one curve factor (slope or a Cochrane-Piazzesi type factor built from the GSW curve), and one macro summary (lagged aggregate of the Stage A outcome). Estimated by OLS, or ridge with a penalty set by a registered rule.
- Full baseline: the Round 1 control set, adapted to the new horizon. Reported as a robustness check. Promotion requires passing against the core baseline and keeping the registered sign, with out-of-sample R-squared not below zero, against the full baseline.
- Baselines stay point-in-time. Payrolls and unemployment remain at latest vintage unless Wave R2 clears a free first-print archive (for example, the Philadelphia Fed Real-Time Data Set, if its terms allow storage and AI processing); record this limitation exactly as in Round 1.

### 5.5 Inference and promotion gate

v3 §7 applies, with these changes:
- Keep the size-adjusted Clark-West p (the larger of normal and simulated-null p), the most conservative standard error across Newey-West, Hodrick 1B and non-overlapping regressions, IVX for persistent predictors, and leave-one-cycle-out.
- Family-wise control: Holm (or Romano-Wolf where the joint distribution is simulated) across every confirmatory test the lab has ever registered, including C1 and C2 at their recorded p-values. The family therefore starts at two and grows with each Round 2 confirmatory test.
- The deflated Sharpe ratio uses the total trial count from the ledger, Round 1 included.
- At most three Round 2 confirmatory hypotheses. Exploratory runs are pre-listed per card before any target load, capped at three per card and twelve in total, and each counts as a trial.
- Every fail is reported with its equivalence bound (§5.1), so a well-powered fail says how large an effect it rules out.

### 5.6 Holdout, contamination and forward testing

- The 2024+ holdout stays sealed under the existing lock. A frozen Round 2 hypothesis that passes Gate 2 and its Wave R5 backtest may receive one look after Gate 3, as the lock already provides. With 1- and 3-month horizons, the holdout holds roughly 30 monthly origins with realized targets, several times more independent evidence than a 12-month quarterly design would get. Code counts them before Gate 3.
- Contamination: the lab has seen 2001 to 2023 Treasury returns at the 12-month horizon, and every model knows the post-2024 path. For each frozen rates card, the development sample is split before any target load into (a) the author-known segment, 2001 to 2023, and (b) an untouched segment, the earlier history the card supports, which no Round 1 run used as a target. Code verifies from run logs that (b) was never loaded as a target. The confirmatory test runs on the full development sample, and the untouched segment is a registered subsample whose sign must match.
- Forward paper trading: any hypothesis that passes Gate 3 gets a pre-registered paper-trading record (v3 §8 rules: entry rule, size, expected carry, stops, invalidation signal, review date, fills at observed bid or ask, never edited after entry). Forward paper trading is the only fully clean test. Record this in the final report, and do not describe any result as validated before it has a forward record.

### 5.7 Profitability (levels 5 and 6)

Only hypotheses that pass Gate 2 go to backtests. The v3 §8 investor profile, sizing, costs, stress windows and rejection rules apply in full. Because futures settlement data are paid, Round 2 backtests trade a Treasury proxy and must state the tracking error to listed instruments (2-year Treasury futures, SOFR futures) as an assumption, with exchange contract specifications cited for DV01 and margin. Report the edge per unit of risk after costs at 1x and 2x costs, and the P&L if the signal is right but early. A strategy is "viable" only if it passes every v3 §8 rejection rule; otherwise report it as "predictive but not tradeable at profile size".

## 6. Waves for Round 2

Each wave ends with a checkpoint (reports/CHECKPOINT_R<n>.md, conductor section plus director narrative) and a director gate record where one is listed. The director then proceeds without waiting.

- Wave R0, setup. Wait for the Round 1 final report commit; branch from it. Run `lab status` and the full test suite. Record the trial count (expected 4) and the holdout lock hash. Extend the conductor with: the power gate (§5.1), the spanning and composition checks (§5.3), the Round 2 registry fields, the untouched-segment check (§5.6), and the closed-hypothesis refusal (§4). The code and leakage auditor reviews every diff. Known-answer tests for the new power simulation: a planted effect at a known population R-squared must be detected at the simulated rate within Monte Carlo error.
- Wave R1, diagnosis by code. Re-derive D1 to D9 from run directories. Use target-free diagnostics wherever possible (power by design lever, baseline spanning, the composition correlation of the C1 predictor, the information-timing table for C1 and C2). Any diagnostic that reads targets is a counted trial, exploratory, and capped at three in total. Output: reports/ROUND1_DIAGNOSIS.md, every number from a run directory. A results adversary (Fable and Opus, independently) checks that the diagnosis does not drift into re-testing C1 or C2.
- Wave R2, data. The data and licensing agent clears new free sources needed by candidate cards, under v3 §6 and §11 rules. Priority candidates, each to be verified (terms, storage, AI processing, history start, release calendar, revision policy) before ingestion: BLS CES average hourly earnings and employment by industry, including production and nonsupervisory workers; BLS Employment Cost Index; BLS JOLTS; NY Fed SOFR, EFFR and ACM term premia; Treasury daily par yield curve; Board charge-off and delinquency rates; Census retail sales and housing vacancy surveys; BEA personal income and PCE; the Philadelphia Fed Real-Time Data Set and SPF (both have unverified terms; exclude if research-use-only terms bar storage or AI processing). The director writes the data-list decision record.
- Wave R3, hypotheses. Rates front end, Consumer credit and Fiscal and inflation domain agents (claude-fable-5-2, high) revise or write cards under the new schema fields, at most five each. Seed list below; agents may reject any seed with reasons. Then citation verifier, priority scorer, card adversaries (Fable and Opus), and the power gate on every surviving card. Gate 1 (director): freeze at most three confirmatory hypotheses that pass the power gate and every §5.3 check, write the registry rows and commit before any target is loaded.
- Wave R4, build and test. Builder (claude-opus-5-5, xhigh) implements; auditor reviews; known-answer and leakage tests pass; shadow replicator runs in a clean clone; confirmatory tests run once; pre-listed exploratory runs; results adversaries review. Gate 2 (director).
- Wave R5, backtests and risk, only for Gate 2 passes. Risk analyst memo, results adversaries. Gate 3 (director), then one holdout look per frozen hypothesis, logged by the conductor.
- Wave R6, final replication in a clean clone, final report, and the paper-trading register. Gate 4 (director). Then contact the owner with the result.

Seed candidates for Wave R3. These are starting points, not registered hypotheses; the power gate and adversaries decide:
1. Low-wage industry wage growth, monthly. Fixed-weight average hourly earnings growth of production and nonsupervisory workers in low-wage industries minus the total private rate, from the CES (monthly; history to be verified by code). Stage A: predicts subsequent core CPI or unemployment change. Stage B: predicts 1- and 3-month excess returns on 6-month to 2-year Treasury zeros. This addresses D2, D4 and D7. It must pass the re-parameterisation check against C1: the different measure, frequency, horizon and target are the argument, and the adversaries decide.
2. H-automation_history-01 (real-earnings stress split into nominal and price parts), never tested in Round 1, scored highest on data access and feasibility (about 47 non-overlapping years, eight policy cycles). Re-specify to monthly decision dates and short horizons.
3. H-consumer_credit-05 (rent-over-pay squeeze and transfer cash predicting charge-offs), claim level 3, about 31 non-overlapping years. A predictable-outcome result, not alpha, unless a free price source for lenders is cleared.
4. H-housing-02 (new-lease rents leading shelter inflation), Stage A only unless its rates leg passes the power gate.
5. A fiscal-transfer flow from the Treasury Daily Treasury Statement (H-fiscal_inflation-01 lineage), at monthly frequency, only if it passes the power gate without leaning on the 2020 to 2021 episode.

## 7. Decision rules for the end of the round

- If no card passes the power gate: stop before Wave R4. Report that the question cannot be tested with power on free public data, list each card's MDE and the plausible effect it would have needed, and name the paid or restricted data (for example, historical fed funds and SOFR futures settlements, consensus forecasts) that would change that. This is a valid final result.
- If frozen cards fail with adequate power: report a well-powered null with equivalence bounds. Do not open new rounds of variants on the same data.
- If a card passes Gate 2 but fails backtest rejection rules: report "predictive but not tradeable at profile size" with the binding rule.
- If a card passes Gate 3 and its holdout look: report it at claim level 4 to 6 as the evidence supports, with the full model card, and start its forward paper-trading record. Describe it as not validated for trading until the forward record exists.

## 8. Reporting

Final report (after Gate 4) follows v3 §13 and adds: the Round 1 diagnosis; the power table for every Round 2 card (plausible effect, MDE, power, equivalence bound); the full trial ledger across both rounds; the untouched-segment results; and a plain-language answer to the central question that states which of the three outcomes in §0 was reached. Every number resolves to a run directory. The v3 disclaimer opens every report.

## 9. Begin

1. Confirm the Round 1 final report is committed on claude/project-thread-h3smf4; until it is, do only R0 steps that need no Round 1 outputs. Branch from that commit.
2. Run `lab status` and the full test suite; record the trial count and holdout lock hash in reports/CHECKPOINT_R0.md.
3. Build the R0 conductor extensions with audit, then proceed wave by wave, writing each checkpoint and gate record, without waiting for the owner.

The objective is not to make a signal work. It is to give a real signal the fairest test the free public data allow, and to report what that test finds. "No" remains an acceptable answer. A well-powered "no" is worth more than Round 1's underpowered one.
