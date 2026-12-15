# Citation review: H-fiscal_inflation-02

- Card: H-fiscal_inflation-02, version 1
- Date: 2026-12-15
- Reviewer: citation verifier (Wave 3 checker), model claude-opus-5-5
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible because this environment cannot capture raw pages. Each cited page was re-fetched independently with WebFetch, which returns a model-processed reading of the page and limits verbatim quotes to about 125 characters. "yes" means the fetch reported the quoted text verbatim. It is not a byte-level match against a stored capture.
- WebFetch calls for this card: 3 (URLs shared with other cards were fetched once and reused)

| # | Evidence item (short) | URL | quote_found | supports | primary | unit_match | Reasoning |
|---|---|---|---|---|---|---|---|
| 1 | BLS research indexes by equivalized-income quintile | bls.gov r-cpi-i | yes | supports | yes | yes | The quote is the opening of a sentence that defines equivalized income (before-tax income divided by the square root of household size). |
| 2 | Quintile indexes start December 2005 | bls.gov r-cpi-i | yes | supports | yes | yes | The sentence appears verbatim. The relative-importance file covers December 2005 to December 2024. |
| 3 | Released once a year | bls.gov r-cpi-i | yes | supports | yes | n/a | The sentence appears verbatim. |
| 4 | Larger measurement error caveat | bls.gov r-cpi-i | yes | supports | yes | n/a | The sentence appears verbatim. |
| 5 | Inequality reduces output via MPC-income correlation (model) | nber.org w24280 | yes | supports | yes | yes | Auclert and Rognlie (2018) contains the phrase verbatim. The unit is income. |
| 6 | Same paper: effect is small | nber.org w24280 | yes | supports | yes | yes | The phrase appears verbatim, and the card correctly labels it as contradicting evidence on size. |
| 7 | Tariff price shock works by cutting purchasing power | cbo.gov 61389 | yes | partially | yes | no | The June 4, 2025 CBO letter says tariff-driven inflation of 0.4 pp a year in 2025-26 ends by "reducing the purchasing power of households and businesses". This is aggregate, and the analogy to a necessities squeeze at the bottom is the card's own inference. |

Speculation items (2) were not checked, as the brief requires.

citations: pass
