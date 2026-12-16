<!-- review: results_adversary v1 | hypothesis: H-fiscal_inflation-02 | model: fable | date: 2026-12-16 -->
# Results adversary review: H-fiscal_inflation-02 (C2)

**Verdict: do not proceed.** Report the development-sample result as final and spend no holdout look on it.

The registered test fails every clause of its own threshold, and the one alternative reading on file (the shadow's
1994 start) also fails. The failure verdict is trustworthy. The reported direction and size of the effect are not:
the sign of the coefficient depends on the sample start, the policy cycle and the subperiod, and the design had
almost no power. The honest summary is "no evidence of incremental predictive content; the design could not have
detected one", not "the effect is negative" and not "the effect is absent".

## What I read

- `hypotheses/registry.csv`, row H-fiscal_inflation-02
- `hypotheses/frozen/H-fiscal_inflation-02.yaml` and `H-fiscal_inflation-02.mapping.yaml`
- `experiments/C2/runs/20261216T034055Z/metrics.json` (all of it)
- `replication/shadow_H-fiscal_inflation-02/delta.json`
- `templates/results_adversary.md` (the brief template)

No code, no notes. Every number below is quoted from metrics.json or delta.json unless it is marked "my
arithmetic" or "my inference". I could not check anything that needs the code.

## The questions in the brief

### 1. Is the effect beyond the pre-registered baseline? No.

- Walk-forward OOS R-squared of adding {q_CE, q_x_K} to the nested baseline: -0.1917 over 46 test origins.
  MSPE 3.247 unrestricted against 2.725 restricted. Adding the registered terms makes the forecasts worse.
- Clark-West t = -1.08, p = 0.859 (normal), 0.807 (simulated null), 0.859 used.
- The unweighted mechanism (gap_x_K over the C1 baseline plus energy) also fails: OOS R-squared -0.036, Clark-West
  p = 0.845. So the card's fallback reading "price squeeze matters, distribution adds nothing" does not apply
  either. Neither version adds anything.

### 2. Most conservative standard errors: fails, with the wrong sign under every method.

- q_CE (registered > 0): Newey-West -0.795 (one-sided p 0.888), Hodrick 1B -0.610 (0.786), non-overlapping January
  -2.897 on 7 degrees of freedom (0.904), IVX beta -0.066.
- q + q*K (registered <= 0, a point-estimate clause): OLS +0.183 with Newey-West SE 1.07. This clause fails on a
  coin flip; Hodrick (-0.266) and non-overlapping January (-2.912) give the other sign. It is noise, not evidence
  in either direction.
- The only positive q_CE number in the file is the Stambaugh univariate slope with no controls (+0.30, no SE
  reported, not a card clause). With the baseline in, the sign is negative. The sign of q_CE depends on whether the
  inflation controls are present.

### 3. Leave-one-cycle-out: no deletion survives, and the sign is not stable.

- Six real deletions, none with OOS R-squared > 0. Best case is deleting easing_zlb_2007_2015: OOS R-squared
  -0.003, Clark-West p 0.400 used (0.185 normal), on 11 test origins. In that deletion the q_CE coefficient flips
  to +1.256. The pooled negative sign is carried by the ZLB period.
- Subperiod coefficients on regime-0 dates: -0.662, +0.647, +2.758. Two of three are positive while the pooled
  estimate is negative. `subperiod_signs_stable` is false.
- Three of the nine LOCO rows (easing_1990_1993, tightening_1994_1995, mid_1995_2000) drop zero observations and
  repeat the full-sample numbers. They are not checks. The run covers six cycles, not nine, and the subperiod
  labelled 1990_2007 contains data from 2001 only. A report should not count nine deletions.

### 4. Trial-count-deflated Sharpe: not available, and there is nothing to deflate.

`promotion_gate_spec7.deflated_sharpe` is "not computed: no strategy returns before Gate 2". This is trial 2. A
forecast with negative OOS R-squared gives no basis for expecting a positive Sharpe before deflation. `t_above_3`
is false.

### 5. Family-wise control: fails.

Holm family is complete (C1 p = 0.973, C2 p = 1.0); adjusted p = 1.0 for both. Nothing in the registry survives.

Caveat on the 1.0: it comes from the IVX directional convention. The IVX t is -0.34 and the file gives
`p_sign_positive` = 1.0, so the rule appears to assign p = 1 whenever the estimate has the wrong sign (my reading
of the output). That is a conservative convention, not a measured p-value, and should not be quoted as one. It does
not change the outcome: the other three methods give 0.79 to 0.90.

### 6. Hidden duration, carry or recession bet? There is no effect to attribute, but two things stand out.

- The baseline already holds the usual carry and cycle proxies (lag_rx12, slope, cp, payrolls, unemployment). The
  unconditional mean of rx12 is 0.325 with Newey-West SE 0.291, so there is no reliable premium in the sample
  either.
- q_CE is mostly spanned by the baseline. The MDE design records `baseline_r2` = 0.90, and the MDE labels define
  the incremental R-squared as (1 - baseline_r2) times the predictor term's R-squared, which I read as: about 90
  percent of q_CE's variance is explained by the baseline columns (computed there with f1..f5 in place of cp). The
  distributional weighting leaves roughly a tenth of the signal that is not ordinary headline, core and energy
  inflation. Together with the control-dependent sign in point 2 and the ZLB-dependent sign in point 3, the
  estimate behaves like a regime-level inflation-composition variable, not a distributional channel.

### 7. Is the effective N large enough? No, and the lab knew this before loading targets.

- 87 overlapping origins, T/h = 21.75, 22 non-overlapping. The regression has 14 parameters. The non-overlapping
  January fit has n = 21 and 7 degrees of freedom. The 46 OOS forecasts are about 11.5 independent observations
  (my arithmetic, 46/4).
- Regime K = 1 covers 6 of 87 realized origins (my arithmetic, 87 - 81) and 1 of 22 non-overlapping ones. All of
  them sit in the last cycle: deleting tightening_2022_2023 leaves the q_x_K coefficient at exactly 0.0. The second
  sign condition and the interaction rest on one episode.
- `mde.detectable` is false. The simulated power is 0.025 at zero effect and 0.0945 at the top of the grid
  (population R-squared 0.6). No effect size on the grid reaches even 10 percent power against a target of 80
  percent. The MDE simulated a single added predictor and only the Clark-West and OOS clauses, so real power for
  the full threshold is lower still.

Consequence: this failure is close to uninformative about whether the mechanism exists. A pass would have been
equally suspect.

### 8. Would a skeptic accept it?

A skeptic would accept "the registered test failed". A skeptic would reject any claim of an effect in either
direction, and would also reject "the hypothesis is refuted".

## Is the reported failure trustworthy?

The verdict (fail) is. The headline numbers behind it are less solid than they look. False-fail channels I checked:

**Sample reading.** The card says only "Development sample as C1". The original run starts 2001-04-30 (91 dates,
first OOS origin 2011-07-29, 46 forecasts); the shadow applies the same rule from 1994-01-31 (116 dates, first OOS
origin 2004-04-30, 75 forecasts). This reading is not among the declared interpretations in metrics.json, although
it is the single choice that flips the headline:

| | original (2001 start) | shadow (1994 start) |
|---|---|---|
| OOS R-squared | -0.1917 | +0.0148 |
| Clark-West p | 0.859 | 0.120 |
| coefficient on q_CE | -0.795 | +0.733 |
| coefficient on q_x_K | +0.978 | +2.072 |

The shadow still fails the card: Clark-West p 0.120 is above 0.05 (and above the 0.025 that Holm's first step
needs with a family of two), and q + q*K is +2.80 (my arithmetic from the two shadow coefficients), which violates
the second sign condition by far more than the original does. delta.json does not say whether the shadow's 0.120 is
size-adjusted; the original design's Clark-West test over-rejects (simulated size 0.1345 at nominal 0.05), so the
adjusted figure would be weaker. Under both readings the test fails. The reasons differ, which is why the result
should not be described as "wrong sign".

**Engine.** On the 87 common dates the target (rx12), the predictor (q_CE), K, payrolls, unemployment, CPI, core
and energy match exactly. The curve contract check passes (46,803 values, maximum difference 0.0003 pp against a
tolerance of 0.005). Three baseline columns differ:

- med_wage_g4: 12 dates from 2001-04-30, maximum difference 1.03. Consistent with the documented first-print and
  mixed-basis handling of 2000 to 2003 quarters in the limitations section (my inference).
- lag_rx12: all 87 dates, mean absolute difference 0.16, correlation 0.984. Since rx12 itself matches exactly, the
  two engines must define or time the lag differently.
- slope_2y_3m: all 87 dates, maximum difference 1.13, correlation 0.886. The declared stale-curve baseline lag is a
  candidate cause, but a correlation of 0.886 looks too low for one day of staleness. I cannot confirm this without
  the code.

cp, C, gap_x_K and q_x_K are not in the feature comparison at all. delta.json contains no explanation fields and no
like-for-like headline (shadow engine on the 2001 sample, or the reverse). So the 0.21 gap in OOS R-squared and the
sign flip cannot be split between the sample start and the baseline differences. **The shadow deltas are partly
explained, not fully.** The original numbers are not yet independently replicated. Exact agreement on q_CE and
several other series may also mean the two share a data store, in which case that agreement is not independent
confirmation; I cannot tell from the file.

**Regime handling in the walk-forward.** Because every K = 1 origin is at the end of the sample, at most the final
two of the 46 test forecasts were made with any K = 1 observation in training (my inference from the dates and
counts). For the earlier K = 1 test origins the model applies the regime-0 coefficient, which the hypothesis itself
says is wrong there. That could manufacture a failure. The LOCO row that deletes tightening_2022_2023 removes every
K = 1 date and closes this channel: OOS R-squared -0.417 on 39 forecasts, Clark-West p 0.732, coefficient -0.907.
The regime-0 test fails on its own.

**Data vintages.** Payrolls and unemployment enter at the latest revision; the file says the direction of the
resulting bias is "assumed, not shown". The stale curve baseline works the other way. Neither is quantified. A
19 percent MSPE deterioration (my arithmetic from the two MSPEs) and a wrong-signed coefficient under four methods
are unlikely to be reversed by revision noise in two controls, but that is a judgment, not a result.

**Small inconsistencies, none decisive.** `clark_west.hac_pairs` says "by time position" while
`settings.cw_hac_pairs` says "by distance in origin periods" (identical in the full sample, possibly not in LOCO
rows with a gap). `mde.design.embargo` is 0 against `design.embargo_days` 7. `mde.design.n_baseline` is 11 against
15 listed `baseline_r2_columns`.

Bottom line: no reading on file comes near a pass. To become a false fail, the result would need Clark-West
p < 0.05 after size adjustment, both signs, every cycle deletion and Holm at once. Nothing here suggests that.

## Wave 5 and the Gate 3 holdout

Do not proceed.

1. The card decides, and it fails six of six clauses. Both spec 7 promotion flags that could be computed are
   negative.
2. Backtesting needs a sign. The data offer two, depending on the sample start. Choosing one now is a decision made
   after seeing target data, which the run's own interpretations note calls a new trial. A backtest built on that
   choice is selection.
3. The holdout cannot help. It starts 2024-01-01. With a 12-month horizon and quarterly origins, at most eight
   origins have realized targets as of today, about two non-overlapping observations (my arithmetic). That can
   neither confirm nor rescue a design with under 10 percent power on 22.
4. Spending a sealed look on a development failure turns the holdout into a second development sample, for C2 and
   for whatever shares it later.

## What the final report should say

- The registered run (2001 start) is the run of record: failed, trial 2, counted.
- The shadow's 1994 reading exists, was not registered or declared, and also fails. Give both sets of numbers.
  Adopting it would be a new, exploratory trial.
- The sign of the q_CE coefficient is unstable across samples, cycles, subperiods and control sets. Do not report a
  direction.
- The pre-target MDE found no detectable effect size. State that the failure is weak evidence about the mechanism.
- The interaction and the second sign condition rest on one episode.
- Six cycles were tested, not nine.
- The shadow reconciliation is incomplete (lag_rx12, slope_2y_3m, four uncompared columns, no like-for-like
  headline). A like-for-like comparison on the 87 common dates would close it. It needs no holdout data and would
  not change this verdict.
