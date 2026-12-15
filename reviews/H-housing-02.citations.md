# Citation review: H-housing-02

- Card: H-housing-02, version 1
- Date: 2026-12-15
- Reviewer: citation verifier (Wave 3 checker), model claude-opus-5-5
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible; this
  environment cannot capture raw pages. Each cited page was re-fetched independently through WebFetch, whose
  reader model returns summaries and short quotations under a length limit. "yes" below means the reader reported
  the exact string present; it is not a byte-level match against a stored page.

| # | Evidence item (short) | URL | quote_found | supports | primary | unit_match | Reasoning |
|---|---|---|---|---|---|---|---|
| 1 | Rent measurement weight in CPI | clevelandfed.org WP 22-38R | yes | supports | yes | n/a | Adams, Loewenstein, Montag, Verbrugge (2023); exact sentence. The page does not show BLS affiliations, so "BLS and Cleveland Fed authors" is unconfirmed here. |
| 2 | New-tenant rents inform future all-tenant rents | same | yes | supports | yes | n/a | Exact sentence. |
| 3 | New-lease rents are the timelier indicator | federalreserve.gov powell20221130a | yes | supports | yes | n/a | Chair Powell, 2022-11-30, housing services section. |
| 4 | Source of the lag | same | yes | supports | yes | n/a | Explains why housing inflation lags at inflection points. |
| 5 | Rent budget share by income quintile | bls.gov MLR 2024 equivalized income | yes | supports | yes | yes | Item is rent of primary residence, 2021 shares; the 14.8 and 3.8 chart values were not checked. |
| 6 | Lowest quintile faced higher inflation 2006-2023 | same | yes | supports | yes | yes | Q1 minus Q5 gap of 0.28 point a year on the R-CPI-I. |
| 7 | New-tenant index prototype, revised, paused | bls.gov r-cpi-ntr | yes | supports | yes | n/a | Exact sentence; page calls the series prototype research indexes, perpetually revised. |
| 8 | Census vacancy from 1956, asking rent from 1988 | census.gov HVS histtabs | yes | supports | yes | n/a | Table 1 title exact; Table 11A/B median asking rent runs 1988 to present. |
| 9 | Q2 2026 vacancy release, no significant change | census.gov Q226press.pdf | yes | supports | yes | n/a | Exact phrase; release dated 2026-07-28 (28 days after quarter end); rate 7.3 percent. |

Observed items: 9. Found: 9 yes. Supports: 9. Excluded (FRED/ALFRED): 0. WebFetch calls: 6.

citations: pass
