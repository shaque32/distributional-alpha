# Citation verification: R2-fiscal_inflation-04

Verifier: citation_verifier (Round 2). Each source was opened once with WebFetch. Where a URL was shared with another card, it was fetched once and the result reused. The quotes come from the fetch tool's extraction of each page. Where the tool paraphrased because of its quote-length limit, this file says so.

## Evidence items

| # | Source | 1. Cited text/numbers present? | 2. Support | 3. Primary? Same unit/series? |
|---|---|---|---|---|
| 1 | Kansas City Fed Economic Bulletin, Bundick, Smith and Van der Meer, 2023-03-01 | Partly. "Growth in employment and wages, which vary with broader economic conditions, are key determinants of demand for shelter". Build time: "it takes about 18 months to build an apartment complex after a permit has been acquired". Method: "univariate regressions of inflation components on their own lags" plus V/U, sample 2000-2022, no coefficients printed (Chart 2 is graphical only). On the comparison, the source says rent pass-through is "just as large as the pass-through to these labor-intensive industries" (non-housing core services), and core goods have the smallest. | partially. The determinants sentence, the 18 months and the method description all match. The claim that rent responds more to labour-market tightness than non-housing services is NOT supported: the source says the two are about equal, and rent exceeds only core goods. The mechanism's wording, "rent inflation responds more to labour-market tightness than other core components", overstates the source in the same way. | Primary (Reserve Bank staff). The unit is the aggregate labour market (V/U), not low-wage sector payrolls, and the card says so. |
| 2 | BLS Employment Situation Table B-8 (t24) | Yes: column "Nov. 2026(p)": total private $32.86 and leisure and hospitality $21.51. Leisure and hospitality is the lowest major sector (the next lowest is retail trade at $22.48, a subsector). | supports | Primary (BLS). Same production and nonsupervisory unit as CES_LH_PNS_AHE_SA and CES_PRIVATE_PNS_AHE_SA. The page is a live release, so the figures shown will change. |
| 3 | Fed SHED 2026 (data year 2025), housing | Yes: "Thirty-three percent of adults with less than $50,000 of income owned their home"; 86 percent at $100,000 or more. | supports | Primary. The unit is adults by income, not workers in leisure and hospitality. The link from the sector to renters is the card's inference. |
| 4 | NBER w25987, Stock and Watson | Yes: bandpass correlation 0.62 (Table 4, 1984-2019q1); CSI weight 0.496, "half of the weight is placed on housing ex energy". | supports | Primary. PCE housing, not CPI rent. |
| 5 | NBER w14322, Stock and Watson | Yes: "sometimes better than and sometimes worse than a good (not naïve) univariate benchmark". | supports | Primary. Aggregate inflation. |
| 6 | MPRA 120818, Kishor | Yes: Table 3 3-step AR(1) 1.098, +Zillow 1.060 (2018:M3-2023:M10); Table 5 pre-pandemic 3-step 0.790 and 0.810. | supports. The derived 0.07 and -0.05 in the justification are correct arithmetic (0.068 and -0.051) and are labelled as the author's. | Primary. The target is annualized monthly CPI rent inflation h months ahead, not the change in 12-month inflation. |
| 7 | BLS CPI factsheet, OER and rent | Yes: "The CPI program collects rent data from each sampled unit every 6 months". | supports | Primary. Same series. |
| 8 | Philadelphia Fed, Crone, Nakamura and Voith | Yes: "Until the end of 1977" the index "tended to omit rent increases when units had a change of tenants or were vacant". | partially. The source adds "substantial bias remained until 1985", which overlaps the card's second subperiod (1984-2003) and all of the first. | Primary. The index in the source is the CPI-W tenant rent index. |

Citations inside `plausible_justification`: the Kansas City Fed bulletin, w25987, w14322 and Kishor (items 1, 4, 5 and 6), all covered above.

## plausible_oos_r2

0.02: the numbers it cites are supported. The Kansas City Fed method description (univariate, 2000-2022, no coefficients), Stock and Watson's 0.62, the w14322 quote and Kishor's ratios are all in the sources. The value 0.02 is a judgement positioned below the lab's own 0.03 on card 01, which is internal. The source's support for the mechanism is weaker than the card states (see item 1).

## Attributions not found in the opened source

- No number attributed to a source was missing from it.
- The Kansas City Fed bulletin does not say rent responds more to labour-market tightness than non-housing services or "other core components". It says rent pass-through is about equal to non-housing core services and larger than core goods. This affects both the evidence item and the mechanism text.
