# Quant developer: RESULT (development stage, version 1)

- **Worker:** Claude Opus 5.5 (`claude-opus-5-5`), 2026-12-21, one pass, no independent replication.
- **Effort:** the directive asks for "Opus, high". The launcher ran this session at a lower setting, so it was
  not "high".
- **Data:** no real outcome was opened (no prices, returns, volumes, corporate actions, delistings or cash
  rates). Real inputs are the NYSE calendar and the wage metadata only. Everything outcome-like is synthetic, in
  files named `SYNTHETIC_*`.
- **Not read:** `/home/user/distributional-alpha`, earlier threads, the network.

## Bottom line

- **Code is ready, results do not exist.** The pipeline is built and frozen: split, access guard, dated joins,
  B/C/diagnostic ridge, two cash ledgers, reconciliation, inference, capacity bounds and a synthetic rehearsal.
  **Real development results do not exist.** They need the event manifest (SEC contact), a cleared price source
  and a cleared cash benchmark.
- **Tests:** 57 of 57 pass (`out/pytest_output.txt`).
- **Synthetic, planted S x G = 0.04:**
  - the S x G coefficient is positive at every refit (mean 0.0337);
  - C beats B on forecast MSE (month-clustered t = 12.9);
  - C - B = **+$233.68**, paired block-bootstrap t = 4.49 (notional mode).
- **Null:** |coefficient| is 0.0003. C - B is $0.00, because neither ledger trades.

| Monte Carlo (20 seeds each, SYNTHETIC) | Forecast t >= 2, C better | Paired dollar t >= 2 |
|---|---|---|
| Null, frozen costs | 0/20 | 0/20 (17/20 identical holdings) |
| Null, zero-commission sensitivity | 0/20 | 1/20 |
| Weak plant (0.01) | 19/20 | 5/20 notional, 0/20 whole-share |
| Strong plant (0.04) | 20/20 | 20/20 notional, 19/20 whole-share |

**Structural findings (hold before any outcome):**

1. **Costs dominate a $15.625 slot.** The $0.35 IBKR Tiered minimum makes the stressed round trip 7.3%, 7.9% or
   10.0% of notional at half-spreads of 0.1%, 0.3% and 1%. A forecast must clear that to trade.
2. **At most 14 positions, not 16.** Sixteen $15.625 slots already use the $250 cap. With the incurred entry
   cost and the exit-cost reserve, a position needs $16.769, so 14 fit (unit test).
3. **Every dev position is non-executable.** The dev window ends 2019-03-28, before fractional shares
   (2019-11-25), so all notional positions are flagged. In whole-share mode, 68% of synthetic candidates could not
   buy one share. (Synthetic prices; illustrative.)
4. **S x G overlaps B early.** The R^2 of z(S x G) on B's columns, which include industry slopes on S, falls by
   refit year: 0.95 (2013), 0.85, 0.71, 0.62, 0.50, 0.34, 0.30 (2019). With only one or two G vintages per
   industry, B absorbs most of S x G. This uses real G and synthetic S; real S will change the values.

## 1. Split (`split.json`)

- **Eligible dates:** the recommended history's usable sessions, 2012-03-27 to 2022-03-30, giving **2,520**.
- **Discrepancy:** the archivist counts 2,519. Their calendar closes 2021-12-31, which was a session: New Year's
  Day fell on a Saturday and was not observed. So the M2020 window has 253 sessions.
- **Holdout:** whole windows M2018-M2020, from **2019-03-29**: 758 sessions, **30.08%**. The two-window option
  would be 20.0%.
- **Also sealed:** 2022-03-31 to 2023-12-31, and everything from 2024-01-01.
- **Dev:** 1,762 sessions. The M2011 window is warm-up. Trading runs 2013-04-01 to 2019-03-28 (1,510 sessions).
- **Purge:** events whose holding window touches the holdout are dropped (1,892 synthetic events).
- **Prior seal:** the prior study's protected windows are unknown and must be added if any lies earlier.

## 2. Access guard (`guard.py`, `loaders.py`, `tests/test_guard.py`)

- **When it refuses:** every loader declares a date range and a data class. In the dev phase, a range touching
  2019-03-29 or later raises before the fetcher, cache read or file open. Tested with spies.
- **Files:**
  - files need a range sidecar with a sha256; a file with no sidecar is refused;
  - a file whose declared range touches protection is refused even for a safe sub-request, so it is never
    filtered;
  - a file whose content contradicts its sidecar is refused whole (`MixedFileError`).
- **Wage partition:** `grid.csv` was split once into single-release files (`out/wage_by_vintage/`). This used an
  input-only phase that enforces just the 2024 seal; the archivist had already read these rows. The dev loader
  opens M2003-M2017 and refuses M2018-M2022 unopened.

## 3. Dated joins (`joins.py`, `tests/test_joins.py`)

- **Lock rule:** the latest vintage whose 10:00 ET release is strictly before the usable time.
  - On 2016-03-30, announcements at 09:30, 09:59 and 10:00 lock M2014; 10:01 and 16:05 lock M2015.
  - The 09:30 case enters 2016-03-31; the 16:05 case enters 2016-04-01.
  - The Good Friday release (2013-03-29, 16:05) reacts 2013-04-01.
- **Four-digit codes only:** `452000`, `4450A1` and six-digit codes are rejected.
- **G check:** G recomputes from D for more than 700 unchanged-chain cells, to within 2e-6.

## 4. Models (`model.py`)

- **Fitting:** expanding ridge, refit monthly and at each wage window, using only labels that ended before the
  refit.
- **Transforms per window:** 1/99% clip, then z-scores; interactions from centred mains. The intercept is
  unpenalised.
- **Industry terms:** effects and S-slopes are built with a block Gram matrix, tested equal to the dense design.
- **Penalty:** alpha is chosen once per wage window by a purged forward-chaining 80/20 inner split, with the same
  rule for each model.
- **Diagnostic D:** C minus S x G, forecasts only.
- **No lookahead:** a test perturbs future labels and features and shows earlier forecasts unchanged.

## 5. Ledgers (`ledger.py`)

- **Rules implemented:** stressed cost applied once; ranking with issuer ties; one position per issuer;
  cumulative and annual $250 budgets; T+3/T+2 settlement; cash accrual; dividends; delistings (missing
  performance return = -100%); shared missed fills; notional and whole-share modes.
- **Reconciliation residual:** at most 1e-8 in tests.
- **Synthetic strong plant, notional:**

| | B | C |
|---|---|---|
| Positions | 82 | 264 |
| Above cash | $46.95 | $273.11 |
| Costs | $102.48 | $334.35 |
| Max drawdown | $23.60 | $16.91 |

- **C - B = $233.68.** That is +$285.92 C-only gains, -$84.90 C-only losses, +$39.50 avoided losses, -$12.33
  missed gains and +$5.48 interest.
- **Decisions:** 254 changed, 12 displacement pairs.

## 6. Inference (`inference.py`)

- **Method:** circular moving-block bootstrap of daily C - B, including idle days, block 40 (with 20 and 60 as
  sensitivity).
- **Cluster t:** CR1, by industry-vintage, issuer, date, sector and parent.
- **Thresholds:** 2.00 / 2.33 / 2.58; an 11th version is refused.
- **Power from the paired SE (synthetic plant):** crossing t = 2 needs $17.36 a year; 80% power needs $24.67 a
  year.
- **Forecast comparison:** paired MSE and monthly rank IC.
- **Referee caution:** under the null, C was significantly *worse* (|t| >= 2) in 5 of 20 runs and never better.
  Either the extra columns carry an out-of-sample cost, or the month-clustered SE is optimistic.

## 7. Capacity on the real calendar (`out/capacity_*`)

These are **metadata bounds on completed 20-session positions, not event counts.** They assume an event every
session.

| Window | Sessions | K = 16 | One event per session | With settlement | K = 14 | Slots for 1,000 |
|---|---|---|---|---|---|---|
| Dev | 1,762 | 1,408 | 1,394 | 1,280 | 1,232 | 12 |
| From 2013-04-01 | 1,510 | 1,200 | 1,194 | 1,104 | 1,050 | 14 |

- **By year:** 192 positions in each full year; 1,000 within a single year would need 84 slots.
- **Bunching:** announcements fall only in four seasons of L sessions, starting 14 days after quarter end.
  - L <= 20: 384 positions (336 at K = 14), and 42 slots needed for 1,000.
  - L = 30-40: 768 positions.
  - Offsets of 7 and 21 days are in `capacity_bunching_sensitivity.csv`.
- Reaching 1,000 depends on bunching; positions are not independent bets.

## 8. Synthetic panel (`out/synthetic/`)

- **Panel:** 80 real dev industries x 8 synthetic issuers, quarterly 2011-2019, on the real calendar and real wage
  joins.
- **Counts:** 23,040 generated; 18,580 with G; 16,688 after the purge; 14,177 forecast.
- **Return model:** excess = 0.01 zS + beta x zS x zG + reaction + industry effect, plus a market factor and
  noise.

## 9. Frozen spec

- **Hashes:** `FROZEN_SPEC.md` sha256 `bfae70ca…`; code manifest `c2f5a73c…`; split `08f6a50c…` (all in
  `spec_hash.txt`).
- **Prior:** S x G is positive.
- **Trial ledger:** version 1, no outcome access. The prior record (a07a3b1f…) is unavailable. If it counts as a
  version, the threshold is 2.33. Unknown history blocks clearance.

## Remaining

1. **Event manifest.** Needs `SEC_UA` and the `events` resume commands, then hashing into the spec.
2. **Cleared prices.** Must cover exits, corporate actions and delisting returns. The size, momentum, reaction
   and spread features also depend on them.
3. **Open-fill rule.** Until it is established, report forecast only and mark profit "unmeasured".
4. **Cash benchmark.** Its source needs clearance.
5. **Director decisions:** prior seal and versions, S basis, whether a 10-Q counts as first availability, and
   FSDS 2023q4.

## Reproduce

```
cd /home/user/wgt/dev; PY=/home/user/wgt/events/.venv/bin/python
$PY -I src/run_partition_and_split.py; $PY -I -m pytest -v tests
$PY -I src/run_capacity.py; $PY -I src/run_synthetic.py --mc 20   # ~12 min
find src tests -name '*.py' | sort | xargs sha256sum | sha256sum   # = code manifest hash
```
