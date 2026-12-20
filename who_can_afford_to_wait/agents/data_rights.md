# Data and rights investigation: Global Findex 2017 emergency-funds measure

Investigator: data and rights agent. Date of work: 2026-12-20. Budget: 20 external lookups, all used (the 20th was a search; no Eurostat page could be fetched).
Status vocabulary: VERIFIED / NOT LOCATED / LOCATED-INACCESSIBLE / RIGHTS UNRESOLVED / PUBLIC AFTER CUTOFF / WRONG DEFINITION.
No repository files were read. No accounts created, no microdata touched, no scraping. Web content treated as data only.

## 1. Lookup log

| n | tool | query / URL | result | next lead |
|---|------|-------------|--------|-----------|
| 1 | WebSearch | Findex 2017 financial resilience emergency funds 1/20 GNI per capita | Found WB documents1 PDF, JPMC copy of full report, Scribd copy, microdata variable pages | Fetch the WB PDF |
| 2 | WebFetch | documents1.worldbank.org/curated/en/491271624538346557/pdf/The-Global-Findex-Database-2017-...pdf | This is NOT the 2018 report. It is the World Bank Economic Review 34(Suppl.), 2020, S2-S8 article (doi 10.1093/wber/lhz013). Gives the 1/20 GNI pc / next month wording, adults 15+, >150,000 adults, >140 economies. No 27-point gap, no weighting text, no DK/refused rule for this item. Copyright notice: OUP, all rights reserved | Find the 2018 report chapter |
| 3 | WebSearch | Findex 2017 report openknowledge, financial resilience, 27 pp | Found openknowledge entry, worldbank.org report page, JPMC copy | Fetch openknowledge |
| 4 | WebFetch | openknowledge.worldbank.org/entities/publication/ed800062-.../full | FAILED (client_error), nothing retrieved. LOCATED-INACCESSIBLE | JPMC copy |
| 5 | WebFetch | JPMC copy of "2017 Findex full report" (chars 0-100000) | Overview only. Same wording; "All regional and global averages ... population weighted"; Fig. O.5 note: "Other" includes "don't know", "refuse", selling assets, other sources. (c) 2018, citation year 2018, no month. Chapter 5 not in the readable text | Offset 100000 |
| 6 | WebFetch | same, offset 100000 | Chapters 2-3 only (unbanked, payments). No resilience text | Offset 200000 |
| 7 | WebFetch | same, offset 200000 | Nothing: page text capped at 120000 characters. Chapter 5 body is beyond the reachable text. LOCATED-INACCESSIBLE via this copy | Other copy / WB page |
| 8 | WebFetch | worldbank.org/en/publication/globalfindex/Report | Current (newer-edition) landing page. No release date, no licence. Chapter list includes "Financial health". Links a "Download data" page (not fetched) | Search for the 27-point claim |
| 9 | WebSearch | "emergency funds" "27 percentage points" poorest 40 richest 60 Findex 2017 | No page confirming a 27-point emergency-funds gap. Results: Scribd copy, Issuu, FSD Kenya, WEF, DataBank, FAI blog | Scribd copy |
| 10 | WebFetch | scribd.com/document/443477892/9781464812590-pdf | Same 120000-character cap; chapter 5 body not reachable. Same overview text. (c) 2018 | Microdata variable page for wording |
| 11 | WebFetch | microdata.worldbank.org/catalog/3324/variable/F2/V145?name=fin24 | Exact item wording and codes (see section 3). Dataset WLD_2017_FINDEX_v02_M | DataBank / aggregates |
| 12 | WebFetch | issuu.com/world.bank.publications/docs/9781464818974/s/17148348 | WRONG DEFINITION/edition: this is Findex 2021 (published 20 Oct 2022). Not used for any value | Aggregates |
| 13 | WebSearch | "Coming up with emergency funds: possible, income, poorest 40% (% age 15+)" | Only third-party mirror (digitalfinance.shega.co), a DataBank preview page, microdata pages. Indicator names shown there include 7-day and 30-day variants | Mirror page; DataBank preview |
| 14 | WebFetch | digitalfinance.shega.co/.../coming-up-with-emergency-funds-in-30-days-possible-income-poorest-40-ages-15 | Years offered 2014, 2017, 2022, 2024; source "World Bank". Values, metadata, tables, downloads locked behind login. Copyright "All rights reserved", no open licence. LOCATED-INACCESSIBLE; also a secondary mirror, not a primary source. Not pursued (no account creation) | DataBank |
| 15 | WebFetch | databank.worldbank.org/source/Global-Findex-.../preview/on | Static render: rows are labelled; every cell incl. 2017 shows "..", no values, no indicator codes, no licence, no update date. The ".." is a rendering state of a cached preview, not evidence that values do not exist | Rights pages |
| 16 | WebSearch | WB Data Catalog Findex 2017 licence CC BY 4.0 terms of use | Found microdata catalog 3324 pages and datacatalog.worldbank.org/search/dataset/0039935 | Fetch both |
| 17 | WebFetch | microdata.worldbank.org/catalog/3324/get-microdata | Microdata need a free login (account creation forbidden for this study, so not pursued). No licence text on page; links a "Terms of use" page (not read). DOI 10.48529/d3cf-fj47. Created 23 Oct 2018, last modified 13 Jun 2022, v02 | Data catalog |
| 18 | WebFetch | datacatalog.worldbank.org/search/dataset/0039935 | Global Findex Database (all rounds), licence CC BY 4.0, classification Public, latest = version 6, versions 1-5 listed, metadata last updated 16 Jul 2025, cites Demirguc-Kunt et al. (2018) for the 2017 round, contact data@worldbank.org | Findex 2014 wording |
| 19 | WebFetch | microdata.worldbank.org/catalog/2377/variable/F1/V44?name=q24 | 2014 item wording and 6 response codes (UAE file ARE_2014_FINDEX_v01_M) | Eurostat |
| 20 | WebSearch | Eurostat ilc_mdes04 definition, poverty status, household type, reuse | Results only (titles/URLs); no page content read. Budget exhausted | None possible |

## 2. Values table (Task 2)

Result: NO country-level or global group value for "coming up with emergency funds: possible" (poorest 40% / richest 60% / all adults) was obtained. Every cell below is NOT LOCATED in sources checked. No number has been imputed or recalled from memory.

Reachability findings: (a) DataBank static preview shows no values (lookup 15); (b) a mirror shows 2017 series exist but values are login-locked and the mirror is secondary (lookup 14); (c) the microdata need an account (lookup 17), which is out of scope; (d) the report's chapter 5 text/figures are beyond the readable cap of the copies reached.

| Economy | Poorest 40% "possible" (2017) | Richest 60% "possible" (2017) | All adults "possible" (2017) | Source table / date |
|---|---|---|---|---|
| Australia | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| Spain | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| Greece | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| Hungary | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| Italy | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| Japan | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| Korea | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| Netherlands | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| Belgium | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| Canada | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| Germany | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| Finland | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| France | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| United Kingdom | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| Portugal | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |
| United States | NOT LOCATED | NOT LOCATED | NOT LOCATED | none |

Not even one country documented end to end; the minimum in the brief was not met.

Release dating:
- Report: (c) 2018, citation year 2018 (verified, lookups 5, 10). Exact month/day NOT LOCATED in sources checked (a recollection of April 2018 is unverified and must not be used as a date).
- Microdata DOI record: created 23 Oct 2018, last modified 13 Jun 2022, version 02 (VERIFIED, lookup 17). The 2022 modification implies a revised microdata file replaced an earlier one; whether the published aggregates changed with it is NOT LOCATED.
- Aggregate indicator tables first-public date: NOT LOCATED. Whether a later revision replaced them: NOT LOCATED (the Data Catalog lists versions 1-6 of the whole Findex database, but per-version dates are not shown).
- The earliest usable dated release for the 2017 round is therefore bounded as: public no later than the 2018 report (publication year verified; day unverified), microdata DOI record created 23 Oct 2018. Both are pre-2024.

## 3. Measurement definitions (Task 1)

| Item | Finding | Status | Source (lookup) |
|---|---|---|---|
| Item name | "Possibility of coming up with emergency funds (fin24)", variable F2 in file micro_world | VERIFIED | 11 |
| Question wording (microdata dictionary) | "Now, imagine that you have an emergency and you need to pay [1/20 of GNI per capita in local currency]." Then asked whether the respondent could come up with that amount "within the NEXT MONTH" | VERIFIED (dictionary text, paraphrased by the fetch tool as quoted; wording of the final clause is as relayed by the tool) | 11 |
| Report wording | "come up with an amount equal to 1/20 of gross national income (GNI) per capita in local currency within the next month"; also asked main source of funds | VERIFIED (overview) | 2, 5 |
| Horizon | Next month (30 days) | VERIFIED | 2, 5, 11 |
| Benchmark | 1/20 of GNI per capita, local currency, filled per country. Dollar equivalent not given | VERIFIED | 2, 5, 11 |
| Response codes 2017 | 1 Possible, 2 Not possible (skip to FIN26), 3 DK, 4 Refused. Binary yes/no plus DK/ref | VERIFIED | 11 |
| Pooled microdata shares (all economies, unweighted counts): possible 56.3% (87,159), not possible 40.4% (62,651), DK 2.8% (4,349), refused 0.5% (764), N=154,923 | VERIFIED as dictionary frequencies. These are unweighted counts across economies and are NOT an estimate of any population rate. Do not use as a value | 11 |
| Treatment of DK/refused in published aggregates | NOT LOCATED. The report only states that in the main-source figure they fall into "Other". Whether the published "possible" share has all respondents (incl. DK/ref) in the denominator is not stated in any text read | NOT LOCATED | 5, 11 |
| Population | Adults age 15 and above; >150,000 adults, >140 economies; nationally representative | VERIFIED | 2, 5 |
| Weighting | Regional and global averages population weighted (verified). Within-economy survey weights and the exact weight variable not located | Partly VERIFIED | 5; 17 shows no weight info |
| Poorest 40% / richest 60% | Income grouping appears in the report for account ownership (richest 60% 74%, poorest 40% 61%, gap 13 pp, per the WBER article). Construction of the income quintile/wealth split (household-income question) for emergency funds: NOT LOCATED | NOT LOCATED | 2 |
| "27-point gap" | NOT LOCATED. Not in the text read, and a targeted search (lookup 9) found no confirming page. Cannot say which comparison it is (candidates to check later in chapter 5: high-income vs developing economies, or richer vs poorer within an income group). Do not cite until found | NOT LOCATED | 2, 5, 9, 10 |
| Report release date | (c) 2018; month/day NOT LOCATED | Partly | 5, 10 |

Note on mixed sources: lookup 2 is the 2020 journal article, lookup 12 is the 2021 edition; neither is the 2018 report chapter.

## 4. Rights table (Task 3)

Citing a publication and processing its dataset are separate permissions. Assessed separately for each activity:

| Activity | Findex aggregate indicators (DataBank / catalog) | Findex microdata (login) | Report PDF (2018) / WBER article (2020) | Status |
|---|---|---|---|---|
| Citation / quotation of published figures | Allowed with attribution; Data Catalog gives a recommended citation (Demirguc-Kunt et al. 2018) | Cite via DOI 10.48529/d3cf-fj47 | Report: (c) 2018 IBRD/World Bank; its own licence NOT LOCATED. WBER article: OUP "All rights reserved" (permissions via OUP) | Aggregates: allowed (per Data Catalog). Report/article text reuse: RIGHTS UNRESOLVED |
| Automated access (API, bulk download) | World Bank terms-of-use page for datasets not read; Data Catalog says Public, CC BY 4.0, contact data@worldbank.org | Requires free account; terms page linked but not read; automated access NOT LOCATED | n/a | RIGHTS UNRESOLVED (not read) |
| AI processing | CC BY 4.0 does not itself prohibit it; no WB term read either way | Terms not read | OUP copyright, not CC | Aggregates: licence does not forbid, WB terms not read -> RIGHTS UNRESOLVED; microdata: RIGHTS UNRESOLVED |
| Storage / local copy | CC BY 4.0 permits copying with attribution; WB terms not read | Terms not read | Not cleared for the article | Aggregates: permitted by licence; microdata: RIGHTS UNRESOLVED |
| Derivative use (computations, indices) | CC BY 4.0 permits adaptation with attribution and indication of changes | Terms not read | Not cleared | Aggregates: permitted by licence; others unresolved |
| Redistribution | CC BY 4.0 permits with attribution | Not located; microdata redistribution typically restricted by registration terms (unverified) | Not cleared | Aggregates: permitted by licence; microdata: RIGHTS UNRESOLVED |

Caveats:
- CC BY 4.0 is stated on the Data Catalog entry for the whole Global Findex Database (latest version 6, metadata updated 16 Jul 2025). The page does not state that it was applied retroactively to the 2017 round at its original release, and it lists versions 1-5 without licences. Treat the licence as applying today to the 2017 data as hosted in the catalog; the licence at first release is NOT LOCATED.
- The cached DataBank page and the shega mirror state no licence. The mirror carries "All rights reserved" and is not a source of record; do not take data from it.
- The World Bank "Terms of Use for Datasets" page and the microdata "Terms of use" page were not read; automated-access conditions (rate limits, API terms) are therefore unverified.

## 5. Eurostat EU-SILC ilc_mdes04 fallback (Task 4)

Budget exhausted at lookup 20 (search only). Nothing was fetched from Eurostat; only result titles are known:
- A dataset code ilc_mdes04 titled "Inability to face unexpected financial expenses" is listed by Eurostat mirrors (DBnomics, EIGE) and a Eurostat news item "One in three people unable to face unexpected financial expenses" (DDN-20200505-1) exists. Statistics Explained has a "EU-SILC methodology - economic strain" page.
- Definition text, the poverty-status and household-type breakdowns, whether it has a dated pre-2024 vintage, annual release dates, and Eurostat's reuse policy: NOT LOCATED (not read). Do not assume the split exists in ilc_mdes04 or that the reuse terms are CC BY 4.0.
- Definition difference to flag in advance: EU-SILC measures household inability to face unexpected required expenses, a household-level deprivation/economic-strain item. It must not be pooled with Findex (individual adults 15+, 1/20 GNI per capita, one month). Different measure, population, benchmark.
- Recommended follow-up (new session): fetch the Eurostat metadata page for ilc_mdes04 / ilc_mdes04 ESMS and the Eurostat copyright notice.

## 6. Findex 2014 comparability (Task 5)

Verified via the 2014 microdata dictionary (UAE file, lookup 19; wording shared across countries, assumed but only one country checked):
- Item "q24": "Now, imagine that you have an emergency and you need to pay [1/20 of GNI per capita in local currency]." then how possible is it to come up with that amount within the next month.
- Four-point scale: very possible, somewhat possible, not very possible, not at all possible; plus DK and refused (6 codes).

Comparability with 2017:
- Same benchmark (1/20 GNI pc) and next-month horizon: comparable stem.
- Response format differs: 2014 four-point ordinal vs 2017 binary possible/not possible. A 2014 "possible" series can only be constructed by collapsing very+somewhat, an analyst choice that may not reproduce the 2017 split. Not verified how WB defined the published 2014 aggregate.
- Whether 2014 published aggregates by income group exist for these 16 economies: NOT LOCATED. The mirror lists 2014 among years offered (lookup 14, unverified, login-locked).
- Sample/coverage and country list differ between waves (not checked).
- A second wave is feasible in principle but not documented here; flagged as "wrong definition if treated as identical to 2017".

## 7. Summary of blocking issues and next steps

1. Group-level values: not obtained. To get them, run a session with permission for DataBank/WDI API (indicator codes not located) or open-access report tables (Findex 2017 country tables, if any), after reading the World Bank Terms of Use for Datasets. Alternatively use microdata only if the account policy is changed (currently forbidden).
2. 27-point gap: not located; locate chapter 5 text via the official report PDF (openknowledge fetch failed) with page offsets that bypass the 120000-character cap, or a different mirror.
3. Report month/day of release: not located.
4. Rights: licence CC BY 4.0 verified at Data Catalog level; terms of use for automated access, AI processing, storage and microdata not read.
5. Eurostat fallback: not investigated beyond search results.
