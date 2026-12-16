# Risk memo: H-rates_front_end-01 (C1 failed on development sample; no backtest; holdout sealed)

Sources, all code output. R1 = `risk/outputs/C1.json`; R2 = `risk/outputs/C1x_h15.json`;
M1 = `experiments/C1/runs/20261216T033935Z/metrics.json` (confirmatory, trial 1);
M2 = `experiments/C1x_h15/runs/20261216T035133Z/metrics.json` (exploratory H.15 variant, trial 3);
card = `hypotheses/frozen/H-rates_front_end-01.yaml`. `predictions.parquet` was not opened (no tool), so nothing
here is per-origin beyond what R1/R2 list. Loss-differential sign: positive = the term helps. That convention is
not stated in R1/R2; I infer it from agreement with the sign of `walk_forward.oos_r2` in both runs.

## 1. What the tilt loads on (R1 `corr_tilt_with_state`, `n_test` 39)
- Inflation regime: `core_g12` 0.57580795654534, `cpi_g12` 0.5708590141841572, `C` 0.4624777377192586.
- Reversal in lagged excess return (anti-momentum, not carry): `lag_rx12` -0.5085713747130608.
- Slope: `slope_2y_3m` 0.4597511393342704; `f1` 0.37676400837969853; `cp` -0.12665640983168977.
- Labour market / recession state: small. `ur` 0.10943497109246217, `payroll_g12` 0.05167298107112553.
- Direction: `tilt.mean` 0.10461480299614401, `tilt.share_positive` 0.7692307692307693, and
  `corr_tilt_with_realized_target` -0.16734567276126425.

Reading: a mostly one-way long front-end lean that grows with inflation, a steeper curve and poor past excess
returns. All of these are baseline state variables. These are pairwise correlations, not a decomposition.

## 2. Where it lost (R1 `loss_differential_by_cycle`, `concentration`)
| cycle | n | sum |
|---|---|---|
| easing_zlb_2007_2015 | 11 | 0.10425234925393928 |
| tightening_2015_2018 | 14 | -0.4359769879288261 |
| easing_2019_2021 | 11 | -2.0039496372405505 |
| tightening_2022_2023 | 3 | -3.735173527011675 |

- `total_loss_differential` -6.070847802927112; `largest_3_sum` -6.370698692402888 from origins 2022-07-29,
  2022-04-29, 2022-01-31. Three origins exceed the whole loss; the other test origins net to roughly nothing.
  2022-01-31 sits in the easing_2019_2021 window (M1 `loco.rows`, end 2022-02-28), so that cycle's sum is partly 2022.
- 2022 does not hide a gain: with tightening_2022_2023 deleted, M1 `loco.rows[].oos_r2` is -0.04595271940412693.
- Unverified, needs a per-origin code table: M1 `mde.design.active_mask` ends in a run of 0.0 and
  `effective_sample.n_regime0_origins` is 74 against `n_realized_origins` 80. If the 2022 origins are C = 1 dates,
  W(1-C) is zero there and the loss comes from baseline coefficients re-estimated with the term, not from the term.

## 3. Disguised bet: do not read the wrong-signed coefficient as a signal
- M1 `coefficients.terms.W_1mC.methods`: `newey_west.estimate` -0.2360249604415428, `t_registered_direction`
  -1.920156792985454; `hodrick_1b` t -1.6847414001223775; IVX (`persistence.by_term.W_1mC.ivx`, r1q, no controls)
  `t_stat` -2.156855244721329, `p_sign_negative` 0.031016945048579467. M2 `newey_west` t -2.1782871447326446.
- Against it: `nonoverlap_january.estimate` is 0.09490360873006626 (t 0.39051292399097687, `n` 20, `dof` 9).
  M1 `subperiods[].beta` runs 0.14314706307108027, -0.030679262972157832, -0.7381427980066134. `loco.rows[].beta_W_1mC`
  moves from -0.07371231487605737 (easing_2019_2021 deleted) to -0.5714454572823541 (easing_zlb_2007_2015 deleted).
  The negative sign is a late-sample, overlapping-observations result.
- The walk-forward OLS was free to use the negative sign and still lost: M1 `walk_forward.oos_r2`
  -0.05917152798021319, `clark_west.t_stat` -1.2145409486141452.
- Nominal tests over-reject here: M1 `walk_forward.clark_west_size_check.simulated_size` 0.116 at `alpha` 0.05.
  `mde.detectable` is false (top of `mde.grid`: [0.6, 0.419]); the design cannot separate signal from noise either way.
- M2 trap: `walk_forward.oos_r2` 0.0045810057573009155 (`clark_west_size_check.p_conservative` 0.27636181909045476)
  with a wrong-signed coefficient, and R2 `tightening_2022_2023.sum` -6.300079703072131 against
  `total_loss_differential` 0.6945449513398222. Sign of OOS R2 flips with the yield source; exploratory only.
- Net: sections 1 and 2 describe a long-duration, inflation-conditioned, contrarian position that lost in the
  2022 tightening. Flipping the sign is a post hoc new hypothesis (card: any change is a new id), not a finding.

## 4. Before any future version could be traded
1. New frozen id with the sign fixed in advance; holdout untouched; trial counted in the Holm family.
2. A design with `mde.detectable` true. Now: `effective_sample.n_nonoverlapping_regime0` 19; card level 4 asks
   for eight non-overlapping C = 0 origins after the freeze plus a survey-error or futures replication.
3. Per-origin code table of tilt, C and loss differential, and the tilt residualised on slope, `lag_rx12` and
   inflation, with the predictive content shown in the orthogonal part.
4. `loco.all_survive` true, `subperiods[].positive` consistent, NW, Hodrick and non-overlapping estimates of one
   sign, and no small set of origins carrying the result (`concentration`).
5. Same sign of result on GSW and H.15 targets; size-adjusted p-values only.
6. A Gate 2 backtest: costs, duration-neutral variant, explicit rule for C = 1 dates, drawdown through a
   tightening cycle, deflated Sharpe (M1 `promotion_gate_spec7.deflated_sharpe`: "not computed").
7. Real-time vintages for payrolls, unemployment and the GSW curve (M1 `limitations`).
