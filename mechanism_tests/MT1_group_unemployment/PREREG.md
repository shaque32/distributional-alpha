# MT1 pre-registration: do group unemployment rates lead the headline rate?

Written 2026-12-17 before any outcome data for this test was fetched. Committed and pushed before the fetch.

## Status and scope

- Owner instruction (project chat, 2026-12-17): run the free thesis test as a backtest.
- This is a **mechanism test**. It has no traded outcome, so under `closeout/REOPEN.md` item 9 it takes no slot.
  The programme ledger stays at `5` trials, slots 4 and 5 stay reserved, the sealed holdout is not touched, and
  `governance/reopen.yaml` is not written by the lab. The test is counted here as mechanism test number `1`.
- A pass does not license a trade. It licenses collecting first-print and consensus data, nothing else.

## Hypothesis

A rise in the unemployment rate of less-educated or Black workers, relative to the headline rate, over the last
three months predicts next month's change in the headline rate, beyond the headline's own recent changes and season.

## Data (all from the BLS public API v1, no key, public domain)

| Role | Series | Description |
|---|---|---|
| Headline | LNU04000000 | Unemployment rate, 16 and over, not seasonally adjusted |
| Signal 1 | LNU04027659 | Less than a high school diploma, 25 and over, not seasonally adjusted |
| Signal 2 | LNU04000006 | Black or African American, 16 and over, not seasonally adjusted |
| Placebo | LNU04000091 | Ages 35 to 44, not seasonally adjusted |

Not seasonally adjusted series are used because they are not revised by later seasonal re-estimation, which would
leak future data into a backtest. Seasonality is handled with calendar-month dummies estimated only on past data.
Fetch window: 1992-01 to 2023-12. Nothing dated 2024-01 or later is fetched.

## Design

- Target: `y[t+1] = u[t+1] - u[t]`, headline, percentage points.
- Signal: `s[t] = mean over k = 0, 1, 2 of (dg[t-k] - du[t-k])`, where `dg` is the group's monthly change.
- Benchmark model M0: 12 calendar-month dummies for the target month, plus `du[t]`, `du[t-1]`, `du[t-2]`.
- Test model M1: M0 plus `s[t]`.
- Excluded: any observation whose target month or signal window touches 2020-03 to 2021-12, and any month with a
  missing print.
- Out-of-sample scheme: expanding window, first forecast for target month 2000-01, last 2023-12, coefficients
  re-estimated every month on past data only.
- Statistic: Clark-West adjusted mean-squared-error z, one-sided, for M1 against M0.
- Effect size: partial correlation `rho` between `y[t+1]` and `s[t]` given M0, on the full sample, with a one-sided
  `95` percent upper bound by the Fisher transform.

## Outcomes (fixed now)

- **PASS**: for at least one of the two signals, Clark-West z is at least `3.0`, the full-sample coefficient on the
  signal is positive, the placebo's z is below `2.0`, and the signal's z exceeds the placebo's.
- **CLEAR FAIL**: the upper bound on `rho` is below `0.20` for both signals.
- **INCONCLUSIVE**: anything else.
- `0.20` is the smallest effect of interest: the scoping review put the plausible range at `0.05` to `0.15`, and
  at `0.15` a market proof on 12 releases a year would take about 11 years, so anything under `0.20` is of no
  practical use.

## Power check (run on synthetic data only, before the fetch)

`power_check.py` simulates the exact pipeline on synthetic series with the planned sample size and a planted `rho`.
The gate passes only if all three hold:

1. False pass rate at `rho = 0` is at most `0.005`.
2. Probability of a CLEAR FAIL at `rho = 0` is at least `0.80`.
3. Probability of a PASS at `rho = 0.30` is at least `0.80`.

Power at `rho = 0.15` and `0.20` is printed for honesty; it is not part of the gate. If the gate fails, the outcome
data is not fetched and the test is recorded as not run.

Departure from the trading power gate, stated plainly: the lab's trading gate asks for power at the plausible
effect. This test would fail that gate at `0.15`. It is run because it is a mechanism test with a three-way outcome,
where a CLEAR FAIL is as informative as a PASS.

## Untouched period

2024-01 to 2026-11 is not fetched. It is opened only if the result is PASS, as a single confirmation with the same
code, and needs a positive Clark-West z to confirm. With about 34 months it cannot reach z of 3 by itself.

## What this backtest cannot judge

- The **first-print** headline rate and the **consensus surprise**. BLS archive pages refuse this environment's
  requests and no free consensus history exists. A PASS here means "predicts the change", not "predicts the surprise".
- Whether a prediction-market price already holds the signal. That needs market data the lab may not pull.
- Jobless claims are not in the benchmark, because the claims host is not on the fetch allowlist. A PASS would have
  to survive claims before it meant anything.

## Disclosure

While testing API access, one unfiltered response showed the seasonally adjusted headline rate for five months of
2026. Those values are in the untouched period and are not used.
