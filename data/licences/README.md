# Data licence records, Round 4 (retrieved 2026-12-17)

Gate: SPEC_R4.md section 5.6. Unverified terms mean excluded. Raw data stays under gitignored data/raw/; commit hashes and aggregates only. Excluded and not researched: FRED/ALFRED/FRASER, U Michigan, Atlanta Fed, OECD, BIS, Yahoo, Stooq.

| Source | Ruling | Storage | Auto download | AI proc. | Derived pub. | Redistrib. | History revised | Key reason |
|---|---|---|---|---|---|---|---|---|
| [onet](onet.md) | cleared-with-conditions | yes | yes | yes | yes | yes | by version (31.1 current, archived) | CC BY 4.0; attribute with version |
| [felten_lm_aioe](felten_lm_aioe.md) | cleared-with-conditions | yes | yes | yes | yes | yes | no (arXiv v2, 18 Mar 2023) | arXiv CC BY 4.0; 774 SOC rows; no industry table |
| [eloundou_gpts](eloundou_gpts.md) | excluded | yes (paper) | yes | yes | ShareAlike | ShareAlike | versions v1-v5 | arXiv CC BY-SA 4.0; no full scores in paper; repo licence unread |
| [felten_aioe_2021](felten_aioe_2021.md) | excluded | unverified | unverified | unverified | unverified | unverified | unverified | GitHub not readable; no licence verified |
| [census_qwi](census_qwi.md) | cleared-with-conditions | yes | yes | yes | yes | unverified (no) | yes, full series every quarter | no copyright text; API terms allow analyze; R2026Q4 latest |
| [bls_oews](bls_oews.md) | cleared-with-conditions | yes | yes | yes | yes | yes | no restatement found; overlapping panels | BLS public domain; May 2022 and earlier |
| [bls_ce](bls_ce.md) | cleared-with-conditions | yes | yes | yes | yes | yes | unverified | BLS public domain; 2023 and earlier |
| [crosswalks](crosswalks.md) | SOC: cleared; NAICS: cleared-with-conditions | yes | yes | yes | yes | SOC yes, NAICS unverified | no | NAICS page returned 403, terms unread |
| [bea_pce_bridge](bea_pce_bridge.md) | excluded (treated as barred; location and robots status unverified) | unverified | treated as barred, unverified | unverified | unverified | unverified | unverified | apps.bea.gov robots disallows; file terms unread |
| [sec_edgar](sec_edgar.md) | excluded | unverified | unverified | unverified | unverified | unverified | unverified | 403; contact UA needed, none approved |
| [ken_french](ken_french.md) | used under a disclosed deviation (automated download and AI processing flags were unverified when used); no further pulls or reads until the owner rules | yes | unverified | unverified | yes | no | yes, monthly | "do not allow redistribution ... in any form"; rescindable |

Facts verified: [mclean_pontiff_2016.md](mclean_pontiff_2016.md): post-publication decline 58%, out-of-sample 26%, publication-informed 32%; QWI lag three quarters.

Consequence for SPEC 5.6: an exposure score clears (Felten LM AIOE for occupations, O*NET for task controls) so the family can be built; industry exposure must be constructed from OEWS staffing (May 2022 or earlier) via the SOC crosswalk. R4-L outcome (QWI) clears with conditions. R4-F is blocked (EDGAR excluded). R4-M (French) is cleared for local use only, with unverified automated-download and AI-processing wording.

## Close-out evidence relabel (2026-12-17)

- Summary-table rows for bea_pce_bridge and ken_french are restated below; the table rows above were updated to match. Evidence labels: "verified" only where a record quotes the robots line or terms text for the exact path.
- bea_pce_bridge: **excluded; treated as barred; location and robots status unverified** (replaces "no (robots)" in the Auto download column; the record does not confirm the file location).
- ken_french: **used under a disclosed deviation (automated download and AI processing flags were unverified when used); no further pulls or reads until the owner rules.** (replaces "cleared-with-conditions (local only)".)
- Every record now has a relabel section stating: robots lines (quoted only where the record already quoted them), response to a generic request, key or sign-up, and evidence label. Robots lines were not re-read; there was no network in the close-out.

### Licence deviations

Sources used while a licence flag was unverified:

1. Ken French Data Library: automated download and AI processing unverified when used. Published: aggregate statistics only (R4-M years-needed arithmetic); no raw rows.
2. Census QWI: redistribution flag unverified (no sentence on redistribution of raw files found; treated as no). Raw files not retained or committed; only hashes of full streams and filtered extracts, and aggregates, were committed.
3. NAICS crosswalk page (Census, crosswalks.md): the NAICS landing page returned 403, so its terms were unread; only a general Census statement was read and redistribution is unverified. The three concordance files returned 200 and no data was ingested; the Round 4 code does not read them.
