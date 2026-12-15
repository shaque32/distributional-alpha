# Citation review: H-fiscal_inflation-03

- Card: H-fiscal_inflation-03, version 1
- Date: 2026-12-15
- Reviewer: citation verifier (Wave 3 checker), model claude-opus-5-5
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible; this
  environment cannot capture raw pages. Each cited page was re-fetched independently through WebFetch, whose
  reader model returns summaries and short quotations under a length limit. "yes" below means the reader reported
  the exact string present; it is not a byte-level match against a stored page.

| # | Evidence item (short) | URL | quote_found | supports | primary | unit_match | Reasoning |
|---|---|---|---|---|---|---|---|
| 1 | Rachel and Summers: debt and social insurance raise neutral rates | nber.org/papers/w26198 | yes | supports | yes | n/a | Sentence ends with the quoted clause; its subject is government debt, pay-as-you-go pensions and public health insurance, as the card says. |
| 2 | Mian, Straub, Sufi: debt lowers natural rate | nber.org/papers/w26940 | yes | supports | yes | n/a | "Indebted Demand" abstract contains the fragment. |
| 3 | Same paper links saving to inequality | nber.org/papers/w26940 | yes | supports | yes | n/a | Abstract contains the fragment on income inequality and indebted household demand. |
| 4 | BIS: fiscal expansions more inflationary depending on regime | bis.org ar2026e2.htm | yes | supports | yes | n/a | Full sentence continues "when public debt is allowed to rise" without a stabilisation plan, matching the card's gloss. |
| 5 | BIS: more sovereign debt absorbed by private investors | bis.org ar2026e2.htm | yes | supports | yes | n/a | Preceding sentence describes central bank share of holdings falling from 27% to 17% during QT, 2022-2025. |
| 6 | Fiscal-dominance mechanism | nber.org/papers/w30727 | yes | supports | yes | n/a | Bianchi, Faccini and Melosi; exact string confirmed on a second fetch; abstract also says the central bank accommodates unfunded shocks. |
| 7 | CBO: 2025 legislation gains concentrated at top | cbo.gov 61367-Distributional-Effects.pdf | yes | supports | yes | yes | Top decile gains about $13,600 a year (2.7 percent); lowest decile loses about $1,200 (3.1 percent), 2026-2034 averages, P.L. 119-21. |
| 8 | MTS is the monthly record of receipts and outlays | fiscaldata.treasury.gov MTS outlays | yes | supports | yes | n/a | Dataset page contains the fragment. |

Observed items: 8. Found: 8 yes. Supports: 8. Excluded (FRED/ALFRED): 0. WebFetch calls: 7 (one repeat to confirm item 6 verbatim).

citations: pass
