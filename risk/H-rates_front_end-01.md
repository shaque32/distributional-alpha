# Risk memo: H-rates_front_end-01 (C1 failed on development sample; no backtest; holdout sealed)

Sources, all code output. R1 = `risk/outputs/C1.json`; R2 = `risk/outputs/C1x_h15.json`;
M1 = `experiments/C1/runs/20261216T033935Z/metrics.json` (confirmatory, trial 1);
M2 = `experiments/C1x_h15/runs/20261216T035133Z/metrics.json` (exploratory H.15 variant, trial 3);
F1 = `replication/final_H-rates_front_end-01/` (`metrics.json` unless a file is named; also `forecasts.csv`,
`panel.csv`, `delta.json`); F2 = `replication/final_H-fiscal_inflation-02/metrics.json`;
card = `hypotheses/frozen/H-rates_front_end-01.yaml`. The original run's `predictions.parquet` was not opened (no
tool), so per-origin values of the original run are still limited to what R1/R2 list. Loss differential =
e_r^2 - e_u^2, positive where the term helps, and `largest_3_origins` is ranked by absolute size with
`largest_3_sum` netting signs (`src/risk/diagnostics.py`; the earlier version of this memo inferred the sign
convention, it is now read from the code).

Revision: R1/R2 were regenerated with added state columns; the figures already cited are unchanged. Section 1 adds
the two new C1 columns. The open question flagged in section 2 is resolved from F1 and F2.

## 1. What the tilt loads on (R1 `corr_tilt_with_state`, `n_test` 39)
- Inflation regime: `core_g12` 0.57580795654534, `cpi_g12` 0.5708590141841572, `C` 0.4624777377192586.
- Reversal in lagged excess return (anti-momentum, not carry): `lag_rx12` -0.5085713747130608.
- Slope: `slope_2y_3m` 0.4597511393342704; `f1` 0.37676400837969853; `cp` -0.12665640983168977.
- New columns: `med_wage_g4` 0.4393444827530654, `energy_g12` 0.3874463004915604 (no `gap_x_K` or `K` column in R1).
- Labour market / recession state: small. `ur` 0.10943497109246217, `payroll_g12` 0.05167298107112553.
- Direction: `tilt.mean` 0.10461480299614401, `tilt.share_positive` 0.7692307692307693, and
  `corr_tilt_with_realized_target` -0.16734567276126425.

Reading: a mostly one-way long front-end lean that grows with inflation, median wage growth, a steeper curve and
poor past excess returns. All of these are baseline state variables. These are pairwise correlations, not a
decomposition. Qualification from section 2: the positive correlation with `C` means the tilt is larger on C = 1
origins, which are exactly the origins where W(1-C) is zero. The inflation loading is therefore at least partly
a by-product of re-estimated baseline coefficients, not a position taken by the registered term.

## 2. Where it lost (R1 `loss_differential_by_cycle`, `concentration`)
| cycle | n | sum |
|---|---|---|
| easing_zlb_2007_2015 | 11 | 0.10425234925393928 |
| tightening_2015_2018 | 14 | -0.4359769879288261 |
| easing_2019_2021 | 11 | -2.0039496372405505 |
| tightening_2022_2023 | 3 | -3.735173527011675 |

- `total_loss_differential` -6.070847802927112; `largest_3_sum` -6.370698692402888 from origins 2022-07-29,
  2022-04-29, 2022-01-31 (largest by absolute size; the sum is net). The other test origins net to roughly nothing.
  2022-01-31 sits in the easing_2019_2021 window (M1 `loco.rows`, end 2022-02-28), so that cycle's sum is partly 2022.
- 2022 does not hide a gain: with tightening_2022_2023 deleted, M1 `loco.rows[].oos_r2` is -0.04595271940412693.
- Resolved (was "unverified"). All three `largest_3_origins` are C = 1 dates, so W(1-C) is zero at each of them.
  - F2 `sensitivity_sample_reading_B.K1_dates`: 2021-07-30, 2021-10-29, 2022-01-31, 2022-04-29, 2022-07-29,
    2022-10-31 (`n_K1_dates` 6); the same six dates close F2 `primary.K1_dates`. K is C (card; F2
    `judgment_calls[id=K_rounding].card_text`).
  - F1 `n_oos_c1` 6, `n_c1_dates` 6, `n_c0_dates` 74, `n_decision_dates` 80; `subperiods_c0["2016-2022"].last`
    is 2021-04-30 against `last_decision_date` 2022-10-31, i.e. no C = 0 date after 2021-04-30.
  - F1 `forecasts.csv` and `panel.csv`, rows 2022-01-31, 2022-04-29, 2022-07-29: `C` 1.0, `WC` -0.0.
  - The two replications use different threshold rules (F1 `judgment_calls[id=J6]` rounded, F2 unrounded) and
    agree: F1 `n_dates_where_C_differs_under_unrounded_rule` 0; F2 reading B
    `n_dates_core_within_0p05_of_threshold` 0.
  - The original run agrees on the counts: M1 `effective_sample.n_regime0_origins` 74 of `n_realized_origins` 80;
    M1 `subperiods[2].n_regime0` 22, F1 `subperiods_c0["2016-2022"].n_c0_dates` 22.
- Consequence. At those origins the term contributes nothing directly; the two forecasts differ only through
  baseline coefficients re-estimated with the term in the regression (F1 `judgment_calls[id=J12]` states this).
  They do differ: F1 `forecasts.csv` 2022-04-29 has `forecast_baseline` 0.469106402449984 and
  `forecast_augmented` 1.099275129192013. The same holds for the whole `tightening_2022_2023` row above (its three
  origins are the last three K1 dates) and for three of the eleven `easing_2019_2021` origins. The two cycles made
  only of C = 0 origins are `easing_zlb_2007_2015` and `tightening_2015_2018`.
- Still not established: the sign of each origin's loss differential in the original run. In F1's own forecasts
  the 2022-07-29 row has `error_augmented` 0.3189212824787422 against `error_baseline` 0.7190577223073173 (the
  augmented forecast is closer), while 2022-01-31 (-4.110354970218233 against -3.8825478421068484) and 2022-04-29
  (-2.4725751291920135 against -1.8424064024499844) are worse. F1 is not the run behind R1: F1 `delta.json`
  `headline.first_oos_origin` original 2013-04-30, final 2013-01-31; `headline.n_oos` original 39, final 40. So
  "three largest losses" holds for the net (`largest_3_sum`), not origin by origin.
- The term also fails where it is active, in the replication: F1 `oos_c0_origins_only` has `n_oos` 34, `oos_r2`
  -0.03479370077215438, `clark_west_p` 0.6037403024243945 (all origins: `oos_r2` -0.04130436834096374). R1 and M1
  carry no C = 0-only split for the original run.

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
- Net (revised): sections 1 and 2 look like a long-duration, inflation-conditioned, contrarian position that lost
  in the 2022 tightening, but the origins that carry the loss are C = 1 dates where the registered term is
  switched off. The loss there is the cost of estimating the augmented model (shifted baseline coefficients, no
  explicit rule for C = 1 dates), not the result of a wage-compression position. Neither reading supports a
  trade: the replication shows no gain on C = 0 origins either, and flipping the sign is a post hoc new
  hypothesis (card: any change is a new id), not a finding.

## 4. Before any future version could be traded
1. New frozen id with the sign fixed in advance; holdout untouched; trial counted in the Holm family.
2. A design with `mde.detectable` true. Now: `effective_sample.n_nonoverlapping_regime0` 19; card level 4 asks
   for eight non-overlapping C = 0 origins after the freeze plus a survey-error or futures replication.
3. Per-origin code table for the original run (tilt and loss differential; C per date is now available in F1
   `forecasts.csv` and `panel.csv`), every R1 diagnostic split into C = 0 and C = 1 origins, and the tilt
   residualised on slope, `lag_rx12` and inflation, with the predictive content shown in the orthogonal part.
4. `loco.all_survive` true, `subperiods[].positive` consistent, NW, Hodrick and non-overlapping estimates of one
   sign, and no small set of origins carrying the result (`concentration`).
5. Same sign of result on GSW and H.15 targets; size-adjusted p-values only.
6. A Gate 2 backtest: costs, duration-neutral variant, explicit rule for C = 1 dates (section 2 shows why: the
   largest absolute loss differentials sit on them), drawdown through a tightening cycle, deflated Sharpe (M1
   `promotion_gate_spec7.deflated_sharpe`: "not computed").
7. Real-time vintages for payrolls, unemployment and the GSW curve (M1 `limitations`).
