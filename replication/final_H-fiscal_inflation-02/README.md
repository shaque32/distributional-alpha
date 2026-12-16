# Final replication: H-fiscal_inflation-02 (frozen confirmatory test C2)

Independent end-to-end implementation of the registered test, written from the registry entry only
(registry row, frozen card, frozen mapping, the frozen C1 card it references, `governance/policy_cycles.yaml`)
and the official raw files under `data/raw_ro`. No original or shadow code, outputs, reviews or reports were read.
No network access. All result numbers are in `metrics.json`; this file contains none.

## Run

```
python3 -I replication/final_H-fiscal_inflation-02/run.py /tmp/final/H-fiscal_inflation-02
python3 -I replication/final_H-fiscal_inflation-02/compare.py <reference_metrics.json>   # deltas, computed in code
```

Needs Python 3.13 with numpy and pyyaml only. scipy/statsmodels are not used; the Student-t
tail is computed in `stats.py` and checked against reference values.

## Files

| file | content |
|---|---|
| `run.py` | panel construction, walk-forward, inference, leave-one-cycle-out, verdict, writes `metrics.json` and `panel.csv` |
| `rt_data.py` | raw-file loaders, holdout guard, release-archive parsers, real-time lookup, sha256 check against `data/MANIFEST.csv` |
| `stats.py` | OLS with rank handling, Newey-West, Clark-West, Student-t tail |
| `judgment_calls.json` | every place the card was not specific and the reading used; written before the first run and embedded in `metrics.json` |
| `compare.py` | flattens a reference metrics file and this one and writes deltas (coefficient, SE, OOS R-squared, counts) |
| `metrics.json` | all results |
| `panel.csv` | the decision-date panel (development sample only) with the publication basis of each input |

## Holdout

The window approved at Gate 3 is empty, so only the development sample is used. Loaders drop a line before its
value is parsed when its date is past the cutoff: yields after 2023-12-31, predictor reference periods after the
last development origin, and release-archive entries dated 2024-01-01 or later. `metrics.json: holdout` records
the latest dates parsed.

## What is computed

1. **Precondition (before any yield data are loaded).** CE annual releases with a documented publication date are
   read from the stored BLS archive index and matched to LABSTAT quintile tables. The code counts the
   non-overlapping origins they support and records status, documented dates, and survey years that have no
   documented date (never used). See `metrics.json: preconditions`.
2. **Predictor.** `q = sum_k (w_k,Q1 - w_k,Q5) * pi_k` over the frozen groups plus the residual, with shares from
   the latest documented CE table published before the decision date and 12-month NSA CPI-U changes from the
   latest CPI release before the decision date. `K = 1` when the latest published 12-month core change exceeds 3.0.
3. **Target.** `rx12(t) = 2*y2(t) - y1(t+12m) - y1(t)` from the stored GSW file, last business day of January,
   April, July and October.
4. **Baseline.** C1 baseline (constant, lagged non-overlapping rx12, 2y-3m slope, recursive forward-spread factor,
   payroll growth, unemployment, headline and core CPI, median weekly earnings growth, K) plus 12-month energy CPI
   change and gap*K.
5. **Test.** Expanding walk-forward from the first origin whose training window holds ten non-overlapping K=0
   origins with realised targets; OOS R-squared of adding {q, q*K}; one-sided Clark-West with Newey-West (6 lags).
6. **Coefficients.** Newey-West, Hodrick-type and January non-overlapping standard errors, one-sided p-values, the
   most conservative p for each sign condition, and an IVX-type sign check.
7. **Leave-one-cycle-out** over `governance/policy_cycles.yaml`.
8. **Verdict** against the card's threshold, including Holm over the registry rows and the card's wording for a
   pass of only the unweighted mechanism (auxiliary walk-forward without q).
9. **Sensitivity (not the headline).** The same test on the alternative reading of "Development sample as C1"
   (`sensitivity_sample_reading_B`).

## Known limits

- Payroll employment and the seasonally adjusted unemployment rate are current-vintage values placed on real-time
  release dates; first prints are not in the raw store. NSA CPI-U and CPS weekly earnings levels are not revised.
- CE tables are the current LABSTAT vintage. The archive index documents when each annual release came out, not
  which tables it carried.
- K = 1 on few development dates, so the q*K coefficient, the forecasts at K = 1 origins and the January regression
  rest on a handful of observations (`primary.K1_dates`, `primary.n_dates_core_within_0p05_of_threshold`).
- The Hodrick-type and IVX-type estimators are adaptations for an ageing-bond 12-month return sampled quarterly;
  the exact constructions are in `judgment_calls.json` (`inference_methods`).
