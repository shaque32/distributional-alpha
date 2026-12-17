# felten_lm_aioe: Felten, Raj and Seamans (2023), arXiv 2303.01157

- Retrieved: 2026-12-17
- URLs: https://arxiv.org/abs/2303.01157 ; https://arxiv.org/pdf/2303.01157v2
- arXiv licence (abs page licence link): http://creativecommons.org/licenses/by/4.0/ (CC BY 4.0; the page marks it "Rights to this article"). The PDF itself carries no licence text (searched).
- Dates: "Submitted on 2 Mar 2023 ( v1 ), last revised 18 Mar 2023 (this version, v2)". v1 2 Mar 2023 11:04 UTC; v2 18 Mar 2023 19:46 UTC. Paper title page: "this draft: 18 March 2023".
- PDF downloaded to data/raw/felten_2303.01157/2303.01157v2.pdf (874,167 bytes). data/raw/* is gitignored (.gitignore line 6, verified with git check-ignore).
- sha256: 8ecd70d65e875b817cded2b13bb4e668d196a4ef737c2411ddda32f56a17ad2b

## Content inspected
- Appendix "FULL LIST OF OCCUPATIONS SORTED BY LANGUAGE MODELING EXPOSURE SCORE": full table of 774 rows (ranks 1 to 774, 774 distinct SOC codes), columns Rank, SOC Code, Occupation Title, Language Modeling AIOE (from 1.926 Telemarketers 41-9041 down to -1.854). Codes appear to be the 2010 SOC (e.g. 47-3011 Helpers--Brickmasons ...), not stated in the paper; needs the 2010-to-2018 crosswalk.
- Industry: NO full industry table. Only Table 2 "Top 20 Industries Exposed to AI" (20 rows, rendered as an image; no NAICS codes extractable). The paper states industry scores follow Felten et al (2021) by weighting occupations (AIIE), so an industry score must be rebuilt from the occupation scores and BLS OEWS industry staffing (an owner-side construction, not supplied by the paper).
- Method: "The AIOE measure was constructed by linking 10 AI applications ... to 52 human abilities ... using a crowd-sourced matrix"; "Next, we set αi equal to 0 for every AI application except for language modeling, which retains a weight of 1." Ability weights are O*NET prevalence and importance. AI progress data from EFF. O*NET version not stated.
- Labour-market outcomes: none used in the score. Only a wage check: "We obtain mean and median occupational wage data from the Bureau of Labor Statistics (BLS), for 2021" and "We have 708 occupations present in both datasets." Reported correlation with original AIOE: 0.979.
- The paper says scores are also "listed in the appendix and on GitHub" (GitHub not accessed).

## Flags
| Item | Answer |
|---|---|
| Storage | yes (CC BY 4.0) |
| Automated download | yes (arXiv PDF, plain GET; no login) |
| AI processing | yes (CC BY 4.0, no use-type limit) |
| Derived publication | yes with attribution |
| Redistribution | yes with attribution (CC BY 4.0) |
| History revised | no; arXiv v1 and v2 are fixed and dated; the scores freeze at v2 (March 2023, before 2024) |

## Ruling: cleared-with-conditions
Occupation-level scores only (774 SOC rows). Conditions: cite Felten, Raj and Seamans (2023) arXiv 2303.01157v2, state CC BY 4.0, mark changes; extract the table from the PDF by code with a row-count check (774) and a hash of the PDF; map SOC 2010 to 2018 via the BLS crosswalk; industry exposure needs a separately cleared staffing source (OEWS May 2022 or earlier). Note the ability-based score is built on a language-modelling weight chosen after ChatGPT (March 2023) but uses no post-2023 outcome data.

## Close-out evidence relabel (2026-12-17)

- robots.txt lines read for the exact path: not recorded; not re-read in the close-out (no network in this session)
- Response to a generic request: arXiv PDF obtained by plain GET (recorded).
- Key or sign-up needed: no login, as recorded.
- Evidence label: cleared on the quoted arXiv licence link (CC BY 4.0, abs page); the PDF carries no licence text.
