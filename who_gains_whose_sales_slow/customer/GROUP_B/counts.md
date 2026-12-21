# Counts, GROUP B (Customer researcher)

Every number below is computed by scripts/finalize.py from screen.csv and assignments.csv.

## Issuers after each filter

| Filter | Issuers | Listed 10-K filings |
|---|---|---|
| Candidates in group B (candidates.csv) | 407 | 2125 |
| After structural screening (decision = proceed) | 95 | 489 |
| With at least one 10-K accepted (bound >= 0.70) | 38 | 148 |

## Accepted issuer-years (10-K filings) and issuers by category

| Category | Accepted issuer-years | Accepted issuers |
|---|---|---|
| Apparel and services | 117 | 31 |
| Household furnishings and equipment | 21 | 4 |
| Personal care products and services | 6 | 1 |
| Food at home | 4 | 2 |
| Total | 148 | 38 |

## Screening rejects by reason code (issuers)

- product_not_in_dictionary: 66
- multiple_categories: 58
- business_customers: 51
- third_party_payers: 34
- government_funded: 14
- wholesale: 11
- non_US_over_30pct: 10
- indeterminate: 8
- business_nonUS: 8
- multiple_categories_nonUS: 7
- not_consumer: 6
- franchisor: 5
- non_US: 5
- non_US_franchisor: 4
- non_US_wholesale: 3
- non_US_multiple: 2
- non_US_government_funded: 2
- government_funded_nonUS: 2
- mixed_franchise_nonUS_business: 1
- manufacturer_wholesale: 1
- wholesale_bound_fails: 1
- diversified_education_media: 1
- non_US_franchise: 1
- mixed_E&P: 1
- wholesale_bullion: 1
- bound_fails_concessions: 1
- non_US_pawn: 1
- non_US_indeterminate: 1
- franchise_hotel: 1
- wholesale_nonUS: 1
- advertising_media: 1
- government_customers: 1
- bound_fails_admissions: 1
- non_US_business: 1

## Detailed evaluation: rejected filings by reason

- indeterminate: 322
- bound_lt_70: 19

Indeterminate rejections by missing component (us = foreign operations without a disclosed revenue share or no US statement; category = no parsable/numeric category share; direct = wholesale or franchise mentions without a number):

- missing us,direct: 98
- missing us: 78
- missing category: 69
- missing us,category: 42
- missing direct: 20
- missing us,category,direct: 7
- missing category,direct: 6
- missing syms_liquidation: 2

## Accepted issuer-years by fiscal-filing year

- filed 2011: 8
- filed 2012: 26
- filed 2013: 25
- filed 2014: 23
- filed 2015: 18
- filed 2016: 20
- filed 2017: 19
- filed 2018: 9
