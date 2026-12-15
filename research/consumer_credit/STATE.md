# STATE: consumer_credit

Updated 2026-12-15, end of Wave 2b (amendment pass).

Done:
- Target changed for the whole domain. Lender equity returns, spreads and consensus forecasts have no usable free
  source, so every live card predicts lender LOSS outcomes from filings (claim level 3). No card claims a market
  error; spec H2 as written is not testable in this build.
- 01 v2: NY Fed 30+ day transition flow to the two-quarter change in lender net charge-off rates (SEC notes
  data), beyond each lender's own filings. Prior: zero increment.
- 02 v2: withdrawn (Philadelphia Fed predictor excluded, no prices, one cycle); its usable part is the lower-tier
  interaction in 01.
- 03 v2: supply side. Three-year receivables growth to the eight-quarter change in loss rate. On SEC data alone,
  about three independent windows.
- 04 v2: withdrawn (one development event; the rest in the sealed holdout).
- 05 new: renter squeeze (housing) and Treasury transfer cash (fiscal) to the Board credit card charge-off rate.
- Regime rule: BLS core CPI above 3.0 percent (the fiscal card's K), plus a calendar transfer window.
- SOURCES.md: S24 to S35 added. ASKS_OUT.md: three new asks.

Open questions:
- XBRL tag coverage for net charge-offs and delinquency (unchecked).
- Clearance of Call Report data (decides whether 03 is testable) and of the Board charge-off release.
- Start dates of the NY Fed transition series and the Board card charge-off series.
- Whether filings accepted in early 2024 for 2023 Q4 count as holdout.
- Lender universe and lower-tier classification are unvalidated.
- No quote is yet checked against raw page text.

Next step:
- Code citation check; data_licensing answers.
- For a confirmatory slot: 03 only with the bank panel; otherwise 05 (longest sample). 01 is the rival.

Process note: Glob and Grep were not available; files were opened by path with Read. No shell was used.
