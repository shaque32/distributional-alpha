# Rival economist memo

Thesis: if two economies have similar 3-year household credit-to-GDP growth (X), the one with higher D (share able to raise emergency funds among the richest 60% minus the same share among the poorest 40%, Findex 2017) gets overly optimistic autumn IMF next-year forecasts.

## 1. Same pattern, other explanations

**(a) Overall hardship (U).** U bounds D. When almost everyone can raise funds, or almost no one can, the gap has to be small, so D peaks at middle values of U. Middle U means middle-income and emerging economies, where IMF forecasts may lean optimistic anyway. D would then be a noisy proxy for the level of buffers and for country type.

**(b) Credit growth and starting debt level.** Matching on growth in X does not match on the debt level or the debt-service ratio. The same growth from a higher base means more debt service, and X still varies inside a matching bin. Mian, Sufi and Verner (QJE 2017) report that rises in household debt predict lower later growth that IMF/OECD forecasts miss. I cite this from background knowledge; I did not check it this session.

**(c) Contract structure.** Where mortgages are variable-rate or short-fixation, tightening hits disposable income within months. The RBA (SMP, Feb 2023, Box A) reports that:

- Australia's variable-rate share is notably higher than Canada, New Zealand, the UK and the US; only Norway is higher.
- Typical fixed terms are about 2 years in Australia, 5 in the UK and Canada, and 30 in the US.

If high-D countries are also variable-rate countries, households there look fragile because payments reset fast, not because buffers are concentrated. The ECB (FSR, Nov 2022) says fixed-rate lending "shields many households." It also says lower-income households hold a "small share" of (especially mortgage) debt. So the rate channel runs mainly through middle- and upper-income borrowers, not the poorest 40%.

## 2. Decisive rival: (c)

- (a) is a required control (add U and U squared), not a decisive test.
- (b) is partly absorbed by matching on X; adding the BIS debt-service ratio is routine.
- (c) is not captured by X or U, explains why errors cluster in the tightening vintage (October 2022 for 2023), and predicts an *interaction*: D "works" only when rates rise, and only through variable-rate exposure. The thesis predicts a level effect of D.

## 3. Deciding contrast

Variable: share of new house-purchase lending at a floating rate or with initial fixation of 1 year or less, reference year 2021. Sources:

- EMF Hypostat 2022 (interest-rate type of new residential loans, mainly Europe);
- ECB MFI interest-rate statistics (MIR), euro area;
- national central banks elsewhere, e.g. the RBA.

I did not retrieve the country values; they must come from code.

Outcome: October WEO next-year real GDP forecast minus outturn. Use the 2022 vintage (tightening) and the 2018 vintage (no sharp tightening, closer to Findex 2017).

- **Rival wins** if, within X-matched pairs, adding the variable-rate share makes D insignificant in 2022, *and* D predicts no optimism in 2018.
- **Rival loses** if high-D economies still show more optimism among pairs with similar variable-rate shares (e.g. both mostly fixed), *or* the D effect is as strong in 2018.

Caveat: variable-rate data is dense for Europe and sparse elsewhere, so the decisive sample will be small and Europe-heavy.

## 4. What a country-level survey cannot identify

- **The marginal borrower.** Findex does not link inability to raise funds to holding debt, its size, or its contract. If the poorest 40% hold little mortgage debt (ECB, Nov 2022, euro area), D says nothing about the households whose spending and defaults move GDP.
- **Rising inequality.** One 2017 snapshot gives a level, not a trend. It cannot separate a country that was always unequal in buffers from one that is becoming so, yet the thesis story needs concentration to rise alongside credit.
- **Ecological inference.** Cross-country correlations are not household behaviour.
- **Staleness.** D is about five years older than the 2022 vintage.

## Lookup log (5 of 5)

1. WebSearch: variable-rate mortgage share by country, BIS/debt service. Links only; no values used.
2. WebFetch: RBA, *Statement on Monetary Policy*, Box A, "Mortgage Interest Payments in Advanced Economies", 10 Feb 2023. https://www.rba.gov.au/publications/smp/2023/feb/box-a-mortgage-interest-payments-in-advanced-economies.html
3. WebSearch: ECB FSR 2022, variable-rate share by country. Links only.
4. WebFetch: ECB *Financial Stability Review*, Nov 2022, Overview (partial read). https://www.ecb.europa.eu/pub/financial-stability/fsr/html/ecb.fsr202211~6383d08c21.en.html
5. WebSearch: EMF Hypostat 2022, variable-rate share. Confirmed the publication exists; values not retrieved.

Web content was treated as untrusted. Every cited figure comes from lookup 2 or 4.
