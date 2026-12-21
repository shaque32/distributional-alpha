# Independent review - RESULT

Role: independent reviewer. Model: Fable 5.2 (`claude-fable-5-2`). Effort: role spec is high; the effort setting is not observable from inside my session. Date: 2026-12-21. One session; I used none of the archivist's scripts or outputs until my own numbers existed.

## Verdict on the proposed stop
**Not overturned.** I found no source that is lawful for this use, account-free, daily, covers 2012-2019 with exited stocks or a documented survivorship scope, and has stable identifiers. The stop should be reworded in two places (below). No price, return or volume observation was fetched; terms, robots and documentation only (WebFetch/WebSearch).

Caveat on quotations: the fetch tool returns quotes through a summarising model, several from stored copies. Each row in `out/rights_checks.csv` (23 rows) gives URL, access date, how it was read, and the quote.

## Task 1: overturn attempt

| Candidate | Result | Deciding evidence |
|---|---|---|
| Stooq (.com, .pl) | Fails | Both robots.txt requests refused (`robots_disallowed`), so the terms text is still unread. Secondary: "As March 2026, Stooq requires an API key for data downloads" (pandas-datareader issue 1012); bulk files need a CAPTCHA (QuantStart). A CAPTCHA-issued key is an access control aimed at automated clients, so the route is closed for an agent whatever the terms say. Delisted coverage stated nowhere. |
| Nasdaq Data Link WIKI | Fails | Docs call it "curated by our community and released into the public domain". Secondary sources: data run 1962-01-02 to 2018-03-27, about 3,000 companies, "create a free NASDAQ account" to download, and now "no longer offered on Nasdaq Data Link". Quandl's notice as quoted in a 2018 GitHub issue: "we do not recommend using it for investment or analysis". The product page and Nasdaq terms returned client_error. Ends before 2019; delisted scope undocumented; no account-free copy with provenance found. |
| Alpaca | Fails | Market Data MSA (last updated Oct 19, 2026): account and credentials required, "you may not Redistribute Market Data", and an AI clause naming "software agent" (fragment only; context not returned). History since 2016 per the auditor. |
| Open-licence releases (Zenodo, Mendeley, Dataverse, figshare, GitHub, Hugging Face) | Fails | Six searches (two for WIKI mirrors). Best hits: HF Data Library (CC BY 4.0, no account, but "March 7, 2022 to the present"); Mendeley "501 companies, 2010-2016" (CC BY 4.0, no named price source, no exits or corporate actions stated); Zenodo CNNpred (index features); a 48-stock Zenodo file with no provenance; a 15-ticker GitHub repo with no licence. None is a dated all-stock panel with exits. |
| FINRA | Fails | Equity API terms cover the "otcMarket" dataset group and need access credentials; nothing says prices are included. |
| IEX HIST | Fails | Free and "No registration is required", but first data is May 15, 2017, trailing twelve months, one venue, no corporate actions. |
| SEC | Fails on scope | Filings are public but hold no daily price series (reasoning from form content; I fetched nothing). |
| Local data | None | `/mnt/project-files/wage-gap-trade/` is empty. |

**Cash benchmark: this part of the auditor's "unclear" is overturned.** Federal Reserve Board policy: "information on Board's website is in the public domain" unless otherwise indicated, and may be copied without permission, citing the Board. H.15 lists the 3-month bill secondary-market rate and needs no registration or FRED key. One constraint: the Fed's full-history files contain 2024+ dates, which the seal forbids fetching. Treasury's XML feed (`pages/xml?data=daily_treasury_bill_rates&field_tdr_date_value=<year>`, bill rates from 2002, "Looping through years is possible") is year-bounded and states no registration; Treasury's policy page carries no reuse statement either way. So the cash benchmark is not a blocker.

**Rewording I recommend.**
1. "No lawful free price source exists" is a universal negative the evidence cannot carry. Supported wording: "none was found among the sources read by two workers (20 and 23 ledger rows, overlapping); Stooq's and Nasdaq Data Link's terms remain unreadable to an agent".
2. Limit the named fact to stock prices. The cash benchmark is available.

## Task 2: independent reproduction
Own code: `scripts/extract_rows.py` (reads the 15 raw zips M2008-M2022 directly), `scripts/compute_g.py`, `scripts/usable_window.py`, `scripts/check_breaks.py`. Raw zip hashes pass `sha256sum -c`.

| Item | Archivist | Mine | Match |
|---|---|---|---|
| Cells with G, recommended history | 2,616 | 2,616 | yes |
| Per vintage M2011-M2020 | 291, 279, 277, 276, 287, 289, 229, 229, 229, 230 | identical | yes |
| Distinct industries | 292 | 292 | yes |
| Cell set and G values against `grid.csv` (checked afterwards) | - | 2,616 of 2,616 keys; max abs G difference 0 at six decimals | yes |
| Usable window | 2012-03-27 to 2022-03-30, 10.01 yr | same dates; 10.0068 yr | yes |
| Sessions in window | 2,519 | **2,520** | **no** |
| Restaurants 722500 D | 0.260432 (M2018), 0.298836 (M2019) | 0.260432 (8.37/10.86, row 75243), 0.298836 (8.47/11.42, row 67439) | yes |
| Restaurants G | 0.083265, 0.081873 | 0.083265, 0.081873 | yes |
| Target G(M2020) from 452000 | 0.033011 | 0.033011 (rows 34715, 35163, 29500, 29258) | yes |

**Discrepancy and cause.** The archivist's `calendar_nyse.py` adds next year's observed New Year holiday to the holiday set and returns "closed" before reaching its own exception line, so it drops Friday 31 December whenever 1 January is a Saturday: 2004-12-31, 2010-12-31 and 2021-12-31. NYSE traded on those days (BNN Bloomberg, Nov 2021, https://www.bnnbloomberg.ca/nyse-quirk-means-new-year-s-won-t-be-a-trading-holiday-1.1680032: "a full session on New Year's Eve"). The event researcher's sessions file and my separate rule-based calendar agree with each other on every day from 2009-05-01 to 2023-12-29. Effects: recommended 2,520 not 2,519; G(M2020) window 253 not 252; warm-up 732 not 731; strict total 758 not 757; lenient 1,953 not 1,952. Calendar years are unchanged, so no conclusion moves.

**Break classification checks.**
- All "changed" claims confirmed. My own parse of the QCEW 2012 table gives exactly the ten cross-group codes listed (2381/2383, 3219/3371, 3333/3341, 4236/4237, 4431/4512) plus 7221/7222 to 7225, which the archivist marks absent. The 2017 table gives 4521/4529 tied to 4522/4523, and 5171/5172 to 5173 (marked absent). No cross-group code is classified "same".
- Scope claims confirmed in BLS text and my employment ratios: 6241 (BLS: "this shift caused a scope increase for OES in NAICS 624120"; ratio 1.364), 7132 (local-government gambling "sampled with certainty" from the November 2011 sample; ratio 1.98), 5251 and 5259 (ratio 0.196 each).
- Ten "same" links sampled (3117, 3118, 3326, 5211, 2389; 2122, 5417, 5122, 6244, 2373): each has either no listed 6-digit change or changes closed inside the group.
- The 2017 notice lists 4522 and 4523 under 3-digit 452; the files hold 452100 and 452900 through M2016, only 452000 for M2017-M2021, and 455000 in M2022. Target's match is the broad series, as reported.
- Residual risk, not an error: 425100 has an employment ratio of 0.62 at M2017 to M2018, inside the archivist's [0.5, 2.0] tolerance and undocumented. It touches three cells.
- Release dates for M2009-M2021 match the "For release 10:00 a.m." line in each stored page.

## What remains possible
- All input-only work: the wage grid, event calendar, capacity bound, frozen specification and access tests need no prices.
- Cash benchmark from year-bounded Treasury pages or Fed H.15.
- Not attempted by me: Stooq's and Nasdaq's terms pages (blocked), a second pass on Internet Archive copies of WIKI, and Kaggle (account required, so out of scope).

## Smallest fact that would reverse the stop
One dated daily price file, lawfully in the workspace, that includes exited stocks, splits and dividends for 2012-03-27 onward, under terms that let an AI agent or an owner-run script process it. In practice that is the owner's own vendor licence with written confirmation of delisted coverage and agent use, which needs an account and so is the owner's decision. A verified account-free copy of WIKI would not reverse it: it ends 2018-03-27, its exit coverage is undocumented, and its publisher advised against using it for analysis.

## Files (sha256 in `out/SHA256SUMS.txt`)
`out/rights_checks.csv`, `out/review_cells.csv` (2,616 rows), `out/rows_08.csv` to `out/rows_22.csv`, `out/compute_g.log`, `out/usable_window.log`, `out/check_breaks.log`, `scripts/*.py`.

Rerun from `/home/user/wgt/review`:
```
for v in 08 09 10 11 12 13 14 15 16 17 18 19 20 21 22; do python3 -I scripts/extract_rows.py /home/user/wgt/wage/raw out/rows_$v.csv $v; done
python3 -I scripts/compute_g.py out /home/user/wgt/wage/break_classification.csv out
python3 -I scripts/usable_window.py /home/user/wgt/wage/raw/docs/nr /home/user/wgt/wage/raw/docs/release_archive.htm /home/user/wgt/events/out/nyse_sessions_2003_2023.csv
python3 -I scripts/check_breaks.py /home/user/wgt/wage/raw/docs/cew /home/user/wgt/wage/break_classification.csv out
```
