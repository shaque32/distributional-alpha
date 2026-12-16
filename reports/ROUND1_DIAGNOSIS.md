# Round 1 diagnosis by code (Wave R1)

_Research only. Nothing here is investment advice or a recommendation to trade. No real trades, brokerage connections, purchases or paid data were used._

Source of every number: `round2/R1/diagnosis.json`, written by `python -m src.round2.diagnosis` from the Round 1 run directories listed there, the store (predictors and release dates only) and target-free power simulations. No statistic in this wave uses a Treasury return, so no trial was spent (trial count unchanged). The contamination scan for D9 opens saved Round 1 files that contain return columns only to find which dates hold values (director ruling R1-1, `round2/decisions/R1_rulings.md`: not a trial).

## Verdict on the starting hypotheses D1 to D9

| # | Starting hypothesis (spec v4 §3) | Re-derived by code | Holds? |
|---|---|---|---|
| D1 | The design could not detect a plausible effect | C1: detectable at 80% power = no; power at population R² 0.60 = 0.42. C2: detectable = no; power at 0.60 = 0.09. Round 1's grid is TOTAL population R² of the predictor term; incremental over the baseline that is 0.37 for C1 and 0.06 for C2. Clark-West and OOS clauses only, so an upper bound for the full threshold | yes |
| D2 | Too few independent observations | C1: 80 overlapping origins, 20 non-overlapping, 39 OOS forecasts, non-overlapping regression with 9 dof. C2: 87, 22, 46 | yes |
| D3 | Overloaded baseline | C1: 9 baseline regressors, first training window 37 origins; predictor-on-baseline R² 0.39. C2: 11 regressors; predictor-on-baseline R² 0.90 | yes; note the R² figures in spec §3 are the predictor's spanning by the baseline, not the baseline's fit |
| D4 (C1) | C1's employed-only decile measure moves with the cycle for mechanical reasons, with the wrong sign | corr(W_raw, 12-month unemployment change) = 0.40 (Spearman 0.15; block-bootstrap 95% interval -0.01 to 0.64; after removing C1's macro baseline terms -0.09); by subperiod: 2003-2007: -0.46 (n 20); 2008-2012: 0.12 (n 20); 2013-2019: -0.30 (n 28); 2020-2023: 0.85 (n 16). corr with leisure-and-hospitality employment growth -0.40; n = 84. W_raw > 0 means the first decile grows more slowly than the median; the conjecture predicts a negative correlation | not established either way: the pooled sign is opposite to the conjecture, the subperiod signs alternate, and the partial correlation is near zero. A target-free correlation cannot say what drove C1's coefficient. The spec §5.3 rule still applies to Round 2 cards: an employed-only measure with a large cycle correlation must be replaced by a composition-robust one or justified |
| D4 (C2) | C2's measure is mostly re-weighted headline, core and energy inflation | R² of q_CE on 12-month headline, core and energy CPI inflation alone = 0.66 (n 91) | yes |
| D5 | Regime interactions identified by one episode | C1 regime C=1: 6 origins, 2 non-overlapping, 1 episode. C2 regime K=1: 6 origins, 2 non-overlapping, 1 episode (greedy calendar-window count; spec §3 counted one, from the January non-overlapping regression) | yes |
| D6 | A low-variance, slow target with no measurable premium | unconditional mean (NW SE): C1 0.18 (0.29), C2 0.33 (0.29), recorded in Round 1 metrics | the absent premium holds; 'low-variance' is not shown by a number here |
| D7 | No information-timing advantage | median release lag after period end: CPS first decile 18 days (quarterly), CE quintile tables 279 days (annual), core CPI 15 days, payrolls and unemployment 5 days (monthly) | yes for C1: its decile arrives after the monthly aggregates for every month of the quarter. For C2 the stale CE weights do not matter: all its time variation comes from the CPI release itself, so it has no lag and no advantage (its problem is overlap with the baseline, D3 and D4) |
| D8 | Clark-West over-rejects in this design | C1: size of the nominal test 0.076 at alpha 0.025; critical value raised from 1.96 to 2.76 | yes (handled correctly in Round 1) |
| D9 | Author-known data | earliest Treasury target window that entered any Round 1 estimate or saved output: 1984-01-31; computed in memory only (never estimated or saved) from 1959-01-31 (ruling `round2/decisions/R0_untouched_segment_ruling.md`). The earliest date is conservative: those 1985 values were computed by the final C1 replication and dropped before estimation | yes, and wider than spec §3 assumed |

## Power by design lever (target-free, Round 2 threshold with simplifications, Holm family of five)

Simplifications: equal LOCO blocks instead of dated cycles; full-baseline clause off; Gaussian homoskedastic shocks; three core terms and family of five (Round 2 settings, also in the Round 1 like row). 'Not reached' means the simulated power stays below the target up to the largest incremental R² the design can produce.

| Design | Origins | Scored | Horizon | MDE (incremental population R²) | Same effect in one-month terms | Median OOS R² at MDE | Power where the scan stopped | Binding clause there |
|---|---|---|---|---|---|---|---|---|
| Round 1 like: quarterly 2001-2023, 12-month horizon | 88 | 48 | 4 | not reached | not reached | not reached | 0.10 at 0.405 | wf_cw |
| monthly 2001-2023, 12-month horizon | 264 | 144 | 12 | not reached | not reached | not reached | 0.26 at 0.365 | coef_t3 |
| monthly 2001-2023, 3-month horizon | 273 | 153 | 3 | 0.258 | 0.144 | 0.270 | 0.90 at 0.300 | wf_cw |
| monthly 2001-2023, 1-month horizon | 275 | 155 | 1 | 0.109 | 0.109 | 0.101 | 0.93 at 0.150 | loco |
| monthly 1972-2023, 3-month horizon | 621 | 501 | 3 | 0.092 | 0.042 | 0.082 | 0.86 at 0.100 | coef_t3 |
| monthly 1972-2023, 1-month horizon | 623 | 503 | 1 | 0.035 | 0.035 | 0.028 | 0.89 at 0.040 | loco |

## What the diagnosis means for Round 2 (director)

- The Round 1 design was not informative: under the full threshold it cannot reach 80% power at any effect on the grid. Its fails say nothing about whether the mechanism exists.
- History length is the lever that matters. With monthly origins over the long history the minimum detectable effect falls by a large factor; one-month and three-month horizons need about the same effect once both are expressed in one-month terms. Samples that start with the Round 1 window stay untestable at any plausible effect, whatever the horizon. Even the best design needs a one-month OOS R² that is high relative to the spec §5.1 justification line, so most Round 2 cards should be expected to fail the power gate.
- The C1 composition story (D4) is neither confirmed nor refuted by target-free evidence. Round 2 wage cards use fixed-industry CES earnings rather than employed-only deciles anyway, which removes the question.
- Both Round 1 predictors were published after the aggregates the market reacts to (D7). Round 2 cards must either use inputs released no later than those aggregates or explain the information advantage.
- The author-known window starts at 1984-01-31, well before the Round 1 test window (D9). Untouched segments for Round 2 rates cards end before it and must carry the ruling's wording.
- Nothing in this wave re-tests C1 or C2: no statistic used a target, no coefficient was estimated, and both remain closed (round2/closed_hypotheses.yaml).
