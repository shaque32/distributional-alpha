# Citation review: H-rates_front_end-01

- Card: H-rates_front_end-01, version 2
- Date: 2026-12-15
- Reviewer: citation verifier (Wave 3 checker), model claude-opus-5-5
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible because this environment cannot capture raw pages. Each cited page was re-fetched independently with WebFetch, which returns a model-processed reading of the page and limits verbatim quotes to about 125 characters. "yes" means the fetch reported the quoted text verbatim. It is not a byte-level match against a stored capture.
- WebFetch calls for this card: 8 (URLs shared with other cards were fetched once and reused)

| # | Evidence item (short) | URL | quote_found | supports | primary | unit_match | Reasoning |
|---|---|---|---|---|---|---|---|
| 1 | FF futures excess returns predictable by cycle variables (level 3) | frbsf.org WP 2006-23 | yes | supports | yes | n/a | The Piazzesi and Swanson abstract says "excess returns are surprisingly well predicted by macroeconomic indicators such as employment growth". |
| 2 | BLS publishes first decile and median quarterly, NSA | bls.gov wkyeng.t05 | yes | supports | yes | yes | The table title matches and ends "not seasonally adjusted", and the columns include "First decile" and "Second quartile (median)". |
| 3 | Q3 2026 release lag 21 days | bls.gov wkyeng.nr0 | yes | supports | yes | n/a | The release line reads "Wednesday, October 21, 2026" and covers Q3 2026, which is 21 days after September 30. |
| 4 | NY Fed household debt data from Q2 2010 | newyorkfed.org databank | yes | supports | yes | n/a | "Q2 2010 TO DATE" appears under the Quarterly Report on Household Debt and Credit entries. |
| 5 | Delinquency flow split by loan type, not income | newyorkfed.org HHDC_2022Q1 | yes | supports | yes | n/a | Chart 13 has that title, and the fetch found no income split, only splits by loan type, credit score, age and state. |
| 6 | Board yield curve is not an official release | federalreserve.gov nominal-yield-curve | yes | supports | yes | n/a | This is the verbatim answer to the FAQ "Is this model an official Board statistical release?". |
| 7 | 2021-23 wage compression, low-wage pay rising faster | nber.org w31010 | yes | supports | yes | yes | The Autor, Dube and McGrew (2023) abstract contains the phrase and refers to "Rapid relative wage growth at the bottom of the distribution". Both concern the wage distribution, but the paper's exact wage measure was not checked against weekly-earnings deciles. |
| 8 | FOMC recorded strain on lower-income budgets and kept tightening | fomcminutes20221214.pdf | yes | supports | yes | no | The minutes say "Several participants remarked that budgets were stretched for low-to-moderate-income households", and the range was raised to 4-1/4 to 4-1/2. The unit is household income, not the wage decile. |

Speculation items (2) were not checked, as the brief requires.

citations: pass
