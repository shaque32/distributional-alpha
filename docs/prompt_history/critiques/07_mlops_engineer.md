# Critique 07 — ML / MLOps lead

## Verdict
The research questions are good, but the prompt asks for "reproducible experiment tracking" and never says what that means. An autonomous agent will read it as "save some notebooks". Nothing records which experiment produced a number, and nothing stops 12 agents from repeatedly peeking at the holdout. It also invites tree models on N≈60–200 quarterly macro observations. As written, a reported p-value or Sharpe could not be audited, and results would not be reproducible.

## Top flaws

**1. "Reproducible experiment tracking" (L63) is a slogan, not a mechanism.**
Weak: there is no artifact, schema or rule, so every agent will invent its own.
Replace: "Every empirical result must come from `python -m src.run experiments/<id>/config.yaml`. The run writes `experiments/<id>/runs/<timestamp>/` containing: the resolved config, git SHA (refuse to run if the working tree is dirty), `uv.lock` hash, seed, SHA-256 of every input Parquet, metrics.json, predictions.parquet, and stdout log. A number that does not trace to a run directory may not appear in any report."

**2. "Where possible, reserve a genuinely untouched final evaluation period" (L120).**
Weak: "where possible" plus 12 agents means the holdout is gone by Phase IV. Nothing enforces it.
Replace: "Before any modelling, write `holdout.yaml` (start date, frozen by commit, hash recorded in README). `src/data/load.py` must drop rows on or after the holdout start unless `HOLDOUT_UNLOCK=1` is set. Only the director may set it, once per pre-registered hypothesis, and each unlock is logged in `holdout_access.log`. A second evaluation on the holdout invalidates the result."

**3. "Tree-based machine learning where justified" (L117) has no test of what counts as justified.**
Weak: with monthly or quarterly distributional series (the DFA is quarterly from 1989, so roughly 140 obs; unverified exact count), gradient boosting will memorise regimes.
Replace: "Default model class: OLS / ridge / lasso with ≤5 predictors per hypothesis. Nonlinear or tree models are allowed only if effective independent obs ≥ 20× features (count overlapping horizons as one obs per horizon length), and only if they beat the ridge baseline in walk-forward by a pre-declared margin. For panel/cross-sectional equity tests (Agent 3), trees are allowed with grouped-by-date CV."

**4. "Never use randomly shuffled train/test splits" (L65) is a rule with no test behind it.**
Weak: the agent can't break it by accident only if something checks.
Replace: "`tests/test_leakage.py` must pass in CI (or in a pre-commit hook) before any run is recorded: (a) for every feature, `available_at <= decision_time` using ALFRED vintage dates or explicit publication lags; (b) train max date + horizon + embargo < test min date; (c) a shuffled-target placebo gives out-of-sample R² ≈ 0; (d) a feature shifted forward one period must be *rejected* by the pipeline. Ship a deliberately leaky fixture and assert it fails."

**5. Multiple testing is mentioned (L119) but not counted.**
Weak: you cannot correct for tests nobody logged.
Replace: "Maintain `hypotheses/registry.csv` (id, pre-registration date, target, features, horizon, primary metric, decision threshold). Every run increments the trial count for its hypothesis. Reports must state the total trials across the lab and apply Holm, or a deflated Sharpe that uses that count."

**6. "Agents maintain their own research files" (L13) gives you no observability.**
Weak: you can't see what autonomous agents actually ran, what failed, or what they retried until the result looked good.
Replace: "Each agent appends to `logs/<agent>.jsonl` one line per action: {ts, agent, hypothesis_id, action, run_dir, outcome, note}. Failed and abandoned runs are kept, never deleted. The director's daily summary is generated from these logs, not from memory."

**7. "Begin with simple models" (L64) has no definition of "done".**
Weak: agents will keep iterating until the result looks significant.
Replace: "An experiment is done when: config is committed, the leakage tests pass, a walk-forward result exists against the market-implied baseline (for example, futures-implied rate for `market_error`) and a rates+spreads+earnings baseline, the pre-declared threshold is marked pass or fail, and a model card is written. Then stop. Any tweak after that is a new hypothesis id."

## Missing elements
- **Environment pinning:** `uv` or `pip-tools` lockfile, Python version pinned, and a seed set globally via one `src/utils/seed.py`. Record data snapshot dates, because FRED/ALFRED pulls change over time.
- **Experiment manifest schema** (YAML): `id, hypothesis_id, target, market_baseline, conventional_baseline, features[{name, source, vintage_rule, lag}], horizon, cv{type: expanding, embargo}, model, seed, metric, threshold, holdout: false`.
- **Model card per promoted result:** data window, number of effective obs, trials spent, baselines beaten, known regime sensitivity, failure cases, and "do not use if…".
- **Lightweight tracking:** use git, Parquet and a DuckDB `runs` table built from run dirs. MLflow, W&B and servers are not needed. `make reproduce ID=<id>` must regenerate every figure in the final report from raw data. Phase VI replication runs this command in a fresh clone.
- **Market-baseline requirement:** a model counts as positive only if it beats the market-implied forecast *and* a conventional macro model on the same point-in-time sample. Beating a naive random walk is not enough.
- **Data provenance:** `data/raw/` is immutable, there is a `MANIFEST.csv` of source URL, retrieval timestamp and hash, and there are no hand-edited files.
- **Phase gates:** Phase III/IV cannot start until `tests/` and `holdout.yaml` exist.
