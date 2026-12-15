# Citation review: H-equities_kshape-01

- Card: H-equities_kshape-01, version 2
- Date: 2026-12-15
- Reviewer model: claude-opus-5-5 (Wave 3 citation verifier; did not author the card)
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible in this
  environment. Each cited page was re-fetched independently with WebFetch, which passes the page through a
  summarizing reader model. That reader sometimes declines to return passages longer than about 125 characters
  verbatim and some pages came from its stored copy. "yes" below means the reader returned the quoted string (or
  confirmed an exact match); it is not a byte-level check against raw page text.

| # | Citation | quote_found | supports | primary | unit_match | Reasoning |
|---|----------|-------------|----------|---------|------------|-----------|
| 1 | BLS Employment and Earnings table 9b, Dec 2019 | yes | supports | yes | n/a | Column header "Index of aggregate weekly payrolls" in a table of production and nonsupervisory employees by industry; note the table title says not seasonally adjusted, while the card's predictor plans to use seasonally adjusted B-9 values. |
| 2 | BLS Usual Weekly Earnings release, 2021-01-21 (pdf) | yes | supports | yes | yes | Table 5 title returned; columns include first and ninth deciles and the title states not seasonally adjusted, full-time workers. |
| 3 | SEC Financial Statement Data Sets (dera URL, not redirected) | yes | partially | yes | n/a | Page confirms numeric face-financial data; "as filed" is the card's reading and is not stated in the quoted sentence. |
| 4 | UConn-hosted SSRN working paper 4386368 | yes | supports | yes | yes | Abstract defines the predictor as the high- minus low-income sentiment difference and says it indicates future performance of high-end vs low-end firms. |
| 5 | Same working paper | yes | supports | yes | yes | Section 3.2 sorts stocks into four beta portfolios from 2000; high-beta = high-end, confirming exposure is proxied by beta, not customer income. |
| 6 | FEDS Note, consumer sentiment vs verified retail purchases (2025-04-24) | yes | supports | yes | n/a | Clause present; it is not itself dated but the preceding sentence places the gap in the post-pandemic period. |
| 7 | FEDS Note, decomposing retail spending by household income (2024-10-11) | yes | supports | yes | yes | Abstract states middle- and high-income households fuelled retail demand; data are a Numerator household panel, Jan 2018 to Aug 2024. |
| 8 | NBER w22366 abstract | yes | partially | yes | n/a | Phrase present; measure is real-time sales proxies from about 50 million mobile devices and other sources, but the abstract does not state the sample period, so "earlier sample" cannot be checked. |

citations: pass
