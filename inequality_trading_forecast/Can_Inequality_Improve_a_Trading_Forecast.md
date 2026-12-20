# Can Inequality Improve a Trading Forecast?

Round of 20 December 2026. Exploratory and unvalidated for trading. No trade, holdout access or new round was started.

## The answer

**No candidate reached a scored test, so inequality has not yet changed a decision Shayan could afford to make.**

The strongest testable idea is this. Use the New York Fed's monthly Survey of Consumer Expectations (SCE) to measure the gap between households earning under $50k and over $100k in their expected probability of missing a minimum debt payment. If that gap widens while the national average holds steady, expect Dollar General (DG) to earn less than usual from the close two trading days before its quarterly earnings release to the close of the release day. A long-only account would then stay in cash instead of holding DG through the announcement. The forecast must beat three things: a conventional model using the same market data and the national average, holding DG on every announcement, and cash.

It is a near miss, for two reasons:

- **The inequality input cannot be rebuilt as first published.** The income-group values live only in the SCE chart workbook. That workbook also holds sealed 2024 to 2026 observations, and no pre-2024 edition of it was found.
- **No documented permission covers a 2013 to 2023 development comparison.**

**How many independent decisions exist:**

| Source | Decisions |
|---|---|
| History, 2013 to 2023 | About 42 DG announcements |
| Development set | 29 |
| Scored in development, after a 12-event training burn-in | 17 |
| Untouched set | 12 |
| Live account | About 4 a year |

At 4 a year, 1,000 live bets would take about 250 years.

**What it would earn if it worked.** The loss caps limit each position to $250. Even a strong 200 bp gross edge on every one of four trades a year then yields $20 gross, or $18.47 after 1.5x costs. The idea could be statistically interesting yet economically trivial at this account size.

**Decision: Park.** The smallest change that unlocks a fair test is an input check on documented pre-2024 SCE material that rebuilds the income gap as first published, with group sizes and standard errors. That check needs no prices or returns. If it shows at least 10 development-period changes in the gap larger than two standard errors, and not collinear with the national average, the design earns one scored run under the frozen specification. Otherwise, Reject.

**What would change my mind:** a pre-2024 vintage of the SCE workbook, or the 2013 to 2019 public microdata with weights, showing that the gap moves independently of the average. Separately, a different instrument whose position size is not capped at $250 by gap risk.

## First-page scorecard

All results below are **unmeasured**. No price, return or earnings result for any period was opened. Nothing hypothetical is printed as historical performance.

| Evidence | Result |
|---|---|
| **What was forecast** | **Instrument:** DG common stock (NYSE).<br>**Target:** log return from the close of trading day A-2 to the close of announcement day A, minus cash.<br>**Predictor release:** the SCE monthly release, scheduled 11:00 ET and usually on the second Monday (dates move). Only the latest release dated strictly before A-2 is used.<br>**Earliest order:** decision at 15:30 ET on A-2, market-on-close entry.<br>**Exit:** market-on-close on A. DG releases results before the open (8-K accepted at 07:06 ET in the traced example). |
| **What inequality added** | **Group comparison:** SCE mean probability of missing a minimum debt payment, income under $50k minus income over $100k. The term enters as the change since DG's previous decision, with the sign restricted to be negative.<br>**Prediction changes, number of changed decisions, extra turnover:** unmeasured, because the income gap has not been rebuilt.<br>**Analytical decision threshold:** dD* = (h - x'γ)/β_D. It cannot be evaluated without fitted coefficients. |
| **Forecast accuracy** | **Frozen error measure:** per-event net return above cash.<br>**A, B and C on the same dates, and the C minus B paired difference with Newey-West(1) uncertainty:** unmeasured. |
| **Economic result** | **A (cash; always-long DG; buy-and-hold SPY), B, C and C minus B in gross and net dollars, net return, benchmark difference and drawdown:** unmeasured.<br>**Break-even:** 15.3 bp gross edge per round trip, which is $0.38 on a $250 position. This assumes a 5 bp half-spread (DG's spread is unverified) and the current fee rates. |
| **Reliability** | **Independent events:** about 42, of which 29 are development, 17 scored and 12 untouched.<br>**Years:** 10.5, which meets the 8-year rule. The 1,000-bet rule is unreachable.<br>**Dominant common shock:** 2020 COVID transfers and the 2022 inflation squeeze.<br>**Versions:** 1, unscored.<br>**Required t:** 2.58. The wider programme's trial history is unknown.<br>**Net t:** unmeasured.<br>**Power** against a plausible effect: about 1% (referee's audit). |
| **Practicality** | **Worst-case exposure:** $250 per trade, a full loss, because a stop cannot guarantee a fill through an earnings gap.<br>**Years to live validation:** about 250 for 1,000 bets.<br>**Remaining access issues:** the income-gap vintage and permission for development prices.<br>**Seal:** intact. |

## 1. Predictability

Model B and Model C were specified and frozen. Their specification hash is 61ff8205…3f0c, logged in logs/SPEC_HASH.txt. Both were then implemented, and neither was fitted.

**Model B** is a ridge regression on an expanding window. It uses five inputs:

- the change in the national SCE debt-stress average (U);
- the change in the gasoline price;
- Walmart's earnings-day reaction relative to SPY;
- DG's 20-day return relative to SPY;
- the change in University of Michigan consumer sentiment.

Its intercept carries the earnings-announcement premium, which is the strongest conventional explanation (Frazzini and Lamont; Savor and Wilson).

**Model C** adds one term, the change in the income gap (dD), with its sign restricted to be negative. If the fitted sign is positive, C collapses to B. C never trades the opposite story of trade-down, where stressed middle-income shoppers raise DG's sales.

Predictability is unmeasured, for three reasons:

1. **The gap cannot be rebuilt as first published.** The SCE chart guide defines the three income groups. The current workbook, frbny-sce-data.xlsx, holds the debt-delinquency chart. The four pre-2024 press releases checked (July, October and November 2019, and July 2023) report only the national value. The income split therefore sits in a workbook that also contains sealed observations. No dated earlier edition was found:
   - the landing page links only the current file;
   - no archived copy turned up in a web search;
   - the Wayback Machine was blocked to our tools;
   - FRED and ALFRED do not carry the series.
2. **Revisions are unknown.** The SCE survey weights use income, education, region and age targets from the American Community Survey that are updated yearly. No document says whether past values are revised.
3. **The gap may be too noisy.** The over-$100k group is about 20% of roughly 1,200 respondents. The referee's rough estimate is a standard error near 1.5 pp for the gap, against about 0.6 pp for the national value. That estimate rests on an assumed within-group spread and unverified group sizes.

## 2. Profitability

Unmeasured. Three results come from code (out/run_output.txt):

- **Break-even.** The hurdle of 1.5 × (two 5 bp half-spreads + SEC Section 31 fee + FINRA TAF) is 15.3 bp. That is $0.38 on $250 and $5.37 on $3,500.
- **Sizing.** DG can gap on earnings, so the maximum possible loss is the whole position. Position size is the smallest of available cash, the remaining $250 strategy budget and the remaining $500 annual budget. The first position is therefore $250, and one full loss ends the strategy.
- **Dollar ceiling.** At 4 events a year and a $250 position, gross edges of 25, 50, 100 and 200 bp yield $2.50, $5, $10 and $20 a year. After costs that is $0.97 to $18.47. At $3,500, which the caps do not permit, the range would be $13.53 to $258.53 after costs.

**Unverified inputs:**

- DG's fractional-share eligibility at Fidelity;
- DG's quoted spread;
- Section 31 and TAF rates before 2024.

## 3. Attribution

Unmeasured. The code splits C minus B net dollars into five parts:

- trades added;
- trades avoided;
- sizing changes;
- cost differences;
- interest on idle cash.

The split reconciles exactly to the ledger, and a test enforces that. A random-timing placebo with C's exposure fraction checks whether C only held more cash.

The rival's analysis shows when B and C must take the same positions:

- the sign restriction binds, so β_D = 0;
- no new SCE release arrived between two decisions;
- the announcement premium keeps both models long on every event.

The effective sample is therefore the number of events where they disagree, not 42. The frozen failure rule requires at least 10 disagreements among the 17 scored development decisions.

## How the candidate was chosen

Three specialists worked independently first, without seeing outcomes:

- the market specialist listed what a $3,500 account can trade repeatedly;
- the household economist listed where unequal resources change decisions;
- the referee listed what creates false positives.

The ranking was recorded before any outcome was viewed (logs/DIRECTOR_LOG.md and CANDIDATE_COMPARISON.md).

**Lead 1, forced selling by poorer households, failed its premise.** Hoopes et al. (Economic Journal, 2022) found that the extra selling in 2008-9 came from the top 1% and top 0.1% of income, retirees and large dividend earners. Their data are taxable gross sales, not net flows. The strongest surviving version was the near miss: year-end tax-loss selling in municipal closed-end funds (Starks, Yong and Zheng, Journal of Finance 2006), scaled by top-share concentration. It ranked second because it gives about one independent event a year, its inequality input is a slow quarterly trend, and the calendar does the work.

**Lead 2 survived as the candidate.** The SCE income split is not in the headline, which leaves room for a late reaction. DG's 10-K names "low and fixed income households" as core customers, which is a disclosed exposure. Earnings dates are set independently of SCE releases. Dollar Tree was dropped because its own 10-K says the Dollar Tree banner "serves a broad range of income customers".

**Closest failed ideas:** store footprints, consumer lenders and the low-wage models. What changed:

- **Source:** a national survey split by income, not store geography or lender books.
- **Mechanism:** an earnings surprise for a disclosed customer base.
- **Execution:** one scheduled event per quarter.

**Novelty is provisional.** The complete rejection list was not available in the supplied material.

## The dated decision

The traced decision is DG's third quarter of fiscal 2019. Timestamps are taken from public filings and releases. Predictor values and prices were left blank, as required.

| Field | Value |
|---|---|
| Predictor release used | SCE October survey, released Tue 5 Nov 2019. Scheduled 11:00 ET; the page carries no time stamp. Moved up from 12 Nov. National value 11.6%. |
| Previous release | 15 Oct 2019 (September survey, 12.6%) |
| Income gap D | Blank: not in the press text |
| Announcement | Thu 5 Dec 2019. 8-K accepted 07:06, before the open. NYSE regular session. |
| Earnings-date notice | Unverified for this quarter. The analogous notice in Feb 2020 came 21 days ahead. |
| Earliest order and decision | Tue 3 Dec 2019, 15:30 ET, market-on-close |
| Exit | Thu 5 Dec 2019, market-on-close |
| Prices | Blank |

**Rejected observation.** The November survey, released 9 Dec 2019, became public after the exit. The code rejects it.

**Caveat.** The spec measures dU from DG's previous decision in August 2019, which is not encoded. The -1.0 shown in the output is a release-to-release change, not the specified dU.

## Referee's strongest unresolved objection

The experiment cannot be informative.

**Power.** Plausible effects for a single survey term are an annualised information ratio around 0.3. Against that, the chance of passing both the development threshold (t ≥ 2.58) and the untouched check is about 1%. A failure would therefore say almost nothing about whether the gap matters. A pass would more likely reflect hidden exposure, such as C simply holding more cash, or hindsight in choosing DG.

**Hindsight in choosing DG.** DG's reputation for strain among low-income customers was built largely on its own disappointing results late in the sample. The choice was made from 10-K text, not returns. Even so, the referee judges it holdout-informed. This point rests on the referee's general knowledge, not on a file.

**Gaps the referee found in the frozen spec:**

- whether the 70/30 split applies to eligible or scored events;
- which fit's unrestricted β_D triggers failure condition (d);
- how the ridge penalty is scaled;
- the referee's stage 0 two-standard-error gate on D was dropped.

These go to version 2 only if a scored run is ever authorised. Changing them now would count as a second trial.

## What succeeded, and what remains unproven

**Succeeded:**

- an independent stage 0 across three roles;
- a documented candidate ranking;
- a frozen, hashed specification;
- a runnable implementation of B, C, the cash ledger, loss caps, settlement, attribution and the placebo;
- 30 passing tests covering timestamp order, duplicate events, stale data, leakage, cost arithmetic, cash constraints, settlement, attribution reconciliation, the sign restriction and the real timeline;
- a scoring guard that refuses to run (exit code 2) without permission and inputs.

**Unproven:**

- whether the income gap moves beyond sampling noise;
- whether it was ever revised;
- any predictability;
- any dollars.

The trading question remains open.

---

## Appendix A. Team, models and limits

| Role | Requested | Used |
|---|---|---|
| Director | Opus, high | Opus 5.5 (this session) |
| Market specialist | Opus, high | Opus subagent |
| Household economist | Fable, high | Fable subagent |
| Data investigator | Sonnet, high | Sonnet subagent |
| Rival researcher | Opus, high | Opus subagent |
| Quant developer | Sonnet, high | Sonnet subagent |
| Statistical referee | Fable, high | Fable subagent (stage 0 and one challenge round) |

**Limits observed:**

- At most three workers ran at once.
- There was no recursive delegation and one challenge round.
- Effort levels were the platform default and could not be set per agent.
- About 70 source lookups were used against a target of about 50: market specialist 12, economist 11, data investigator 34, rival 10, director 3. The overrun went mainly to the decisive missing field.
- Agreement between agents was not counted as evidence.

**Workspace.** The owner chose to commit this round to the repository as shaque32, which departs from the directive's no-commit boundary. The work sits in a new folder. No existing repository file was read, and no PR, conductor or trial slot was used.

## Appendix B. Files

- `spec/FROZEN_SPEC.md` and `logs/SPEC_HASH.txt`
- `CANDIDATE_COMPARISON.md`
- `logs/DIRECTOR_LOG.md`
- `logs/SOURCE_AND_RIGHTS_LOG.md`
- `stage0/` (three independent memos)
- `stage1/` (data investigator, rival, referee challenge)
- `code/` (asof, models, ledger, scorecard, analytic, guard, run, timeline_check)
- `tests/`
- `out/run_output.txt` and `out/pytest_output.txt`

**Reproduce:** `python -m pytest tests` and `python code/run.py`. `python code/run.py --score` refuses with exit code 2.
