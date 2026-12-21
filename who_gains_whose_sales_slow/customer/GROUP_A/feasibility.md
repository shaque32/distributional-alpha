# Feasibility checks (GROUP_A)

## 1. CE 2010 table was public before 2012-04-01
- Dated BLS source: BLS Consumer Expenditures (Annual) News Release USDL-11-1395, header "For release: 10:00 a.m. (EDT), Tuesday, September 27, 2011". URL https://www.bls.gov/news.release/archives/cesan_09272011.htm; saved as evidence/bls_cesan_09272011.htm, sha256 d71a0109dee09ccb3582d4094012a3dfeb5cedcc5231037b977497060003f2c8.
- The table itself (raw/ce/q.txt, from cu-income-quintiles-before-taxes-2010.pdf, Table 55) carries the footnote "Source: Consumer Expenditure Survey, U.S. Bureau of Labor Statistics, September, 2011". The PDF metadata creation date is 2011-08-23.
- Conclusion: the 2010 CE aggregate-share table was public about six months before 2012-04-01. Caveat: the news release is dated September 27, 2011; the exact posting date of the PDF itself was not found in a dated BLS page, but its "September, 2011" source line and creation date both precede 2012-04-01.

## 2. H reproduced from the original table (H = (Q1 share + Q2 share)/100 - 0.213)
- Food away from home: row in q.txt line 98: 8.3, 11.2 -> (8.3+11.2)/100 - 0.213 = -0.018.
- Electricity: row in q.txt line 113: 13.5, 17.6 -> (13.5+17.6)/100 - 0.213 = 0.098.
- All 28 dictionary rows are in ce_weights.csv (category, q1, q2, H, necessity indicator). ce_crosscheck.py compares each row against the original xlsx (cu-income-quintiles-before-taxes-2010.xlsx): 0 mismatches. (Necessity flag marks the PROTOCOL list: Food at home, Food away from home, Apparel and services, Electricity, Natural gas, Water and other public services, Telephone services.)

## 3. One exclusion reproduced from original filings
Dine Brands Global (CIK 49754), 10-K filed 2012-03-01 (accession 0000049754-12-000005), screen decision reject, FRANCHISOR.
- Quote: "Our current standard domestic Applebee's franchise arrangement calls for an initial franchisee fee of $35,000 and a royalty fee equal to 4% of the restaurant's monthly net sales."
- From the filing's selected-data table: company restaurant sales 531.0 of total revenues 1,075.2 (USD millions, FY2011), i.e. 0.494 direct consumer share; franchise revenues 398.5. Royalties and fees from franchisees are not direct consumer sales, so even with a = 1 and b = 1 the bound is 0.494 < 0.70. Rejected.
