# Director data record, Wave R2

Sources cleared and loaded for Round 2 (data/catalog.yaml, status cleared-round2; licensing notes in
research/data_licensing/ROUND2_SOURCES.md):
- BLS CES production and nonsupervisory hourly earnings and employment for total private, leisure and hospitality,
  and retail; all-employee series and total nonfarm (LABSTAT flat files, approved BLS contact, keyless API exhausted).
- BLS CPI-U not seasonally adjusted: all items, core, shelter, rent of primary residence, food at home, energy.
- BLS CPS unemployment rate.
- Census HVS quarterly rental vacancy rate (historical Table 1, parsed in memory; only pre-holdout rows stored;
  availability set to quarter end plus 45 days).
- Round 1 sources reloaded unchanged (GSW curve, H.15, CE shares, CPS earnings deciles).

Cleared but not loaded (no Round 2 test reached a stage that needed them): Federal Reserve Board charge-off rates
(Data Download Program XML route), Treasury Daily Treasury Statement (from October 2005), NY Fed EFFR, SOFR and ACM.

Excluded: FRED and ALFRED, Philadelphia Fed real-time data set and SPF, Michigan, Atlanta Fed, OECD, BIS (terms);
BEA (no allowed automated route); every paid source (futures settlements, consensus forecasts, lender panels).

Limitations carried into every card:
- CES series are latest vintage with benchmark revisions; no machine-readable first-print archive exists. They enter
  with the conservative lag rule and are labelled latest-vintage.
- The leisure and hospitality series before the June 2003 NAICS conversion is a BLS reconstruction, not what a
  forecaster could see at the time.
- CPI rent before the late 1970s missed rent increases at tenant turnover (bias reported to persist to 1985), and
  official core CPI included mortgage interest costs before 1983.
- GSW short maturities (three months and below) are Svensson extrapolations; the curve excludes bills.

Holdout: no 2024 or later observation was written to the store. One exposure is recorded in R3_rulings.md (R3-4).
