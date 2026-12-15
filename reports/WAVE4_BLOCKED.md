# Wave 4: paused for data access (2026-12-15)

> Exploratory research produced with AI agents. Not investment advice.

**State.** Waves 0 to 3 and Gate 1 are complete. Wave 4 code is complete and audited: the evaluation engine,
fail-closed ingestors for every cleared source, as-of features, and the experiment pipeline for the two frozen
confirmatory tests (C1 = H-rates_front_end-01, C2 = H-fiscal_inflation-02). The latest re-audit
(audit/wave4_pipeline_recheck.md) passed with no blocking findings. No data has been loaded and no trial has been spent.

**Blocker.** This cloud environment's network policy blocks code from reaching the official data hosts. A workaround
through GitHub Actions was blocked by the session's safety controls and was not pursued. The fix is a project
environment with these hosts allowed: www.federalreserve.gov, www.newyorkfed.org, www.bls.gov, download.bls.gov,
api.bls.gov, www.bea.gov, apps.bea.gov, api.fiscaldata.treasury.gov, home.treasury.gov, www.sec.gov, www.census.gov,
www.philadelphiafed.org. Environment changes apply to sessions started after the change.

**Resume steps for the next session (director).**
1. `uv sync`, `uv run lab status`, `uv run pytest`.
2. Settle the re-audit's pre-run items R1, R2, R5, R6 (audit/wave4_pipeline_recheck.md) with the builder; re-audit.
3. Ingest cleared sources (`uv run python -m src.ingestion`), commit raw MANIFEST and store metadata.
4. Run preconditions for C1 and C2 (first-print check, CE table history, MDE). If unmet, record "precondition not
   met" and downgrade per the frozen files.
5. Shadow replicator on the development sample, results adversaries, CHECKPOINT_4, Gate 2 decision record.
6. Wave 5 (backtests on the Treasury proxy, risk memo), Gate 3 (holdout ingestion, once per frozen hypothesis),
   Wave 6 (final replication in a clean clone), final report, Gate 4.
