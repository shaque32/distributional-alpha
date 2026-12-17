# bls_ce: BLS Consumer Expenditure Surveys published tables

- Retrieved: 2026-12-17 (bls.gov contact User-Agent used; contact not recorded here)
- URLs: https://www.bls.gov/cex/tables.htm ; https://www.bls.gov/opub/copyright-information.htm ; https://www.bls.gov/bls/pss.htm ; https://www.bls.gov/cex/csxfaqs.htm ; https://www.bls.gov/robots.txt
- Tables listing (tables.htm): calendar-year "Age of reference person" tables exist "2012 forward"; "Selected age ranges of reference person" 2016 forward; income tables (income before taxes, quintiles, deciles) listed back to 1989; two-year cross-tabulated tables (age by income) "1986 forward". Latest listed calendar year: 2025 (post-2023 tables are out of bounds; use 2023 and earlier calendar years only).
- A guessed direct XLSX URL for an age table returned HTTP 404; the real file URLs come from the tables page and were not downloaded.

## Terms quoted
- "everything that we publish, both in hard copy and electronically, is in the public domain, except for previously copyrighted photographs and illustrations."
- "You are free to use our public domain material without specific permission, although we do ask that you cite the Bureau of Labor Statistics as the source."
- Robot rule: "excessive robot activity on BLS websites is prohibited."

## Flags
| Item | Answer |
|---|---|
| Storage | yes |
| Automated download | yes, low rate, contact UA (tables are static files; the CE survey microdata are a separate product, not requested) |
| AI processing | yes |
| Derived publication | yes, cite BLS |
| Redistribution | yes (public domain) |
| History revised | unverified: no revision policy for published CE tables was read; a table year may be reissued. Record hashes at download. |

## Ruling: cleared-with-conditions
Conditions: calendar years 2023 and earlier only; store hashes and download URL; mapping from CE categories to industries is the lab's own construction (quality unverified, as in SPEC 5.6); revision status of earlier tables unverified, so label them "as downloaded on date".

## Close-out evidence relabel (2026-12-17)

- robots.txt lines read for the exact path: not recorded; not re-read in the close-out (no network in this session) (the URL list includes bls.gov/robots.txt but no lines are quoted; the quoted "excessive robot activity on BLS websites is prohibited" is terms text, not a robots line).
- Response to a generic request: not recorded (contact User-Agent used; a guessed XLSX URL returned 404).
- Key or sign-up needed: unverified.
- Evidence label: cleared on the quoted BLS public-domain terms; no 'barred' statement. Revision status unverified.
