# Darden Restaurants fiscal-2015 10-K audit (mapping exercise)

Filing: Darden Restaurants, Inc., CIK 940944, accession 0000940944-15-000039, period 2015-05-31, filed 2015-07-24.
Main document: https://www.sec.gov/Archives/edgar/data/940944/000094094415000039/dri-201510xk.htm
Financial statements are incorporated by reference in EX-13: https://www.sec.gov/Archives/edgar/data/940944/000094094415000039/dri-201510xkex13.htm
(both cached under /home/user/wgs/raw/edgar/10k/940944_0000940944-15-000039.*; main-document sha256 f4839456f3d7fb58dedcb04e506776d8de8041493f3f757e3b7a3cb72c6329fb).
Nothing was presumed; each item below was read from the filing text and recomputed by code.

## 1. Geography (US versus outside US)
- "we operated 1,534 restaurants through subsidiaries in the United States and Canada" (10-K Item 1; EX-13 Note 1).
- EX-13 segment table footnote: "Includes six locations in Canada for all periods presented." (Olive Garden segment). So 1,528 of 1,534 company-operated restaurants are in the US.
- Segment note: "customers and long-lived assets of our reportable segments are predominantly in the U.S." Darden does not disclose revenue by country, so US share `a` is a restaurant-count proxy: a = 1,528/1,534 = 0.996 (flag a_count_proxy_company_owned_restaurants). It is not a revenue-weighted figure.
- Franchised or area-development restaurants outside the US (34 in total, 24 in the Middle East, Mexico, Brazil, Peru, El Salvador, Malaysia plus Puerto Rico and two US airports) are not company-operated; they generate royalties only, not consumer sales.

## 2. Ownership (company-operated versus franchised)
- "We own and operate all of our restaurants in the United States and Canada, except for three restaurants located in Central Florida and three restaurants in California that are owned jointly by us and third parties, and managed by us, one franchised restaurant in Atlanta, one franchised restaurant in Detroit and eight franchised restaurants in Puerto Rico."
- Joint-venture restaurants (6) are managed by Darden and consolidated; franchised restaurants are 34 of roughly 1,568 in the system.
- Direct consumer share `c`: the "Other Business" segment (sales 929.6 of 6,764.0 USD millions) contains Yard House, Seasons 52, Bahama Breeze (company-owned) plus consumer-packaged goods and franchise revenues. The filing does not split these out. Worst case treatment (all of Other Business non-direct) gives c >= 1 - 929.6/6,764.0 = 0.863; this is a floor, because most of Other Business is company-owned restaurants.
- Red Lobster was sold in July 2014 and is presented as a discontinued operation; it is not in FY2015 sales.

## 3. Alcohol (subtract from Food away from home)
Disclosed alcohol shares of brand sales: Olive Garden 6.7 percent, LongHorn Steakhouse 9.7, Eddie V's 32.5, Bahama Breeze 23.1, Seasons 52 26.6, Yard House 38.3; Capital Grille undisclosed.
Because brand mix inside the Fine Dining and Other segments cannot be weighted from the filing, the upper bound uses the maximum disclosed brand share (38.3) for all non-Olive-Garden, non-LongHorn sales: 3,789.6x6.7% + 1,544.7x9.7% + 1,429.7x38.3% over 6,764.0 = 14.1 percent. Category share b = 0.859 (flag alcohol_upper_bound_brand_weighted).

## 4. Bound and decision
a = 0.996, b = 0.859, c = 0.863 (worst case). Bound = a + b + c - 2 = 0.718 >= 0.70, so ACCEPT as Food away from home, with flags alcohol_upper_bound_brand_weighted, a_count_proxy_company_owned_restaurants, c_worst_case_all_other_business_segment_nondirect. The margin is real but not large; every proxy used is conservative (max-brand alcohol, all-Other-Business non-direct, Canada as non-US).

## 5. Related years
FY2016 (bound 0.712) and FY2017 (0.707) are also accepted on the same method. FY2010 to FY2014 are rejected as alcohol_weighting_unresolved: the brand alcohol and segment data needed for the weighted bound were not extracted, and the unweighted max-brand bound falls below 0.70. That is a limitation of this work, not a finding that those years fail.

Row: /home/user/wgs/customer/GROUP_A/assignments.csv (cik 940944, filed 2015-07-24).
