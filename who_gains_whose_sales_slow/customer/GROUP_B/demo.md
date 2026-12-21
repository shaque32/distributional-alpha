# Demo: three issuers end to end (GROUP B)

Method: structural screen from the latest 10-K filed on or before 2012-04-01 (or the first listed 10-K), then every listed 10-K scored with a (US share), b (category share), c (direct-sale share); bound = max(0, a+b+c-2); accept if bound >= 0.70. If c is unknown but a+b-1 < 0.70 the filing is rejected as bound_lt_70 (upper bound). No revenue outcomes or later filings were used for any earlier date.

Dillard's: accepted every year (category table). Blue Nile: accepted with a < 1 from a stated international share. Bon-Ton: rejected every year because apparel-type categories are below 70 percent of sales.

## DILLARD'S, INC. (CIK 28917, SIC 5311)

Screening filing 0001047469-12-003143 filed 2012-03-22: decision **proceed** (apparel).

> s", "our" or "Registrant") ranks among the nation's largest fashion apparel, cosmetics and home furnishing retailers. The Company, originally founded in 1938 by William T. Dillard, was incorporated in Delaware in 1964. As of January 28, 2012, we operated 304 Dillard's stores, including 16 clearance 

URL: https://www.sec.gov/Archives/edgar/data/28917/000104746912003143/a2208236z10-k.htm

| Filing (filed) | a (US) | b (category) | c (direct) | bound | decision | reason |
|---|---|---|---|---|---|---|
| 0001047469-11-002536 (2011-03-23) | 1.0 | 0.77 | 1.0 | 0.77 | accept | bound_ge_70 |
| 0001047469-12-003143 (2012-03-22) | 1.0 | 0.78 | 1.0 | 0.78 | accept | bound_ge_70 |
| 0001047469-13-003588 (2013-03-28) | 1.0 | 0.78 | 1.0 | 0.78 | accept | bound_ge_70 |
| 0000028917-14-000049 (2014-03-27) | 1.0 | 0.79 | 1.0 | 0.79 | accept | bound_ge_70 |
| 0000028917-15-000046 (2015-03-25) | 1.0 | 0.8 | 1.0 | 0.8 | accept | bound_ge_70 |
| 0000028917-16-000262 (2016-03-23) | 1.0 | 0.79 | 1.0 | 0.79 | accept | bound_ge_70 |
| 0000028917-17-000058 (2017-03-24) | 1.0 | 0.79 | 1.0 | 0.79 | accept | bound_ge_70 |
| 0000028917-18-000159 (2018-03-30) | 1.0 | 0.8 | 1.0 | 0.8 | accept | bound_ge_70 |

Evidence for 0001047469-12-003143 (category Apparel and services):

> A: d midwest regions of the United States. Our stores are located in 29 states. We conduct our retail merchandise business under highly competitive conditions. Although we are a large regional department store, we have nu || B: mix Cosmetics 15%; Ladies' apparel and accessories 37%; Juniors' and children's apparel 8%; Men's apparel and accessories 17%; Shoes 16%; Home and furniture 6%; Construction segment 1%; Total 100%

flags: a_no_foreign_operations_found_us_locations;c_no_wholesale_or_franchise_found

URL: https://www.sec.gov/Archives/edgar/data/28917/000104746912003143/a2208236z10-k.htm

## BLUE NILE INC (CIK 1091171, SIC 5944)

Screening filing 0001193125-12-081934 filed 2012-02-27: decision **proceed** (apparel).

> porated in 1999 as a Delaware corporation, Blue Nile is the leading online retailer of high quality diamonds and fine jewelry. Our mission is to build the premier specialty retailer of jewelry by offering consumers high quality products at compelling values through an empowering shopping experience.

URL: https://www.sec.gov/Archives/edgar/data/1091171/000119312512081934/d263699d10k.htm

| Filing (filed) | a (US) | b (category) | c (direct) | bound | decision | reason |
|---|---|---|---|---|---|---|
| 0000950123-11-019883 (2011-02-28) |  | 1.0 | 1.0 |  | reject | indeterminate |
| 0001193125-12-081934 (2012-02-27) | 0.839 | 1.0 | 1.0 | 0.839 | accept | bound_ge_70 |
| 0001091171-13-000018 (2013-02-25) | 0.844 | 1.0 | 1.0 | 0.844 | accept | bound_ge_70 |
| 0001091171-14-000014 (2014-02-25) | 0.837 | 1.0 | 1.0 | 0.837 | accept | bound_ge_70 |
| 0001091171-15-000032 (2015-03-02) | 0.829 | 1.0 | 1.0 | 0.829 | accept | bound_ge_70 |
| 0001091171-16-000189 (2016-03-01) | 0.829 | 1.0 | 1.0 | 0.829 | accept | bound_ge_70 |

Evidence for 0001091171-13-000018 (category Apparel and services):

> A: nationally. For the fiscal year ended December 30, 2012 , international net sales represented 15.6% of our total net sales. We continue to increase marketing a || B:  Delaware corporation, Blue Nile is the leading online retailer of high quality diamonds and fine jewelry. We offer our products for sale through the bluenile.com website in over 40 countries and territories throughout t

flags: a_from_foreign_pct_statement;b_descriptive_single_category;c_no_wholesale_or_franchise_found

URL: https://www.sec.gov/Archives/edgar/data/1091171/000109117113000018/nile-20121230x10k.htm

## BON TON STORES INC (CIK 878079, SIC 5311)

Screening filing 0001047469-12-004161 filed 2012-04-11: decision **proceed** (apparel).

>  corporation, was founded in 1898 and is one of the largest regional department store operators in the United States, offering a broad assortment of brand-name fashion apparel and accessories for women, men and children. Our merchandise offerings also include cosmetics, home furnishings and other go

URL: https://www.sec.gov/Archives/edgar/data/878079/000104746912004161/a2208741z10-k.htm

| Filing (filed) | a (US) | b (category) | c (direct) | bound | decision | reason |
|---|---|---|---|---|---|---|
| 0001047469-12-004161 (2012-04-11) | 1.0 | 0.683 | 1.0 | 0.683 | reject | bound_lt_70 |
| 0001047469-13-004476 (2013-04-17) | 1.0 | 0.68 | 1.0 | 0.68 | reject | bound_lt_70 |
| 0001047469-14-003853 (2014-04-16) | 1.0 | 0.689 | 1.0 | 0.689 | reject | bound_lt_70 |
| 0001047469-15-003545 (2015-04-15) | 1.0 | 0.691 | 1.0 | 0.691 | reject | bound_lt_70 |
| 0001047469-16-012172 (2016-04-13) | 1.0 | 0.693 | 1.0 | 0.693 | reject | bound_lt_70 |
| 0001047469-17-002544 (2017-04-12) | 1.0 | 0.686 | 1.0 | 0.686 | reject | bound_lt_70 |

Evidence for 0001047469-12-004161 (category Apparel and services):

> A: tics, home furnishings and other goods. We currently operate 272 stores in 23 states in the Northeast, Midwest and upper Great Plains under the Bon-Ton, Bergner's, Boston Store, Carson Pirie Scott, Elder-Beerman, Herberg || B: mix Merchandise Category 201%; Women's Apparel 24.6%; Home 17.6%; Cosmetics 14.1%; Men's Apparel 11.7%; Accessories 9.7%; Footwear 8.9%; Children's Apparel 6.9%; Intimate Apparel 4%; Juniors' Apparel 2.5%; Total 100%

flags: a_no_foreign_operations_found_us_locations;c_no_wholesale_or_franchise_found

URL: https://www.sec.gov/Archives/edgar/data/878079/000104746912004161/a2208741z10-k.htm
