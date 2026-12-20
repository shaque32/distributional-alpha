# Pre-screen PS-2: firm exposure to lower-income customers (store footprints from 10-K filings)

Written 2026-12-20, before any number for this pre-screen was computed and before any sec.gov request. Committed
before the code that computes it.

## Basis and scope

- Owner choice (project chat, 2026-12-20): run decision-memo option 1, the free, predictor-only firm-level
  pre-screen, to look for a tradable inequality edge.
- `governance/reopen.yaml` is a protected, owner-only path. The lab did not write or draft it. A chat choice is not
  a trigger under `closeout/REOPEN.md`, so this pre-screen re-opens nothing on its own. It is the predictor-only
  step that `REOPEN.md` requires before anything else, it loads no outcome data, and it is not a trial.
- Inherited and unchanged: ledger at `5` trials, slots 4 and 5 reserved, holdout (2024-01-01 onward) sealed,
  closed cards stay closed. Nothing dated 2024-01-01 or later is read.
- Hard limits unchanged: no trades, no purchases, no paid data, no sign-ups, no fabricated figures. The only
  approved data contact is for BLS; it is not reused for sec.gov.
- Counting: whatever the result, one row is appended to `closeout/facts/prescreens.jsonl` (the "pre-screens"
  line). The closed snapshot `closeout/facts/search_count.json` is not regenerated.

## Theme and design being screened

- Unit: listed US retailers and restaurants. The inequality variable varies by firm through where its stores are:
  exposure = store-weighted share of lower-income households across the states in its 10-K property table.
- Signal (as a market design would use it): exposure times a monthly regional or national shock to lower-income
  households, predicting next-month firm returns, read with monthly Fama-MacBeth slopes over the 36-month forward
  window. The traded object is one long-short portfolio sorted on that signal.
- Mandated controls for the residual exposure: industry (4-digit SIC) and log revenue.

## External anchor (fixed before computing)

The closest published design is Smajlbegovic, "Regional Economic Activity and Stock Returns" (JFQA 2019; working
paper version 2015). It measures each firm's state exposure from 10-K text and times it by state economic-activity
forecasts. Sample: July 1995 to June 2014, about 4,100 firms a month, all sectors. Headline: equal-weighted
quintile long-short alpha `0.467` percent a month, t = `4.85` (Pastor-Stambaugh model); value-weighted `0.431`
percent, t = `3.03`. These figures were checked against the raw text of the 2015 PDF by `grep`.

The anchor is generous to this theme: it uses every state shock, not only lower-income shocks, and every sector,
not only retail. An inequality-only, retail-only version should be weaker and noisier, not stronger.

## How each field is computed (all by `prescreen/firm_store_footprint.py`)

- Haircut: anchor mean times `0.42` (cut 58 percent), then times `0.5`. Volatility is not haircut.
- Per-SD effect: quintile spread divided by `2 x phi(z_0.8) / 0.2` (top-minus-bottom quintile mean gap of a
  standard normal, about 2.80 SD).
- Series test (field 6): anchor monthly Sharpe = t / sqrt(months); annual = monthly times sqrt(12); years needed
  = 14.8 / SR squared, before and after the haircut.
- Units test (fields 2, 3, 6): Fama-MacBeth over T = 36 months, df = T - 1. Normal floor = 3.84 sigma /
  sqrt(N_eff x T); t-based bar = (t_0.99865 + t_0.80) sigma / sqrt(N_eff x T). Sigma is the monthly idiosyncratic
  return SD, a stated range of 8 to 12 percent (unverified). The code solves for the N_eff each bar would need and
  compares it with an upper bound: N_eff cannot exceed the number of firms, and the anchor's whole all-sector
  universe was about 4,100.
- If the theme fails at that upper bound, N_eff from 10-K store tables cannot rescue it, and no sec.gov request is
  needed to reach the verdict. If it passes at the bound, N_eff must be measured from 10-K filings dated before
  2024, which needs an owner-approved sec.gov contact.

## Pass rule (from `closeout/REOPEN.md`)

Every one of the ten fields must pass. Any failed or missing field kills the theme. The result file is
`prescreen/firm_store_footprint.yaml`.
