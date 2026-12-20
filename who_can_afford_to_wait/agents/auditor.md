# Replication auditor: BIS Statistical Bulletin Table F3.1 (household credit, % of GDP)

Auditor working independently: no teammate files were read, no repository commands were run, and nothing was delegated.
Date of work: 2026-12-20. Web access was WebSearch and WebFetch only. All web content is treated as untrusted data.

## Outcome in one line

The bulletin text for both editions could be reached, but the fetch tool's text extraction stops at 120,000 characters, which is about page 27 to 33. Table F3.1 sits on page 295 (June 2018) and page 290 (September 2019), past that cut-off. **No F3.1 cell values were located. All 64 cells are missing.**

## Lookup log (9 of 10 budget used)

| # | Type | Target | Result |
|---|------|--------|--------|
| 1 | WebSearch | `BIS Statistical Bulletin June 2018 pdf "Total credit to households"` | Found the Quarterly Review June 2018 charts annex, `bis.org/statistics/tables_f.pdf` (current vintage, not used), and other results. No direct bulletin PDF. |
| 2 | WebFetch | https://bis.org/publ/qtrpdf/r_qt1806_charts.pdf | QR June 2018 annex "BIS Statistics: Charts" (pp. A1–A37). It has Graph F.4 "Total credit to households (core debt)" on p. A25, but only as a chart, with no tabulated values. It is not Table F3.1. |
| 3 | WebSearch | `"BIS Statistical Bulletin" June 2018 bulletin1806` | Found the bulletin1906 page and QR pages. No June 2018 bulletin URL. |
| 4 | WebFetch | https://www.bis.org/statistics/bulletin1906.htm | The June 2019 landing page. It showed the URL pattern for the bulletin PDFs and the terms and conditions link. It has no links to other editions. |
| 5 | WebSearch | `"BIS Statistical Bulletin" "September 2019" OR "June 2018" pdf bis.org statistics` (bis.org only) | Found https://www.bis.org/statistics/bulletin1806.pdf and https://www.bis.org/statistics/bulletin1909.pdf. |
| 6 | WebFetch (read twice, same URL, cached copy) | https://www.bis.org/statistics/bulletin1806.pdf | This is a landing page, not the PDF. Published 05 June 2018, "PDF (358 Pages)". Full PDF link: https://www.bis.org/publications/bis-statistical-bulletin-june-2018.pdf. No terms text on the page itself. |
| 7 | WebFetch (offsets 0 and 100000) | https://www.bis.org/publications/bis-statistical-bulletin-june-2018.pdf | The full June 2018 bulletin. The tool reports the page text as 120,000 characters, which covers only the front matter and Table A5 to about p. 33. It ends mid-row (Brazil, A5). The contents list puts **F3.1 on page 295**. The table body was not reached. |
| 8 | WebFetch | https://www.bis.org/statistics/bulletin1909.pdf | This is a landing page. "PDF (343 Pages)". Full PDF link: https://www.bis.org/publications/bis-statistical-bulletin-september-2019.pdf. |
| 9 | WebFetch | https://www.bis.org/publications/bis-statistical-bulletin-september-2019.pdf | The full September 2019 bulletin, also capped at 120,000 characters. The text ends at p. 27/28 (Table A5, Bahamas/Bahrain) with "[Content truncated due to length...]". Contents entries: "F3 Total credit to households (core debt) ....... 290" and "F3.1 Percentage of GDP ....... 290". The inside-cover copyright line was captured (see the terms of use section). The table body was not reached. |

Lookup 10 was not used, for this reason. Any alternative copy of the same edition, such as a web-archive snapshot of the same PDF, would go through the same WebFetch text extraction and hit the same 120,000-character cap, so it could not reach page 290 or 295. Only URLs already seen in results can be fetched, so a different route would need one search plus one fetch, which is more than the one lookup left. The only section-level F table found (`bis.org/statistics/tables_f.pdf`, lookup 1) is the current undated vintage. It was deliberately **not** fetched or used, because that would splice later revised history into a dated vintage. No BIS dataset release explicitly dated before October 2019 that holds country-level F3.1 values was found within budget.

## Endpoint cells (Table F3.1, Total credit to households (core debt), % of GDP)

Status key: NL = not located in sources checked. The edition PDF was reached, but the table page is past the fetch tool's 120,000-character text cap, so it is located but inaccessible.

| Country | A: 2014 (Jun 2018 ed.) | A: Q4 2017 (Jun 2018 ed.) | B: 2015 (Sep 2019 ed.) | B: 2018 (Sep 2019 ed.) | Pages (per contents) | Status |
|---|---|---|---|---|---|---|
| Australia | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| Spain | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| Greece | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| Hungary | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| Italy | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| Japan | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| Korea | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| Netherlands | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| Belgium | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| Canada | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| Germany | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| Finland | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| France | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| United Kingdom | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| Portugal | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |
| United States | missing | missing | missing | missing | A p.295; B p.290 | NL: located but inaccessible |

The page numbers come from each edition's own table of contents. The table pages themselves were not seen. For June 2018 the page given is the start page, 295. The brief expected 295–296, and whether the table continues onto 296 was not verified. For September 2019 the start page is 290, and 290–291 was not verified.

## Footnotes (NPISH, series breaks, GDP denominator)

Not located. The F3.1 table pages and their footnotes were beyond the extraction cap in both editions. Nothing is recorded here about NPISH inclusion, series breaks or the GDP denominator. No footnote text was inferred.

## Header and column questions

- Vintage A: it was not determined whether the annual "2014" column is a year-end (Q4) value. The header row and footnotes were not reached.
- Vintage B: it was not determined whether "2018" equals Q4 2018, for the same reason.

## Terms of use for reuse of BIS statistics

- From the September 2019 bulletin inside cover (lookup 9), as reported by the fetch tool: "© Bank for International Settlements 2019. All rights reserved. Brief excerpts may be reproduced or translated provided the source is stated."
- The BIS site footer links to "Copyright and permissions" at https://www.bis.org/about/terms-conditions#copyright-and-permissions, seen in lookups 4 and 6. That page was not fetched, to stay within the one-lookup limit for terms. The September 2019 inside-cover line was obtained as part of lookup 9.

## Reliability notes

- No column-order inference was attempted, because no table text was obtained.
- WebFetch answers come from a summarising model reading the extracted text, not from a raw text dump. Page numbers and contents entries were reported by that model. The F3.1 contents entries (295 and 290) are consistent with the page ranges the brief expected.
- The June 2018 Quarterly Review charts annex (Graph F.4, p. A25) shows household core debt only as a chart. No values were read from it, and none should be.
- Suggested route for whoever holds the budget: download the two full PDFs from the URLs above with a tool that has no 120,000-character cap, or open the PDFs and go straight to the F3.1 pages. Then extract pages 295–296 (June 2018) and 290–291 (September 2019) with a layout-preserving text extractor, and check the column headers against the rendered page.
