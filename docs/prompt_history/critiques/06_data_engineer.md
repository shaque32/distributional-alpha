# Critique 06: Principal Data Engineer (PIT financial/macro platforms)

## Verdict
The prompt names "point-in-time" and "vintages" but specifies no mechanism, so the agent will build a `data/raw` dump of latest-revised FRED pulls and call it PIT. The central target, `market_error = realized - market_implied`, depends on the one input the free-source list does not cover: historical futures and implied rate curves. As written, the market side of every regression will be missing or improvised, and the data layer will be the main source of look-ahead bias.

## Top flaws

**1. "data/ (raw/ processed/ vintages/)" (sec. 4).** A `vintages/` folder is not bitemporal storage. Revised data ends up in `processed/` and gets joined on observation date.
Replace with: *"Store every series in one long Parquet table keyed `(series_id, obs_date, realtime_start, realtime_end, ingested_at)`. Features may only be built through `as_of(series_id, decision_ts)`, which returns the latest value whose `realtime_start <= decision_ts`. Reading a latest-revised series directly from a model is a test failure."*

**2. "Historical data vintages" (Agent 10).** There is no rule for sources that don't publish vintages (DFA, WID, most OECD/IMF tables, Census, Trends).
Add: *"Each source is tagged `vintage_mode ∈ {native (ALFRED, Philly Fed RTDSM), snapshot (we archive from first ingest), reconstructed (release calendar + assumed lag), none}`. Series with `reconstructed` or `none` can't enter a backtest before our first snapshot date without a documented lag of at least the observed maximum publication delay. Results must report which mode each feature used."* Note: the DFA are quarterly, published with roughly a one-quarter lag, and revised back in history. Treat them as `none` until you have archived them.

**3. "Use free and public data where possible" plus the source list (sec. 4).** Every source listed is macro. None gives historical fed funds or SOFR futures settlements, swaption/OIS curves, CDS, ABS spreads or options. CME settlement history is sold through CME DataMine (paid; an education programme exists). FRED does not carry futures. I have not verified any free, licensed bulk history for FF or SOFR futures, and none should be assumed.
Add: *"Before Phase III, write `data/MARKET_DATA_GAP.md` listing every market-implied series each hypothesis needs, as one of: free-and-licensed, free-but-ToS-restricted, or paid (with vendor and an estimate marked UNVERIFIED). Hypotheses whose `market_implied` input is paid stop until purchase is approved."*

**4. No licensing or ToS controls (Agent 8: "Google Trends; Rental listings; Job postings").** The prompt says "legally obtainable" but doesn't make the agent check terms. Scraping Zillow, Indeed or Investing.com usually breaches their ToS. Google Trends returns sampled, rescaled indices that change between pulls.
Add: *"No scraping without a recorded ToS review in the catalog (`license`, `tos_url`, `redistribution_allowed`). Google Trends: take N≥5 pulls on different days, store each, and use the mean with dispersion as the measurement error. Never treat a single pull as a fixed history."*

**5. No idempotency, rate-limit or secrets rule (sec. 4, `src/ingestion/`).**
Add: *"Each ingestor is idempotent (re-running yields identical rows apart from `ingested_at`), resumable, and honours documented rate limits (FRED API: 120 req/min, UNVERIFIED for current terms) with backoff. Keys are read from env vars, never committed, and `.env` is in `.gitignore`. Store raw responses as-is with a sha256 hash, then parse into Parquet."*

**6. "tests/" with no content (sec. 4).** There's nothing to catch leakage.
Add required tests: *"(a) For each feature, the as-of value at t equals a recomputation from the ingested vintage table filtered to `realtime_start <= t`. (b) A synthetic future-dated revision does not change any feature before its release. (c) A schema contract per source (dtype, units, frequency, null rate), failing on drift. (d) The release-lag table covers every feature."*

**7. "dashboard/" (sec. 4).** This is scope creep that comes before any validated data. Drop it, or defer it until Phase V.

## Missing elements

**Data catalog (`data/catalog.yaml`, one entry per series):** `series_id, source, url, license, tos_url, redistribution_allowed, cost, api_key_env, rate_limit, frequency, units, seasonal_adj, vintage_mode, first_snapshot_date, typical_release_lag_days, max_release_lag_days, release_calendar_url, revision_policy, owner_agent, ingestor_path, schema_hash, last_ingested_at, known_issues`.

**Lineage:** every feature and experiment records the input `(series_id, ingested_at, sha256)` set and the git commit. Phase VI replication has to rebuild from those hashes.

**Decision timestamp:** define `decision_ts` (for example, 16:00 ET on the decision day) and require every market and macro input to have been observable before it.

**Honest free vs paid list (to be confirmed by the agent; items marked UNVERIFIED are not yet confirmed):**
- *Free, with vintages or PIT:* ALFRED; Philly Fed RTDSM and SPF (forecast vintages); FOMC SEP and Greenbook (with a 5-year lag).
- *Free, market-derived:* H.15 / Treasury par yields; NY Fed SOFR/EFFR; NY Fed ACM term premia and the Fed's Kim–Wright (yield minus term premium works as a free proxy for the expected rate path); FRED ICE BofA OAS indices (licence restricts history, UNVERIFIED current depth).
- *Paid or restricted:* FF/SOFR futures settlement history (CME DataMine), OIS/swap curves, CDS, ABS spreads, options-implied distributions, card transaction panels, Trends-at-scale. Any of these needs approval under sec. 8.

Sources: [CME DataMine](https://www.cmegroup.com/market-data/datamine-historical-data.html), [CME DataMine FAQ](https://cmegroup.com/market-data/datamine-faq.html), [CME DataMine for Education](https://cmegroup.com/market-data/cme-datamine-for-education.html)
