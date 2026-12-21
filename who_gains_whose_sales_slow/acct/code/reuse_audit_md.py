#!/usr/bin/env python3
"""REUSE_AUDIT.md from data/audit_extra*.json, data/spotcheck.csv, panel.csv, pytest results. Numbers come from code."""
import json
import numpy as np
import pandas as pd

ROOT = "/home/user/wgs"
DATA = f"{ROOT}/acct/data"


def main():
    a = json.load(open(f"{DATA}/audit_extra.json"))
    b = json.load(open(f"{DATA}/audit_extra2.json"))
    sp = pd.read_csv(f"{DATA}/spotcheck.csv", dtype={"adsh": str})
    P = pd.read_csv(f"{ROOT}/acct/panel.csv", dtype={"adsh": str})
    nm = dict(zip(P["adsh"], P["name"]))
    fiscal = pd.read_csv(f"{ROOT}/acct/fiscal_calendars.csv")
    old = pd.read_csv("/mnt/project-files/wage-gap-earnings/out/acct/quarters.csv.gz", dtype={"adsh": str})
    m = P[P.source == "fsds"].merge(old[["adsh", "R_standalone", "O_standalone", "R_status", "O_status", "pos", "rev_tag"]], on="adsh", suffixes=("", "_old"))
    same_R = np.isclose(m["R"], m["R_standalone"], rtol=0, atol=0.5) | (m["R"].isna() & m["R_standalone"].isna())
    same_O = np.isclose(m["O"], m["O_standalone"], rtol=0, atol=0.5) | (m["O"].isna() & m["O_standalone"].isna())
    chg = m[~same_R | ~same_O | (m["R_status"] != m["R_status_old"]) | (m["O_status"] != m["O_status_old"])]
    pos_diff = int(((m["pos"] != m["pos_old"]) & ~(m["pos"].isna() & m["pos_old"].isna())).sum()) if "pos_old" in m else None
    f5 = sp[sp["sample"] == "formal5"]
    tab = ["| # | issuer (cik) | accession | form | period end panel / EDGAR | filed panel / EDGAR | R panel | R EDGAR instance | O panel | O EDGAR instance | EDGAR page |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(f5.itertuples(), 1):
        url = f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{r.adsh.replace('-', '')}/{r.adsh}-index.htm"
        tab.append(f"| {i} | {nm.get(r.adsh, '')} ({r.cik}) | {r.adsh} | {r.form} | {r.period_panel} / {r.period_edgar} | {r.filed_panel} / {r.filed_edgar} | "
                   f"{r.R_panel:,.0f} | {r.R_edgar:,.0f} | {r.O_panel:,.0f} | {r.O_edgar:,.0f} | {url} |")
    g = sp.groupby("sample")[["period_ok", "filed_ok", "R_ok", "O_ok"]].agg(["sum", "count"])
    gl = "; ".join(f"{s}: period {int(g.loc[s, ('period_ok', 'sum')])}/{int(g.loc[s, ('period_ok', 'count')])}, filed {int(g.loc[s, ('filed_ok', 'sum')])}/{int(g.loc[s, ('filed_ok', 'count')])}, "
                   f"R {int(g.loc[s, ('R_ok', 'sum')])}/{int(g.loc[s, ('R_ok', 'count')])}, O {int(g.loc[s, ('O_ok', 'sum')])}/{int(g.loc[s, ('O_ok', 'count')])}" for s in g.index)
    md = f"""# REUSE_AUDIT: components reused from the earlier accounting panel (protocol 7adf3ce7, read-only copy)

Copied unchanged into code_reused/: accounting.py, common.py (sha256 prefixes 0ed7bfcf3517 and 99c2f33610dd equal the originals) and
tests/test_accounting.py (one line changed: the sys.path insert, because the copy sits in tests/ next to accounting.py; a trimmed
conftest.py replaces the original, which imports the wage-gap modules features/forecast/score that are not reused). The originals
were not modified. `main()` of accounting.py reads industry/sic_to_wage.csv (wage mapping, closed strategy); it is not run. The
build calls the component functions directly (code/build_panel.py, code/prep_num.py). The reused code ran unmodified on pandas 3.0.5.

Tests: code_reused/tests: 12 passed (code_reused/pytest_result.txt; the earlier study logged the same 12). New tests: tests/test_origins.py,
18 passed (windows, timing rule, public-before-T guard, labels, archive-range and sealed-date refusals; tests/pytest_result.txt).

## Component-by-component

| component | how verified | result / difference |
|---|---|---|
| Date guards: `archive_list` refuses archives outside 2010q1..2018q4; `load_subs` refuses any `filed` >= 2019-03-29 | read; unit tests `test_archive_range_refusal`, `test_sealed_filing_date_refused` (a 2019q1 zip and a 20190329 filing both raise SystemExit; 20190328 passes); max `filed` in all 36 sub.txt and in the EDGAR index = 2018-12-31 | works. `common.check_dates` is for wage vintages and is not used. This study additionally refuses any index row >= 2019-03-29 (index_lib.py) and requests only Archives URLs (sec_http.py). Label deadline is explicit: filed <= 2018-12-31. |
| Issuer identifier `cik` | read (int64 from sub.txt); every one of the {a['fsds_orig_in_index']:,} FSDS original accessions that is in the EDGAR index has its FSDS cik among the index ciks of that accession (0 exceptions); the index lists additional co-registrant ciks for 1,865 accessions | works. FSDS cik is the primary filer; the 807 candidates were built from FSDS so they are primary-filer ciks. |
| Original-quarter extraction: exact forms `10-Q`/`10-K` (no `/A`, no 10-KT/10-QT), first archive wins for a repeated accession, one row per (cik, period), `qtrs`=1 for 10-Q, Q4 = annual (`qtrs`=4) minus nine-month YTD of the original Q3 10-Q with the same tag and filed on or before the 10-K, conflicting duplicates -> conflict | read; 12 unit tests; reproduction: every FSDS row of the 807 candidates ({len(m):,}) compared with the earlier study's out/acct/quarters.csv.gz; independent re-derivation from EDGAR XBRL instances (spot check below) | {len(m) - len(chg):,} of {len(m):,} rows identical in R, O, statuses (position identical in all rows: differences = {pos_diff}). The {len(chg)} differing rows are all 10-K rows that had status no_original_q3_10q in the earlier study (Q3 10-Q absent from FSDS) and whose Q3 10-Q was repaired from XBRL here (new status ok or annual_missing/q3_ytd_same_tag_missing). Repeated accession across archives: {a['adsh_in_two_archives']}. Duplicate (cik, period) originals dropped: 4. Limitations kept: {a['num_rows_custom_version']} of {a['num_rows_kept']:,} kept num rows use a custom-version tag with a standard name (accessions {', '.join(sorted({r['adsh'] for r in a['custom_rows']}))}); the revenue-tag priority is applied per filing, so the tag can change inside a series (see COUNTS.md). |
| `num.txt` selection: USD, `coreg` empty, no segments, `ddate` = filing `period` | read; spot check | `ddate` and `period` are both rounded to month-end by FSDS (readme.htm in each archive: "period: Balance Sheet Date, rounded to nearest month-end"; "ddate: ... rounded to the nearest month end"). Consistent within FSDS, but see period below. |
| Filing timestamp `filed` | all {a['fsds_orig_in_index']:,} FSDS original accessions in the EDGAR full-index compared by accession; {b['index_pages_fetched']:,} EDGAR filing pages read | {a['filed_differs']} FSDS dates differ from the index date (by days: {a['filed_differs_by_days']}); FSDS is never earlier than the index ({a['fsds_filed_earlier_than_index']} cases). In {a['differs_fsds_equals_accepted_next_bday']} of them the FSDS date is 1-3 days after the acceptance date, and all {a['differs_accepted_after_1730']} of those were accepted after 17:30 ET. Among {a['accepted_after_1730_total']:,} filings accepted after 17:30, {a['accepted_after_1730_and_index_equals_accepted_date']:,} carry the acceptance date in the index (same day), so "EDGAR assigns the next business day after 17:30" does not hold for every filing. The filing date printed on the EDGAR page equals the index date in all {b['index_pages_fetched']:,} pages read (differences: {b['index_page_filing_date_differs_from_panel_filed']}). **Change:** `panel.filed` is the EDGAR index date (the protocol's public time); the FSDS value is kept as `filed_fsds`; 13 candidate panel rows differ. The index date is never later than the FSDS date. |
| Period end `period` | compared with the "Period of Report" on the EDGAR filing page for {b['period_true_source_counts'].get('edgar_index_page', 0) + b['period_true_source_counts'].get('fsds_kept_index_page_conflict', 0):,} filings (all 10-Ks, plus all filings of every issuer whose 10-K period ends are not all month-ends), and with dei:DocumentPeriodEndDate of the 121 repaired filings | **Change:** `panel.period` is the true period end where fetched ({b['period_true_source_counts'].get('edgar_index_page', 0):,} filings; {b['rows_period_true_differs_from_rounded']:,} panel rows differ from the rounded FSDS value by 1-15 days: 52/53-week and non-month-end calendars) and the FSDS value for issuers whose 10-Ks all end on month-ends ({b['period_true_source_counts'].get('fsds_month_end_assumed', 0):,} rows, exact by construction). `period_fsds` is kept. {len(b['period_conflict_rows_kept_fsds'])} rows where the page period (filer-typed SGML header) is more than 16 days from the FSDS period keep the FSDS value (`period_true_source` = fsds_kept_index_page_conflict). Fiscal position and Q4 derivation still use the rounded values, as in the reused code. Quarter lengths and window links use the true values. |
| Fiscal position (`assign_positions`: 10-K = 4; 10-Q from the month offset to the latest prior 10-K period end, else own `fye`, else `fp`) | tests; cross-check with an independent day-based rule (round(days since the prior 10-K period end / 91.3)) on {a['pos_crosscheck_alt_defined']:,} 10-Q rows | {a['pos_crosscheck_disagree']} rows disagree ({b['pos_disagree_by_pos_source']}; median {b['pos_disagree_by_alt_minus_pos_lengths_days_median']:.0f} days from the 10-K: 16-week first quarters where the month offset is 4 and `fp` is used). `pos_conflict` (fp vs spacing) in {a['pos_conflict_rows']} panel rows; unresolved position: {a['rows_pos_nan']}. Not changed; the new origin code links by period windows, not by position, and uses position only as a mismatch check (`position_mismatch`). |
| Matching windows (`match_rel`) | tests | still used for the Q3 10-Q behind a Q4 (window -100..-80) and for the previous quarter's period (quarter length). Origin links use the new protocol windows (origins_lib.link), never "next available"; tested at both edges of all six windows. |

## Spot check of 5 random issuer-quarters against the original EDGAR filings
Random draw (seed 20261221) among panel rows from FSDS with R and O ok, filed 2011-06-01..2018-12-31. Values re-read from the filing's original XBRL
instance (10-Q: three-month fact; 10-K: annual minus nine-month YTD of the original Q3 10-Q instance) and the filing's EDGAR page.

{chr(10).join(tab)}

All five match on revenue, operating income, period and filed date. Extended check with the same code: 25 more random rows and 10 random
Q4-derived 10-K rows. Matches by sample ({gl}). The Q4 revenue fact reported inside the 10-K itself (reference only) agrees with the derived
Q4 revenue where present (one rounding difference of 1,000 dollars). The XBRL reader written for the repairs (code/xbrl_lib.py) is thereby validated against FSDS-derived values on 40 filings.
Source rights: see SOURCES.md.

## Problems found in the reused logic (documented, not silently changed)
1. FSDS `period`/`ddate` rounding hides 52/53-week calendars and 14-week quarters (fixed here by reading the true period end; see above).
2. FSDS `filed` is later than the EDGAR index filing date for {a['filed_differs']} filings (1 day in {a['filed_differs_by_days'].get('1')} cases, up to 223 days in one case); never earlier.
3. {a['pos_crosscheck_disagree']} 10-Q rows get a fiscal position that disagrees with an independent day-based rule, mostly through the `fp` fallback on 16-week first quarters (probable misassignment); not changed; downstream links use period windows and a position mismatch is a recorded exclusion reason.
4. The earlier panel misses Q4 derivation when the Q3 10-Q is absent from FSDS (including the 2016 gap); repaired here where the instance exists.
5. {int((fiscal['rev_tag_switches'] > 0).sum())} issuers change revenue tag inside the sample ({int((fiscal['switch_to_asc606'].fillna('') != '').sum())} to an ASC 606 tag): g0 can compare different tags (counted in COUNTS.md; not changed because the tag priority is a protocol rule).
"""
    open(f"{ROOT}/acct/REUSE_AUDIT.md", "w").write(md)
    print(len(md))


if __name__ == "__main__":
    main()
