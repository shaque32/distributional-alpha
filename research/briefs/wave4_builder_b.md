# Wave 4 builder brief B (director): ingestion, features, experiment pipeline

Repository root: /home/claude/distributional-alpha. Python via `uv run`. Read SPEC.md sections 6, 7 and 10,
hypotheses/frozen/*.yaml, data/catalog.yaml (entries with status cleared-gate1 only), governance/holdout.lock,
governance/policy_cycles.yaml, src/asof.py, src/ingestion/guard.py, src/run.py, src/evaluation/inference.py,
src/models/walkforward.py.

Constraint you must respect: this environment's network blocks the data sites (federalreserve.gov, bls.gov, etc.).
Do NOT try to reach them, and do not try any workaround (no proxies, mirrors, GitHub Actions, other hosts). Write the
ingestors so they will run when the network is opened, and test them only with SYNTHETIC fixtures that are clearly
labelled synthetic and live under tests/fixtures/synthetic/. Never write a real-looking data value from memory.

Write only: src/ingestion/** (not guard.py), src/features/**, src/regimes/**, src/run.py, experiments/*/config.yaml,
tests/test_pipeline_*.py, tests/fixtures/synthetic/**. Do not modify protected files (governance/, approvals/,
templates/, src/conductor/, src/gates/, tests/test_known_answer.py, tests/test_leakage.py, .claude/, .github/).
Commit nothing.

Build:
1. Ingestors, one module per cleared source, each calling src.ingestion.guard.check_entry(entry, end_date) first:
   Board zero-coupon curve CSV (feds200628), H.15, BLS CPI (CPI-U NSA all items, core, and the C2 item groups),
   BLS CPS usual weekly earnings deciles (find the series via the BLS flat files under download.bls.gov/pub/time.series/le/
   at run time; do not hard-code IDs you are not sure of — resolve them from the series file by title and record the
   resolved IDs), BLS CES payrolls, CPS unemployment rate, BLS Consumer Expenditure quintile tables.
   Each stores raw responses unmodified under data/raw/<source>/ with sha256 in data/MANIFEST.csv, is idempotent and
   resumable, honours a polite rate limit with backoff, uses a descriptive User-Agent, and writes to the bitemporal
   long table data/store/store.parquet (columns as src/asof.py requires). For sources without native vintages,
   vintage_mode is snapshot or reconstructed with available_at = documented release date (BLS release calendars) or,
   when unknown, obs period end plus the catalog's max_release_lag_days plus one period, as SPEC section 6 requires.
   Holdout: refuse any observation dated 2024-01-01 or later unless governance/state.json shows holdout ingested
   (the guard handles the date check; also filter rows).
2. src/features/: build W, C, q_CE and every baseline term in hypotheses/frozen/ strictly through src.asof.as_of at
   each decision date; build the target rx12 from the zero-coupon curve with the holdout rule (no target whose window
   reaches 2024-01-01). Also build the one-period (quarterly) excess-return series the engine needs for Hodrick and IVX
   (see the engine's docstrings), and document how it relates to rx12.
3. src/run.py: complete the experiment body for configs experiments/C1/config.yaml and experiments/C2/config.yaml
   (and their exploratory variants as separate configs). Keep the existing contract (clean tree, tests pass, trial
   counter, provenance). Write metrics.json (every statistic the frozen threshold needs, the MDE from
   min_detectable_oos_r2_by_simulation, pass/fail per threshold clause, LOCO table), predictions.parquet, log.
   Write the C2 mapping file hypotheses/frozen/H-fiscal_inflation-02.mapping.yaml only as a proposal at
   experiments/C2/mapping_proposal.yaml (the director freezes it).
4. tests/test_pipeline_*.py: end-to-end on synthetic fixtures: ingest-from-fixture, as-of feature build, a planted
   effect recovered through run-like code, holdout rows refused, refusal of uncleared catalog entries.
5. `uv run pytest` must pass. Also add `make reproduce ID=<id>` support by writing a script src/reproduce.py
   (the Makefile is the director's; say in your final message what the target should call).
Final message: 250 words or less: what you built, pytest summary, open questions, files written.
