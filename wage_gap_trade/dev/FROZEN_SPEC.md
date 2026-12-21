# FROZEN SPECIFICATION: Does the Wage Gap Improve the Trade? (development stage, version 1)

Frozen on 2026-12-21 by the quant developer (Claude Opus 5.5, `claude-opus-5-5`), before any real outcome was
opened. None has been opened: no price, return, volume, corporate-action or cash-rate observation has been read.
The sha256 of this file is in `spec_hash.txt`. Any edit to this file or to the code listed in
`out/code_sha256.txt` makes a new version that must be entered in the trial ledger (section 10).

## 1. Question and expected sign

Two forecasters see the same operating news S and the same initial market reaction. Forecaster C also sees how
the industry's lower-tail wage gap G has changed. The question is whether C's $3,500 cash account earns more than
B's over 20-session holds after costs.

**Economic prior, preregistered and kept:** the S x G coefficient in C is **positive**. G > 0 means pay at P10 has
fallen behind the median relative to the last three years. Under this prior, low-wage labour cost pressure is
easing, so an earnings improvement (S > 0) is more persistent and an earnings deterioration less likely to reverse.
G < 0 (lower-tail compression, for example from minimum-wage increases) signals cost pressure that makes good
news less persistent.

The prior study's sign was not available to this worker. If it differs, the director must log the difference
(section 12). A development pass with C beating B but a negative S x G coefficient is reported as **inconsistent
with the prior**. It does not count as support. This is an employer-side test. It does not address household
liquidity or causality.

## 2. Sources and versions (sha256)

| Input | File | sha256 |
|---|---|---|
| Frozen wage history | `/home/user/wgt/wage/grid.csv` (`eligible_recommended`, `G_recommended`) | 5b33499c3c9d300864091177a497eb07048db2070915870c54dcd20dea3bd211 |
| Release times | `/home/user/wgt/wage/release_dates.csv` (all 10:00 ET) | 35b796077cad935960b72802d256a4fc5a8841236d798458798571e5e66d0a91 |
| G windows | `/home/user/wgt/wage/vintage_windows.csv` (variant `recommended`) | 08cf3337e5bf52d5f581411e8bae92a5f6884f514fb9bfc52f85cbfe7716cafd |
| NYSE sessions | `/home/user/wgt/events/out/nyse_sessions_2003_2023.csv` | 6f31316f0297015fc91dc869891343879f65d13829166d20777eb9912e6b92d8 |
| Calendar code (imported) | `events/scripts/wgtevents/nyse_calendar.py` | 89fcff88560f1315d07485d956024a6c6eed6af9079d6ace39ea6a8e8aecb142 |
| Schedule code (imported) | `events/scripts/wgtevents/schedule.py` | 5d90b324e3902e34ff519bce37f99552a627d818627045a794f33b0d9ca8248d |
| Capacity code (imported) | `events/scripts/wgtevents/capacity.py` | e04621679ae73fd92fc0ee05d00ea955ac8721f31f2bdb0b3a585a874cb81fae |
| Split | `/home/user/wgt/dev/split.json` | 08f6a50c01e863c032d369bf275f96a6acf659b718edc56a58320cb4c23f40c9 |
| Wage partition | `dev/out/wage_by_vintage/MANIFEST.json` | ed8f0601ede2242612483c38c7779effd76d67801a53e3655ba3b172de52d6f3 |
| Code manifest | `dev/out/code_sha256.txt` (sha256 of every file under `dev/src` and `dev/tests`) | c2f5a73cf622dd1906e57de320a573a73576ead7af3eebdc7bcc5fc9bee0e1d7 |
| Event manifest | not yet built: needs the owner-approved SEC contact (`events/RESULT.md`) | to be hashed before any outcome is opened |
| Prices, corporate actions, delistings | **no source cleared** (`rights/RESULT.md`) | n/a |
| Cash benchmark | 3-month Treasury bill, investment basis (H.15 / Treasury daily bill rates); source not yet cleared | n/a |

## 3. Event manifest (one row per event, hashed before outcomes)

Each row has these fields:

- `event_id`, `issuer_id` (CIK), `parent_id`;
- `industry` (one supported four-digit NAICS group), `vintage` (locked wage vintage), `G`, `W`, `D`;
- `usable_et`, the earliest verified availability: min(8-K Item 2.02 acceptance, periodic-filing acceptance), as
  set out in `events/RESULT.md`;
- `reaction_session`, `entry_date`, `exit_date`, `entry_idx`, `exit_idx`;
- `S`, `LI`, `size`, `mom`, `react`, `exp_half_spread`;
- `block` (warm-up, dev or holdout), and `status` with its exclusion reason.

The event researcher's exclusion log and filter counts are part of the manifest.

## 4. Eligibility rules

1. **Universe.** Domestic, exchange-listed, nonfinancial operating companies, including later exits, with the
   screens in `events/scripts/wgtevents/filters.py` and `listing.py`, applied to attributes known before the
   event.
2. **Industry.** Exactly one supported four-digit NAICS group, from pre-event codes and dated segment evidence.
   Three-digit series (for example 452000), OES aggregates and six-digit codes are never matched
   (`joins.norm_industry`).
3. **S.** S = (OpInc_q - OpInc_{q-4}) / Rev_{q-4}, using quarterly GAAP operating income and the same fiscal
   quarter one year earlier. S is defined only when Rev_{q-4} > 0. Excluded: noncomparable periods (fiscal-year
   change, missing quarter, amended-only values) and missing values. The basis is the comparative column, as in
   `events` decision 2.
4. **Wage lock.** Use the latest May vintage whose 10:00 ET release is **strictly before** `usable_et`. A 09:30 or
   10:00 announcement on a release day uses the previous vintage. A 10:01 or 16:05 announcement uses the new one.
   The event is eligible only if that row has a recommended G (M2011 to M2020).
5. **Timing.** The reaction session is the first session whose open is at or after `usable_et`. Entry is at the
   next session's open (day 1). Exit is at the close of day 20 (`wgtevents.schedule`).
6. **Complete rows.** An event missing any B or C feature is excluded from both models, so the rows are
   identical.

## 5. Split, purge and access

- **Eligible dates.** The usable sessions of the recommended history: 2012-03-27 to 2022-03-30, **2,520
  sessions** on the cross-checked NYSE calendar. The archivist reports 2,519 because their calendar drops
  2021-12-31, a session.
- **Holdout.** The whole windows M2018, M2019 and M2020, from 2019-03-29 to 2022-03-30: 758 sessions,
  **30.08%** of eligible sessions. Removing M2018 would bring the share below 30%. Also sealed: 2022-03-31 to
  2023-12-31 (after the history, inside the tail) and everything from 2024-01-01.
- **Dev.** M2011 to M2017, from 2012-03-27 to 2019-03-28: 1,762 sessions.
- **Warm-up.** The M2011 window (2012-03-27 to 2013-03-28) is training only. Trading and forecast evaluation run
  from 2013-04-01 to 2019-03-28 (1,510 sessions).
- **Purge.** Drop any event whose reaction, entry, holding days or exit fall on or after 2019-03-29. Training
  labels must end before each refit date.
- **Access guard** (`src/wgtdev/guard.py`):
  - Every loader declares its date range and data class.
  - Any range touching 2019-03-29 or later is refused before any fetch, cache read or file open.
  - Files need a sidecar declaring their range. A file with no sidecar, a protected range or mixed content is
    refused whole, never filtered.
  - The wage grid was partitioned once into single-release files, an input-only step under the 2024 seal. The dev
    loader opens only M2003 to M2017.
- **Prior seal.** The prior study's protected windows are unknown. They must be added before outcomes if any lies
  before 2019-03-29.

## 6. Features and models

- **Features:** S, W = ln P50, and the following:
  - LI = ln(employees / trailing-four-quarter revenue in $M), from the latest 10-K accepted before `usable_et`;
  - size = ln(market capitalisation at close s), where s is the last session closing before `usable_et`;
  - mom = close(s-21) / close(s-252) - 1;
  - react = total return from close s to the close of the reaction session;
  - exp_half_spread = half the Corwin-Schultz spread estimate over the 20 sessions ending at the reaction
    session, clipped to [0.0005, 0.05].
- **B:** expanding-window ridge on S, W, SW, LI, size, mom, react, plus industry dummies and industry slopes
  (dummy x zS). **C:** identical rows, transforms and estimator, plus G and SG. **Diagnostic D:** C minus SG only.
  D produces forecasts only and is never traded.
- **Transforms,** fitted inside each training window:
  1. Clip each main variable to the window's 1st and 99th percentiles, then z-score it.
  2. Form SW = (S-mS)(W-mW) and SG = (S-mS)(G-mG) from the clipped, centred mains, then z-score them.
  3. The intercept is not penalised.
- **Label:** (exit close value + dividends) / entry open - 1, minus the cash return over the same sessions.
  Delisting is handled as in section 7.
- **Refits:** at the first session of each month and of each wage window. Training uses events with exit_date
  before the refit date. A forecast uses the latest refit on or before its entry date. The minimum is 200
  training rows.
- **Penalty:** lambda = alpha x n_train. Alpha comes from {1e-4, 1e-3, 1e-2, 1e-1, 1, 10} and is chosen once per
  wage window.
  - The choice uses one forward-chaining split of the training rows: the earliest 80% of decision dates fit, the
    rest validate, and fit labels are purged at the cut.
  - The criterion is minimum validation MSE, with ties going to the larger alpha.
  - The same rule is applied separately to each model's own columns.
- **Reported each refit:** the S x G coefficient, and the R^2 of z(SG) on all of B's columns. 1 - R^2 is the
  remaining S x G variation.

## 7. Execution, costs and ledgers

1. **Accounts.** Two $3,500 cash accounts (B and C). Long only. No shorts, leverage or derivatives.
2. **Entry rule.** Buy only when the forecast exceeds the stressed round-trip cost fraction. Rank by forecast
   minus cost. Ties go to the lower `issuer_id`. At most one open position per issuer.
3. **Slots.** Equal slots of $15.625 ($250/16), with at most 16 open positions.
4. **Budget for a new position.** It needs min(250 - incurred_cumulative, 250 - incurred_this_year) - sum over
   open positions of (mark + exit-cost reserve) to be at least notional + entry cost + exit cost.
   - Incurred = max(0, -realised net P&L including costs and dividends).
   - The $500 annual aggregate is enforced as $250 per ledger per year, which keeps the two counterfactual
     ledgers uncoupled.
   - With the frozen fees this admits **at most 14 concurrent positions** (unit test).
5. **Costs per side, 1.5 x applied once.** Half-spread + slippage 0.10% + commission + SEC fee on sales.
   - Commission is max($0.35, $0.0035 x shares), the IBKR Pro Tiered minimum from the 2026 snapshot. The 1%
     cap is not applied, which is conservative.
   - The SEC fee is 0.0000206 x sale value.
   - Historical schedules are unverified.
   - The same stressed cost is used for the entry threshold and charged in the ledger.
6. **Fills.** Entry at the official open is **not established** for small or fractional orders
   (`rights/broker_assumptions.md` s.3). If unresolved, trading profit is reported unmeasured or as forecast
   only.
   - Exit is at the close of day 20.
   - A missed fill is an event-level flag shared by B and C. The order is cancelled with no retry, and the next
     candidate may take the slot.
7. **Settlement and cash.** Trades settle T+3 if the trade date is before 2017-09-05, and T+2 from then. Idle
   settled cash accrues the cash benchmark at rate x calendar days / 365.
8. **Dividends, delistings and fixed expenses.**
   - Dividends are credited on the ex-date.
   - A delisted position closes at its last close x (1 + delisting return), with no commission. A missing
     performance delisting return is -100%; a missing merger return is 0.
   - Fixed expenses are $0 because no verified fee exists. They are reported separately and cancel in C - B.
9. **Executability.** The whole dev window is before IBKR fractional shares (2019-11-25), so all notional ledger
   positions are flagged non-executable.
   - The `whole` mode buys floor(15.625 / reference price) shares. A zero-share order is not executable and is
     counted.
   - Both modes are reported. Profit claims require the executable mode.

## 8. Reported quantities

- **Per ledger:** net dollars above cash, annual dollars, costs, maximum drawdown, turnover, exposure, idle days
  and positions.
- **Paired:** daily C - B P&L on all 1,510 sessions, including idle days.
- **Decision-level reconciliation** (residual must be under $0.01):
  - common positions;
  - C-only gains and losses;
  - B-only avoided losses and missed gains;
  - interest difference;
  - displacement pairs, changed decisions and the fee difference.
- **Identical holdings** mean an incremental value of exactly 0.
- **Forecasts:** paired MSE (B - C, clustered by date and by month), monthly rank IC, and the same comparison for
  B versus D.

## 9. Inference

| Item | Specification |
|---|---|
| Claim 1, "C earns money" | Daily excess P&L of C. t = mean / moving-block bootstrap SE (circular, block 40 sessions, 2,000 draws, seed 12345). |
| Claim 2, "Inequality adds money" | Daily C - B, resampled in blocks of common dates. The 40-session block keeps overlapping holdings together. Sensitivity at blocks of 20 and 60. |
| Thresholds | net t >= 2.00 for one version, 2.33 for two to five, 2.58 for six to ten. No eleventh version. Both claims must pass. |
| Dependence challenges | CR1 cluster t of signed position contributions by industry-vintage, issuer, entry date, 2-digit NAICS sector and parent (when `parent_id` is present). Market-wide moves are handled by the date blocks. Any result whose t falls below threshold under any challenge is reported as **fragile**. |
| Power | From the paired SE: the effect needed to cross t* is t* x SE, and the effect detectable with 80% power is (t* + 0.8416) x SE. Both are reported per day and per year. No assumed volatility. |

## 10. Trial ledger

| Version | Date | What | Outcome access |
|---|---|---|---|
| 1 | 2026-12-21 | This spec. Synthetic dress rehearsal only (`out/synthetic/`). | **None.** Synthetic paths are not outcomes. |

The prior study's trial record (spec hash beginning a07a3b1f) was **unavailable**. If the director counts that
study as a version, this is version 2 and the threshold is 2.33. Unknown trial history prevents clearance until
resolved.

## 11. Stopping rules

1. **Before outcomes:** stop and park if the event manifest, a cleared price source or an executable fill rule is
   missing. In that case run only the paired forecast diagnostic on any lawfully cleared labels and mark trading
   profit "unmeasured".
2. **During dev:** a ledger that hits its $250 cap opens nothing more, and its open positions run off. There is no
   respecification after outcomes: sign, horizon, wage definition, universe and costs are fixed.
3. **After dev:**
   - If either claim fails its threshold, report the full negative result and stop.
   - If both pass and the S x G sign is positive, submit for independent review. The holdout stays sealed; it
     needs separate approval and then the same sign with t >= 1.
   - Live bets (six months AND 1,000 tiny bets) are not authorised here.

## 12. Changes from the old specification and open items

- **History.** The recommended history (M2011 to M2020, 10.01 years) replaces the strict three-year count. The
  continuity judgments are in `wage/break_classification.csv`.
- **Split.** The split is new: 30.08% holdout in whole wage windows.
- **Tuning rule.** Ridge alpha uses the inner-CV rule above. The old penalty is unknown.
- **Wage lock.** The lock is strict-before at 10:00 ET.
- **Size and budget.** $15.625 slots are kept. The budget arithmetic limits concurrency to 14.
- **Unknown prior items.** The prior study's hash, its expected sign, its penalty and its protected windows could
  not be compared, because the prior folder was unavailable.
- **Decisions for the director:**
  - FSDS 2023q4 acceptance (`events`);
  - whether a 10-Q accepted before the 8-K counts as first availability;
  - the open-fill rule;
  - the cash-benchmark source.
