# Citation review: H-rates_front_end-04

- Card: H-rates_front_end-04, version 2
- Date: 2026-12-15
- Reviewer: citation verifier (Wave 3 checker), model claude-opus-5-5
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible because this environment cannot capture raw pages. Each cited page was re-fetched independently with WebFetch, which returns a model-processed reading of the page and limits verbatim quotes to about 125 characters. "yes" means the fetch reported the quoted text verbatim. It is not a byte-level match against a stored capture.
- WebFetch calls for this card: 10 (URLs shared with other cards were fetched once and reused)

| # | Evidence item (short) | URL | quote_found | supports | primary | unit_match | Reasoning |
|---|---|---|---|---|---|---|---|
| 1 | From Aug 2020, max employment framed as broad-based and inclusive | powell20200827a | yes | supports | yes | n/a | "maximum employment is a broad-based and inclusive goal" was returned verbatim. The leading clause ("In addition, our revised statement emphasizes that") was confirmed by paraphrase only because of the tool's quote limit. |
| 2 | 2025 review returned to flexible inflation targeting, removing 2020 asymmetric elements | powell20250822a | yes | supports | yes | n/a | The sentence reads "we returned to a framework of flexible inflation targeting and eliminated the 'makeup' strategy", and "shortfalls" was removed. Note: the speech does not mention removing the "broad-based and inclusive" wording, which the card's mechanism field asserts without a citation. |
| 3 | Fed staff treat distribution as a consequence of strategy via employment | FEDS 2020-073 | yes | supports | yes | no | The Feiveson et al. (2020) abstract ties disproportionate gains for disadvantaged households to employment gains from the strategy switch. The unit is historically disadvantaged households, not the wage decile. |
| 4 | Oct 2026: range held; a few noted strain on lower/middle-income budgets | fomcminutes20261028 | yes | supports | yes | no | The minutes read "agreed to maintain the target range ... at 3-3/4 to 4 percent" and "A few noted that higher prices of necessities were straining the budgets of lower- and middle-income households." The unit is household income. The Dec 2026 increase comes from FACTS.yaml and was not checked here. |
| 5 | Dec 2026 SEP core PCE median for 2026 = 3.3 | fomcprojtabl20261209 | yes | supports | yes | n/a | The Core PCE inflation row shows a median of 3.3 for 2026, with 3.4 in the September projection. |
| 6 | Jan 2012 page: no medians, no core PCE row | fomcprojtabl20120125 | yes | supports | yes | n/a | The Figure 1 title matches. The page has range and central-tendency rows only, and its only inflation table is "PCE inflation". |
| 7 | Unadjusted CPI-U indexes not revised | bls.gov cpi questions-and-answers | yes | supports | yes | n/a | "so these series are final when issued" refers to CPI-U and CPI-W. The page says seasonally adjusted indexes are revised for up to 5 years, which is consistent with the card's use of NSA indexes. |
| 8 | Perceived policy rule varies over time | nber.org w30480 | yes | supports | yes | n/a | The sentence is in the Bauer, Pflueger and Sunderam abstract verbatim. |
| 9 | Dec 2022: no participant anticipated cuts in 2023 | fomcminutes20221214.pdf | yes | supports | yes | n/a | The sentence appears verbatim, and the minutes also record strain on low-to-moderate-income budgets and a 50 bp increase. |
| 10 | 1994: futures underpriced the tightening | FEDS Notes 2015-09-24 | yes | supports | yes | n/a | The note reads "substantially underestimated the subsequent tightening--300 basis points": futures implied about 111 bp before the February 1994 start. |

Speculation items (2) were not checked, as the brief requires.

citations: pass
