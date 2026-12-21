# Demonstration: three issuers end to end (GROUP_A)

Procedure: screen from the latest 10-K filed on or before 2012-04-01 (Item 1 plus revenue passages), then evaluate every listed 10-K. Rows come from screen.csv and assignments.csv (numbers computed by code).

## 1. Cracker Barrel Old Country Store (CIK 1067294), category Food away from home
- Screen: 10-K filed 2011-09-27 (0001140361-11-046998), PROCEED: restaurant plus retail stores, company-operated, no wholesale or franchising.
- Evaluation, 10-K filed 2012-09-25 (0001140361-12-041343): "Revenue in dollars: (1) | Restaurant | $ 2,054,127 | ... Retail | 526,068 | ... Total revenue | $ 2,580,195"; "The restaurants do not serve alcoholic beverages"; "we operated 620 stores in 42 states". a = 1.0 (US listing, flag a_us_listing), b = 2,054,127/2,580,195 = 0.796, c = 1.0, bound 0.796, ACCEPT. Retail (gift shop) revenue is in the denominator, so it lowers b; it is not excluded.
- Result: accepted FY2011 to FY2015 and FY2017 (six listed filings), bound 0.794 to 0.803.

## 2. Luby's (CIK 16099), category Food away from home
- Screen: 10-K filed 2012-11-13 (0001193125-12-465459), PROCEED (cafeterias; culinary contract services and franchise are small).
- Evaluation, 10-K filed 2014-11-12 (0001437749-14-020335): sales table "Restaurant sales 368,267; Culinary contract services 18,555; Franchise revenue 7,027; Vending revenue 532"; "Beer and wine ... generally, account for less than 2% of restaurant sales". b = 0.979 (alcohol taken at 2 percent), c = restaurant sales/total = 0.935 (contract services, franchise and vending treated as non-direct), a = 1.0. Bound = 1.0 + 0.979 + 0.935 - 2 = 0.914, ACCEPT.
- Result: five filings accepted, bound 0.907 to 0.919.

## 3. Publix Super Markets (CIK 81061), category Food at home
- Screen: 10-K filed 2012-02-29 (0001193125-12-089457), PROCEED: supermarkets in five southeastern US states.
- Evaluation, same filing: "The percentage of consolidated sales by merchandise category for 2011, 2010 and 2009 was as follows: Grocery 86% 85% 85%, Other 14% 15% 15%". b = 0.86, a = 1.0 (flag us_share_unverified: a one-region US operator but no explicit sentence of "all operations in the US" quoted), c = 1.0. Bound 0.86, ACCEPT, flagged grocery_category_may_include_nonfood_grocery.
- FY2013 onward filings no longer give the merchandise split, so those years are rejected (indeterminate): a later disclosure is not carried forward by code.
