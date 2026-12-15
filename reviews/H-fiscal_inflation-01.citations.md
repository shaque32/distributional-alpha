# Citation review: H-fiscal_inflation-01

- Card: H-fiscal_inflation-01, version 1
- Date: 2026-12-15
- Reviewer: citation verifier (Wave 3 checker), model claude-opus-5-5
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible because this environment cannot capture raw pages. Each cited page was re-fetched independently with WebFetch, which returns a model-processed reading of the page and limits verbatim quotes to about 125 characters. "yes" means the fetch reported the quoted text verbatim. It is not a byte-level match against a stored capture.
- WebFetch calls for this card: 9 (URLs shared with other cards were fetched once and reused)

| # | Evidence item (short) | URL | quote_found | supports | primary | unit_match | Reasoning |
|---|---|---|---|---|---|---|---|
| 1 | US fiscal support raised inflation about 3 pp by end-2021 | frbsf.org Economic Letter 2022-07 | yes | supports | yes | n/a | Jordà, Liu, Nechio and Rivera-Reyes attribute the divergence to fiscal support (CARES Act, ARPA). |
| 2 | Divergence tied to household disposable income | same | yes | supports | yes | n/a | The sentence appears verbatim. It concerns aggregate household disposable income, and reading it as "the transfer channel" is the card's own interpretation. |
| 3 | Redistribution via MPC differences is small | nber.org w24280 | yes | supports | yes | no | Auclert and Rognlie (2018) say "this effect is quantitatively small in the data and in our model". Their unit is income, not programme eligibility. |
| 4 | Deficit reduction with transfers to the poorest: smaller consumption drop | imf.org Fiscal Monitor Apr 2023 ch2 exec summary | yes | supports | yes | no | The quote is the opening of a longer sentence in the IMF Fiscal Monitor executive summary. The unit is the poorest households, not programme eligibility. |
| 5 | CBO: 2025 law lowers bottom resources, mainly via in-kind transfers | cbo.gov 61367 | yes | supports | yes | no | The sentence appears verbatim. The preceding sentence places the loss in the lowest decile (about $1,200, 3.1 percent of income), as the card discloses. The unit is income decile. This is a projection. |
| 6 | DTS is a daily publication of cash operations | fiscaldata.treasury.gov DTS dataset | yes | supports | yes | n/a | The page reads "contains a series of tables showing the daily cash and debt operations" verbatim, but the tool cut off the tail "of the U.S. Treasury." The page also shows a range from 10/03/2005 and "Released Daily". |
| 7 | Programme-level SNAP line (and WIC, TANF, SSI, UI, refunds), 2026-12-09 | api.fiscaldata.treasury.gov dts | yes | supports | yes | n/a | All six lines are present for record date 2026-12-09, including the exact "USDA - Supp Nutrition Assist Prog (SNAP)". |
| 8 | Three stimulus rounds by month and amount | pandemicoversight.gov | yes | supports | yes | n/a | The page reads "More than 476 million payments totaling $814 billion in financial relief" and gives the March 2020, December 2020 and March 2021 rounds with per-person amounts. |
| 9 | SNAP emergency allotments ended nationally after Feb 2023, a legislated contraction | ers.usda.gov Amber Waves 2024 | yes | partially | yes | n/a | The quote is accurate, but the page describes the end as staggered state by state (17 states stopped between April 2021 and September 2022). It does not say the end was legislated or national, so "ended nationally" and "legislated" are not supported by this source. |

Speculation item (1) was not checked, as the brief requires.

citations: pass
