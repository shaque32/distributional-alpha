# Citation verification: R2-fiscal_inflation-02

Verifier: citation_verifier (Round 2). Each source was opened once with WebFetch. The quotes come from the fetch tool's extraction of each page. Where the tool paraphrased because of its quote-length limit, this file says so.

## Evidence items

| # | Source | 1. Cited text/numbers present? | 2. Support | 3. Primary? Same unit/series? |
|---|---|---|---|---|
| 1 | FiscalData, DTS deposits and withdrawals dataset page | Yes: date range "10/03/2005 — 12/11/2026"; "Released Daily". Changes are listed for October 2021 (Federal Reserve Account renamed Treasury General Account), April 2022 ("closing balance today column values will be null from April 18, 2022 onwards") and February 2023 (Table V removed; Table IV renamed). | supports, for the dates. None of the three listed changes is about SNAP or TANF line names, so they do not document the programme line renamings the construction relies on. | Primary (Treasury). Same dataset. |
| 2 | FiscalData API, record_date 2005-10-03 | Yes: Withdrawals include "Food Stamps" and "Temporary Assistance for Needy Families (HHS)". No SSI or WIC withdrawal line. "Supplemental Security Income" appears only as a description under Deposits ("Deposits by States"). | supports, for 2005-10-03. The later dates the card cites (2012-06-01, 2019-06-03, 2023-06-01) were not fetched, so the later line names in the construction are unverified here. | Primary (the dataset itself). Same series. |
| 3 | NBER w16684, Parker, Souleles, Johnson and McClelland | Yes: "spent about 12-30% (depending on the specification) of their stimulus payments on nondurable expenditures"; total "about 50-90% of the payments"; "substantial and significant for older, lower-income, and home-owning households". | supports | Primary (abstract of the paper). The unit is a one-off 2008 tax rebate, not SNAP or TANF recurring benefits, so it is an analogy for the marginal propensity to consume, not the same series. |
| 4 | FRBSF Economic Letter 2022-07, Jordà, Liu, Nechio and Rivera-Reyes | Partly verbatim. "considerable uncertainty" is verbatim. The extraction paraphrased the main sentence because of its length: US income transfers may have added about 3 percentage points to inflation by 2021 Q4. The card's exact wording ("may have contributed to an increase in inflation of about 3 percentage points") could not be confirmed word for word, but the number and timing match. | supports, as a single-episode estimate. | Primary (staff analysis). The unit is aggregate US income transfers, much broader than SNAP and TANF. |
| 5 | NBER w14322, Stock and Watson | Yes: "sometimes better than and sometimes worse than a good (not naïve) univariate benchmark". | supports | Primary. The source covers aggregate inflation forecasting with activity variables, not transfers. |

## plausible_oos_r2

0.01: not contradicted, but not derived from a source. The quotes used in the justification are all present (items 3, 4 and 5). As the card says, no source gives an out-of-sample figure for a transfer-flow predictor, so 0.01 is the author's judgement. The claim that "SNAP and TANF are indexed programmes whose real growth is small" outside 2020-21 is not attributed to any opened source. The Round 1 minimum-detectable-effect figures (0.27, 273 origins, 0.10) are internal lab numbers, not web citations, and were not checked.

## Attributions not found in the opened source

- No number attributed to a source was missing from it.
- The card says the DTS dataset page lists layout changes in October 2021, April 2022 and February 2023. The page does list changes on those dates, but none concerns the SNAP or TANF lines. The line-name mapping rests only on the API reads, of which only 2005-10-03 was checked.
