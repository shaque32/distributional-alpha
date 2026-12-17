# ken_french: Kenneth R. French Data Library

- Retrieved: 2026-12-17
- URLs: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html ; https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/det_49_ind_port.html (fetched, 200) ; https://mba.tuck.dartmouth.edu/robots.txt (the paths read do not disallow /pages/faculty/ken.french/ ; the file lists other faculty paths).

## Terms quoted
- "Gene Fama and I provide the data on this site for our academic colleagues. Since it is available, we allow others to use it as academics would, to produce summary statistics, charts, and figures. We do not allow redistribution of the data in any form, including in software that is distributed. You may use the data if your use is consistent with these guidelines. Please be forewarned that this permission may be rescinded in the future."
- Revision: "We reconstruct the full history of returns each month when we update the portfolios. (Historical returns can change, for example, if CRSP revises its database.)"
- Also: "Copyright Eugene F. Fama and Kenneth R. French" (footer). Notices on CRSP format changes (FIZ to CIZ after December 2024) and a paper explaining changes in how factors are built.

## Flags
| Item | Answer |
|---|---|
| Storage | yes, as academics would (local use) |
| Automated download | unverified: no sentence on automated retrieval read; files are plain downloads, no login; use at low rate |
| AI processing | unverified (the lab's analysis is "summary statistics, charts, and figures"-type use; model training on it is not addressed) |
| Derived publication | yes for "summary statistics, charts, and figures" |
| Redistribution | no, "in any form" |
| History revised | yes, full history rebuilt every month |

## Ruling: cleared-with-conditions (local use only, minimal)
Conditions: files gitignored, never committed or attached to any release, no raw rows in any output; commit only sha256 hashes of each pull and aggregate statistics; one pull per vintage with a date label (history changes monthly, so any pre-2024 series is latest-vintage, not first print); not part of any packaged software; permission may be rescinded, so an exclusion switch must exist; only industry portfolio returns dated before 2024-01-01 are read. Automated download was not tested for wording; if the director counts unverified automated download as exclusion, French is excluded (R4-M cannot run).

## Close-out evidence relabel (2026-12-17)

- Ruling (replaces the ruling above; the old text and all hashes in this record are kept): **used under a disclosed deviation (automated download and AI processing flags were unverified when used); no further pulls or reads until the owner rules.**
- Use as found in the code (src/round4/r4m_years.py): one automated download of 49_Industry_Portfolios_CSV.zip with the generic lab User-Agent; the file was read as a stream, monthly value-weighted section only, rows after 2022-10 skipped unparsed (48 skipped, last month read 202210). Zip sha256 13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e (from round4/power/R4-M/years_needed.json). Published: aggregate statistics only (years-needed arithmetic), no raw rows.
- robots.txt lines read for the exact path: not recorded; not re-read in the close-out (no network in this session) (the record says only that the paths read do not disallow /pages/faculty/ken.french/). Note: the record does not say the download path ftp/ was checked, and dartmouth.edu is not on governance/fetch_allowlist.yaml per SPEC_CLOSEOUT E6.
- Response to a generic request: the det_49_ind_port.html page returned 200 (recorded); the zip fetch returned a status recorded in the run output, not in this record.
- Key or sign-up needed: no login (plain downloads), as recorded.
- Evidence label: redistribution barred is verified on quoted terms ("We do not allow redistribution of the data in any form"); automated download: unverified; AI processing: unverified.
