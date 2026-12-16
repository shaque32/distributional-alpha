# Risk memo: H-fiscal_inflation-02 (C2, income-weighted price squeeze)

Sources (code output only; every number below is copied with its key path, none computed here):
- R1 = `risk/outputs/C2.json`, run `experiments/C2/runs/20261216T034055Z` (confirmatory); M1 = its `metrics.json`.
- R2 = `risk/outputs/C2x_residual_core.json`, run `experiments/C2x_residual_core/runs/20261216T035223Z`; M2 = its `metrics.json`. Exploratory (M2 `confirmatory: false`, `mapping.frozen: false`): residual priced by core CPI-U. Never evidence for the card.
- Definitions (`src/risk/diagnostics.py`): tilt = f_unrestricted - f_restricted; loss differential = e_r^2 - e_u^2, positive where {q_CE, q_x_K} help.

**Status.** M1 `threshold.pass: false`; every clause false. `walk_forward.oos_r2` -0.191662775220925; `threshold.clauses.clark_west.value` 0.8594371621669119; `coefficients.ols_beta.q_CE` -0.7946614347636403 (registered positive). No backtest, no strategy returns (`promotion_gate_spec7.deflated_sharpe`: "not computed"). Holdout sealed. Nothing here is tradable.

**What the tilt loads on (R1 `corr_tilt_with_state`, `n_test` 46).** Largest loads are labour slack and the forward factor, not inflation: `ur` -0.5845512885591536, `cp` -0.3780532391973627. Headline inflation `cpi_g12` -0.15333651082329597; `core_g12` 0.07020966168546225; slope `slope_2y_3m` 0.08510211067062465; carry `lag_rx12` 0.002502733076059638; inflation regime `C` and `K` both 0.10218692592282254 (identical: the card sets K = C). `tilt.mean` -0.18642842641426344, `tilt.sd` 0.5575683389808996; `corr_tilt_with_realized_target` -0.06760075958903165. Energy inflation: not measured. `energy_g12` is in the baseline (M1 `design.baseline`) but not among the diagnostic state columns, so no energy correlation exists in either file.

**Where it lost (R1).** `loss_differential_by_cycle.easing_zlb_2007_2015`: n 18, sum -22.494014106534696, against `concentration.total_loss_differential` -24.021935403148422. `easing_2019_2021` sum -1.472575691872561; `tightening_2015_2018` sum 0.23140129875506216; `tightening_2022_2023` (n 3) sum -0.286746903496228. Concentration: `largest_3_origins` 2011-10-31, 2012-01-31, 2011-07-29 with `largest_3_sum` -19.655282268177576. These are the first scored origin (M1 `walk_forward.first_origin` 2011-07-29) and the two decision dates after it, i.e. the shortest training windows. The failure is broad in sign but its size is three early ZLB origins.

**Disguised energy or recession bet?** Energy: cannot be answered from these outputs (gap above); the frozen mapping prices two of four named groups on energy indices, so the exposure is mechanical and must be measured. Recession/slack: yes for the confirmatory run, in the sense that the tilt tracks unemployment and the forward factor and lost in the ZLB easing cycle; it is a lossy state loading, not a distributional signal. Three traps a trader could misread:
1. Deleting the ZLB cycle flips the sign: M1 `loco.rows[easing_zlb_2007_2015]` `beta_q_CE` 1.2562553118470794, but `n_test` 11, `oos_r2` -0.0029403492436963496, `cw_p` 0.39980009995002497. M2 same row: `oos_r2` 0.04827382781091516, `cw_p_normal` 0.05208785852895011, `cw_p_simulated_null` 0.2723638180909545.
2. The exploratory variant "helps" in the inflation spike: R2 `tightening_2022_2023` n 3, sum 2.362695845167937, with tilt loading on headline inflation (`cpi_g12` -0.4960074443589751), carry (`lag_rx12` 0.4166092704655175) and slope (`slope_2y_3m` -0.3215742596805939). That is a headline-inflation and carry profile on three origins.
3. One mapping line moved the top correlate from `ur` (R1) to `cpi_g12` (R2): the exposure is mapping-fragile, not a stable factor. M1 `subperiods[].beta`: -0.661988014561954, 0.6472058893652411, 2.758117948660399; `promotion_gate_spec7.subperiod_signs_stable: false`.

The non-distributional mechanism also failed (M1 `unweighted_mechanism.oos_r2` -0.03555290740804651, `clark_west.p_value` 0.8449423903436831).

**Before any future version could be traded.** A new frozen card and counted trial, plus:
- Power: M1 `mde.detectable: false` (top `mde.grid` entry [0.6, 0.0945] against `power_target` 0.8); `clark_west_size_check.simulated_size` 0.1345 at alpha 0.05. A design that can detect the effect, fixed before targets.
- Regime identification: M1 `effective_sample.n_regime0_origins` 81 of `n_realized_origins` 87; deleting `tightening_2022_2023` leaves `beta_q_x_K` 0.0. The K interaction rests on one cycle.
- Diagnostics extended in code: tilt correlation with `energy_g12`, `gap_x_K`, each q_CE component and a recession indicator; per-origin loss differentials; uncertainty on the correlations (46 overlapping origins, M1 `effective_sample.n_nonoverlapping` 22).
- All card clauses passing with no cycle or three origins carrying the total, and stable subperiod signs.
- Gate 2 outputs: strategy returns, deflated Sharpe, alpha after duration, carry and equity factors, stress windows, costs (spec section on rejection rules).
- Vintage limits resolved or bounded (M1 `limitations`: payrolls, unemployment and the GSW curve enter at latest revision).

**Limits.** Correlations carry no standard errors; `largest_3_*` ranks by absolute size and nets signs; per-origin values are not in the risk outputs.
