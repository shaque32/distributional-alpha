# bea_pce_bridge: BEA PCE bridge tables

- Retrieved: 2026-12-17
- URLs: https://www.bea.gov/help/faq/147 ; https://www.bea.gov/robots.txt ; https://apps.bea.gov/robots.txt ; https://www.bea.gov/industry/input-output-accounts-data
- The bridge files are served from apps.bea.gov (per prior note, not independently confirmed this session: the www.bea.gov data page returned only a script-driven shell with no bridge link in its HTML). A request to guess an apps.bea.gov file URL was blocked in this session and was not made.

## Terms quoted
- BEA FAQ 147: "Unless stated otherwise, the information posted on this website may be used or reproduced without specific permission." and "A citation such as "Source: U.S. Bureau of Economic Analysis" would be appreciated."
- apps.bea.gov robots.txt (verbatim lines): "User-agent: *", "Disallow: /", followed by an Allow list: /scb/, /eFile/, /efile/, /regional/bearfacts/, /histdatacore/, /fesac/, /well-being/, /api/, /API/, /international/factsheet/, /industry/factsheet/, /iTable/, /itable/, /regional/rims/rimsii/, /surveys/ (list continues). The industry bridge file paths are not on the part of the list read.
- www.bea.gov/robots.txt disallows only admin, search, user and framework paths.

## Flags
| Item | Answer |
|---|---|
| Storage | yes on www.bea.gov content (FAQ); unverified for the bridge files |
| Automated download | no: apps.bea.gov robots disallows all but listed paths; the bridge path is not allowed by the list read |
| AI processing | unverified |
| Derived publication | yes in principle (FAQ), cite BEA |
| Redistribution | unverified for the bridge files |
| History revised | unverified (bridge tables are revised with annual updates; not read) |

## Ruling: excluded
Reason: automated download from apps.bea.gov is disallowed by robots.txt as read, and the bridge file location and terms are unverified. Not used. (The BEA public-domain-style FAQ statement applies to www.bea.gov content, and a manual download by the owner could be reconsidered.)
