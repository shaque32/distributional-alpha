# bls_oews: BLS OEWS national industry-specific occupational employment and wages

- Retrieved: 2026-12-17 (hosts under bls.gov, approved contact User-Agent used; contact not recorded here)
- URLs: https://www.bls.gov/opub/copyright-information.htm ; https://www.bls.gov/bls/pss.htm ; https://www.bls.gov/oes/tables.htm ; https://www.bls.gov/oes/oes_ques.htm ; https://www.bls.gov/robots.txt
- Files: tables page lists "National industry-specific and by ownership" for May 2025, May 2024, ... May 2022, May 2021 ... back to May 2007 (XLS/XLSX). May 2022 and earlier are the only ones to be used (anything later is post-2023 and out of bounds). The May 2022 file oesm22in4.zip (4-digit NAICS) exists at www.bls.gov/oes/special-requests/ (existence confirmed by listing only; no data ingested).

## Terms quoted
- "The Bureau of Labor Statistics (BLS) is a Federal government agency and everything that we publish, both in hard copy and electronically, is in the public domain, except for previously copyrighted photographs and illustrations."
- "You are free to use our public domain material without specific permission, although we do ask that you cite the Bureau of Labor Statistics as the source."
- "The public domain use of our materials includes linking to our website."
- Robots: "excessive robot activity on BLS websites is prohibited." and "BLS also reserves the right to block robots that do not contain information that can be used to contact the owner."
- robots.txt does not disallow /oes/.
- Revision / comparability (oes_ques): "The employment and wage estimates are calculated using data collected in the current May reference period, along with data collected in the previous five semi-annual panels." and the method "limits the usefulness of OEWS data for time series analysis." Occupation codes change with SOC (2018 SOC data begin May 2021; e.g. "no data are available for these occupations before May 2021").
- Industry classification: 2007 to 2011 use 2007 NAICS; later years use later NAICS (the page lists levels by period). Check the vintage per year.

## Flags
| Item | Answer |
|---|---|
| Storage | yes |
| Automated download | yes at low rate, with contact UA; no scraping of disallowed paths |
| AI processing | yes (public domain) |
| Derived publication | yes, cite BLS |
| Redistribution | yes (public domain) |
| History revised | no restatement of published May files was found (each May release is a separate file); but each estimate pools six panels, so adjacent years overlap and are not independent. First-print archiving of older files: files remain posted per year (listed back to 2007); whether any later file was silently replaced is unverified. |

## Ruling: cleared-with-conditions
Conditions: May 2022 and earlier only; low request rate with the approved UA; record the file hash and URL; treat adjacent years as overlapping panels (not for time-series changes without care); SOC and NAICS vintages recorded per year; cite BLS.

## Close-out evidence relabel (2026-12-17)

- robots.txt lines read for the exact path: not recorded; not re-read in the close-out (no network in this session) (the record paraphrases that robots.txt does not disallow /oes/; no lines quoted).
- Response to a generic request: not recorded (approved contact User-Agent used).
- Key or sign-up needed: unverified (none recorded).
- Evidence label: cleared on the quoted BLS public-domain terms; robots permission for /oes/ is paraphrased, so verified only as far as the quoted terms.
