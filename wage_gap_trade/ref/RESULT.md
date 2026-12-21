# Statistical referee: objections before any result

Model: Fable 5.2 (`claude-fable-5-2`), as the directive assigns. Effort: the directive asks for high; the setting is not visible inside the session, so I cannot confirm it. One session, 2026-12-21.

Inputs: `wage/grid.csv` and `events/out/nyse_sessions_2003_2023.csv`. No price, return or volume observation was read. Every return SD, return correlation and forecast R² below is an assumption.

## 1. Independence

Recommended history (c) has 2,520 sessions (2012-03-27 to 2022-03-30). Development is the 1,762 sessions before 2019-03-29: 6.99 years, 88 non-overlapping 20-session blocks. The holdout is 758 sessions (30.1%). A final-30% cut of the prior strict or lenient history would start 2021-05-06 or 2021-09-01, both later than this boundary.

| G observations in development | Count |
|---|---|
| Industry-vintage cells with G | 1,928 of 2,616 (73.7%); 292 industries, 7 release dates |
| (a) Common year effect alone: cross-sector same-vintage correlation 0.017, Kish design effect | 339 |
| (b) Serial dependence alone: same-industry lag-1 correlation 0.52, lag-3 -0.24 | 1,214 |
| (b) Cells sharing no D input (4+ vintages apart) / no survey panel (6+ apart) | 581 / 520 |
| (a)+(b)+(c): same-sector correlation 0.10 (2-digit), 0.16 (3-digit) | 627 to 758 |
| Clusters | 7 release dates (2 share no D input), 20 sectors, 88 subsectors |

The 1,214 and 627 to 758 rows are participation counts, (trace R)² / trace(R²), of the correlation matrix R built from the measured correlations. Panel weights predict a lag-1 correlation of 0.46 for pure noise (reproduced) and 0.57 for a random-walk signal.

**Effective N: about 600 independent G observations in development (range 520 to 760)**, before intersecting with issuers (no event calendar yet). Clustered on the 7 release dates, t = 2.00 on 6 degrees of freedom has one-sided p = 0.046, and matching the normal p of 2.00 needs t = 2.52.

**The 1,000-bets route.** Development capacity is 16 × 88 = 1,408 positions. Overlapping positions are not independent: at pairwise return correlation ρ, 16 concurrent positions are worth 16 / (1 + 15ρ) bets. At ρ = 0.2 (assumed) that is 4.0 per block, or 352 in development. Reaching 1,000 needs ρ ≤ 0.027 and utilisation of at least 71%; the events worker's synthetic bunching demo gave 52% (733). Positions in one industry-vintage reuse one G value, so for the wage question they repeat a single observation.

Neither route is demonstrated in development: 6.99 years is under eight, and 1,000 independent bets need near-zero correlation between stocks.

## 2. Signal to noise in G

Confirmed from the files: residual SD of D 0.0287; SD of G after vintage means 0.0280 (development 0.0254; 0.0223 within industry). The median published RSE of the mean wage is 1.0%, so the proxy noise SD is 0.0141 for D and 0.0144 for G.

| Estimate | Reliability of G (signal share of variance) |
|---|---|
| Median-RSE proxy | 0.74 all; 0.68 development; 0.63 within industry |
| Variogram of D, lags 1 to 8 (random-walk signal plus panel noise) | 0.61 to 0.76 (noise SD of D 0.010 to 0.017) |
| Each cell's own RSE | 0.13 all; about zero in development; 0.57 without the top RSE quartile |
| Percentile error 1.5 times the proxy | 0.27 in development; all noise at 1.76 times |

The within-industry figure matters because forecast B already carries industry slopes on S, which absorb each industry's average G. The top RSE quartile (1.7% or more) is 25% of development cells but 49% of G's variance; its proxy noise SD (0.042) exceeds its observed SD of G (0.038).

The files do not identify reliability: 0.6 to 0.7 at best, possibly below 0.3. An S × G coefficient shrinks to that fraction of its true value before ridge shrinkage, and the sample needed grows 1.5 to 3.7 times.

## 3. Power of the paired C minus B test

**Prior illustration, reproduced.** 2.00 × 8% / √1,000 = 0.506%. Times $15.625 times 201.6 positions a year (16 × 252 / 20) = $15.94. The inferred assumptions: a one-sample test, 1,000 independent bets, 8% SD per position, $250 fully deployed for 4.96 years, no costs. That edge crosses t = 2 half the time; 80% power needs 0.719%, or $22.64. The assumptions are inferred from the match (prior folder unavailable).

**Free of assumptions.** t equals the annualised mean-to-SD ratio times √years. With 6.91 development years (last 20 sessions purged):

| Threshold | Ratio to cross | Ratio for 80% power |
|---|---|---|
| 2.00 | 0.76 | 1.08 |
| 2.33 | 0.89 | 1.21 |
| 2.00, two years lost to training | 0.90 | 1.28 |

**In dollars.** A changed decision is a position held by exactly one portfolio. With n changed decisions a year, 20-session SD σ, correlation ρ between concurrent changed positions and Y years, the edge per changed decision that crosses t is t·σ·√((1 + ρ·n·20/252) / (n·Y)). Annual dollars are edge × n × $15.625; 80% power needs 1.42 times as much.

| Changed decisions a year | σ assumed | Edge per decision to cross 2.00 | $ a year to cross | $ a year, 80% power |
|---|---|---|---|---|
| 10 | 8% / 20% | 1.92% / 4.81% | 3.01 / 7.52 | 4.27 / 10.68 |
| 50 | 8% / 20% | 0.86% / 2.15% | 6.72 / 16.81 | 9.55 / 23.88 |
| 200 | 8% / 20% | 0.43% / 1.08% | 13.45 / 33.62 | 19.11 / 47.76 |

These rows use ρ = 0. At ρ = 0.3 and 200 decisions the crossing figure is $32 to $81. The 2.33 threshold multiplies everything by 1.165. A simulation of daily paired differences (4,000 runs per case) gives P(t ≥ 2) of 0.49 to 0.50 at the crossing edge, 0.78 to 0.80 at the 80% edge and 0.02 with no edge.

C beating cash, fully invested, needs $21 to $79 a year to cross 2.00 (σ 8% to 20%, ρ 0.1 to 0.3, assumed): 8.5% to 32% a year on $250.

## 4. Trial accounting

| Version | Status |
|---|---|
| Prior specification, hash a07a3b1f | Returns not measured, per the directive. Its trial record is unavailable here, so earlier attempts are unverified. |
| This study | New history (c), continuity judgments and split: a second frozen specification. |
| Forecast-only diagnostic | Counts as outcome access if run. |
| Open choices | Four histories, two S bases, two availability rules, FSDS 2023q4 in or out, three fee schedules: 96 combinations against a cap of ten. |

The thresholds are one-sided normal p of 0.0228, 0.0099 and 0.0049; five and ten versions give family rates of 0.050 and 0.049. **The binding threshold is 2.33 unless the prior ledger is produced and shows no earlier evaluated version. Until then the trial history is unknown and, under the directive, no result can be cleared.**

## 5. Objections

| # | Objection and calculation | Decisive? |
|---|---|---|
| 1 | Development ends 2019-03-28. IBKR fractional trading began 2019-11-25 (rights audit), so zero development sessions can execute a $15.625 slot. | Yes, for attainable profit: report it unmeasured. |
| 2 | Stressed round-trip commission on $15.625 is 19.2% at a $1.00 minimum and 6.7% at $0.35 (2026 fees; historical schedules not retrieved). With an assumed 0.2% spread, a forecast of SD 1.2% (R² 1%, σ 12%, assumed) clears the $0.35 hurdle with probability 2.5e-9. Both portfolios then hold cash and the incremental value is zero by rule. At zero commission, 40% of events clear. | Yes: the fee schedule decides the result and must be frozen from dated sources. |
| 3 | Trial history unknown (section 4). | Yes, for clearance. |
| 4 | C minus B needs an annualised ratio of 0.76 to cross and 1.08 for 80% power, on about 600 effective G observations of reliability at most 0.7. | Strong: a null would be inconclusive, not negative. |
| 5 | Seven release dates, two without shared inputs; neither coverage route is met in development (section 1). | Strong: raises the critical value. |
| 6 | `wage/scripts/calendar_nyse.py` closes 2021-12-31, a session. History (c) is 2,520 sessions, strict 758, lenient 1,953; development is unaffected. | No. |

## 6. Rules to freeze before outcomes

- Statistic: mean daily net C minus B over all development sessions, idle days included; one-sided, sign fixed in advance.
- Standard error: the larger of a block bootstrap with blocks of at least 21 sessions and one clustered on the 7 release dates, using t critical values.
- Threshold 2.33 (section 4), required on both financial claims.
- Report changed decisions first. If zero, record incremental value zero with no t.
- The sign must survive dropping each year, each sector, the top RSE quartile and the largest industry-vintage.

## Reproduce

`sh /home/user/wgt/ref/scripts/run_all.sh` runs `independence.py`, `reliability.py` and `power.py` with `python -I` and writes `out/*.json`, two CSV grids and `out/SHA256SUMS.txt`. Input hashes: `grid.csv` 5b33499c…, `nyse_sessions_2003_2023.csv` 6f31316f….
