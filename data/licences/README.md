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
| [bea_pce_bridge](bea_pce_bridge.md) | excluded | unverified | no (robots) | unverified | unverified | unverified | unverified | apps.bea.gov robots disallows; file terms unread |
| [sec_edgar](sec_edgar.md) | excluded | unverified | unverified | unverified | unverified | unverified | unverified | 403; contact UA needed, none approved |
| [ken_french](ken_french.md) | cleared-with-conditions (local only) | yes | unverified | unverified | yes | no | yes, monthly | "do not allow redistribution ... in any form"; rescindable |

Facts verified: [mclean_pontiff_2016.md](mclean_pontiff_2016.md): post-publication decline 58%, out-of-sample 26%, publication-informed 32%; QWI lag three quarters.

Consequence for SPEC 5.6: an exposure score clears (Felten LM AIOE for occupations, O*NET for task controls) so the family can be built; industry exposure must be constructed from OEWS staffing (May 2022 or earlier) via the SOC crosswalk. R4-L outcome (QWI) clears with conditions. R4-F is blocked (EDGAR excluded). R4-M (French) is cleared for local use only, with unverified automated-download and AI-processing wording.
