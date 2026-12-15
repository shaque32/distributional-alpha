# Citation review: H-automation_history-01

- Card: H-automation_history-01, version 1
- Date: 2026-12-15
- Reviewer model: claude-opus-5-5 (Wave 3 citation verifier; did not author the card)
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible in this environment. Each cited page was re-fetched independently through WebFetch, whose summarizing reader returns quotes and paraphrases, not raw page text. Several fetches were served from a stored copy with a retrieval time earlier than this review, so independence from the author's own fetches is not guaranteed. Hand arithmetic in the card was not recomputed here; it must be recomputed by code.

| # | Evidence (short) | URL | quote_found | supports | primary | unit_match | Reasoning |
|---|---|---|---|---|---|---|---|
| 1 | Real AHE fell, all employees, mid-2022 | bls.gov realer_07132022 | yes | supports | yes | n/a | Exact sentence found; it refers to all employees deflated by CPI-U. |
| 2 | Production and nonsupervisory real AHE, CPI-W | bls.gov realer_07132022 | yes | supports | yes | yes | Exact sentence found in the production and nonsupervisory section, deflated by CPI-W as the card states. |
| 3 | FOMC recorded strain on lower-income budgets | fomcminutes20221214.pdf | yes | supports | yes | yes | Phrase found ("Several participants remarked that budgets were stretched for low-to-moderate-income households"). |
| 4 | No easing contemplated for 2023 | fomcminutes20221214.pdf | yes | supports | yes | n/a | Exact sentence found. |
| 5 | Start-2022 1-year and 2-year yields | Treasury daily par yield CSV 2022 | yes | supports | yes | n/a | Row for 01/03/2022 matches verbatim; column order (1 Yr, 2 Yr) confirmed from header. Implied-rate arithmetic not checked here. |
| 6 | End-2022 1-year yield | Treasury daily par yield CSV 2022 | yes | supports | yes | n/a | Row for 12/30/2022 matches verbatim; note the end date is the last trading day of 2022, not exactly 12 months after 2022-01-03. |
| 7 | 2013: weak pay due to slack, first hike years away | Fed MPR July 2013 | yes | supports | yes | n/a | Exact sentence found; the same report also states participants expected the first increase in 2015 or 2016. |
| 8 | Practitioner reasoned from squeezed budgets to lower inflation and yields | Hoisington Q4 2021 letter (Mauldin S3) | yes | partially | no | n/a | Quote found; the letter explicitly expects inflation to unwind in 2022 but argues lower yields only by implication, and the fund return figure is not on this page (it is in the SEC filing cited by H-automation_history-02). |
| 9 | 1994 tightening exceeded futures-implied path | FEDS Note 2015-09-24 | yes | supports | yes | n/a | Phrase found; the note says the futures-implied path before February 1994 substantially underestimated the subsequent tightening. |

Speculation items (2) not checked; no URL.

citations: pass
