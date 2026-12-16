# Citation verification: R2-fiscal_inflation-03

Verifier: citation_verifier (Round 2). Each source was opened once with WebFetch. Where a URL was shared with another card, it was fetched once and the result reused. The quotes come from the fetch tool's extraction of each page.

## Evidence items

| # | Source | 1. Cited text/numbers present? | 2. Support | 3. Primary? Same unit/series? |
|---|---|---|---|---|
| 1 | BLS MLR 2024, quintile inflation | Yes: rent of primary residence "more than 10.9 percentage points greater" (Chart 3 lists 10.91). Chart 2 (2021 expenditure-weight shares) row "Food at home \| 8.3 \| 11.1 \| 8.9 \| 8.3 \| 8.2 \| 7.1", so Q1 is 11.1 and Q5 is 7.1. | supports | Primary (BLS). The same CPI items (rent of primary residence, food at home) that the predictor uses. |
| 2 | BLS MLR 2024 (same page) | Yes: "The inflation gap between the two quintiles was 0.28 percentage point per year" (2006-23). | supports | Primary. Same quintile-index construction. |
| 3 | IDEAS, Edelstein and Kilian (JME 2009) | Yes: the abstract says the primary effect of energy price shocks involves "a reduction in consumer spending". It also says energy shocks were important but not the dominant factor in US consumption growth. | supports | Abstract of a primary paper. The unit is retail energy prices, not rent or food, and the card uses it as an analogy. |
| 4 | VoxEU column, Kilian and Vigfusson | Yes: "at best small out-of-sample MSPE reductions" (cumulative GDP growth up to two years, against an autoregression); one-quarter results "are less clear cut and depend on the precise definition of the oil price variable"; "the MSPE reductions are between 19% and 26% at the one-year horizon" for the three-year net increase model (refiners' acquisition cost); "over fitting problems in small samples" for the 2008 forecast. | supports | Secondary: an author-written summary column of CEPR DP 8980 (2012). The page does not mention JBES 2013, so the card's "JBES 2013" attribution is not confirmed. The unit is oil prices and real GDP, not non-energy necessities and unemployment, which the card acknowledges. |
| 5 | Fed SHED 2026 (data year 2025), housing | Yes: "Nearly one-third of renters with less than $50,000 in income reported being behind on rent"; 5 percent at $100,000 or more (Table 48: 33 percent under $25k and 31 percent at $25-50k). | supports | Primary. The unit is renters by income. |
| 6 | NBER w25987, Stock and Watson | Yes: "housing excluding energy (also 0.62)" among the highly cyclical components (Table 4, 1984-2019q1). | supports, for the reverse-causation risk as stated. | Primary. The unit is PCE housing, not CPI rent of primary residence. |
| 7 | Philadelphia Fed, Crone, Nakamura and Voith | Yes: "Until the end of 1977" the index "tended to omit rent increases when units had a change of tenants or were vacant". | partially. The source also says "substantial bias remained until 1985", so the bias in the rent half of the predictor reaches into the card's second subperiod (1980-2001), not only the first. | Primary. The index in the source is the CPI-W tenant rent index. |

Citations inside `plausible_justification`: Kilian and Vigfusson (item 4) only.

## plausible_oos_r2

0.01: the cited anchor is supported, and the value itself is judgement. The VoxEU column does say linear oil models give "at best small" out-of-sample gains, that one-quarter results are "less clear cut", and that the 19-26 percent one-year gains come from a net-increase model whose 2008 fit is attributed to overfitting. Moving from energy to rent and food ("move far less than energy") is the author's own reasoning, not taken from a source. The Round 1 figure of 0.08 is internal.

## Attributions not found in the opened source

- No number attributed to a source was missing from it.
- "JBES 2013" (the Kilian and Vigfusson column): the opened page names only CEPR DP 8980 (2012) and gives no author or date line.
