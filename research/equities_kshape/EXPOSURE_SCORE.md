# EXPOSURE_SCORE: firm income-exposure score E and the shared targets (specification for code)

Author: equities_kshape (claude-fable-5-2, Wave 2b), 2026-12-15. Status: proposal. Every rule below must be frozen
before Gate 1 and before any target data are loaded; each alternative tried afterwards is a trial. Items marked
UNVERIFIED are the author's recollection and must be confirmed by the builder from the named source. Source
numbers refer to SOURCES.md in this folder.

Naming used in all version 2 cards: LOW-INC = firms whose customers are mostly lower-income households;
HIGH-INC = firms whose customers are mostly higher-income households. (Version 1 said "low-exposure basket",
which was ambiguous.)

## 1. Inputs (all free)

- SEC Financial Statement Data Sets, quarterly zip files from 2009 Q1 (source 11, 21). Files SUB and NUM.
  Fields used, as named in the SEC documentation: SUB `adsh, cik, name, sic, countryba, form, period, fy, fp,
  filed, accepted, prevrpt`; NUM `adsh, tag, version, ddate, qtrs, uom, value, coreg, segments`.
- EDGAR Form 10-K documents (text of the primary document), located by `cik` and accession number.
- BLS Consumer Expenditure Survey Table 1101, "Quintiles of income before taxes: Shares of annual aggregate
  expenditures and sources of income" (source 22). XLSX files exist from 2004, PDF back to 1989 (source 6). Each
  row gives the share of that item's aggregate spending made by each income quintile; rows sum to 100.

## 2. Universe U(y), set once a year on the scoring date (1 January of year y)

A filer is in U(y) if all hold, using only filings accepted before the scoring date:
1. It files Form 10-K and appears in SUB.
2. `sic` is in 5200 to 5999 (retail trade, including eating places) or equals 7011 (hotels and motels).
   Excluded by rule: 5912 (drug stores: most revenue is paid by insurers, not household budgets) and 5541
   (gasoline stations: revenue follows fuel prices). The meaning of each code is UNVERIFIED; the builder reads
   the SEC SIC code list and records it.
3. `countryba` is US.
4. Revenue over the latest four reported fiscal quarters is at least 1,000 million dollars. (No price source is
   approved, so there is no market-value filter.)
5. At least nine consecutive fiscal quarters of revenue are available (needed for the target).

Pre-declared extension, counted as a separate trial: add `sic` 2300 to 2399 and 3100 to 3199 (apparel and
leather-goods makers), because several high-end brands are classified there. Expected size of U(y): unknown;
the author's guess of 60 to 150 firms is UNVERIFIED.

## 3. Leg A: category tilt from the Consumer Expenditure Survey

For survey year Y and item row c, let s_q(c) be quintile q's share of aggregate spending on c, and s_q(all) the
same for the row "Annual aggregate expenditures".

    tilt(c, Y) = ln[(s_1(c) + s_2(c)) / (s_1(all) + s_2(all))] - ln[s_5(c) / s_5(all)]

Positive means the item is bought disproportionately by the lowest two quintiles. Illustration only, by hand
from values returned by a summarizing fetch of the 2022 table (code must recompute): food at home about +0.49,
other lodging about -0.78, food away from home about -0.11, apparel and services about +0.03.

    A(i, y) = sum over c of w(i, c) * tilt(c, y - 2)

Year y - 2 is used because the table for year Y is published in the autumn of Y + 1 (one observed date: 2025
data on 2026-10-29, source 7).

Crosswalk w from `sic` to Table 1101 rows (a judgment table: freeze once; row names must be matched to the
table by the builder, and those not in source 22's fetch are UNVERIFIED):

| `sic` | Table 1101 rows and weights |
|---|---|
| 5411 | Food at home 1.0 |
| 5331, 5399 | Food at home 0.5; Housekeeping supplies 0.2; Personal care products and services 0.1; Apparel and services 0.1; Household furnishings and equipment 0.1 |
| 5311 | Apparel and services 0.6; Household furnishings and equipment 0.3; Personal care products and services 0.1 |
| 5600 to 5699, 5944 | Apparel and services 1.0 |
| 5700 to 5729 | Household furnishings and equipment 1.0 |
| 5730 to 5736, 5940 to 5949 except 5944 | Entertainment 1.0 |
| 5200 to 5271 | Household furnishings and equipment 0.5; Maintenance, repairs, insurance, other expenses (owned dwellings) 0.5 |
| 5500 to 5599 except 5541 | Vehicle purchases (net outlay) 1.0 |
| 5810, 5812 | Food away from home 1.0 |
| 7011 | Other lodging 1.0 |
| any other code in range | tilt 0 (all items) |

Known limit: Leg A measures category mix. It cannot separate a dollar store from a premium grocer.

## 4. Leg B: Form 10-K text

Document: the latest Form 10-K (not an amendment) with `accepted` before the scoring date. Strip markup; extract
Item 1 and Item 1A by heading (from "Item 1." to "Item 1B." or "Item 2."); if extraction fails, use the whole
document and set a flag. Lower-case; replace hyphens with spaces; split into sentences.

Customer tokens: customer, customers, consumer, consumers, guest, guests, shopper, shoppers, household,
households, client, clients, clientele, member, members.

Dictionary L (lower income). Counted anywhere: "low income", "lower income", "limited discretionary",
"paycheck to paycheck", "supplemental nutrition assistance", "food stamp", "government assistance",
"public assistance", "earned income tax credit", "child tax credit", "unbanked", "underbanked",
"value conscious", "budget conscious", "cash strapped", "rent to own", "lease to own", "layaway",
"credit constrained". Counted only in a sentence that also has a customer token: "fixed income",
"fixed incomes", "tax refund", "tax refunds", "benefit payments", "underserved", "subprime",
"financially constrained".

Dictionary H (higher income). Counted anywhere: "luxury", "affluent", "wealthy", "high net worth",
"high income", "higher income", "upper income", "high end", "higher end", "upscale", "fine jewelry",
"couture". Counted only with a customer token: "stock market", "equity markets", "financial markets",
"second home", "second homes".

Excluded on purpose: "minimum wage" (labour-cost context), "premium" (insurance and pricing contexts),
"wealth" alone ("a wealth of"). A sentence with both an L and an H phrase counts for neither.

n_L and n_H are the numbers of counted sentences. B(i, y) = ln[(1 + n_L) / (1 + n_H)]. A firm with no hits has
B = 0.

Anchor documents read this wave (two documents, an illustration and not a validation): a discount retailer's
10-K contains "Many of our customers have fixed or low incomes and limited discretionary spending dollars."
(source 12); a home-furnishings retailer's 10-K contains "particularly affected by the financial health of the
higher end customer" (source 29).

## 5. Combined score and baskets

z() standardizes across U(y). E(i, y) = z(A) + z(B). LOW-INC(y) is the top third of E; HIGH-INC(y) the bottom
third; the middle third is unused. E is a STOCK (a slow firm trait) and is used only to form baskets; it is never
a time-series signal. Pre-declared second version, counted as a trial: sector-neutral baskets from B alone,
ranked within two-digit `sic`.

## 6. Shared targets (all cards)

Revenue per fiscal quarter from NUM, `uom` USD, `coreg` empty, `segments` empty, first tag present in this order:
Revenues; RevenueFromContractWithCustomerExcludingAssessedTax; RevenueFromContractWithCustomerIncludingAssessedTax;
SalesRevenueNet; SalesRevenueGoodsNet (tag names UNVERIFIED against the taxonomy). Use `qtrs` = 1 values; the
fourth quarter is the `qtrs` = 4 value minus the three reported quarters. Take each value from the earliest
filing that reports it (as first filed, never restated). Cost of revenue likewise from CostOfRevenue,
CostOfGoodsAndServicesSold, CostOfGoodsSold, or Revenues minus GrossProfit.

- g(i, q) = ln[Rev(q) / Rev(q - 4)]. Revenue surprise SUR(i, q) = g(i, q) minus the mean of g over the four
  previous quarters. Drop firm-quarters with |g| above 0.5; winsorize SUR at the 1st and 99th percentiles of
  each bucket. This is surprise against a mechanical forecast, a PROXY for surprise against consensus.
- Gross-margin change DGM(i, q) = GM(q) - GM(q - 4), with GM = 1 - cost of revenue / revenue.
- Bucket b = the calendar quarter that contains the middle month of the fiscal quarter.
- Y(b) = mean SUR over LOW-INC firms in b minus mean SUR over HIGH-INC firms in b. G(b) is the same for DGM.
- Decision date for bucket b: the last business day of the previous calendar quarter. Every predictor must be
  public by then. No firm in bucket b has reported that quarter by the decision date.
- Development buckets: from the first bucket with data (about 2010 Q3, to be computed) to 2023 Q4.

## 7. Validation and acceptance rule

All of V1 to V5 must pass, or every card that uses E is blocked. V1 to V4 use no target data.

- V1 coverage: at least 20 firms in each basket in at least 80 percent of development years.
- V2 independent-source check (spec section 6): Spearman rank correlation between the firm-average of A and
  the firm-average of B, over firms with at least one text hit, is positive at one-sided p below 0.05.
- V3 text precision: 100 hit sentences per dictionary, drawn with a fixed seed, are labelled by a checker that
  sees neither firm names nor outcomes ("does this sentence describe the income or wealth of the firm's
  customers?"). Precision must be at least 0.80 for each dictionary. Phrases with precision below 0.5 on ten or
  more samples are dropped once, before target data are loaded.
- V4 stability: rank correlation of E between consecutive years at least 0.8.
- V5 outcome check: the registered test of H-equities_kshape-02 (response to dated low-income transfer cash).
- Not possible in this build: a check that the LOW-INC minus HIGH-INC spread is not a market-beta, size or
  quality spread. It needs single-name prices, for which no licensed free source exists.

## 8. Known weaknesses

- The dictionaries and the crosswalk were written by a model that knows which retailers did well or badly through
  2026. Generic phrases limit this; they do not remove it.
- Few firms state customer income; many will score B = 0 and be ranked by Leg A alone.
- Customer mix changes over the cycle (trade-down); an annual score cannot follow it.
- Units differ: Leg A is consumer units by quintile of income before taxes; Leg B has no unit. Results must be
  described as "firms sorted by a customer-income exposure score", not as household-income-group results.
- V5 uses development-period revenue; those quarters cannot later be cited as independent support.
- 53-week fiscal years and acquisitions distort year-over-year revenue; the |g| filter is crude.
