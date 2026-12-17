# MT1 result: CLEAR FAIL

Run 2026-12-17 against `PREREG.md` (committed and pushed before any data was fetched). Numbers are in `result.json`.

| Signal | Clark-West z | Full-sample coefficient | Partial correlation | Upper `95` percent bound |
|---|---|---|---|---|
| Less than high school | `0.77` | `0.067` | `0.078` | `0.166` |
| Black | `-0.94` | `-0.038` | `-0.044` | `0.046` |
| Placebo, ages 35 to 44 | `1.90` | `0.268` | `0.133` | `0.220` |

- Sample: `354` usable months, 1992 to 2023; `262` out-of-sample forecasts from 2000.
- Verdict rule: both thesis signals have an upper bound below `0.20`, so the result is CLEAR FAIL.
- Neither thesis signal comes near z of `3.0`. The Black-rate signal has the wrong sign.
- The placebo did better than both thesis signals. Whatever small lead exists in group rates is not specific to
  disadvantaged groups, which is what the thesis needed.

## What this closes

Unemployment-rate contracts as a thesis-based path: the relative moves of less-educated and Black unemployment do not
predict next month's headline change in any useful size. The untouched period (2024 onwards) stays unopened, because
it is opened only after a PASS.

## Limits, stated plainly

- This tests one construction of the signal (three-month relative change). The design was fixed in advance and is not
  re-specified after the result.
- The headline here is the not seasonally adjusted rate with month dummies, not the first-print seasonally adjusted
  rate that contracts settle on. A fail on the cleaner, unrevised series makes a pass on the settled series unlikely
  but does not strictly rule it out.
- Group rates are noisy survey estimates; a true lead could be hidden by sampling error. That would also make it
  unusable in practice.

## Deviation from the pre-registration

- Data source: the BLS public API refused requests (shared daily limit), so the same four series were read from the
  BLS LABSTAT flat file `ln.data.1.AllData`, streamed and filtered so that nothing after 2023-12 was stored. Series,
  window, code and thresholds are unchanged. The BLS-approved contact was supplied at run time and is not in the repo.

## Counting

Mechanism test number `1`, outcome CLEAR FAIL. No slot used. Programme ledger unchanged at `5` trials; sealed holdout
untouched; `governance/reopen.yaml` not written.
