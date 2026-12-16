# Results adversary review: Wave R1 diagnosis (reports/ROUND1_DIAGNOSIS.md, round2/R1/diagnosis.json)

Reviewer: Opus (independent of the Fable review). Date: 2026-12-16.

Read: spec v4 §3, §4, §5.1-5.3, §6 (Wave R1); `reports/ROUND1_DIAGNOSIS.md`; `round2/R1/diagnosis.json`;
`src/round2/diagnosis.py`, `render_diagnosis.py`, `power.py`, `checks.py`; `experiments/C1/runs/20261216T033935Z` and
`experiments/C2/runs/20261216T034055Z` (`metrics.json`, `features.parquet` non-target columns only);
`hypotheses/frozen/H-rates_front_end-01.yaml`; `src/features/labor.py`; `src/evaluation/inference.py` (Round 1 MDE);
`round2/round1_target_loads.yaml`; `round2/trial_ledger.csv`; `governance/policy_cycles.yaml`;
`reviews/results_H-rates_front_end-01.opus.md` §6 and `reviews/results_H-fiscal_inflation-02.fable.md` §6.

Checks I ran myself were target-free. I used predictor and macro columns from `features.parquet` and the store, plus
`power_gate` simulations with no data. I did not read any `rx*`, `lag_rx*` or `r1q` column. Scratch scripts are in
/tmp/rev, outside the repository. I edited no existing file.

## Verdict: ACCEPT WITH CORRECTIONS

The wave does not re-test C1 or C2, and every number I traced matches its source. Two of the director's conclusions
go further than the evidence: the D4 reading, and the "one-month horizon is the only lever" claim. One header
sentence ("No Treasury return was read") is literally false. All of these should be fixed before Round 2 relies on the
report. None of them needs a trial.

## Q1. Does any step read Treasury returns or re-test C1/C2?

1. **No re-test, so no trial is due.** No step estimates a coefficient, forecast or test statistic involving a C1 or
   C2 target. Nothing adds a control, flips a sign, changes a window or regime threshold, or runs a subperiod. The
   steps are:
   - D1, D2, D3 and D8 copy fields from `metrics.json`.
   - D4 correlates C1's predictor with macro series.
   - D5 counts regime dates.
   - D6 copies the recorded unconditional mean.
   - D7 reads release dates.
   - The lever table is a pure simulation.

   The ledger correctly stays at 4.
2. **The statement "No Treasury return was read in this wave" (report header and closing bullet) and
   `"reads_targets": false` (JSON) are inaccurate.** `d9_contamination` calls `checks.touched_target_windows`. That
   function calls `pd.read_parquet(f)` / `pd.read_csv(f)` on every features file and replication panel, including all
   `rx*`, `lag_rx*` and `arx*` columns. It uses only `notna()` to date the windows. That is a target *availability*
   scan: no statistic of return values is computed or stored, so in substance it is not a test and should not count
   as a trial. The wording must still say what happened, for example: "Target columns were loaded only to date
   their non-missing span (D9). No statistic of target values was computed. D6 copies Round 1's recorded mean."
   Better still, restrict the scan to the date column plus a per-column null mask (pyarrow `is_valid`) so that values
   are never materialised. The director should record a one-line ruling that this is not a trial. Spec §6 says "any
   diagnostic that reads targets is a counted trial", so the ruling needs to be explicit, not implied.
3. A minor guard weakness: `_feat` excludes columns by prefix (`rx`, `lag_rx`, `arx`) but not `r1q`, which is a
   return column in both features files. No current call requests it. An allow-list (which `NON_TARGET_COLS` already
   is) should be enforced instead of a deny-list.

## Q2. Do the numbers trace, and are the "holds?" verdicts justified?

Every rendered number matches `diagnosis.json`, and every JSON number matches its cited `metrics.json` field or
store computation. I re-ran D4 and three lever rows independently (2001-2023 h=1 was a new row) and reproduced the
values exactly. The verdicts are another matter.

4. **D1: holds, but the framing understates how weak C2's test was.** Round 1's grid value (0.6) is the population
   R² of the *predictor term*, not the incremental R² (`inference.py` MDE_LABELS; `mde.labels`). The incremental
   effect is (1 - baseline_r2) × 0.6:
   - C1: 0.37 incremental, with power 0.42.
   - C2: about 0.06 incremental, because q_CE was 90 % spanned, with power 0.09.

   The C2 number is therefore not "power at a huge effect". It is power at a modest incremental effect through a
   nearly spanned predictor. The report should state the incremental values. Two further points:
   - The Round 1 grid stopped at 0.6. The report should say "not detectable up to 0.6", not imply the full range that
     spec §5.1 item 3 now requires.
   - The parenthetical "Clark-West and OOS clauses only, so an upper bound for the full threshold" applies to C1 as
     well. As placed, it reads as if it applies to C2 only.
5. **D2: holds.** C2's non-overlapping regression has 7 dof (`D2_D3...C2.nonoverlapping_regression_dof`), but the
   report omits it. "80 overlapping origins" should read "80 realized (overlapping) origins".
6. **D3: holds, and the correction is right.** `mde.design.baseline_r2` is the predictor-on-baseline R² (docstring,
   `inference.py` line 540), so spec §3's "baseline in-sample R² 0.39 / 0.90" is mislabelled there. Two additions are
   worth noting:
   - The Round 1 spanning regression included `lag_rx12` and f1-f5 (`mde.baseline_r2_columns`). This is a Round 1
     artefact and does not need to be recomputed. Round 2's `checks.spanning` rightly refuses target-derived columns.
   - The C2 half of D4 is not re-derived anywhere (see finding 11).
7. **D4: the "holds?" verdict is not justified as written.** The sign reading itself is correct. W_raw =
   -100·[(Δ4 ln D1) - (Δ4 ln M)] (`labor.py` `w_history`; frozen card), so positive W_raw means first-decile growth
   below median growth. A correlation of +0.40 with the 12-month unemployment change therefore means the first decile
   lags the median when unemployment rises. The adversary's conjecture (low-wage job losses raise D1 among the
   still-employed, so W falls in downturns, so b < 0) predicts a *negative* correlation. The report's reading of the
   sign is right, and the JSON `note` string is garbled and self-contradictory and should be rewritten.

   The conclusion "so the conjecture does not explain C1's wrong-sign coefficient" does not follow, for three reasons.
   I checked each of them target-free:
   - **The correlation is unconditional, but C1's b was conditional on a baseline** that contains `ur`,
     `payroll_g12`, `cpi_g12`, `core_g12` and `med_wage_g4`. The partial correlation of W_raw with the 12-month
     unemployment change, controlling for those five terms, is **-0.05** (n = 84). Net of the baseline, the cycle
     link the report relies on disappears. The sign of W's *residual* co-movement with easing, which is what drives
     b, is not identified by this diagnostic.
   - **The +0.40 is fragile.** The Spearman correlation is **0.15**. By subperiod the correlation is **-0.46**
     (2003-2007, n = 20), +0.20 (2008-2015) and +0.68 (2016-2023). The 2003-2007 sign matches the conjecture. In 2020,
     composition raised the median as well as the first decile: `med_wage_g4` was 9.9 in 2020-07. The gap measure can
     move either way under composition shocks.
   - The conjecture concerns W's relation to *subsequent* easing and returns. A contemporaneous correlation with
     Δur cannot settle that, and settling it would need targets. Wave R1 should not spend a trial on that.

   Corrected verdict: **"partly / inconclusive."** The composition flag fires on the spec §5.3 rule, so Round 2 wage
   measures must be composition-robust; that part stands. The correlation neither supports nor refutes the
   composition explanation of C1's sign, and the report should not claim it does. Drop the director's bullet "The C1
   composition story (D4) is not supported by the sign of the correlation" or replace it with that sentence.

   Minor D4 issues:
   - The table labels the statistic "corr(W, ...)" but the code uses W_raw. corr(W, Δur) is 0.37.
   - The low-wage proxy is leisure and hospitality only. Retail would be a natural second series.
8. **D5: holds.** Within the development sample, C1's C = 1 and C2's K = 1 fall on the *same* six dates (2021-07 to
   2022-10). It is the same episode, which strengthens the point. The code counts 2 non-overlapping observations
   (greedy maximum), where spec §3 says "1 of 22" (Round 1's January regression). The report should reconcile the
   two numbers.
9. **D6: partly justified.** The evidence (means of 0.18 and 0.33 with an NW SE of 0.29) supports "no measurable
   premium". Nothing in the wave supports "low-variance, slow". These are copied Round 1 numbers, not a re-derivation,
   and the report should say so (it does, briefly). That is acceptable, since recomputing them would read targets.
10. **D7: holds for C1. Needs nuance for C2.** The median lags are correct from the store's documented rows:
    - CPS D1 is released 18 days after quarter end.
    - Payrolls and unemployment are released 5 days after month end.
    - Core CPI is released 15 days after month end.

    A quarterly series released 18 days after quarter end arrives after every monthly aggregate for that quarter. For
    C2, however, the time-varying part of q_CE is CPI component prices, which are published *in the same release* as
    aggregate CPI. Only the annual CE weights lag, by a median of 279 days. C2's problem is therefore spanning (D3 and
    finding 11) more than timing. "Both distributional inputs arrive after the aggregates" is true of the inputs but
    misleading about C2's predictor.
11. **D4 (C2 half): missing.** Spec §3 D4 also claims that q_CE is largely headline, core and energy inflation
    re-weighted. The wave never re-derives this. A target-free check: q_CE regressed on `cpi_g12`, `core_g12` and
    `energy_g12` alone has R² = **0.68** (87 development origins, C2 features). Add this row. It quantifies "largely"
    and is cleaner than the 0.90 full-baseline figure.
12. **D8: holds. The figures should be reconciled with the spec.** The report cites the size of the MDE-simulation
    test as 0.0765 at alpha 0.025 (the Holm level for a family of 2). Spec §3 cites `walk_forward.clark_west_size_check`
    as 0.116 at 0.05. Both are in the same `metrics.json`. State both and say which one 2.76 belongs to (the first).
    C2 (0.078 at 0.025, critical value 2.65; 0.1345 at 0.05) is omitted.
13. **D9: holds.** The wording "entered any Round 1 estimate or saved output: 1984-01-31" is slightly off. The
    register marks 1984-01-31 as *computed then dropped before estimation, counted conservatively*. The earliest
    window actually used in an estimate is 1989-01-31 (shadow CP regression). The conservative choice is right, but
    the sentence should say so.

## Power-by-lever table: design inputs and the conclusion drawn

I reproduced the 1972-2023 h=3 and h=1 MDEs exactly: 0.0922 and 0.0350 at 400 simulations with the same seed.

14. **"A three-month horizon on the same history needs 2.6 times as large an effect" is a units artifact and
    should be removed.** The MDEs are incremental R² *at each horizon*. For a persistent predictor, the same monthly
    predictability yields an h-month R² roughly h times larger. I converted each MDE to the implied one-period
    coefficient using `effect_map` and `beta_for`. The incremental one-month R² is about **0.040** for the h=3 design
    and **0.034** for the h=1 design. At equal underlying monthly predictability the two horizons have nearly the same
    power. The lever that matters is **sample length and frequency**: monthly origins from 1972 rather than 2001. The
    horizon matters far less. Round 2 should not drop 3-month primary tests on the strength of this table.
15. **"Near the range published bond-return predictors reach out of sample" overstates the case.** The MDE of 0.035
    (median OOS R² 0.028) is optimistic, because it was computed under these assumptions:
    - Gaussian homoskedastic shocks. Real 1972-1985 bond returns were far more volatile, which lowers effective power.
    - Predictor AR(1) of 0.9.
    - Spanning of 0.3.
    - Equal-length LOCO blocks.

    Two sensitivity runs, with the other inputs unchanged:
    - AR(1) = 0.97, which is more realistic for a 12-month wage-growth gap at monthly frequency: the h=1 MDE rises to
      about 0.045 (200 simulations) and the h=3 MDE to about 0.14.
    - Six LOCO blocks instead of twelve: little change (0.036).

    A distributional predictor's *incremental* one-month OOS R² over a curve-plus-macro baseline is plausibly well
    below 0.03, and spec §5.1 already demands justification above 0.05. The fair reading is: "even the best lever
    needs an incremental one-month effect of roughly 0.03-0.05, at or above the upper end of published out-of-sample
    bond predictability. Round 2 should expect most cards to fail the power gate (spec §7, first bullet) unless a
    Stage A leg justifies a larger effect."
16. **"Samples that start with the Round 1 window are untestable … whatever the horizon": correct, but not shown.**
    The table has no 2001-2023 h=1 row. I ran it target-free: N = 275, the same inputs and 400 simulations. The MDE is
    **0.109**, with a median OOS R² of 0.10. Add the row.
17. **The "Round 1 like" row is not the Round 1 design.** It uses 3 baseline terms with spanning 0.3 and the Round 2
    threshold at a family of 5. Round 1 had 9 or 11 terms, spanning 0.39 or 0.90, and a family of 2. The director's
    sentence "The Round 1 design was not informative: under the full threshold it cannot reach 80 % power" should cite
    D1 for Round 1 and describe this row as "a Round-1-sized sample under the Round 2 threshold".
18. **Report the grid ceiling and which clause binds.** For the 12-month rows, "not reached" stops at 0.40 and 0.37.
    These are the DGP's ceilings (`max_incremental_r2`), not the 0.9 that spec §5.1 item 3 names. The report should
    say so.

    `power_by_lever` also discards the per-clause powers that `power_gate` returns. In my run of the Round-1-sized row
    at 0.405, power by clause was:

    | Clause | Power at 0.405 |
    |---|---|
    | wf_cw | 0.24 |
    | coef_t3 | 0.46 |
    | loco | 0.28 |
    | subperiods | 0.90 |

    The t > 3 clause on about 22 non-overlapping Student-t observations, and the walk-forward clause at alpha/5, are
    what kill short samples. Round 2 card designers need to see this.
19. **The 1972 start is predictor-driven, but Round 2 still has to supply two things before a card relies on it.**
    The start comes from CES retail production-worker AHE (`research/data_licensing/ROUND2_SOURCES.md`). Still
    outstanding:
    - Dated policy cycles before 1990 for LOCO. `governance/policy_cycles.yaml` starts in 1990.
    - The code-verified target start date for 6-month to 2-year GSW zeros that spec §5.2 requires.

    The table's twelve equal blocks are a stand-in. That is acceptable for a lever comparison, but the card-level gate
    must use dated cycles.

## Q3. Other things Round 2 should know

20. `checks.composition()` takes `ur.diff(12)`, which is a 3-year change at quarterly frequency. D4 sidestepped the
    function, as the code comment admits, rather than fixing it, and the function is still imported and unused in
    `d4_composition`. Make it frequency-aware (pass the number of periods per year) before cards use it.
21. Two items in the JSON need fixing so that the report and the JSON can be read alone:
    - The D4 `note` field states the sign rule incorrectly.
    - The D1 caveat needs the incremental-R² values from finding 4.
22. The closing bullet "no target was read" should be replaced by the wording in finding 2.
23. **Information from memory: none used.**

## Required corrections (summary)

- Finding 2: header and closing wording on target reads, plus a director ruling that the D9 availability scan is not
  a trial.
- Finding 7: change the D4 verdict to "partly / inconclusive", add the partial correlation (-0.05), the Spearman
  correlation and the subperiod signs, and drop the "not supported" bullet.
- Finding 14: remove the "2.6 times as large an effect" claim and state that the lever is sample length, not horizon.
- Finding 15: soften "near the published range" and add the persistence sensitivity.
- Findings 4, 11, 16 and 17: add C2's incremental R² in D1, the C2 half of D4, the 2001-2023 h=1 row, and the
  relabelled "Round 1 like" row.
- Findings 5, 8, 10, 12, 13, 18, 20 and 21: minor wording and reconciliation fixes, plus the `composition()` fix.
