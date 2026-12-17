# crosswalks: BLS SOC 2010 to 2018; Census NAICS 2012/2017/2022 concordances

- Retrieved: 2026-12-17
- URLs: https://www.bls.gov/soc/2018/crosswalks_used_by_agencies.htm and https://www.bls.gov/soc/2018/home.htm (bls.gov contact User-Agent used; contact not recorded) ; https://www.census.gov/naics/concordances/2012_to_2017_NAICS.xlsx , .../2017_to_2012_NAICS.xlsx , .../2017_to_2022_NAICS.xlsx (generic User-Agent; each returned HTTP 200 and an xlsx container; no data ingested). https://www.census.gov/naics/ returned HTTP 403 to this client, so the NAICS page's own notice could not be read. NAICS 2022 to 2017 and 2022-to-2012 direct files not tested.

## Terms quoted
- BLS SOC page: "Crosswalk from the 2010 SOC to the 2018 SOC ( XLSX )" and "Explanatory note on crosswalk from the 2010 SOC to the 2018 SOC ( PDF )"; "Last Modified Date: April 30, 2020".
- BLS terms: "everything that we publish ... is in the public domain" and "You are free to use our public domain material without specific permission, although we do ask that you cite the Bureau of Labor Statistics as the source."
- Census (no copyright notice read on the NAICS page, which was refused). General Census statement read: "Data users who create their own estimates using data from disseminated tables and other data should cite the Census Bureau as the source of the original data only."

## Flags
| Item | SOC crosswalk (BLS) | NAICS concordances (Census) |
|---|---|---|
| Storage | yes | yes (no restriction read) |
| Automated download | yes, low rate | yes (plain GET, no login; naics landing page 403) |
| AI processing | yes | yes (no restriction read) |
| Derived publication | yes, cite BLS | yes, cite Census |
| Redistribution | yes | unverified; keep gitignored, commit hash only |
| History revised | no (classification is dated); 2028 SOC revision is in progress (page lists "2028 SOC Revision") | no (dated classification files) |

## Ruling
- SOC 2010 to 2018 crosswalk (BLS): cleared. Cite BLS. Many-to-many mappings: record the share of non-1:1 rows.
- NAICS 2012/2017/2022 concordances (Census): cleared-with-conditions: the NAICS landing page with the terms was refused (403), only generic Census statements were read, redistribution unverified, so keep files gitignored and commit hashes only; no row-level copy in the repository.

## Close-out evidence relabel (2026-12-17)

- robots.txt lines read for the exact path: not recorded; not re-read in the close-out (no network in this session) (no robots read recorded for either census.gov or bls.gov).
- Response to a generic request: Census NAICS concordance xlsx files returned HTTP 200 (generic User-Agent, no data ingested); the NAICS landing page https://www.census.gov/naics/ returned HTTP 403. BLS pages were read with the contact User-Agent.
- Key or sign-up needed: no login (plain GET), as recorded.
- Evidence label: SOC crosswalk (BLS): cleared on the quoted BLS public-domain text. NAICS concordances (Census): **cleared on the quoted general Census statement only; the NAICS page terms were unread (403), redistribution and any use restriction unverified**. Code check: src/round4 reads only the BLS SOC 2010-2018 crosswalk (build.py); no NAICS concordance file is read by the Round 4 code, so the exposure to this flag is the 200-status check of the three files, with no data ingested.
