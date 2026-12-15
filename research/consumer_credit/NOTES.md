# NOTES: consumer_credit, Wave 1 (refinement of spec H2)

Author: consumer_credit domain researcher (claude-fable-5-2). Date: 2026-12-15. Source ids (S01 to S23) refer to
SOURCES.md. Claim-ladder level is given in square brackets. "Unverified" means from the author's memory or from a
tool paraphrase, not from a checked quote.

## Short answer on H2

No published evidence was found, in 25 fetches, that public household delinquency FLOWS lead the excess returns of
listed consumer lenders. What was found points the other way: bank equity returns move with same-quarter delinquency
changes (S13), markets assess bank condition better than slower official assessments (S21), and issuers publish their
own charge-offs and delinquencies monthly (S17), weeks before any Fed household release. The part of the literature
that does document predictable lender underperformance is about credit SUPPLY flows (loan growth) at one-to-three-year
horizons (S11, S12), not about borrower stress flows at one-to-two quarters. H2 as written is therefore most likely to
return a valid negative. The cards keep H2 testable, add the supply-side version that has literature support, and
name the baseline that makes a positive result meaningful.

## (a) Free public FLOW series for lower-income credit stress

| Series | True split unit | Stock or flow | Frequency | History start | Release lag | Vintages |
|---|---|---|---|---|---|---|
| NY Fed HHDC: transition into delinquency (30+) by loan type; into serious delinquency (90+) by loan type and by age (S01) | loan type; age. Individuals with a credit report, balance-weighted. NOT income, NOT household | flow | quarterly | about 2003 (unverified; a separate 1999 to 2003 historical file is listed, S02) | 2026 Q3 came out in November 2026, so roughly 6 weeks (unverified exact day) | none native; quarterly PDFs back to at least 2013 appear to be archived on newyorkfed.org (seen in search results), so vintages may be reconstructable |
| NY Fed ZIP-income quartile flow into serious card delinquency (S03), and person-level transitions by ZIP income group (S04) | ZIP (mean adjusted gross income of the ZIP, IRS SOI) | flow | irregular: blog posts with a chart-data file, not a standing series | not stated | irregular | none |
| St. Louis Fed ZIP-income decile card delinquency (S22) | ZIP (2019 per capita AGI deciles) | STOCK (share of debt 30+ days past due) | irregular blog series | Q1 1999 per the tool's reading | irregular | none |
| Philadelphia Fed large-bank card data from FR Y-14M (S05, S06, S07) | credit score band (current and origination score); banks of $100 billion or more only | past-due rates are STOCKS; originations, purchase volume and minimum-payment share are flows | quarterly | 2012 Q3 | about 99 days (2026 Q2 published 2026-10-07) | history "will periodically change"; snapshot from first ingest only |
| CFPB Consumer Credit Trends (S08) | census tract relative income (low, moderate, middle, upper); also credit score and age pages | flow of ORIGINATIONS only; no delinquency | monthly | not stated (2005 from memory, unverified) | about 7 months (April 2026 data published November 2026) | none |
| Fed G.19 (S09) | aggregate; by holder and revolving or nonrevolving | level is a stock; the published "flow" is the net change in credit, which is a borrowing flow, not a stress flow | monthly | 1943 (unverified) | about 5 weeks | native via ALFRED (seen in search, unverified) |
| Fed charge-off and delinquency rates, commercial banks (S13 quote) | aggregate by loan type | charge-offs flow; delinquency rate stock | quarterly | 1985 | about 7 to 8 weeks (unverified) | ALFRED (unverified) |
| Issuer monthly 8-K credit metrics (S17) | firm | net charge-offs flow; 30+ rate stock | monthly | varies by issuer; Capital One example is 2016 and older ones exist | about 2 weeks (unverified) | filings are immutable, so native point-in-time |

Construct-validity conclusions [1]:
- There is NO free, regular, published delinquency-flow series split by household income. The only income-type
  splits are ZIP-level (NY Fed and St. Louis Fed blog analyses) and census-tract-level (CFPB, originations only).
  Under spec section 6 none of these may be called household income group results.
- The only regular, timely delinquency FLOW is the HHDC transition series, split by loan type and age. Age and loan
  type (auto, card) are the available proxies for the lower tier, and they are weak proxies.
- The Philadelphia Fed series is the only regular split by credit score, but it starts in 2012 Q3, arrives about
  99 days late, covers large banks only (which under-represents subprime monoline and non-bank lenders), and its
  delinquency measures are past-due STOCK rates.
- Data gap worth a human decision: the NY Fed could be asked whether the ZIP-income flow series is available as a
  regular download. That is an ask, not something an agent may assume.

## (b) Lead or lag versus lender excess returns: what published work says

- Contemporaneous pricing [3]. Lepley (S13): after 1999, bank stock index returns are "negatively related to
  delinquency changes." in the same quarter, and "for the pre-2000 period, these statistically significant
  relationships disappear." The paper does not test leads or lags. It uses the Fed's aggregate quarterly
  delinquency rate, not a distributional flow.
- Markets are fast [3]. Berger, Davies, Flannery (S21): "supervisory assessments are much less accurate overall."
  than market assessments at predicting future bank performance (rest of abstract was paraphrased by the tool).
- Supply-side predictability [4 in the cited papers, for banks in general]. Fahlenbrach, Prilmeier, Stulz (S11):
  fast-loan-growth banks' stock "significantly underperforms the common stock of banks with loan growth in the
  bottom quartile" over the next three years, and "These banks reserve less for loan losses when their loans grow
  quickly than other banks." Baron and Xiong (S12): bank credit expansion "also predicts lower mean bank equity
  returns" over the following one to three years, across 20 countries.
- Analysts are beatable on losses, not shown for returns [3]. Harris, Khan, Nissim (S14, S15): a combination of
  public disclosures is "a better predictor of the provision for loan losses than analyst provision forecasts,".
  The portion read does not claim return predictability.
- Macro models of delinquency break across regimes [3]. FEDS Note (S16): the unemployment spike in 2020 "leads the
  model to far over-predict the level of delinquency rates", and "The model notably underpredicts the delinquency
  rate in levels in the post pandemic period."; adding the nonprime share of balances narrows the gap.

Net reading [3]: delinquency flows are, on existing evidence, coincident with or lagging lender equity prices. A
lead is not excluded for the distributional GAP (lower tier versus upper tier), which no paper found here tests, but
the prior should be sceptical. Not found and therefore unknown: any study using NY Fed transition rates, ZIP-income
splits, or Y-14M score bands to predict lender stock returns; any study of card master-trust data and issuer returns.

## (c) What the market already prices, and the baseline set

Observed:
- Issuers publish monthly charge-off and delinquency statistics by segment (S17: "Monthly Charge-off and
  Delinquency Statistics", "Domestic Card Metrics", "Auto Metrics").
- Issuers give full-year loss and growth guidance with stated macro assumptions (S18: "Mid-single digit Ending loan
  receivables growth", "Stable macroeconomic environment"; the net charge-off range is on the same slide but its
  number was not cleanly extracted).
- Analysts forecast provisions (S15).

Baseline set every H2-type test must contain (a distributional flow counts only if it adds to all of these):
1. Lagged issuer-level monthly net charge-off and 30+ delinquency rates and their changes (EDGAR 8-K; also
   securitization trust reports on Form 10-D, unverified as to coverage).
2. Change in management net charge-off guidance and in the allowance-to-loans ratio (10-Q, earnings exhibits).
3. Lender loan growth over the prior one and three years (S11 shows it predicts returns).
4. Factor model for the target: market, size, value, profitability, investment, momentum (Kenneth French Data
   Library), plus a bank industry return (the French industry portfolios, as used in S13), plus the change in the
   2-year Treasury yield and the curve slope (H.15).
5. Credit spread information: change in a broad high-yield spread. The ICE BofA series are restricted (see d), so
   the free stand-in is the excess return of a high-yield ETF over a duration-matched Treasury ETF, labelled proxy.
6. Lagged aggregate releases: unemployment rate and initial claims, real PCE, aggregate Fed charge-off and
   delinquency rates, G.19 revolving credit growth, senior loan officer survey standards for consumer loans.
7. Consensus earnings revisions for the lenders: likely paid (I/B/E/S). Free stand-in: the lenders' own post-
   earnings return and guidance change. This is a real gap and is flagged in every card.
8. Lagged target return (one and three months).

## (d) High-yield consumer-sector spreads: are they free?

No. The FRED page for the broad ICE BofA high-yield OAS says "Starting in April 2026, this series will only include
3 years of observations." and that the data are "being provided for your internal use only and you are not
authorized or permitted to publish, distribute" (S10). Page metadata showed history starting 2023-12-15. So even the
broad index is unusable for a backtest that needs 2003 to 2023, and it is licensed. Sector-level (consumer finance,
retail) high-yield indexes are not on FRED at all as far as the author knows (unverified), and are vendor products.

Proposed free tradable proxy targets, in order of preference, all labelled PROXY:
1. Equity proxy (primary): factor-adjusted return of a subprime-exposed consumer-lender basket, and the same basket
   minus a prime-exposed lender or bank-industry portfolio. Tradable in large-cap single names within the investor
   profile. Tracking error to a consumer-sector high-yield spread: unknown and probably large; equity embeds
   franchise and rate-margin effects that a bond spread does not.
2. Broad high-yield credit proxy (secondary): total return of a high-yield corporate bond ETF minus a
   duration-matched Treasury ETF, from 2007 (unverified inception dates). Not consumer-specific; tests only whether
   household stress flows predict the broad credit premium.
3. Non-tradable confirmation only: NY Fed Corporate Bond Market Distress Index (seen in search results, not
   fetched; licence and sector detail unverified).
The spread leg of spec H2 ("changes in high-yield consumer-sector spreads") should be dropped as a confirmatory
target unless the user approves a paid index. Free daily equity and ETF price history with delisted names is itself
unresolved; see ASKS_OUT.md.

## (e) Regime dependence

- Pandemic transfers and forbearance, 2020 Q2 to about 2021 Q4 [2]. Stress flows FELL while unemployment spiked:
  "forbearances, stimulus payments, and reduced consumption led to improved payment behavior." (S03); the macro
  model "far over-predict[s]" delinquency (S16, bracketed edit by author). In this regime a low delinquency flow is a
  policy artifact, and "deferments, forbearances, and loan modifications contributed to increasing credit scores"
  (S03), so credit-score splits are themselves distorted (score migration). Any linear flow-to-return relation
  estimated across this window will be dominated by it. It must be a pre-declared regime dummy or exclusion.
- Rate-hiking cycle and inflation, 2022 onward [1 to 2]. "Since 2022, however, this measure of household distress
  worsened." and the ZIP-income gap "has expanded." (S03), attributed to "high inflation and rising borrowing
  costs". Higher card APRs raise lender margins at the same time as losses, so the sign of the equity response to
  rising flows is ambiguous for card lenders and cleaner for fixed-rate auto and instalment lenders.
- Student-loan administrative cliffs [2]. Payment pause from March 2020 "through September 2023" (S19, S20);
  on-ramp "expired in October 2024 and delinquencies began appearing on credit reports" (S19); reported student
  delinquency "surged from below 1 percent to nearly 8 percent" in 2025 Q1 (S19); about 3.6 million defaulted
  borrowers by 2026 Q1, with "collection efforts ... currently suspended" and "no clear timeline for resumption"
  (S20, as of May 2026). These are measurement breaks: reported flows were mechanically zero and then mechanically
  large. The NY Fed authors expect "spillover ... to broader credit markets is likely to be limited" (S20).
- Current regime (research/regime/FACTS.yaml, unverified raw): policy rate raised to 4 to 4-1/4 percent on
  2026-12-09, headline CPI 3.7 percent. This is a second hiking phase with elevated inflation, the regime in which
  lower-tier stress and lender margins both rise. 2026 Q3 HHDC early-delinquency transitions "continued to tick up"
  for auto loans and mortgages and improved slightly for cards (S01, the second half is a tool paraphrase).
- Sign-flip summary: (i) transfers and forbearance flip the sign of the unemployment-to-delinquency link; (ii) at
  cycle peaks high stress flows coincide with depressed lender prices and high expected returns, so a level
  predictor can flip from negative to positive; use changes or surprises, and declare the turning-point rule ex
  ante; (iii) rate hikes help card-lender margins and hurt funding-sensitive non-bank lenders.

## Effective sample size (honest count)

- HHDC flows: about 84 quarters from 2003 to 2023 in the development sample, but only two household credit cycles
  (2006 to 2010 and 2022 to 2023) and one policy-distorted episode (2020 to 2021). Transition rates are highly
  persistent, so independent information is far below 84.
- Philadelphia Fed score-band series: 2012 Q3 to 2023 Q4 is about 45 quarters and at most one cycle.
- Leave-one-cycle-out validation (spec section 7) with two cycles means any result rests on one cycle at a time.
  This alone makes a promotion-gate pass unlikely; cards say so.

## Things not done or not known

- No raw-page capture; every quote went through WebFetch's summarizer.
- No licence determination for any source; that belongs to data_licensing and the user.
- Did not verify: HHDC transition-series start date, exact release calendar, archived xlsx vintages; CFPB start
  date; whether Form 10-D trust data are a usable monthly panel; ETF inception dates; lender universe and
  delisting history; whether FRED mirrors the Philadelphia Fed series with ALFRED vintages.
- Did not read Cooper, Jackson, Patterson (2003) beyond its catalogue record (S23).
