# NOTES: fiscal_inflation (Wave 2, 2026-12-15)

Source numbers (S1 to S21) refer to research/fiscal_inflation/SOURCES.md. Every quote there is a WebFetch
fragment that still needs a raw-text check by code. Statements marked "recollection" were not fetched and must
not be used as evidence.

## (a) What published evidence says about each channel

### Disinflationary channels

1. High-MPC demand losses. Claim level 2 (mechanism), with a published warning that it is small.
   Auclert and Rognlie (S2): "higher inequality reduces output because marginal propensities to consume are
   negatively correlated with incomes", and then "this effect is quantitatively small in the data and in our
   model". Reading: the short-run demand effect of a shift in income toward low-MPC households exists in the
   model but is small, so a card built on it needs a large shock to the bottom (a transfer cliff, a price
   squeeze), not a slow drift in shares.

2. Saving of the rich and r-star; debt overhang. Level 1 to 2, secular.
   Mian, Straub and Sufi (S1): "large debt burdens by households and governments lower aggregate demand, and
   thus natural interest rates"; "recent trends in income inequality and financial liberalization lead to
   indebted household demand"; "When demand is sufficiently indebted, the economy gets stuck in a debt-driven
   liquidity trap, or debt trap." Note the sign for GOVERNMENT debt in this paper: in the long run it lowers
   the natural rate, the opposite of the next source.
   Rachel and Summers (S3): "neutral real interest rates have declined by at least 300 basis points over the
   last generation."; public debt and social insurance "have all ceteris paribus operated to raise neutral
   real rates."; the private-sector neutral rate "may have declined by as much as 700 basis points since the
   1970s." Reading: published work disagrees on the sign of public debt for r-star (up through bond supply and
   demand support; down through the debt service paid from spenders to savers). That disagreement is itself the
   both-signs test for card H-fiscal_inflation-03.

### Inflationary channels

3. Deficit-financed transfers. Level 2 to 3 for 2020 to 2021; one episode.
   San Francisco Fed (S4): fiscal support "may have contributed to this divergence by raising inflation about
   3 percentage points by the end of 2021."; "U.S. households experienced significantly higher increases in
   their disposable income relative to their OECD peers". IMF (S6): a spending increase "led to an increase in
   inflation of 0.8 percentage point in the 1950–85 period" (WebFetch's paraphrase: per percentage point of GDP,
   smaller after 1985). The IMF also supports the reverse direction that matters today: "Deficit reduction
   combined with transfers to the poorest yields a smaller drop in total private consumption".

4. Fiscal dominance. Level 2.
   Bianchi, Faccini and Melosi (S5): "the central bank accommodates unfunded fiscal shocks"; "unfunded fiscal
   shocks sustain the recovery, but also cause a persistent increase in inflation"; the model predicts "the
   inflationary effects of the ARPA fiscal stimulus out of sample". BIS 2026 (S7): "fiscal expansions are found
   to be significantly more inflationary" (per the paraphrase, when debt is allowed to rise with no clear
   expectation of stabilisation); non-bank holders' "share of total sovereign debt holdings rose from 44% in
   2021 to 53% in 2025"; quantitative tightening "increased the amount of sovereign debt that had to be absorbed
   by private investors." No US-specific term-premium number was obtained.

5. Tariffs. Level 3 for goods prices; a level effect, not a trend.
   Federal Reserve Board staff (S8): "tariffs implemented through November of 2025 have raised core goods PCE
   prices by 3.1 percent through February 2026"; "the data so far suggest that pass-through of these tariffs is
   effectively complete"; "with only half of total estimated pass-through occurring three months after a tariff
   change"; "core goods inflation would be expected to return soon to pre-pandemic levels". CBO (S9): inflation
   higher "by roughly 0.4 percentage points over 2025 and 2026 relative to the agency’s January 2025 economic
   forecast."; "After 2026, the tariffs will not have additional significant effects on prices."; the tariffs
   work by "reducing the purchasing power of households and businesses." and lower deficits ("$3.0 trillion
   lower" over 2025 to 2035 before economic effects). Reading: tariffs are a price-level shock plus a fiscal
   TIGHTENING. Both official sources expect the inflation effect to end. I did not obtain an official source on
   the incidence of tariffs by income group (the CBO letter S10 excludes tariffs); regressivity is recollection.

6. Top-decile wealth effects. Level 2 for the mechanism; level 1 claim about concentration NOT supported.
   Chodorow-Reich, Nenov and Simsek (S11): "a marginal propensity to consume out of a dollar of stock wealth of
   3.2 cents per year.", which "increases local employment and payroll in nontradable industries and in total".
   Minneapolis Fed review (S12): the widely quoted estimate that the top 10 percent "account for more than
   45 percent of spending" comes from a source that "is not a direct measure of consumption expenditures by
   households."; "the latest CE results offer little support for the conventional wisdom of a consistent,
   K-shaped pattern in recent years."; "For now, the available data do not align to tell a clear, K-shaped
   story." Reading: the wealth effect exists, but there is no reliable, timely public FLOW of spending by income
   group. The only real-time predictor would be equity returns, which are a valuation (the spec says to partial
   them out) and are public and priced. I wrote no card for this channel. Reason recorded here so it is not
   re-proposed without a new data source.

## (b) Which channel fits the regime in research/regime/FACTS.yaml, and what would flip the sign

Facts used (all from FACTS.yaml, none re-verified by me): target range raised to 4 to 4-1/4 percent on
2026-12-09; SEP median 4.6 for end-2027; CPI 3.7 headline and 2.9 core (November 2026); PCE 3.8 headline and
3.3 core (October 2026); breakevens 2.07 (5-year) and 2.08 (10-year); FY2026 deficit about 1.99 trillion;
10-year term premium about 0.9.

Assessment (judgement, level 2 at most):
1. "Deficit-financed transfers to low-income households" does NOT describe the current deficit. CBO's analysis
   of Public Law 119-21 (S10) has resources of the lowest decile falling ("will decrease by about $1,200 per
   year (in 2025 dollars), on average", "mainly attributable to reductions in in-kind transfers, such as
   Medicaid and SNAP") and the highest decile gaining ("by about $13,600 annually"). The deficit is large, but
   its incidence is tilted to low-MPC households. On the demand side that is the disinflationary configuration
   of S1 and S2, not the 2021 one. Whether the cash flows have actually fallen is checkable in the Daily
   Treasury Statement (section d); I did not compute it.
2. Headline inflation is above core on both measures (CPI 3.7 against 2.9). That is a necessities-type price
   squeeze: it lowers real income at the bottom and raises the inflation the Fed is reacting to. I could not
   attribute the gap to energy, food or tariffs from the facts file.
3. Tariffs fit as a price-level shock whose pass-through official staff called "effectively complete" in early
   2026 (S8). If that is right, the tariff contribution to 12-month core goods inflation should be fading now.
4. Fiscal dominance is not what the market prices: breakevens near 2.1 percent sit far below realized inflation
   while the Fed is hiking, which reads as a credible central bank, and the term premium estimate is positive
   but not extreme. The BIS supply argument (S7) is a risk, not the current price.
5. So the regime looks like: supply and price-level inflation, a regressive fiscal mix, and a Fed that is
   inflation-constrained. In that regime the Stevenson sign (bottom-end stress, then rates below the priced
   path) is suppressed by the reaction function, which is what H-rates_front_end-04 already states.

A finding that matters for the regime rule: the two core measures disagree about the regime today.
H-rates_front_end-04 uses 12-month core PCE above 2.5 percent (3.3 today, so "constrained"). BEA data are
excluded from the build. A CPI-based stand-in with any threshold at or above 2.9 would classify today as "not
constrained" (core CPI 2.9). The sign predicted for today therefore depends on a data-licensing decision. See
ANSWERS.md and ASKS_OUT.md.

What would flip the sign:
- To the disinflationary (Stevenson) sign: core inflation back to within half a point of target with headline
  at or below core; tariff level effect out of the 12-month rate; means-tested cash flows falling in real terms
  with no offsetting transfer; a real-time labour-market break (unemployment up at least half a point from its
  12-month low).
- To the inflationary-fiscal sign: a new deficit-financed cash transfer to households (it would appear within a
  day in the Daily Treasury Statement lines for individual refunds or a new line), with unemployment not rising.
  I did not check whether any such programme was enacted in 2026.
- To fiscal dominance: breakevens rising together with real yields while the Fed stops hiking with inflation
  above target; debt absorbed by price-sensitive holders (S7). This is a regime, not something the data so far
  can estimate.

## (c) Cards written (four; details in hypotheses/H-fiscal_inflation-0N.yaml)

- 01: real growth of the means-tested transfer cash flow (Daily Treasury Statement) and front-end excess
  returns; sign by a real-time slack rule. Inflationary-demand channel, and its mirror image today (transfer
  cuts). Level 3. 17 non-overlapping years; dominated by 2020 to 2021.
- 02: necessities price squeeze weighted by income-quintile spending shares (BLS) and front-end excess returns;
  the disinflationary channel with the flip in an inflation-constrained regime. Level 3. The only card with
  many cycles (history from the 1960s for the unweighted version).
- 03: composition of the deficit (transfer-driven or not) and breakeven and long-end returns. Term premium and
  r-star channels; tests the S1 against S3 disagreement. Level 3; close to untestable (17 annual points before
  regime filters).
- 04: customs-duty cash flow and core goods CPI, then the front end. Level 2; two episodes; written as a
  control and a dated forward prediction, not as an alpha candidate.

No card claims level 4: the market-implied path is not available free, so every rates target is a Treasury
proxy, and SEP errors measure the committee, not the market.

## (d) Can "fiscal transfers to low-income households" be measured as a dated FLOW from official sources?

Yes, with limits.
- Daily Treasury Statement, table "Deposits and Withdrawals of Operating Cash" (S14, S15). Daily cash
  withdrawals by programme, in millions of dollars, with month-to-date and fiscal-year-to-date sums. Lines read
  for 2026-12-09 include "USDA - Supp Nutrition Assist Prog (SNAP)", "USDA - Supp Nutrition Assist Prog (WIC)",
  "HHS - Temp Assistance for Needy Families", "SSA - Supplemental Security Income", "DOL - Unemployment
  Benefits", "HHS - Grants to States for Medicaid", "Taxes - Individual Tax Refunds (EFT)". Dataset range per
  the page: 2005-10-03 to 2026-12-09, released daily, the page updated the day after the last record date.
- Monthly Treasury Statement (S16, S17). Monthly outlays by agency and programme (Table 5 in the API starts
  2015-03-31; the summary tables start 1980-10-31 per the dataset page). Each monthly issue also exists as a
  PDF, which is a true vintage. Release about the eighth business day of the next month (the page showed
  "New Data Expected 01/13/2027" for December data).
- Limits. (1) The split unit is programme eligibility, not household income: means-tested programmes reach
  low-income households, but the data say nothing about who received what. (2) Medicaid grants go to States
  and are in-kind. (3) Individual tax refunds go to all filers; only their February to March bulge is tilted to
  refundable credits (recollection). (4) Category names and table structure changed (the dataset page lists
  changes in October 2021, April 2022 and February 2023), so a mapping of line items over time is needed, and
  where the 2020 to 2021 stimulus payments were booked must be read from the statements of those days, not
  assumed. (5) The unemployment line is cyclical by construction and must be treated as a control. (6) These
  are cash dates: benefits loaded on cards are counted when drawn, and month-end calendar effects move
  payments across months, so three-month sums are safer than single months.
- Vintages. A daily statement is published once and describes that day; the API may carry later corrections,
  which I did not verify. Recommended mode: reconstructed (record date plus one business day), upgraded to
  native if the archived daily PDFs are ingested.
- Access. Wave 0 recorded that treasury.gov was blocked for code in this container. The API host
  api.fiscaldata.treasury.gov answered WebFetch today; whether code can reach it is a question for
  data_licensing.
