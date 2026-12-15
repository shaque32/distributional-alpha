# Citation review: H-equities_kshape-04

- Card: H-equities_kshape-04, version 2
- Date: 2026-12-15
- Reviewer: citation verifier (Wave 3 checker), model claude-opus-5-5
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible; this
  environment cannot capture raw pages. Each cited page was re-fetched independently through WebFetch, whose
  reader model returns summaries and short quotations under a length limit. "yes" below means the reader reported
  the exact string present; it is not a byte-level match against a stored page.

| # | Evidence item (short) | URL | quote_found | supports | primary | unit_match | Reasoning |
|---|---|---|---|---|---|---|---|
| 1 | Precedent proxies high-end exposure with beta | finance.business.uconn.edu ... SSRN-id4386368.pdf | yes | supports | yes | yes | Memon and Rubin (2023) sort stocks into beta quartiles and call beta a noisy proxy for the income group of a firm's customer. |
| 2 | Signal leads the aggregate market | same | yes | partially | yes | n/a | Abstract says change in sentiment inequality leads "systematic changes"; the card's reading as market timing is an inference. |
| 3 | Large reported alphas | same | yes | supports | yes | n/a | Abstract reports 7%-16% annual alphas, unconditional or conditional on sentiment level; "calls for replication" is the card's judgement. |
| 4 | High-end retailer ties demand to stock market | sec.gov rh-10k_20190202.htm | yes | supports | yes | yes | Item 1A risk factor links the higher end of the housing market and its demand to stock market prices and volatility. |
| 5 | Filing names the higher-end consumer | same | yes | supports | yes | yes | Same risk factor states the higher end consumer makes up the bulk of customer demand. |
| 6 | Luxury consumption used to study equity returns | econpapers.repec.org nberwo 8417 | yes | supports | yes | yes | Ait-Sahalia, Parker and Yogo (NBER w8417) use luxury consumption against the equity premium; phrase present. |
| 7 | Higher-income households drove retail demand 2018-2024 | federalreserve.gov FEDS Note 2024-10-11 | yes | supports | yes | yes | Abstract contains the phrase; data are a Numerator panel of about 150,000 households, January 2018 to August 2024, matching "paid consumer panel". |

Observed items: 7. Found: 7 yes. Supports: 6, partially: 1. Excluded (FRED/ALFRED): 0. WebFetch calls: 4.

citations: pass
