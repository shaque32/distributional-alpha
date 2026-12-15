# Citation review: H-rates_front_end-02

- Card: H-rates_front_end-02, version 2
- Date: 2026-12-15
- Reviewer: citation verifier (Wave 3 checker), model claude-opus-5-5
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible because this environment cannot capture raw pages. Each cited page was re-fetched independently with WebFetch, which returns a model-processed reading of the page and limits verbatim quotes to about 125 characters. "yes" means the fetch reported the quoted text verbatim. It is not a byte-level match against a stored capture.
- WebFetch calls for this card: 7 (URLs shared with other cards were fetched once and reused)

| # | Evidence item (short) | URL | quote_found | supports | primary | unit_match | Reasoning |
|---|---|---|---|---|---|---|---|
| 1 | SEP funds rate is a year-end target midpoint | fomcprojtabl20261209 | yes | supports | yes | n/a | The note continues "at the end of the specified calendar year", which confirms the year-end definition. |
| 2 | SEP unemployment is a Q4 average | fomcprojtabl20261209 | yes | supports | yes | n/a | The note continues "of the year indicated". |
| 3 | Jan 2012 page has central tendencies and ranges, no median, funds rate as counts | fomcprojtabl20120125 | yes | supports | yes | n/a | The Figure 1 title matches. The tables print range and central-tendency rows only, and the funds rate appears as "Number of Participants With Projected Targets". |
| 4 | NY Fed SCE reports by income, monthly from June 2013 | newyorkfed.org databank | yes | supports | yes | yes | The sentence appears verbatim, and the page lists "June 2013 to Date (Monthly)". The unit is self-reported income, as J requires. |
| 5 | Michigan table within income terciles exists | data.sca.isr.umich.edu tables | yes | supports | yes | yes | The title is listed as Table 2n, which matches the card. |
| 6 | SPF 3-month bill forecast starts 1981:Q3 | philadelphiafed.org SPF documentation | yes | supports | yes | n/a | The TBILL entry reads "First survey to include this variable: 1981:Q3." |
| 7 | Perceived policy rule explains funds-rate forecast errors | nber.org w30480 | yes | supports | yes | n/a | Bauer, Pflueger and Sunderam (2022) contains the sentence verbatim. |
| 8 | Large, persistent short-rate expectation errors | ideas.repec.org Cieslak RFS 2018 | yes | supports | yes | n/a | The full sentence is "...errors in investors' expectations about the short-term interest rate over the business cycle". The card's quote stops mid-sentence, and the card's "survey data" is not in the quoted text. |

Speculation items (2) were not checked, as the brief requires.

citations: pass
