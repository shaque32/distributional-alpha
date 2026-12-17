# census_qwi: Census LEHD Quarterly Workforce Indicators

- Retrieved: 2026-12-17 (User-Agent "distributional-alpha research lab"; no key, no login)
- URLs: https://lehd.ces.census.gov/data/ ; https://lehd.ces.census.gov/data/schema/latest/lehd_public_use_schema.html ; https://lehd.ces.census.gov/doc/QWI_101.pdf ; https://lehd.ces.census.gov/doc/QWI_data_notices.pdf (footer "QWI20261204", "Updated 12/4/2026") ; https://www.census.gov/data/developers/about/terms-of-service.html ; https://www.census.gov/about/policies/citation.html ; https://www.census.gov/about/policies/open-gov/open-data.html
- Not reachable: https://www.census.gov/naics/ returned HTTP 403 to this client (relevant to crosswalks.md).

## Terms quoted (raw text)
- API terms of service: "You may use the Census Bureau API to develop a service or service to search, display, analyze, retrieve, view and otherwise "get" information from Census Bureau data."
- Confidentiality duty: "users will not use these data, alone or in combination with any other Census or non-Census data, to identify any individual person, household, business or other entity"
- API attribution: "This product uses the Census Bureau Data API but is not endorsed or certified by the Census Bureau."
- Modification: "You may not modify or falsely represent content accessed through the API and still claim the source is the Census Bureau."
- Limits: "If the Census Bureau reasonably believes that you have attempted to exceed or circumvent these limits, your ability to use the API may be temporarily or permanently blocked."
- Derived estimates (Public-Use Statement): "Data users who create their own estimates using data from disseminated tables and other data should cite the Census Bureau as the source of the original data only."
- Open data: "the Census Bureau publishes its information in machine-readable formats while also safeguarding privacy and security."
- No copyright or public-domain sentence was found on the pages read. No sentence on redistribution of the raw files was found.
- LEHD page: "Note: The data released by LEHD are based on tabulated and modeled administrative data, which are subject to error."

## Release schedule, lag, revisions, noise
- Lag (QWI 101): "The QWI are produced on a quarterly schedule. The latest available data is three quarters behind the production quarter." Firm age and size are one quarter further behind: "the most recent data available for firm age and size tabulations will be one quarter behind other tabulations".
- Latest release: R2026Q4 (Oct to Dec 2026; notice dated 12/4/2026). By the three-quarter rule its latest quarter is 2026Q1 (inferred, not read from a metadata file). Not current in R2026Q4: Alaska (2016Q2), Arizona (2025Q4), Michigan (2021Q4), Puerto Rico (2025q4). Arkansas NAICS 92 suppressed for 2025Q4 and 2026Q1.
- Revision: "The complete QWI time series is recalculated with every release, so numbers may change in any quarter." Data notices: "we generally advise that users do not combine data from different QWI releases." Random draws used to generate missing data may change between releases. Consequence: history is revised every quarter and no first-print archive was found in this session (unverified); a frozen vintage must be stored by release id (version.txt carries RyyyyQq).
- Noise: "Noise Infusion - Confidentiality of the data is protected using a system of multiplicative noise infusion, whereby all released data are "fuzzed.""
- Status flags (schema section 6): 1 OK; 5 "Value suppressed because it does not meet US Census Bureau publication standards."; 9 "Data significantly distorted - fuzzed value released"; also 6, 7, 10, 12; -1 "data not available to compute this estimate"; -2 "no data available in this category for this quarter".
- Age groups (agegrp): A00 All Ages (14-99); A01 14-18; A02 19-21; A03 22-24; A04 25-34; A05 35-44; A06 45-54; A07 55-64; A08 65-99. So 22 to 24 is A03; 35 to 54 is A05 plus A06 (two cells, not one).
- Industry levels (ind_level): A All Industries; S NAICS Sectors; 3 NAICS Subsectors; 4 NAICS Industry Groups; 5 NAICS Industries; 6 NAICS National Industries. Schema: "The 2022 NAICS ... is used for all years." Sector, 3-digit and 4-digit all exist in the public files; 5/6 digit added (notice R2025Q4).
- National QWI exist only as Beta.

## Flags
| Item | Answer |
|---|---|
| Storage | yes ("retrieve") |
| Automated download | yes (API and bulk CSV, no key read for bulk files; API limits apply) |
| AI processing | yes ("analyze"; no restriction found) |
| Derived publication | yes (cite Census as source) |
| Redistribution | unverified; treat as no |
| History revised | yes, every quarter, full series |

## Ruling: cleared-with-conditions
Conditions: (1) store raw files gitignored, commit hashes and aggregates only; (2) one release id per analysis, never mix releases; (3) ingest filters rows dated 2024Q1 and later while streaming; (4) no re-identification; cite Census; (5) label every extract with its release id (R2026Q4 data contain post-2023 revisions to pre-2024 rows: development data labelled latest-vintage, not first-print); (6) keep cell suppressions and flags (5, 9) as missing, never fill; (7) age cells A03 vs A05+A06 are noisy and suppressed in small industry-by-state cells, which the power gate must reflect; (8) respect API limits.

## Close-out evidence relabel (2026-12-17)

- robots.txt lines read for the exact path: not recorded; not re-read in the close-out (no network in this session)
- Response to a generic request: User-Agent "distributional-alpha research lab" was sent; bulk file fetches returned HTTP 200 (qwi_manifest.json); https://www.census.gov/naics/ returned HTTP 403.
- Key or sign-up needed: no key, no login for bulk files, as recorded.
- Evidence label: cleared on the quoted API terms ("retrieve", "analyze"); **redistribution flag unverified** (no sentence on redistribution of raw files was found; "treat as no"). Use in code (src/round4/qwi/ingest.py): bulk CSV streamed for 51 state codes, rows outside 2005-2019 skipped before parsing, raw files not retained, filtered extracts gitignored, only hashes committed. Disclosed deviation: used while the redistribution flag was unverified; no raw values published (aggregates and hashes only).
