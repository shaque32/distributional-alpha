# Results adversary review: Wave R1 diagnosis (Fable)

Reviewed: `reports/ROUND1_DIAGNOSIS.md`, `round2/R1/diagnosis.json`, `src/round2/diagnosis.py`,
`render_diagnosis.py`, `power.py`, `checks.py`, the C1 and C2 `metrics.json`, the non-target columns of both
`features.parquet` files, the store, the frozen C1 card, `src/features/labor.py`, and the Round 1 results reviews.
I did not read any target column, edit any existing file, or run git. All my re-computations are target-free
(predictor, unemployment, employment, release dates, simulated power).

## Verdict: accept with corrections

Wave R1 does not re-test C1 or C2 and should not count as a trial. The numbers trace to their sources. Three
conclusions are stated more strongly than the evidence supports (D4, the horizon reading of the power table, and
the "no Treasury return was read" sentence) and should be corrected before Round 2 cards rely on them.

## 1. Does anything read Treasury returns or re-test C1/C2?

1. **Not a trial.** No step computes a statistic on a target. D1, D2, D3, D6 and D8 copy fields that Round 1
   already recorded in `metrics.json`. D4, D5 and D7 use predictors, regime flags and release dates. The power
   table is simulated. There is no new estimate on either target, no sign flip, no new control set and no
   subperiod re-run. The ledger stays at 4.
2. **Correction: the "no Treasury return was read" sentence is not literally true.** D9 calls
   `checks.touched_target_windows`, which opens every parquet and CSV under `experiments/`, `replication/` and
   `risk/` with no column filter (14 files) and loads the `rx*` and `lag_rx*` columns. It uses only their
   non-missing mask and dates, so nothing is estimated and I agree it is not a trial. The report's header and last
   bullet, and the hardcoded `"reads_targets": false`, should say "target columns were loaded to locate non-missing
   dates; no target value entered any statistic". Better, make the function read the dates and null masks only.
3. **Minor: the column guard in `_feat` is weaker than the docstring says.** `NON_TARGET_COLS` is defined and never
   used. The prefix blocklist (`rx`, `lag_rx`, `arx`) would let through `r1q` (a one-quarter excess return) and `cp`
   (fitted on excess returns). The actual calls request only `W_raw`, `W`, `C` and `K`, so nothing leaked. Use the
   allowlist.
4. **Minor: `diagnosis.json` carries `oos_r2` for C1 and C2** (copied, not rendered). Harmless, but it is a Round 1
   result with no role in a target-free diagnosis; drop it so no later step picks it up.

## 2. Number tracing and "holds?" verdicts

I reproduced D4 (0.399, 0.409, -0.405, n = 84), D7 (18, 279, 15, 5, 5 days) and all five power rows exactly. D1,
D2, D3, D6 and D8 match `metrics.json`.

5. **D1, yes.** Correct. The parenthesis "Clark-West and OOS clauses only, so an upper bound" applies to both runs,
   not only C2 as the sentence placement suggests.
6. **D2, yes.** Correct. C2's non-overlapping regression has 7 dof; it is in the JSON but not in the report.
7. **D3, yes.** The relabelling is right: `mde.design.baseline_r2` is the R-squared of the predictor term on the
   baseline (`src/run.py` `compute_mde`), not the baseline's fit, so spec §3 misdescribes it. Add that it is computed
   on 13 (C1) and 15 (C2) columns, with the CP factor replaced by its five forward rates and with `lag_rx12`
   included, so it is an upper bound for the registered baseline. Target-free cross-check on C1's 80 development
   origins: W on the 12 non-target columns gives 0.48, and on the five macro terms alone 0.33.
8. **D4, "partly": the sign reading is right, the strength and the inference are overstated.**
   - Sign: `W_raw = -100 × (first-decile growth − median growth)`, so positive means the first decile grows more
     slowly. The Round 1 conjecture (opus review §6) is that job losses raise the first decile and so lower W in
     downturns, which is a negative correlation with unemployment change. The pooled correlation is +0.40. The
     report reads this correctly.
   - The JSON `note` field is garbled and reads as the opposite. Rewrite it.
   - "Strongly cyclical" is not supported. The Pearson figure is driven by one episode:

     | Sample | n | corr(W_raw, 12-month unemployment change) |
     |---|---|---|
     | all dates | 84 | +0.40 (Spearman +0.15) |
     | 2003-2007 | 20 | -0.46 |
     | 2008-2012 | 20 | +0.12 |
     | 2013-2019 | 28 | -0.30 |
     | 2020-2023 | 16 | +0.85 |
     | C = 0 dates only (where C1's predictor is non-zero) | 74 | +0.21 |

     A block bootstrap (8-quarter blocks) gives a 95% interval of -0.05 to +0.63. On the C = 0 dates the
     correlations are +0.21 (unemployment change), +0.30 (level) and -0.18 (leisure and hospitality employment), so
     the 0.3 flag fires only because the C = 1 dates of 2021-2023 are included, where the tested predictor W(1 − C)
     is zero.
   - The honest verdict is "not established either way": the pooled sign contradicts the conjecture, two calm
     subperiods have the conjectured sign, and the pooled figure is mostly the 2020-2023 swing (first decile slower
     than the median in 2020, much faster in 2021-2022 as unemployment fell).
   - "So the conjecture does not explain C1's wrong-sign coefficient" goes beyond a target-free diagnostic. A
     predictor-unemployment correlation cannot speak to the coefficient on returns. Say only that the conjecture is
     not supported by the pooled composition correlation.
   - "The cycle link itself is a reason to use a composition-robust measure" does not follow. If the co-movement is
     not compositional it is real wage cyclicality, which a fixed-weight measure will also show. The case for a
     composition-robust measure is that this one cannot separate the two, which is what the Round 1 adversary said.
   - The 84 dates include four origins (2023) beyond the 80 development origins. Predictor only, so no leak, but say
     so.
   - The C2 half of spec D4 (q_CE is mostly re-weighted headline, core and energy inflation) has no row. D3's 0.90
     covers it; say so under D4.
9. **D5, yes.** Correct. One discrepancy to note: the report gives 2 non-overlapping regime-1 origins for each run,
   while Round 1 metrics imply 1 (`n_nonoverlapping − n_nonoverlapping_regime0` = 20 − 19 and 22 − 21) and spec §3
   says 1 of 22. `regime_support` counts within the regime; Round 1 counted the regime's share of the global
   non-overlapping grid. Either way it is far below 10 and one episode. The cut-off `2022-12-31` is hardcoded rather
   than taken from the run's realized origins.
10. **D6, yes for "no measurable premium" only.** Means 0.18 and 0.33 with NW SEs of 0.29 are copied correctly.
    "Low-variance, slow" is not shown by any number in the row, and cannot be re-derived without reading targets.
    Mark it as not re-derived.
11. **D7, yes, with a wording correction for C2.** The lags are right (documented first prints or release-calendar
    dates: first decile 2000-2023, n = 95; aggregates 1994-2023, n = 359; CE 1992-2022, n = 29). For C1 the claim
    holds: 18 days after quarter end, against 5 days (Employment Situation) and 15 days (CPI) for the last month of
    the quarter, and one to two months later for the first two months. For C2, "both distributional inputs arrive
    after the monthly aggregates" misdescribes the predictor. The CE weights are 279 days stale, but all the
    time variation in q_CE comes from CPI components published in the CPI release itself. C2 has no timing
    disadvantage and no advantage: it is a re-weighting of the same release. The conclusion (no information
    advantage) stands; the reason is different. The card-score part of spec D7 (`hypotheses/scores.csv`) was not
    re-derived.
12. **D8, yes.** 0.0765 at alpha 0.025 and 2.76 match. The spec's 0.116 is the size at alpha 0.05 from
    `clark_west_size_check`; both are correct and the report could show both to avoid an apparent mismatch.
13. **D9, yes.** Matches the register and ruling R0-1. See finding 2 for how it was computed.

## 3. Power-by-lever table

14. **Inputs are reasonable and the table is robust.** I re-ran each row and varied the inputs for the 1972-2023
    one-month design: a second seed gives an MDE of 0.034; predictor AR(1) 0.95 (which switches IVX on; the table's
    0.9 sits exactly on the `> 0.9` edge, so IVX is off in every row) gives 0.040; adding the full-baseline clause
    with 8 extra terms gives 0.036; no baseline spanning gives 0.038. None changes the picture.
15. **Correction: "full Round 2 threshold" overstates.** The full-baseline clause of §5.4 is switched off
    (`n_full_extra = 0`), LOCO uses equal blocks rather than dated cycles (the 2007-2015 cycle is far longer than a
    block), and shocks are Gaussian and homoskedastic while 1972-2023 bond returns are not (1979-1982). The second
    and third can only make the real test harder. State all three under the table.
16. **Correction: the "2.6 times as large an effect" sentence is an artefact of units.** It compares R-squared at
    different horizons. With a persistent predictor the same monthly predictability gives a larger R-squared at
    three months. In the simulation's own terms the MDE corresponds to a one-month population R-squared of about
    0.048 for the one-month design and 0.057 for the three-month design, a ratio of about 1.2. History length is the
    lever; the choice between one and three months is close to neutral. As written, the sentence would push cards
    toward one-month horizons for a reason the table does not support.
17. **Missing cell behind "whatever the horizon".** No monthly 2001-2023 one-month row was run. I ran it: MDE 0.109
    incremental population R-squared, median OOS R-squared 0.10. The conclusion holds, but the row should be in the
    table.
18. **"Near the range published bond-return predictors reach out of sample" has no source** and is generous. The
    best design needs a median one-month OOS R-squared of about 0.028. Spec §5.1 treats anything above 0.05 as
    needing explicit justification and says most published predictors are smaller. The fair statement is that even
    the best lever needs an effect at the high end of what the spec considers plausible, so most cards will be
    labelled untestable.
19. **"Round 1 like" is not Round 1.** It uses 3 baseline terms (Round 1: 9 and 11), spanning 0.3, 88 origins and 48
    scored (Round 1: 80 and 87, 39 and 46), and a family of five. It is easier than Round 1 on the baseline and
    harder on the threshold. The "not informative" conclusion is safe (power 0.10 at a near-deterministic effect),
    but rows 1 and 2 hit a ceiling built into the simulation: the predictor can explain at most about 0.40 and 0.37
    of a 12-month target. "Not reached" there means "not reachable in this model", which is worth saying.
20. **Labelling.** "Power at grid top" is right for rows 1 and 2 only. In rows 3 to 5 the JSON `grid_top` is the
    first grid point that cleared the target, where the scan stopped; the true grid tops are 0.62 and 0.70. The
    Horizon column is in origin periods (4 quarters in row 1, months elsewhere). With 400 simulations the alpha/5
    critical value rests on the fourth-largest null draw, so individual power figures carry Monte Carlo error of
    about ±0.02 to 0.04.

## 4. What Round 2 should also know

21. The 1972-2023 designs are hypothetical. No predictor or target has been verified back to 1972, and under D9 only
    1972-1983 is untouched by Round 1 estimates, a period dominated by the Volcker episode.
22. D4 uses `CES_LH_ALL_EMP_SA` and `CPS_UNEMPLOYMENT_RATE_SA_R2` from the Round 2 source catalog, ingested before
    Wave R2 in the wave order (`research/data_licensing/ROUND2_SOURCES.md` exists). The `_R2` unemployment series is
    identical in value to the Round 1 one. Both are latest-revision values with first-release dates; fine for a
    diagnostic, but record the wave-order dependency.
23. The report says "every number from a run directory". The power table and D4/D7 come from simulation and the
    store, which the header does say; the closing bullets' literature comparison (finding 18) is the one claim with
    no source at all.

## Corrections requested before the report is relied on

- Reword the target-read statements (finding 2) and switch `_feat` to the allowlist (3).
- Restate D4 as "not established either way", with the subperiod and C = 0 figures, and remove the inference about
  C1's coefficient and the "cycle link" rationale (8).
- Reword D7 for C2 (11).
- In the power section: drop or restate the 2.6 times sentence in one-month-equivalent terms, add the 2001-2023
  one-month row, list the omitted clauses and assumptions, fix the "grid top" label, and source or remove the
  literature comparison (15 to 20).
