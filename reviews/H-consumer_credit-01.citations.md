# Citation review: H-consumer_credit-01

- Card: H-consumer_credit-01, version 2
- Date: 2026-12-15
- Reviewer model: claude-opus-5-5 (Wave 3 citation verifier; did not author the card)
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible in this
  environment. Each cited page was re-fetched independently with WebFetch, which passes the page through a
  summarizing reader model. That reader sometimes declines to return passages longer than about 125 characters
  verbatim and some pages came from its stored copy. "yes" below means the reader returned the quoted string (or
  confirmed an exact match); it is not a byte-level check against raw page text.

| # | Citation | quote_found | supports | primary | unit_match | Reasoning |
|---|----------|-------------|----------|---------|------------|-----------|
| 1 | NY Fed HHDC 2026 Q3 report (pdf) | yes | supports | yes | n/a | Chart title on p.13 is exactly "Transition into Delinquency (30+) by Loan Type"; the "only timely public flow" part is the author's search claim and cannot be checked from the page. |
| 2 | NY Fed HHDC 2026 Q3 report (pdf) | yes | supports | yes | yes | Chart title on p.27 is exactly the quoted text; the report's chart list shows splits by age and state but none by income, consistent with the card. |
| 3 | FRB Uniform Retail Credit Classification policy | yes | supports | yes | n/a | Policy states open-end loans past due 180 cumulative days and closed-end loans past due 120 cumulative days are charged off. |
| 4 | SEC EDGAR, Capital One Exhibit 99.1 (March 2016) | yes | supports | yes | n/a | Exhibit is titled "Monthly Charge-off and Delinquency Statistics" for the month ended 31 March 2016, so an issuer publishes monthly loss data. |
| 5 | Columbia Business School press release (ExpectedRCL) | yes | partially | no | no | The phrase is present, but the metric is a structural model built on FR Y-9C bank holding company data, not consumer-lender disclosures, and the source is a press release about a paper. |
| 6 | Journal of Financial Intermediation (jfi-aof.org) article | yes | supports | yes | n/a | Abstract states bank stock returns are "negatively related to delinquency changes" in the post-GLBA period (2000 Q1 to 2009 Q1); the regression is contemporaneous with no lead test, as the card says. |
| 7 | FEDS Note, Predicting Credit Card Delinquency Rates (2025-02-28) | yes | supports | yes | n/a | Note says the COVID unemployment spike leads the model to "far over-predict the level of delinquency rates". |
| 8 | SEC Financial Statement and Notes data sets page | yes | supports | yes | n/a | Page states the sets provide text and numeric information from all statements and notes; earliest period listed is 2009 Q1. |
| 9 | FRB Charge-Off and Delinquency Rates, About | yes | partially | yes | n/a | Page confirms data arrive about sixty days after quarter end; the "two weeks after the NY Fed report" comparison is the card's inference and is not on the page. |

citations: pass
