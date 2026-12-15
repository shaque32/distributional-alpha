# Citation review: H-housing-03

- Card: H-housing-03, version 1
- Date: 2026-12-15
- Reviewer: citation verifier (Wave 3 checker), model claude-opus-5-5
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible; this
  environment cannot capture raw pages. Each cited page was re-fetched independently through WebFetch, whose
  reader model returns summaries and short quotations under a length limit. "yes" below means the reader reported
  the exact string present; it is not a byte-level match against a stored page. Pages shared with H-housing-01
  and H-housing-02 were fetched once and reused.

| # | Evidence item (short) | URL | quote_found | supports | primary | unit_match | Reasoning |
|---|---|---|---|---|---|---|---|
| 1 | Ownership by income | federalreserve.gov SHED 2025 housing | yes | supports | yes | yes | 86 percent ownership at $100,000 or more against 33 percent below $50,000. |
| 2 | Rent arrears concentrated at lower incomes | same | yes | supports | yes | yes | Nearly a third of renters under $50,000 were behind on rent in the past year. |
| 3 | Rent budget share by quintile; renter shares | bls.gov MLR 2024 equivalized income | yes | supports | yes | yes | Rent of primary residence, 2021 shares; Table 3 confirms renters 53 percent in Q1 and 17 percent in Q5 (Q4 2021). |
| 4 | Census homeownership by family income | census.gov HVS histtabs | yes | partially | yes | yes | Table 17 title exact, so the split exists; the Q2 2026 values 77.9 and 52.1 were not verified. |
| 5 | HELOC balances rose in 2026 Q3 | newyorkfed.org hhdc_2026q3.pdf | yes | supports | yes | n/a | Exact phrase; report also states 18th consecutive rise and largest since 2005. |
| 6 | Owners' contract rates far below market, 2024 | federalreserve.gov jefferson20240520a | yes | supports | yes | n/a | Exact sentence (Vice Chair Jefferson, 2024-05-20). |
| 7 | FOMC: necessities straining lower- and middle-income budgets | federalreserve.gov fomcminutes20261028 | yes | supports | yes | yes | Exact phrase in policymakers' discussion, October 27-28, 2026. |

Observed items: 7. Found: 7 yes. Supports: 6, partially: 1. Excluded (FRED/ALFRED): 0. WebFetch calls: 1 new (others reused).

citations: pass
