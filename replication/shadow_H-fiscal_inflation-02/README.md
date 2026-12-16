# Shadow replication: H-fiscal_inflation-02 (C2)

Independent implementation of the registered C2 test on the development sample, written from the registry row,
the frozen card, the frozen mapping, `governance/policy_cycles.yaml`, the frozen C1 card (which the C2 card
refers to for target, sample, baseline, regime and test) and the stored official raw files only. The original
`src/`, `experiments/`, `tests/`, `audit/`, `research/` and `reviews/` were not read. No network use.

All result numbers live in `metrics.json`; this file states none.

## Run

```
# environment (offline, from the clone's lockfile, placed inside this folder)
cd /tmp/shadow/H-fiscal_inflation-02
UV_PROJECT_ENVIRONMENT=$PWD/replication/shadow_H-fiscal_inflation-02/.venv \
  uv sync --offline --frozen --no-install-project --no-dev

cd replication/shadow_H-fiscal_inflation-02
.venv/bin/python build_panel.py   # raw files -> panel.csv, build_log.json, ce_share_differences.csv
.venv/bin/python run_test.py      # panel.csv -> metrics.json, oos_forecasts.csv
.venv/bin/python verify.py        # estimator cross-checks against statsmodels -> verify.json
```

## Files

| File | Content |
| --- | --- |
| `build_panel.py` | Loaders with real-time gating; builds q, K, baseline terms and the target per decision date |
| `run_test.py` | Walk-forward, OOS R-squared, Clark-West, coefficient inference, IVX, leave-one-cycle-out, precondition |
| `verify.py` | Checks Newey-West, the January regression and Clark-West against statsmodels |
| `judgment_calls.json` | Every choice made where the cards were not specific (written before the test was run) |
| `metrics.json` | All results, plus the judgment calls and the precondition block |
| `panel.csv` | One row per decision date: target, predictors, reference periods and release dates used |
| `oos_forecasts.csv` | Baseline and augmented forecasts at each out-of-sample origin |
| `build_log.json` | Series ids, documented release-date coverage, fallbacks used, K = 1 dates |
| `ce_share_differences.csv` | Q1 minus Q5 expenditure-share differences by CE reference year |

## Holdout discipline

Every loader drops observations dated 2024-01-01 or later, and release-archive entries dated 2024-01-01 or
later, while parsing; they never reach a data frame. The sample is every decision date whose target is realized
by 2023-12-31 (last origin 2022-10-31). `run_test.py` asserts this before estimating.

## Real-time rule

Each decision date uses the latest reference period whose release date is strictly earlier than the decision
date. Release dates come from the stored BLS archive pages (CPI, Employment Situation, Usual Weekly Earnings,
Consumer Expenditures). Where a reference period is older than the archive page, publication is assumed 45
calendar days after the end of the reference period; `build_log.json` lists the decision dates affected. CE
weights use documented release dates only, with no lag assumption. `panel.csv` records, per decision date, which
reference period and release date each input used.

## Precondition

`metrics.json -> precondition` holds the check of documented CE publication dates: the first documented release,
the first decision date it allows, the number of non-overlapping (annual) origins, and three caveats (the
archive documents the news release rather than the quintile tables themselves; reference years 1994 and 1995
have no documented date; values are the current flat-file vintage).

## Specification as implemented

- Target: `rx12(t) = 2*y2(t) - y1(t+12m) - y1(t)` from SVENY02 and SVENY01, in percent.
- Predictor: `q = sum_k (w_k,Q1 - w_k,Q5) * pi_k` over food at home, household energy, motor fuel, rent of
  primary residence and the residual (weight 1 minus the four shares; CPI all items less food, shelter and
  energy), with 12-month NSA CPI-U changes. `K = 1` when the 12-month NSA core change is above 3.0.
- Baseline: constant, rx12 lagged twelve months, 2-year minus 3-month zero-coupon slope, forward-spread factor
  re-estimated in each training window, 12-month payroll growth, unemployment rate, 12-month headline and core
  CPI, 4-quarter growth of median usual weekly earnings, K, 12-month energy CPI change, unweighted gap times K.
- Augmented: baseline plus `q` and `q*K`. OLS.
- Walk-forward: expanding; first origin is the first decision date with ten non-overlapping K = 0 origins with
  realized targets in the training window.
- Inference: Clark-West with a 6-lag Newey-West variance; coefficients under Newey-West (6 lags), a Hodrick
  1B-type estimator and the non-overlapping January regression, with the most conservative reported; IVX for
  signs; leave-one-policy-cycle-out.

`judgment_calls.json` gives the detail behind each line, including two ambiguities that move the design
materially (how K treats a core change that rounds to 3.0, and whether the unweighted gap enters in levels).
`run_test.py` has switches for those two alternatives. They were not run: the card counts alternatives as
trials, so running them is a decision for the lab, not the replicator.
