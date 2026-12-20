# Stage 0 referee memo: false-positive sources and design rules

Scope: B (conventional) vs C (B + one frozen distributional term D). No returns were examined. No web lookups were made; data-source facts marked [verify] are from memory and must be confirmed against the source's own documentation before use.

Leads: **L1** = buy after selling pressure from household liquid-resource imbalance, exit when it dissipates. **L2** = scheduled distributional release (e.g. NY Fed SCE by income group, monthly) mapped to an ETF/stock that may react late.

Fatal = if the check cannot be run, the result is uninterpretable and the lead stops.

## 1. Threats and neutralizing rules

| # | False-positive source | How it bites here | Check / design rule | Fatal if unchecked? |
|---|---|---|---|---|
| 1 | Look-ahead, vintages, revisions | L1: balance-sheet/liquidity data (e.g. quarterly distributional accounts) is published with long lags and re-benchmarked; today's file is not what was knowable. L2: re-weighting, seasonal or methodology revisions; microdata released later than headline. | Use only as-first-published values with a recorded publication timestamp per observation. If no vintage archive exists, lag by the maximum documented publication delay and show the revision history is nil or immaterial. D is computed only from the release-day table, never from later microdata. | **Fatal** |
| 2 | Release time vs first feasible fill | L2: a release during market hours [verify exact time per release date] cannot be filled at that day's open or at the pre-release price. L1: the "pressure" day's close is not tradable using that close. | Signal timestamp + explicit delay; fill at next open or next close after release, never the same bar. Report the result at fill+1 day too; an edge that vanishes with one extra day is execution fiction for a retail account. | **Fatal** |
| 3 | Shared national shock counted as many events | One monthly release applied to k tickers is one event. Daily rebalancing of a monthly signal adds no independent bets. | Unit of inference = release date (L2) or pressure episode (L1). Collapse to one portfolio return per event, or cluster by date. N in every t-stat is the count of events, stated explicitly. | **Fatal** |
| 4 | Overlapping labels | Holding periods longer than the event spacing, or episodes that overlap, inflate t. L1 exit rule ("after it dissipates") makes holding length endogenous and can peek at the outcome. | Non-overlapping holds, or Newey-West/Hansen-Hodrick with lag >= horizon. Exit rule defined on pre-specified observable data or fixed horizon. Purge + embargo of at least one holding period between development and holdout and between any CV folds. | Fatal for L1 if exit is outcome-dependent |
| 5 | Few independent decisions | A conditional signal (D x shock) fires in a fraction of months; a handful of crisis months (e.g. 2020) can carry everything. | Report number of active events, leave-one-event-out and leave-one-year-out t, and share of P&L from the top 3 events. Reject if sign flips on removing any single year. | Fatal if active events are too few to meet the bar (section 3) |
| 6 | Garden of forking paths | Choice of group cut, gap definition (ratio vs difference, level vs change), series, lookback, target ticker, horizon, shock, threshold. | Freeze one D, one target, one horizon, one threshold in writing before any return is loaded. Every variant looked at, including informal ones, counts toward the 2.33/2.58 tier. Thresholds chosen from D's own history only. | **Fatal** if no pre-registration record |
| 7 | Survey sampling noise in subgroup gaps | A national sample of roughly 1,300 [verify] split into three income groups gives a few hundred per group; a monthly move in a gap is often noise. | See section 2. Rule: D may only take a non-zero value when |change in gap| exceeds 2 standard errors; otherwise D = 0. Report the fraction of months that clear it. | **Fatal** for L2 if SE cannot be estimated |
| 8 | Changing group weights and composition | Rotating panel, fixed nominal income brackets (inflation migrates households upward), post-stratification changes; a "gap" move can be composition, not behavior. | Track group shares over time; recompute gap at fixed shares or fixed real-income percentile cuts where microdata allow; flag months with methodology or panel changes and test with those excluded. | Serious; fatal if shares drift materially and cannot be fixed |
| 9 | Collinearity of D with U | The gap usually co-moves with the aggregate level and with unemployment, inflation, credit spreads, VIX. C then "wins" by re-weighting U. | Orthogonalize: regress D on U and B's regressors using expanding-window (past-only) coefficients; test the residual D-perp. Report corr(D,U), VIF, and B augmented with U-squared and U x shock so D is not proxying for a missing nonlinearity. | **Fatal** |
| 10 | Plain reversal takes the same positions (L1) | If C's entries coincide with a short-term reversal rule, D adds nothing. | B must include the best conventional reversal/liquidity-provision rule (past return, volume, volatility conditioning). Report position overlap between B and C; test only on the disagreement set (dates where C and B differ). If disagreement dates are too few, the lead is untestable. | **Fatal** |
| 11 | C wins by holding more cash | Long-only: any filter that sits out high-volatility periods can raise net t without forecast skill. | Compare C against B scaled to the same average exposure and against a random-timing placebo with C's exact exposure fraction and episode lengths (permutation distribution). Report exposure, and returns per day invested. | **Fatal** |
| 12 | Cost understatement, $3,500 account | Spread, not commission, dominates; fills are at the retail quote; odd lots or fractional-share handling; wide spreads at the open and around releases; cash drag; short-term tax ignored but should be noted. | Cost = 1.5 x (half-spread at the actual trade time + regulatory fees + slippage), using time-of-day spread, per round trip, per event. Restrict to liquid ETFs/large caps. Show break-even cost and result at 2x and 3x. Turnover must be identical in accounting for B and C. | Fatal if break-even cost < 1.5x expected |
| 13 | Unknown prior trial history | If earlier sessions tried variants on the same data, the true trial count is unknown and the 2.00 tier is unearned. Published research on these series is also prior selection. | Assume the worst tier (2.58) unless a complete trial log exists. Additionally report a deflated/Bonferroni-adjusted t under an assumed 10 and 20 trials. Holdout may be opened once; any second look voids it. | Fatal for claiming the 2.00 tier |
| 14 | Holdout contamination | Latest 30% includes well-known macro episodes; designers already know what happened. Sealed post-2024 data must stay sealed. | Design choices justified without reference to holdout-period events; code hashes frozen before holdout run; access logged. | **Fatal** |
| 15 | Placebo failure | Spurious structure in the pipeline. | Shift release dates by +/- k days and shuffle D across months; the effect must disappear. Use a non-distributional series with the same calendar as a placebo. | Strongly recommended |

## 2. Is a change in an income-group gap larger than sampling error?

For groups H and L with sizes n_H, n_L and within-group standard deviations s_H, s_L:

- Mean-based gap: SE(gap) = sqrt(deff x (s_H^2/n_H + s_L^2/n_L)), where deff >= 1 is the design effect from weighting (approximate with 1 + CV^2 of weights).
- Median-based series (common for expectations): SE(median) is about 1.25 x s/sqrt(n) under normality; with skewed or heaped responses use a bootstrap on microdata instead.
- Month-to-month change: Var(change) = 2 x Var(gap) x (1 - rho), where rho is the correlation between adjacent months' estimates induced by panel overlap. A rotating panel raises rho and lowers the SE; estimate rho from microdata, do not assume it.
- Decision rule: z = change / SE(change); treat |z| < 2 as zero. If only published tables are available (no n, no s), the SE cannot be computed and item 7 is fatal. Note that microdata arrive later than the headline, so the SE model must be fitted on past microdata only.

## 3. Power

t of the mean net difference (C minus B) over N independent monthly decisions is approximately IR_annual x sqrt(N/12), where IR is the annualized Sharpe of the C-minus-B return. Required N = 12 x (t/IR)^2.

| Incremental annual IR | N for t = 2.00 | N for t = 2.33 | N for t = 2.58 |
|---|---|---|---|
| 0.3 | 533 months (44 y) | 724 | 888 |
| 0.5 | 192 months (16 y) | 261 | 320 |
| 0.7 | 98 months (8.2 y) | 133 | 163 |
| 1.0 | 48 months (4 y) | 65 | 80 |

Supply: 2013-06 to 2023-12 is 127 monthly observations at most. A 70/30 split gives about 89 development and 38 holdout months, before purging and before removing months where D = 0.

- Development (89): t >= 2.00 needs realized IR >= 0.73; 2.33 needs 0.86; 2.58 needs 0.95.
- Holdout (38): t >= 1 needs realized IR >= 0.56.
- If the true incremental IR is 0.5, expected development t is about 1.36 and the chance of clearing 2.00 is roughly 26%; holdout pass roughly 46%; both together about 12%. At true IR 0.3, development power is about 12%.
- Under the null with one honest trial, passing both by luck is about 0.4% (2.3% x 16%); that protection disappears quickly with untracked trials.
- 127 months is 10.6 years, so the 8-year rule is met in calendar terms, but the 1,000-bet route is unreachable for monthly events. An interacted D that fires in one third of months leaves about 30 development events, requiring an IR per active period that is not plausible.

**Referee's prior:** with this sample, only an incremental IR above roughly 0.7 is detectable, which is large for a single macro-survey term. A pass should be treated with suspicion and a fail as uninformative about small effects. L1 additionally depends on a higher-frequency, point-in-time household liquidity measure existing at all; if only quarterly, lagged data exist, L1 has far fewer than 127 decisions and should be declared untestable rather than tested weakly.
