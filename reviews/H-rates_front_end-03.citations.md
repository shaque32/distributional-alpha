# Citation review: H-rates_front_end-03

- Card: H-rates_front_end-03, version 2
- Date: 2026-12-15
- Reviewer: citation verifier (Wave 3 checker), model claude-opus-5-5
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible because this environment cannot capture raw pages. Each cited page was re-fetched independently with WebFetch, which returns a model-processed reading of the page and limits verbatim quotes to about 125 characters. "yes" means the fetch reported the quoted text verbatim. It is not a byte-level match against a stored capture.
- WebFetch calls for this card: 6 (URLs shared with other cards were fetched once and reused)

| # | Evidence item (short) | URL | quote_found | supports | primary | unit_match | Reasoning |
|---|---|---|---|---|---|---|---|
| 1 | FF futures excess returns positive on average and countercyclical | frbsf.org WP 2006-23 | yes | supports | yes | n/a | The abstract says excess returns on federal funds futures "have been positive on average and strongly countercyclical". |
| 2 | Large, persistent short-rate expectation errors | ideas.repec.org Cieslak RFS 2018 | yes | supports | yes | n/a | The sentence continues "investors' expectations about the short-term interest rate over the business cycle". The quote is truncated mid-sentence, and "survey data" is not in the quoted text. |
| 3 | ACM gives expected average short rates next to fitted yields | newyorkfed.org term-premia-tabs | yes | supports | yes | n/a | The sentence appears verbatim in the page description. |
| 4 | ACM daily and monthly, from 1961, maturities 1-10 years | newyorkfed.org term-premia-tabs | yes | supports | yes | n/a | The quote appears verbatim, and the page states "maturities from one to ten years from 1961 to the present". |
| 5 | H.15 has bills, CMT yields and EFFR, posted daily | federalreserve.gov h15 | yes | supports | yes | n/a | The sentence appears verbatim, and the rows include bills (secondary market), Treasury constant maturities and Federal funds (effective). |
| 6 | SEP funds rate is a year-end target midpoint | fomcprojtabl20261209 | yes | supports | yes | n/a | The note refers to the end of the specified calendar year. |
| 7 | Inequality lowers r* through top-income saving (context) | straub.scholars.harvard.edu Mian-Straub-Sufi | yes | supports | yes | no | The sentence is in the 2021 Jackson Hole abstract, which attributes the effect to high-income saving. The unit is top income shares, not the wage decile, and the card labels the item context only. |

Speculation items (2) were not checked, as the brief requires.

citations: pass
