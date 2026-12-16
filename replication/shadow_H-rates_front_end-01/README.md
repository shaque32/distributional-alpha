# Shadow replication: H-rates_front_end-01

Independent implementation of the frozen confirmatory test C1, development sample only
(origins through 2022-10, targets realized by 2023-12-31). Brief: `templates/shadow_replicator.md` v1.

**Result: fail.** The coefficient has the wrong sign (b_hat = -0.21 against the registered b > 0) and the
out-of-sample R-squared is negative (-0.045). The sign of the OOS R-squared depends on one judgment call
(the burn-in of the recursive z-score, see below); the sign of b_hat does not.

## What was read

- `hypotheses/registry.csv` (header and the row for this id), `hypotheses/frozen/H-rates_front_end-01.yaml`,
  `governance/policy_cycles.yaml`, `templates/shadow_replicator.md`.
- `data/MANIFEST.csv` and the raw files under `data/raw_ro` listed in `metrics.json -> raw_inputs`
  (104 files, every sha256 equal to the manifest value).
- For the environment only: `pyproject.toml`, `Makefile`, `.gitignore`, `.python-version`.
- Not read: `SPEC.md`, `CLAUDE.md`, `GOVERNANCE.md`, the other registry rows, git history, and anything of the
  original implementation (`src/`, `experiments/`, `tests/`, `audit/`, `research/`, `reviews/`).

No network was used. No data line dated 2024-01-01 or later is read for the series used (the readers raise if
one appears). The stored BLS release-archive index pages list release dates up to 2026; only dates before a
decision date are ever selected, and the latest one used is 2022-10-18.

## How to run

```
python3 -I replication/shadow_H-rates_front_end-01/shadow_replication.py
```

Needs Python 3.13 with numpy and pandas only (run about 30 seconds). scipy and statsmodels could not be
installed without network, so OLS, Newey-West, Hodrick 1B and the Student-t distribution are implemented in the
script; a self-test at start checks them against known values and a brute-force HAC.

## Files

| file | content |
| --- | --- |
| `shadow_replication.py` | all code (readers, panel, tests, sensitivities) |
| `metrics.json` | results, data notes, judgment calls, sensitivities, leave-one-cycle-out |
| `panel.csv` | the 80 decision dates with every regressor, release used and target |
| `oos_forecasts.csv` | baseline and augmented forecast per OOS origin |
| `first_prints.csv` | first-print quartiles/deciles per archived release, with the LABSTAT comparison |
| `release_dates.csv` | release dates parsed from the stored BLS archive pages |

## Headline metrics (primary configuration)

| metric | value |
| --- | --- |
| n_decision_dates | 80 (2003-01-31 to 2022-10-31; 74 with C = 0, 6 with C = 1) |
| first_oos_origin / n_oos | 2013-01-31 / 40 |
| oos_r2 | -0.0449 (C = 0 origins only: -0.0361) |
| clark_west_stat / clark_west_p | -0.707 / 0.760 |
| b_hat | -0.210 pp of 12-month excess return per 1 SD of W |
| Newey-West (6 lags) | t = -1.75, one-sided p = 0.960 |
| Hodrick 1B | t = -1.51, one-sided p = 0.935 |
| January regression (20 obs, 9 df) | b = +0.245, t = 1.24, one-sided p = 0.124 |
| most conservative one-sided p | 0.960 (Newey-West) |
| subperiod b, C = 0 dates | 1990-2007 (2003-2007 only): +0.075; 2008-2015: -0.061; 2016-2022: -0.719 |
| AR(1) of W | 0.75 raw quarterly, 0.65 standardized: Stambaugh/IVX not triggered |
| leave-one-cycle-out | b_hat negative in all six cycles that hold sample origins (-0.30 to -0.14) |

Pass components: none of OOS R-squared > 0, Clark-West p < 0.05, b > 0, conservative p < 0.05, all subperiod
signs positive, LOCO survival, t > 3.0 is met. Holm across the registry is not evaluated here.

## Findings about the data that the card left open

1. The first-decile series starts in 2000Q1, so W starts in 2001Q1. Subperiod "1990-2007" contains 2003-2007 only.
2. Published values **are** revised for 2000Q1-2002Q4: the first prints differ from the current LABSTAT file in all
   12 quarters (by 1-3 dollars), and in no quarter after that. The release of 2003-04-17 states that all data were
   revised back to January 2000. The primary run uses first prints and switches those 12 quarters to the revised
   levels for decision dates after 2003-04-17. Using first prints throughout or LABSTAT throughout changes b_hat by
   less than 0.01.
3. The 2013Q3 release came on 2013-11-01, after the 2013-10-31 decision date, so that date carries 2013Q2.
4. Payrolls and unemployment are current-vintage values timed by real release dates (no first-print archive is
   stored for them).

## Sensitivity to judgment calls

All 32 judgment calls are listed in `metrics.json -> judgment_calls`; `sensitivity_to_judgment_calls` re-runs the
whole pipeline for twelve of them. The one that matters:

| burn-in of the z-score (quarterly W values) | first date | n | first OOS origin | oos_r2 | CW p | b_hat | NW t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 (smallest at which an SD exists) | 2001-07-31 | 86 | 2011-07-29 | +0.029 | 0.034 | -0.253 | -2.35 |
| 4 | 2002-01-31 | 84 | 2012-01-31 | +0.025 | 0.036 | -0.253 | -2.25 |
| **8 (primary)** | 2003-01-31 | 80 | 2013-01-31 | -0.045 | 0.760 | -0.210 | -1.75 |
| 12 | 2004-01-30 | 76 | 2014-01-31 | -0.041 | 0.797 | -0.211 | -1.70 |

With a short burn-in the augmented model beats the baseline out of sample at the 5 percent level, but it does so
with a negative coefficient, so the registered pass rule (b > 0) fails in every variant. If the original used a
different burn-in, expect n_decision_dates, first_oos_origin, n_oos and the sign of oos_r2 to differ from this run.

Other variants (core CPI unrounded, NW lag 8 or 12, forward-spread factor on spreads only or on a longer
history, exact-calendar t+12m, same-day releases, earnings vintage) leave oos_r2 between -0.046 and -0.027 and
b_hat between -0.225 and -0.194. The January estimate stays positive and insignificant in all of them
(p from 0.09 to 0.50).

## Limits

- 80 overlapping quarterly observations and 11 parameters; the January regression has 9 degrees of freedom and
  the subperiod regressions 10 to 22. Subperiod and leave-one-cycle-out January numbers are point estimates with
  very little information (one LOCO January regression has 1 degree of freedom and is meaningless).
- Hodrick 1B is adapted to a maturing bond through an exact four-quarter decomposition of rx12 (judgment call J25);
  the intermediate maturities come from the Svensson parameters, where the GSW fit is least reliable.
- The forward-spread factor is a generated regressor; no correction is applied.
- The minimum-detectable-effect simulation named in the card's preconditions is not replicated here.
- The comparison with the original is left to the lab's code; this folder contains no number from the original.
