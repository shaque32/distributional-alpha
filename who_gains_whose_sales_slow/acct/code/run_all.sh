#!/usr/bin/env bash
# Single rerun command:   bash /home/user/wgs/acct/code/run_all.sh
# Needs SEC_UA in the environment (never printed). Network steps are cached on disk (raw/edgar/xbrl/), so a rerun with the
# caches present makes no requests; with empty caches it needs about 2 hours at <= 2.8 requests/second.
set -euo pipefail
cd /home/user/wgs/acct
PY="python3 -I"
$PY code/fetch_index.py            # EDGAR full-index form.idx 2010Q1..2018Q4 -> raw/edgar/xbrl/_fullindex, data/index_sources.csv
$PY code/gap.py                    # index vs FSDS -> data/gap_*.csv, data/missing_candidates.csv
$PY code/prep_num.py               # FSDS num.txt cache for candidate originals (reused accounting.py functions)
$PY code/repair.py                 # filing pages + original XBRL instances for missing candidate filings -> data/repair_raw.jsonl
$PY code/build_panel.py            # (first pass without period_true.csv is fine; rerun after fetch_periods)
$PY code/fetch_periods.py          # true period ends (EDGAR index pages) -> data/period_true.csv
$PY code/build_panel.py            # panel.csv, repaired_filings.csv
$PY code/calendars.py              # fiscal_calendars.csv, CALENDAR_LOG.md
$PY code/origins.py                # origins.csv, labels.csv (separate outcome file)
$PY code/audit_spot.py             # spot check against EDGAR instances -> data/spotcheck.csv
$PY code/audit_extra.py            # audit numbers -> data/audit_extra*.json
$PY code/gap_report.py             # GAP_REPORT.md
$PY code/counts_md.py              # COUNTS.md
$PY code/timelines.py              # TIMELINES.md
$PY code/sources_log.py            # data/filings_sources.csv
python3 -m pytest code_reused/tests tests -q -p no:cacheprovider
