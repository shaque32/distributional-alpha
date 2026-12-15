# NOTES: equities_kshape, Wave 1 (refining spec H3)

Author: equities_kshape domain researcher (claude-fable-5-2). Date: 2026-12-15.
Every quote and URL is in SOURCES.md. Items marked UNVERIFIED come from the author agent's memory and were not
fetched this wave; they must not be treated as facts.

Bottom line: H3 as written is testable only up to claim level 3 with free data. The level 4 test needs analyst
consensus (paid) and a single-name daily price source with clear terms (not yet found). The closest published
result (Memon and Rubin) does not validate income exposure at all: it uses market beta as the exposure proxy,
so its alphas may be market timing. The lab's contribution would be a validated exposure measure and a
beta-neutral, baseline-controlled test. A null result is the most likely outcome.

## (a) Free FLOW series by income group: true split unit and lag

| Series | Type | Split unit (true) | Frequency | Public lag | History | Verdict |
|---|---|---|---|---|---|---|
| UMich sentiment within income terciles | FLOW (sentiment) | self-reported household income tercile, re-cut every month | monthly | tercile tables appear after an embargo of four weeks past the final release | 1980 on, per Memon and Rubin footnote (secondary) | Best free candidate. About 1,000 interviews a month, so roughly a third of that per tercile: noisy. |
| NY Fed SCE (core) | FLOW (expectations) | household income category of the household head | monthly | not confirmed | June 2013 on | Usable but short. Income categories UNVERIFIED this wave. Microdata lag nine months. |
| NY Fed SCE Household Spending | FLOW (spending growth) | as above | every four months | not confirmed | UNVERIFIED | Too sparse for quarterly earnings work. |
| Atlanta Fed Wage Growth Tracker by wage quartile | FLOW (nominal wage growth) | individual average-wage quartile, not household income | monthly, three-month moving average | about six weeks after the reference month (assumption from "second Friday") | start year not on the page | Usable. Covers only people employed in both months, so it misses job loss. |
| Fed and Numerator retail spending by income | FLOW (spending) | panel household income band ($0-$60K, $60K-$100K, $100K+) | monthly | not a regular public release | January 2018 to August 2024 in the note | Validation only. "The Numerator series is available for academic research from 2018 onwards." |
| BEA distribution of personal income | income flow, but annual and modelled | household quintile and decile | annual | more than a year; nowcast is experimental | 2000 to 2024 | Conditioning only. Each release "revises all previous years". |
| BLS Consumer Expenditure Survey shares by quintile | spending shares, annual | consumer unit, quintile of income before taxes | annual | about ten months (2025 data released 2026-10-29) | tables listed back to 1989 | Use for exposure weights, not as a signal. |
| Opportunity Insights tracker | FLOW (card spending) | ZIP-code income quartile | UNVERIFIED | UNVERIFIED | UNVERIFIED | Not fetched. If used, it is a ZIP split and must not be called household income. |
| Bank card reports by income, Conference Board by income | FLOW | varies | varies | proprietary | n/a | Excluded: proprietary or paid. |

Consequences:
1. There is no free, regularly published, household-income-split SPENDING flow at monthly or quarterly
   frequency. H3's "income-group spending flows" leg cannot be built from free data. Only sentiment
   (UMich, SCE) and wage-growth (Atlanta Fed, wage quartile of individuals) flows exist.
2. The UMich embargo matters for timing. Tercile data for the last month of a fiscal quarter become public about
   four weeks after that month's final release, which is close to or after many retailers' earnings dates. A
   nowcast can rely on months one and two of the quarter only. Release lag in the cards is set to 35 days as an
   assumption (final release near month end plus 28 days plus margin), to be replaced by the observed maximum.
3. BEA's distributional income is annual and prototype. Spec H1 names "bottom-two-quintile real disposable
   income growth" as a predictor; the only official source found is this annual, fully revised prototype. That
   is a problem for the rates and credit domains (see ASKS_OUT.md).
4. Vintage: none of these has native vintages for the income splits. Mode is reconstructed (calendar plus lag)
   for history and snapshot from first ingest.

## (b) Firm exposure to low-income versus high-income households

Proposed measure (three legs, two independent of each other, one outcome-based):

A. CEX category leg. Map each firm's revenue to CEX expenditure categories (10-K segment and product
   descriptions, SIC or NAICS). Exposure_low = revenue-weighted share of each category's aggregate spending
   that comes from the bottom two quintiles; exposure_high = the same for the top quintile. Source tables:
   aggregate expenditure shares by "Quintiles of income before taxes".
B. 10-K text leg. Dictionary score on Item 1 and Item 1A for low-income language (for example Dollar General:
   "Many of our customers have fixed or low incomes and limited discretionary spending dollars.") against
   affluent and luxury language. Free from EDGAR. Score each fiscal year from the filing available at the time.
C. Outcome leg (validation only, never an input). The transfer-shock test in card H-equities_kshape-02: the
   score is accepted only if it sorts firms' revenue response to dated low-income transfer shocks with the
   predicted sign.

Proposed acceptance rule, to be frozen before any target data is loaded: legs A and B must agree in rank across
the universe above a pre-set threshold, and leg C must have the predicted sign in a pre-set majority of events.

Construct-validity risks, in order of importance:
1. Price tier within category. CEX categories cannot separate a dollar store from a premium grocer: both sell
   "food at home". Leg A measures category mix, not customer income. Separating tiers needs scanner or panel
   data, which is paid. Leg B is the only free tier signal.
2. Unit mismatch. CEX is consumer units by income before taxes; UMich is self-reported household income
   terciles; the Fed note uses fixed dollar bands; the Atlanta Fed uses individual wage quartiles. A tercile is
   not a quintile. No result may be described as "household income group" without naming the unit.
3. Disclosure bias. Few firms state customer income. Language is boilerplate, strategic, and changes when
   management changes. Text scores will be noisy and may proxy for firm size or sector.
4. Mixed customer bases. Walmart, Target, Amazon and Costco serve all groups. Trade-down moves customers between
   firms, so exposure is not fixed over the cycle (card 03).
5. Exposure correlates with known factors. Memon and Rubin use market beta as their high-end proxy. Any
   exposure score is likely correlated with beta, size, quality and the staples-versus-discretionary split, so
   the long-short portfolio may be a known factor in disguise (card 04).
6. Small cross-section. A large-cap, liquid universe with clear exposure is perhaps 30 to 60 names
   (author's estimate, UNVERIFIED). Idiosyncratic events will dominate.
7. Look-ahead. Classifying firms with today's knowledge (for example which chains lost in 2022 to 2023) leaks.
   The score must be computed from filings dated before each decision date.

Method precedent (UNVERIFIED description, from memory): DellaVigna and Pollet map demographic cohort sizes
through CEX age profiles into industry demand forecasts and test industry returns. Only the paper's opening
question was retrieved verbatim, so this is context, not evidence.

## (c) Published research, and how much the market already knows

- Memon and Rubin (2023 working paper) is the direct precedent. Sentiment inequality "is indicative of the
  future performance of high-end product firms compared with low-end product firms." A strategy "yields annual
  alphas in the range of 7%-16%". But exposure is a beta sort: "We partition all stocks each year (starting in
  the year 2000) into four portfolios according to the magnitude of their beta." And the signal leads the
  market itself: "the change in sentiment inequality is a leading indicator of systematic changes". Claim level
  as published: 3 to 5 asserted by the authors, on Compustat and CRSP data to 2021. Not replicated here. Main
  doubts: beta is not a validated income-exposure measure; the alphas are large for a public monthly survey;
  working paper; it is unclear whether the tercile embargo was respected.
- Agarwal, Qian and Zou (2021): "disaggregated sales provide accurate and persistent signals of customer demand
  relevant to a firm's stock pricing." Froot, Kang, Ozik and Sadka (2016): "our post-quarter measure is related
  negatively to announcement returns, and positively to post-announcement returns." Both use proprietary
  firm-level transaction or device data. They show that real-time demand information predicted returns in their
  samples; they do not show that coarse public surveys do.
- Fed staff (2025): "consumer sentiment surveys on their own have become weaker indicators of future consumer
  behavior", and "the link between overall consumer sentiment and sentiment regarding income seems to have
  broken in mid-2022". This is direct evidence against the sentiment leg after 2022.
- Fed staff (2024): "middle- and high-income households have been fueling the strong demand for retail goods in
  the economy". Claim level 1 (structural trend), on paid panel data.

How much is already known (speculation unless stated):
- Analyst consensus and guidance. Consensus revenue and earnings estimates are paid (I/B/E/S and similar;
  UNVERIFIED cost). Without them the lab cannot say whether a signal adds to consensus. Free proxies:
  seasonal-random-walk revenue surprise from EDGAR XBRL, and announcement-window returns once a price source
  exists. Management commentary on the low-income consumer is public in 10-K, 10-Q and 8-K text.
- Firm-level card and receipt panels are widely sold to funds (speculation; no source fetched). A monthly
  public survey with about 330 respondents per tercile is unlikely to add to that. The prior should be that the
  headline is priced and only slow, mis-measured links (exposure, regime sign) could remain.

## (d) Free tradable target

- Target definition: factor-adjusted return of a low-exposure basket minus a high-exposure basket of large-cap
  US consumer names, beta-neutral, over the three months after the decision date. Factor model: Fama-French
  five factors plus momentum, daily.
- Factors: Ken French data library has "Fama/French 5 Factors (2x3) [Daily]" and "Momentum Factor (Mom)
  [Daily]". Terms: "We do not allow redistribution of the data in any form, including in software that is
  distributed." So factors can be used locally but never committed or redistributed. Needs human sign-off.
- Industry portfolios: "49 Industry Portfolios [Daily]" exist, but an industry cannot separate low-income from
  high-income exposure (retail contains both). Usable only as controls.
- Sector ETFs: staples-versus-discretionary or retail ETFs are not income-exposure portfolios (UNVERIFIED
  holdings; from memory the discretionary sector is dominated by a few mega-caps). A custom basket is needed.
- Single-name daily prices with clear free terms: NOT FOUND this wave. No price vendor terms were fetched.
  Asked of data_licensing. Until answered, the return target is blocked and the cards stop at level 3.
- Fundamentals: SEC Financial Statement Data Sets, 2009 on, "Data sets will be updated quarterly.", with the
  caveat "we cannot guarantee the accuracy of the data sets". Filing dates give point-in-time. Earnings dates
  can come from 8-K acceptance times (UNVERIFIED detail).

## (e) Regime dependence

- Transfer regime (2020 to 2021, UNVERIFIED dates for stimulus and child tax credit payments): low-income
  spending rose while sentiment fell. Expected sign of the sentiment leg: wrong or zero.
- Transfer withdrawal (2022 to 2023): SNAP emergency allotments "ended after February 2023 benefits were issued
  in 32 states", "an average decrease of $86 per person or $163 per household". Useful as dated shocks.
- Inflation shock (2021 to 2023, and the current regime per research/regime/FACTS.yaml, values not raw-verified):
  the real-income squeeze hits low-income households hardest, but trade-down brings middle-income shoppers to
  value retailers. Revenue can rise while margin falls. Sign of a revenue-only test is ambiguous (card 03).
- Demand-deficient, low-inflation regime (2009 to 2015): the plain sign should hold best here, but XBRL
  fundamentals start in 2009 and most of that window has no validated exposure history.
- Equity wealth effect: high-income spending follows asset prices (STOCK valuation changes). The lab rule says
  to partial out lagged equity and house-price returns; card 04 makes that the test.
- Development data end 2023-12-31 (holdout sealed from 2024). That leaves about three distinct consumer cycles.

## Housekeeping and deviations

- One Bash call was made at the very start to read the brief and state files, before the rule "do not use Bash"
  had been read. It was read-only (cat and ls). No shell was used after that.
- One WebFetch was wasted on a paper number recalled from memory (see SOURCES.md).
