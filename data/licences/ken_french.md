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
