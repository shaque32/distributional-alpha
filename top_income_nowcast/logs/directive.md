# Can we estimate the top 1% income share before publication?

**From Astra to Claude Code, for Shayan**  
Run one private, development-only study. Start with the historical information someone could actually have used. If the records support the test, implement it and score it in this run. If they do not, return a documented feasibility verdict and the working parts of the pipeline.

**Question.** On December 31 of year t, can public tax receipts improve our estimate of how much including realized capital gains changes the top 1% share of US income for that year? How much earlier would we know it?

**Why this matters.** The eventual goal is a profitable, long-only forecast grounded in inequality. Toda and Walsh report a relationship between top incomes and subsequent excess equity returns. Their working paper points out that the distributional figures arrive late. We are testing that timing problem directly. A successful estimate would still leave open whether it adds anything beyond information already in prices, whether lower expected returns remain positive, and whether any feasible strategy could meet Shayan’s live requirements.

## 0. Continue the lab and close the earlier tests

Read the authorized research records in [distributional-alpha](https://github.com/shaque32/distributional-alpha), including the trial ledger, original sealing rules, closeout/desk_rejected.yaml, wage_gap_earnings/ and [draft PR 11](https://github.com/shaque32/distributional-alpha/pull/11) where available. Read protocols and development summaries only. Check for a prior equivalent test. Document any missing access and continue independent work. Use a new private directory. Do not alter old trials, publish, push, send messages or open a PR.

The wage-gap model worsened operating-income forecasts. In the revenue study, carrying current growth forward scored 5.851 points of mean absolute error against 7.810 for B and 7.843 for C. The proposed interaction had the predicted sign in only 1 of 17 overlapping refits. Those tests stay closed. Reuse date guards, forecast hashing, paired scoring and independent review. This time an added variable must beat simple forecasts as well as the fitted benchmark.

Keep March 29, 2019 onward, every previously protected period and the original final 30% sealed. Enforce those limits before fetching or opening empirical data, including caches, multisheet workbooks and archives. Use publication dates as well as observation dates. Only eligible development material may enter the study. Research descriptions may inform definitions without importing protected observations. No prices, returns, consensus, Kalshi, live orders, payment, new accounts or invented data. Verify rights for retrieval, automation, AI processing and storage. Keep a source and rights log. If uncertain, use another permitted source or record the gap.

## Team and responsibilities

Use your strongest available reasoning model at high effort for the director, economist and referee. Prefer Opus or an available stronger equivalent. Use Sonnet at high effort or equivalent for retrieval and engineering. Record actual model names, substitutions and work products. If workers are unavailable, do separate passes and disclose where independence was lost.

| Role | Responsibility |
|---|---|
| Director | Enforce the seal, check prior trials, resolve objections, freeze one protocol and sign the verdict. |
| Income data researcher | Recover dated, comparable estimates of both top shares and establish first publication. Keep evaluation values isolated. |
| Treasury researcher | Reconstruct original receipts, definitions, footnotes, due dates and historical release dates. |
| Forecast engineer | Build an as-of dataset, expanding forecasts, tests, hashes and a reproducible command. |
| Skeptical economist | Challenge whether the inputs capture realization timing, tax law, business income or broad growth. State what would defeat the interpretation. |
| Independent statistical referee | Audit timing and selection before scoring. Independently reconstruct predictions and paired gains from source rows afterward. |

Start both source researchers and the economist together. The director should challenge any proposed stop. A failed URL, blocked worker or missing spreadsheet is a retrieval problem. Try dated official releases, author archives, archived attachments, other permitted repositories and contemporaneous tables. Log attempts and coverage. Continue unrelated work in parallel. Preserve the definition when changing sources. Stop searching for a better result once the primary test is scored.

## 1. Reconstruct the outcome before fitting anything

Read the [published abstract](https://academic.oup.com/rfs/article-abstract/33/8/3583/5582661) and the [working paper, Table 1 and conclusion](https://mpra.ub.uni-muenchen.de/79009/1/MPRA_paper_79009.pdf). Check differences across versions. Anchor this study to the working paper’s cgdiff(1%) measure. Report any difference from the final paper.

**Y(t) = top 1% pretax income share including realized capital gains minus the corresponding top 1% share excluding them**, in percentage points, in levels. Verify ranking, denominator, tax unit, geography and income definitions on both sides. The two groups may have different members. This difference is neither a wealth share nor the fraction of capital gains received by the rich.

Start with [Saez’s dated 2015 preliminary release](https://eml.berkeley.edu/~saez/saez-UStopincomes-2015.pdf) and trace the accompanying Piketty–Saez tables and earlier releases. Look for exact numerical tables. Trace two years all the way from the dated source to the subtraction and one revision if available. A report mentioning one share does not date a separate spreadsheet. No chart digitization, approximations, substituted percentiles or retrospective backfilling.

For each year, use the earliest verifiable publication containing both comparable figures for that year in the same vintage. Search for earlier public equivalents. If only an archived copy survives, distinguish the date known public from an inferred first release. Do not claim a lead when an earlier release remains unresolved. Exclude unverified first releases from the primary score and list them separately.

Earlier years in a dated historical table may train a model only after that table became public. Mark them as historical training rows, never as separate first releases. For each origin use one value per prior year, the latest comparable pair already public then. Score forecasts against the first verified pair and record later revision differences separately. Never let a revision travel backward.

## 2. Define one early signal

Use the original Monthly Treasury Statement, Table 4, Individual Income Taxes, current-month gross receipts. Reproduce [June 2014](https://fiscal.treasury.gov/system/files/files/reports-statements/mts/mts0614.pdf#page=6) before scaling. Withheld is $89,738 million and Other is $59,516 million. Check the reallocation footnote against the original page. Compare [September 2014](https://www.fiscal.treasury.gov/files/reports-statements/mts/mts0914.pdf#page=6). Treat modern hosting dates separately from verified historic public release dates.

For calendar years with comparable tables, sum June and September gross receipts for each line. These months are chosen in advance to concentrate on current-year estimated tax installments and avoid the usual April prior-year settlement. Confirm historical payment calendars. Record filing extensions, tax changes, revised allocations and unusual deadlines without switching months.

- W(t) = June plus September individual income taxes withheld.
- O(t) = June plus September individual income taxes classified as Other.
- G(t) = 100 × ln[W(t) / W(t−1)].
- X(t) = 100 × ln[O(t) / O(t−1)] − G(t).

Use originally released monthly amounts consistently. Verify units and positive denominators. Missing information stays missing. Check two complete examples, including the actual publication dates of all four monthly statements per example. Use dated Treasury bulletins to reconcile entries if needed. Prove that any substitute preserves the line, date and vintage.

**Prediction.** Conditional on withheld receipts growth and the latest known top-share gap, faster growth of Other receipts relative to withholding predicts a larger gap. Other includes payments unrelated to capital gains. Investigate safe-harbor rules, self-employment, changes in tax rates, prior-year liabilities and the possibility that gains are realized late in the year. Specify how these could break the prediction. Even a positive forecast result would not isolate a causal inequality effect.

## 3. Freeze eligibility before seeing performance

Use one forecast per calendar year at December 31, 11:59 p.m. Eastern. Include all eligible origins with both a forecast and a subsequently published target inside the permitted development window. Start at the earliest reproducible date. Do not stop at the latest website’s default archive depth. No income estimate already released by the origin qualifies as an advance forecast.

First build an internal coverage table covering every candidate year, including source availability, publication dates, historical training depth, eligible evaluation years, excluded years and reasons. Keep evaluation figures hidden from the modeling team. Show how many years are left after the seal and how many independent publication dates remain. If several years first appear together, flag the batch.

Before unmasking, freeze and hash the manifest, study dates, source rules, training protocol, missing-data treatment, transformations, model code, diagnostics and verdict criteria. Register every deviation and any accidental exposure. Treat this as exploratory given earlier work. Never spend the holdout to solve a short history.

## 4. Run one walk-forward comparison

For prior origin s, construct predictors from records public by December 31 of s. Let L(s) be the latest prior-year gap then available. Never fill L(s) from a later vintage. At origin t, train only on earlier eligible feature rows whose outcomes were public by t. Require at least five complete prior rows for both fitted models. Keep earlier rows in the coverage report.

| Forecast | Fixed rule |
|---|---|
| Carry | Predict L(t). |
| Historical median | Predict the median of the same training outcomes used by the fitted models. |
| B | Fit Y on L and G, with an intercept. |
| C | Exactly B plus X. This is the only new predictor. |

Use expanding ridge regression with training-only standardization, population standard deviations, an unpenalized intercept and mean squared error plus 0.1 times the sum of squared standardized slopes. Drop constant columns and flag any unestimable X. No tuning, alternative months, extra features, nonlinear models, sign reversals or subset selection. The five-row minimum and penalty are design choices for a small exploratory study. They confer no assurance of power.

Generate and hash forecasts before joining evaluation values. Enforce information dates inside each refit. Confirm that deleting later records leaves earlier predictions unchanged. A separate scorer should hold evaluation values until the forecasts are frozen. Recompute independently from the dated input rows.

Show one row per year with forecast date, target release date, calendar days gained, training count, four forecasts, actual, errors and sign of X’s coefficient. Weight years equally. Report paired mean absolute error in percentage points for all four on identical years. Primary gain is MAE(B) minus MAE(C). Also report gains versus carry and median, median paired gain, years won, and the smallest gain after leaving each evaluation year or publication batch out of the score. No refitting for these diagnostics. Identify the most influential year. Avoid precise confidence claims from a handful of annual releases.

## 5. Deliver the decision

- **Worth independent replication** only if at least eight distinct scored development years and eight release batches survive, C beats all three alternatives, X is positive in most refits, and dropping any one evaluation year or publication batch preserves all three gains. Eight is a proposed screening minimum for this study. It does not satisfy the financial evidence bar by itself.
- **No support** if adequately measured and C fails to beat the benchmarks or has the wrong direction. Report uncertainty.
- **Inconclusive** for sparse or concentrated evidence. If forecasts are possible, report the frozen paired score even on the smaller sample, with that limitation.
- **Unmeasured** if the necessary records cannot be verified. Return the verified subset, exact missing links, source attempts and the smallest evidence that would resolve the block. Do not replace the target to produce a score.

Title the report **Can We See the Top 1% Income Gap Before Publication?** Lead with years scored, median lead time, gains against each benchmark, verdict and strongest objection. Include two complete timelines, source and rights logs, release chronology, exclusions, forecast rows, code, tests, hashes, agent notes and rerun command. Deliver matching Markdown and PDF reports under 2,000 words plus a reproducible appendix.

Finish with a separate assessment of whether a successful estimate could ever lead to a viable trading experiment. A predictable tax statistic can still reflect past market moves. Specify what a future price-based benchmark would need to control for. Explain where independent live opportunities could come from and how many years 1,000 would require. One annual US decision means 1,000 years. If no credible route exists, say so. Never multiply one national signal by ticker count. Do not test returns in this assignment.

Preserve Shayan’s later rules. Require eight years OR 1,000 independent bets, costs at 1.5× expected levels, net t ≥ 2.00 for one version, 2.33 for two to five, or 2.58 for six to ten. Keep the final 30% sealed for a same-sign t ≥ 1. Then require at least six months AND 1,000 tiny live bets before scaling. Keep the $3,500 cash account long-only, no leverage, with a $250 loss cap per strategy and $500 annually in total.

**Begin now.** Complete the source audit and every feasible preregistered development step. Report what you recovered, what you learned and what remains unknowable. Leave all protected periods and market data untouched.
