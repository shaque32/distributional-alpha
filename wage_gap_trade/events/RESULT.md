# Event researcher: RESULT (pass 1, before the SEC contact is approved)

- Worker: Claude Opus 5.5 (`claude-opus-5-5`). The directive asks for Opus at high effort. This session ran at the lower reasoning-effort setting the launcher chose, so it was not "high". There was one pass and no independent replication.
- Date: 2026-12-21. Every URL below was accessed on 2026-12-21. The tool's stored-copy timestamps are in `out/webfetch_log.csv`.
- Data handling: no bulk download from sec.gov, no price, return or volume data, and nothing dated 2024 or later. The only bulk download was World Bank WFE listed-company counts for 2003–2023, filtered by the server (`out/curl_log.csv`).

## A. Pipeline (built and tested; waiting on SEC_UA)

Code is in `scripts/wgtevents/`, using only the standard library. scipy and the calendar libraries live only in `.venv`, where they are used for cross-checks.

| Module | What it does |
|---|---|
| `seal.py` | Default-deny URL guard. The date comes from the URL before anything is fetched: the quarter end for full-index files and DERA data sets, and the accession year plus the filing date from the index for single filings. It always refuses companyfacts, companyconcept, **frames** (these return the latest-filed fact, which can come from 2024+ filings), submissions JSON, company_tickers (present-day), EDGAR full-text search, browse-edgar, and any unknown URL. Parsed records are checked a second time. |
| `sec_client.py` | Requires `SEC_UA` and refuses to run without it. Limits requests to 5/s (SEC maximum is 10/s). Caches under `raw/sec/` with a sidecar holding the URL, sha256 and fetch time. The seal check runs before both the cache read and the network call. Retries on 429/5xx. Stops on 403. |
| `edgar_index.py` | Parses `master.idx` and `form.idx`. Form types: 8-K; 10-Q/10-K, including the 10-QSB/10-KSB variants used until 2008–09; 8-A12B/12G, 25, 25-NSE, 15-12B/12G. |
| `headers.py` | Parses `.hdr.sgml` (tag format), the `.txt` SEC-HEADER (text format) and `-index.htm`. Extracts acceptance datetime (America/New_York), items, SIC, state of incorporation and business-address state. Item rules: **Item 12** applies to releases after 2003-03-28 (Release 33-8176). **Item 2.02** from 2004-08-23 (Release 33-8400). Earlier 8-Ks are marked `unidentifiable_by_item`. |
| `fsds.py` | Reads DERA Financial Statement Data Sets from 2009q1 (scope: "Submitted from 4/15/2009"). Uses consolidated USD us-gaap facts only, with no co-registrant and no segments. Tags: `OperatingIncomeLoss`; revenue in the order `Revenues` → `RevenueFromContractWithCustomerExcludingAssessedTax` → `SalesRevenueNet`. Q4 = full year minus the 9-month YTD from the original Q3 10-Q. S is computed on two bases: **comparative** (prior-year column of the same filing) and **original** (prior-year filing), with a reclassification flag above 0.5%. Exclusions: missing value, Rev_{q-4} ≤ 0, fiscal-year-end change, amendments. `prevrpt` is dropped because a regenerated file can carry amendments filed after the seal. |
| `filters.py` | Domestic: US incorporation and US business address. Nonfinancial: excludes SIC 6000–6799 plus 9995/8888/9721. Operating: shell flag, and a name screen for SPACs, funds, trusts and ADRs. Uses attributes from the latest filing **accepted before** the event. The 8-K header is a fallback. |
| `listing.py` | Dated evidence of listing status. Entry: 8-A12B. An 8-A12G before 2006-08-01 is "ambiguous", because Nasdaq became an exchange on 2006-08-01 (SEC press release 2006-127). Exits: 25-NSE (+10 days), 25, 15-12B. 8-K Item 3.01 counts only as a warning. A status of `unknown` is never treated as listed. |
| `nyse_calendar.py` | Rule-based holidays, including Juneteenth from 2022 and no Friday observance when New Year's Day falls on a Saturday. Special closures, each with its source: 2004-06-11 (SEC 2004-77), 2007-01-02 (CBS, 2006-12-29), 2012-10-29/30 (NPR 2012-10-30; SEC 2012-219), 2018-12-05 (ICE, 2018-12-01). 44 early closes at 13:00. |
| `schedule.py` | Reaction session = first session whose open is at or after the usable time. Entry = next open (day 1). Exit = close of session 20. Anything that would run past 2023-12-29 is marked `crosses_calendar_end` and purged. |
| `run_pipeline.py` | Stages: index → fsds → headers → events. Writes `events.csv`, `exclusion_log.csv` and `filter_counts.csv`. Usable time = min(8-K Item 2.02 acceptance, acceptance of the periodic filing). Candidate 8-Ks are those filed in (period end, periodic filing date]. |

**What fails before 2009:** there are no structured values. The pipeline can still build event timing from headers, but S is `missing_pre_xbrl`. Filling that gap means parsing the statements in the filing documents (not implemented) or using a licensed database.

**Tests:** 62 passed (`out/test_output.txt`), all offline with synthetic fixtures. Coverage:
- seal refusals happen before any network call, and a planted sealed cache file is not read;
- UA requirement, 403 stop, ≥0.2 s spacing between requests;
- parsing of both header formats and the index page;
- S arithmetic, Q4 derivation, fiscal-year change, and dropped co-registrant, segment and EUR facts;
- filters and listing status;
- 14 closed dates, 6 open dates and 5 early closes;
- schedule edge cases (exactly 09:30, Friday, Bush closure, UTC input);
- capacity;
- an end-to-end offline run of `run_pipeline.py`.

To reproduce:

```
cd /home/user/wgt/events
.venv/bin/python -I -m pytest -v tests
python3 -I scripts/build_calendar.py
.venv/bin/python -I scripts/crosscheck_calendar.py
python3 -I scripts/verify_examples.py
.venv/bin/python -I scripts/capacity_bound.py --synthetic-demo --K 16
python3 -I scripts/run_pipeline.py --start 2003Q1 --end 2023Q4 --dry-run
```

**Calendar cross-check:** 5,285 sessions from 2003-01-02 to 2023-12-29. My calendar matches exchange_calendars 4.13.4 (XNYS) on every session and every close time. pandas_market_calendars 5.7.2 differs on one date only, giving 2005-06-01 a 15:56 close (`out/calendar_crosscheck.csv`).

**Resume command.** This needs the owner-approved contact. Run the index stage first: it is 84 requests, about 17 s at 5/s, and it reports how many header fetches will follow.

```
cd /home/user/wgt/events
SEC_UA="<approved name> <approved email>" python3 -I scripts/run_pipeline.py --start 2003Q1 --end 2023Q4 --stage index
SEC_UA="<approved name> <approved email>" python3 -I scripts/run_pipeline.py --start 2003Q1 --end 2023Q4 --stage all --max-requests 20000
# rerun the same command until finished; everything already fetched is served from cache.
.venv/bin/python -I scripts/capacity_bound.py --events out/pipeline/events.csv --K 16
```

**Decisions left to the director:**
1. Whether to accept FSDS `2023q4.zip`. Its contents were all filed before 2024, but the file was published in January 2024. It is currently allowed, with `prevrpt` dropped.
2. Which S basis is primary. The code uses comparative, which matches the Ensign arithmetic.
3. Whether a 10-Q accepted before the 8-K counts as "first availability". The code says yes.

## B. Manual verification (individual EDGAR documents)

The examples are not used for model selection. Values are recomputed in `out/examples.csv` by `scripts/verify_examples.py`.

**Ensign (CIK 1125376, SIC 8051, FYE 1231)**
- Q2 2021 10-Q ([ensg-20210630.htm](https://www.sec.gov/Archives/edgar/data/1125376/000112537621000125/ensg-20210630.htm)), three months ended June 30:
  - "Income from operations": 64,854 (2021) and 55,434 (2020).
  - "Total revenue": 638,536 and 584,699. The 2021 filing splits revenue into service revenue (581,079 for 2020) and rental revenue (3,620 for 2020).
- Original Q2 2020 10-Q ([ensg-20200630.htm](https://www.sec.gov/Archives/edgar/data/1125376/000112537620000134/ensg-20200630.htm)), accepted 2020-08-05 16:03:04: a single "Revenue" line of 584,699 and income from operations of 55,434. Same totals as the comparative column.
- The 2021 note says prior-period reclassifications "had no effect on the reported … results of operations."
- **S = 0.016111 on both bases.** The arithmetic is confirmed and both periods are the same calendar quarter.
- Comparability caveat: 2020 revenue includes 12,404 of COVID-related FMAP revenue. Provider Relief Funds were recorded as a liability.
- Announcement: 8-K Items 2.02 and 9.01, with EX-99.1 `q22021pressrelease.htm`, accepted **2021-07-28 16:11:20 ET**. The 10-Q was accepted earlier the same day, at **16:05:46 ET**, so the earliest verified EDGAR availability is 16:05:46 ET. I did not verify the wire time of the press release (the dateline is only "July 28, 2021").
- Schedule: reaction 2021-07-29, entry 2021-07-30 open, exit 2021-08-26 close.

**Target (CIK 27419, SIC 5331 "Retail-Variety Stores", incorporated MN, FYE 0201)**
- Second quarter FY2021: three months ended 2021-07-31 against 2020-08-01.
- 8-K Items 2.02 and 9.01 accepted **2021-08-18 06:49:00 ET**, before the open. Neither the release nor the corporate page shows a time of day. The webcast was at 7:00 a.m. CT. The 10-Q was accepted 2021-08-27 15:18:48.
- From EX-99: operating income 2,467 and 2,300; total revenue 25,160 and 22,975. The original Q2 2020 10-Q also shows 2,300 and 22,975.
- **S = 0.007269 on both bases.**
- Schedule: reaction 2021-08-18, entry 2021-08-19 open, exit 2021-09-16 close.
- **Mapping problem:** the BLS notice [changes_2017.htm](https://www.bls.gov/oes/notices/2017/changes_2017.htm), Table 2, lists 4522 (Department stores) and 4523 (General merchandise stores, including warehouse clubs and supercenters) as "no longer published at the 4-digit NAICS level starting with the 2017 OES estimates." They are published only as 452.
  - Any G for Target that uses May 2017 or later vintages therefore rests on the 3-digit 452 series. **Under the frozen four-digit rule, Target is excluded.**
  - I did not fetch the SIC 5331 → NAICS concordance. The wage archivist owns the workbook rows behind G = 0.0330.

## C. Bound on the eligible universe and capacity

**Firms.** WFE "listed domestic companies" for the USA, from the World Bank (indicator CM.MKT.LDOM.NO): 5,295 in 2003, a low of 3,910 in 2019, and 4,317 in 2023. These counts exclude investment funds and holding/investment companies but include financials, and in 2020–21 they include SPACs. That makes them a generous upper bound on domestic, nonfinancial, listed operating firms. For context, [NBER digest w21181](https://www.nber.org/digest/sep15/w21181.html) reports that listed companies fell "from 8,000 to 4,100 from 1996 to 2012".

**Events.** At most 4 quarterly releases per firm per year, and the share with an Item 2.02 filing is at most 1. That gives **≤ 400 events per 100 eligible firms per year**, and ≤ 400·g where g is the share of the year that falls inside usable G windows (the windows are still to be supplied). Under this upper bound the universe is ≤ 15,640 to 21,180 events per year (`out/universe_bound.csv`). I could not obtain a verbatim SEC count of registrants; the Federal Register PDF window failed (logged).

**Capacity** (`capacity.py`, `out/capacity_checks.csv`):
- **Why a daily cap of K works:** interval graphs are perfect, so "no day above K" is the same as K slots that each hold one position at a time.
- **Algorithm:** earliest-finish greedy with a multiset of slot end times (best fit). It matched the scipy/HiGHS MILP on 300 random instances. Outputs are daily occupancy, binding dates and rejected conflicts, each with its binding days.

| Check (750 sessions, 20-session holds) | Result |
|---|---|
| Fractional ideal at 16 slots | **600** |
| Integer ideal at 16 slots (unlimited supply) | **592** (16 × ⌊750/20⌋) |
| One candidate per session at 16 slots | **587** |
| Slots needed for 1,000 positions | **27** fractionally; **28** in whole positions (27 → 999, 28 → 1,036) |
| $250 / 27 | **$9.26** |

- **Contiguous sessions needed:** reaching 1,000 positions at K = 16 takes **≥ 1,260 contiguous usable sessions**, or Σ 16·⌊U_w/20⌋ ≥ 1,000 across disjoint windows.
- **Full calendar:** all 5,285 sessions at K = 16 give at most 4,224.
- **Slots, not events, are the binding constraint:** about 192 completed positions per year at K = 16, against more than 15,000 candidate events.
- **Bunching demo (synthetic data only, 120 firms × 12 quarters):** 308 of 1,440 events selected, with 238 binding days, compared with an ideal of 592.
- **Not modelled:** settlement and concentration. These positions are not independent bets.

## What remains (exact missing evidence)

1. Owner-approved `SEC_UA`, then the resume commands above. That run produces the measured counts after each filter, distinct firms, years and SIC codes.
2. Pre-2009 S, which needs either statement parsing or a licensed source.
3. Listing status for firms listed before EDGAR, which needs a parser for the Section 12(b) block on the 10-K cover page (not built).
4. Industry mapping from SIC to 4-digit NAICS, plus the exclusion log for multi-business and franchise firms. This depends on the wage archivist's grid.
5. Wire release times, to tighten any time earlier than EDGAR acceptance.

**Files:**
- `scripts/`, `tests/`
- `out/`: test output, calendar, crosscheck, examples, capacity, universe bound, access logs, `code_sha256.txt`
- `raw/worldbank/`
- `.venv/` (local only; scipy, pulp without a solver, exchange_calendars, pandas_market_calendars)
