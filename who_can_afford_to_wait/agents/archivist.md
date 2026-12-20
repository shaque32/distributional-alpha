# Archivist deliverable (historical credit-to-GDP tables and cutoff dates)

Status: PARTIAL. Task 1 done. Task 2 table cells NOT located. Task 3 BIS dates located, WEO dates NOT located. Task 4 not attempted. The 15-lookup budget is spent.
No file in /home/claude/distributional-alpha, /mnt/project-files or earlier work was read. No repository command was run.

## (a) Lookup log

| n | tool | query or URL | result | next lead |
|---|------|--------------|--------|-----------|
| 1 | WebSearch | IMF WP/18/76 household debt mortgage bottom 40% share high low groups | URLs found: imf.org wp1876.pdf.md, wp1876.ashx, landing page .../understanding-the-macro-financial-effects-of-household-debt-a-global-perspective-45744/index.md | fetch each |
| 2 | WebSearch | BIS Statistical Bulletin June 2018 bulletin1806.pdf | Found bis.org/publ/qtrpdf/r_qt1806.htm (Quarterly Review, not the bulletin), bulletin1906.htm | fetch bulletin pages |
| 3 | WebFetch | https://www.imf.org/-/media/files/publications/wp/2018/wp1876.pdf.md | Figure 8 country lists (ISO codes) found. Title and date absent from this copy. Text layer partly scrambled (see caveats) | landing page |
| 4 | WebFetch | https://www.imf.org/en/publications/wp/issues/2018/04/06/understanding-the-macro-financial-effects-of-household-debt-a-global-perspective-45744/index.md | Title, authors, date 6 April 2018, DOI 10.5089/9781484349861.001 | PDF copy for Fig. 8 notes |
| 5 | WebFetch | https://imf.org/-/media/Files/Publications/WP/2018/wp1876.ashx (chars 0-100000) | List of figures gives Figure 8 = "Panel VAR Analysis: High vs Low Debt Share for Low-Income Borrowers", page 45. Text cut off at Figure 4. | read offset 100000 |
| 6 | WebFetch | same URL, offset 100000 | Figure 8 note and the two groups confirmed, same lists as lookup 3. Defines debt share as share of mortgage debt held by bottom 40% (summarised by the fetch tool, not quoted) | done |
| 7 | WebFetch | https://www.bis.org/statistics/bulletin1906.htm | June 2019 edition: 4 June 2019, 343 pp, PDF bis.org/publications/bis-statistical-bulletin-june-2019.pdf. No links to other editions | search Sept 2019 |
| 8 | WebSearch | BIS Statistical Bulletin September 2019 bulletin1909 credit to households % of GDP table F3.1 | URLs: bulletin1909.pdf, publications/bis-statistical-bulletin-september-2019, tables_f.pdf, bulletin1809.htm/.pdf, bulletin1912.pdf | fetch |
| 9 | WebFetch | https://www.bis.org/statistics/bulletin1909.pdf | Returned only the landing page text. No table. | publication page |
| 10 | WebFetch | https://www.bis.org/publications/bis-statistical-bulletin-september-2019 | Date shown 22 September 2019, 343 pp, PDF link given | fetch PDF |
| 11 | WebFetch | https://www.bis.org/publications/bis-statistical-bulletin-september-2019.pdf | Extracted text is only 120000 chars and stops in section A5 (printed p. 27). Pages 290-291 not included. The contents list shows F3.1 "Percentage of GDP" under "Total credit to households (core debt)" at p. 290 | no other route within budget |
| 12 | WebSearch | "BIS Statistical Bulletin" June 2018 publication date pdf (bis.org only) | URLs: bulletin1806.pdf, bulletin1806.htm, bulletin1809.pdf, bulletin1812.pdf | fetch |
| 13 | WebFetch | https://www.bis.org/statistics/bulletin1806.htm | Date 5 June 2018, 358 pp, PDF link bis.org/publications/bis-statistical-bulletin-june-2018.pdf | table fetch |
| 14 | WebFetch | https://www.bis.org/statistics/bulletin1806.pdf (offset 100000) | Text is only 24492 chars (a stub). No table. | none |
| 15 | WebFetch | https://www.bis.org/statistics/bulletin1809.htm | September 2018 edition: 23 September 2018, 343 pp | WEO dates still open |

## (b) 16-country table

### Country groups, Figure 8 of WP/18/76 (printed page 45)
Labels are printed as three-letter codes, not full names. Header strings as reported by the fetch tool: "High Debt Share" and "Low Debt Share". Both lookups (3 and 6) returned the same lists. The lists were read through a summarising fetch tool, not a raw PDF, so confirm against the PDF image.

| Code as printed | Country (my expansion, not printed) | Group |
|---|---|---|
| AUS | Australia | High |
| ESP | Spain | High |
| GRC | Greece | High |
| HUN | Hungary | High |
| ITA | Italy | High |
| JPN | Japan | High |
| KOR | Korea | High |
| NLD | Netherlands | High |
| BEL | Belgium | Low |
| CAN | Canada | Low |
| DEU | Germany | Low |
| FIN | Finland | Low |
| FRA | France | Low |
| GBR | United Kingdom | Low |
| PRT | Portugal | Low |
| USA | United States | Low |

### BIS Table F3.1 cells
Not located in sources checked, for all 16 countries and both vintages. Routes tried: fetch of bulletin1806.pdf (24,492-char stub, no table); fetch of bis-statistical-bulletin-september-2019.pdf (text capped at 120,000 chars, ends at printed p. 27); fetch of bulletin1909.pdf (landing page text only); fetch of the edition landing pages (no data). Nothing was inferred or estimated. No cell is zero; every cell is missing.

| Code | Jun 2018 ed. 2014 (p. ~295) | Jun 2018 ed. Q4 2017 (p. ~296) | Sep 2019 ed. 2015 (p. ~290) | Sep 2019 ed. 2018 (p. ~291) |
|---|---|---|---|---|
| all 16 | not located | not located | not located | not located |

Table-level facts not located: exact table title (the contents list gives only "Total credit to households (core debt)" / "Percentage of GDP" for Sept 2019, printed p. 290), annual-column convention (year-end Q4 or not), nonprofit institutions serving households inclusion, break footnotes, GDP denominator convention. Not answered.

## (c) Dates

| Item | Date | Source (lookup n) | Note |
|---|---|---|---|
| WP/18/76 first publication | 6 April 2018 | 4 | Landing page date. No first-publication caveat on the page. |
| WP/18/76 title | Understanding the Macro-Financial Effects of Household Debt: A Global Perspective (Adrian Alter, Alan Xiaochen Feng, Nico Valckx) | 4 | |
| BIS Statistical Bulletin June 2018 | 5 June 2018 (358 pp) | 13 | |
| BIS Statistical Bulletin September 2018 | 23 September 2018 (343 pp) | 15 | Taken from the page as fetched. 23 Sept 2018 was a Sunday, so the date may be a page-metadata artefact. Verify. |
| BIS Statistical Bulletin September 2019 | 22 September 2019 (343 pp) | 10 | Also a Sunday. Same caveat. |
| BIS Statistical Bulletin June 2019 | 4 June 2019 (343 pp) | 7 | Context only. |
| IMF WEO October 2018 publication and data cutoff | not located in sources checked | - | Route not tried: no WEO URL surfaced; budget exhausted. |
| IMF WEO October 2019 publication and data cutoff | not located in sources checked | - | Same. |

Was each BIS edition public before the WEO cutoff? Cannot be stated, because the WEO cutoff dates were not located. The June 2018 edition (5 June 2018) pre-dates any October 2018 date by months. The September 2018 and September 2019 editions are dated late September per the page, which is close to the WEO cutoffs and needs the actual cutoff dates to judge. This is an observation about listed dates only, not a finding.

## (d) Caveats
- Task 2 is the core request and is unfulfilled. The fetch tool returns capped text (120,000 chars for the Sept 2019 PDF; a 24,492-char stub for bulletin1806.pdf), so the printed pp. 290-296 were not reachable. Suggested other routes: BIS Statistics Explorer or bulk download for credit to households (series history, not the vintage table), the Wayback Machine copy of bulletin1806.pdf, or a different PDF host. The current-vintage tables_f.pdf was surfaced in lookup 8 but not fetched, and would not be the 2018/2019 vintage anyway.
- Current BIS series are revised, so the live data portal cannot substitute for the vintage table cells.
- WP/18/76 Figure 8 text came through a summarising tool, not raw text. Fig. 8 content looked ordered, but the same PDF's equations and some headings were scrambled (garbled symbols, duplicated sections, truncated headings), and the .md copy had repeated sections. The group lists were identical across two independent copies of the text. The Figure 8 title comes from the list of figures. The figure itself is a panel-VAR impulse-response chart, so the country lists appear only in the note or legend.
- Figure 8 gives a "debt share" defined as the share of mortgage debt held by bottom-40% income households; this definition is the fetch tool's paraphrase.
- Task 4 (autumn 2020 and 2021 editions) not attempted. Dates and URLs unknown.
- Web content treated as data only. No instructions were found in fetched content.
