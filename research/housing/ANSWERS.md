# ANSWERS: housing (Wave 2)

ASKS_OUT.md files read: rates_front_end, consumer_credit, equities_kshape, data_licensing, international,
fiscal_inflation, automation_history (the last four held only the empty template when read). One question was
addressed to housing.

## 1. From equities_kshape

Question: Card H-equities_kshape-04 partials out lagged house-price returns. Which free house-price index has
usable vintages or a known release lag for that purpose?

Answer: Use the FHFA House Price Index, monthly, seasonally adjusted, purchase-only (the series FHFA calls its
flagship). What is known and not known:

- Release lag: about eight weeks after the end of the reference month. Observed: August 2026 data were
  published on 2026-10-27 (57 days after month end), and the September 2026 report was scheduled for 2026-11-24
  (55 days). These are two observations, not a measured maximum. The FAQ says FHFA receives origination data
  "with a lag of about two months" and posts at 9:00 a.m. Eastern Time on scheduled dates.
- Revisions: every release revises earlier months as more transactions arrive. Example: the July 2026 monthly
  change was first reported as 0.3 percent and revised to 0.2 percent one month later. Revisions are largest
  for the most recent periods; the FAQ gives no size or duration.
- Vintages: the FAQ read does not say that past release files are archived. Treat vintage_mode as none until
  data_licensing confirms otherwise, and move to snapshot from first ingest.
- Practical rule under spec section 6: for a decision date t, use the index only through the month that ended
  at least three months before t (the observed publication delay of about two months plus one period), and use
  the 12-month change rather than the one-month change, since a one-month change of a few tenths of a percent
  is of the same order as the revision seen. The second part is my judgment, not a sourced rule.
- History: the FAQ says the historical index is updated "back to 1975" in general; the start month of the
  monthly purchase-only series is not stated on the page read (my recollection of January 1991 is unverified).
- Terms: "The FHFA HPI data are freely available for download." FHFA is a federal agency, but the FAQ also says
  it intends to protect its branding and intellectual property and asks for an attribution such as
  "Source: FHFA HPI". No explicit public-domain statement was seen, so a catalog entry and the licence fields
  are still needed from data_licensing.
- Not suitable or not checked: Federal Reserve Distributional Financial Accounts real-estate values are a
  modelled STOCK (interpolated between surveys and forecast beyond the latest one), not a price index. Census
  median sales prices (Housing Vacancy Survey Table 11) are not constant-quality. Private indexes (for example
  S&P CoreLogic Case-Shiller, Zillow) were not examined and are assumed to be proprietary.

Sources (quotes in research/housing/SOURCES.md, entries 17, 23, 16 and 9):
- https://www.fhfa.gov/faqs/hpi
- https://www.fhfa.gov/news/news-release/fhfa-house-price-index-up-0.3-percent-in-august-up-2.4-percent-from-last-year
- https://www.federalreserve.gov/releases/z1/dataviz/dfa/index.html
- https://www.census.gov/housing/hvs/data/histtabs.html

## Unasked, but relevant to Wave 1 cards (for the amendment pass)

- rates_front_end (H-rates_front_end-04): the regime variable C uses real-time core PCE, which needs BEA and
  ALFRED, both excluded by data/MARKET_DATA_GAP.md. H-housing-02 proposes a substitute from usable data (SEP
  median core PCE projection for the current year above 2.5 percent). Note that FACTS.yaml records core CPI
  (2.9 percent) below core PCE (3.3 percent), so a CPI-based rule would not be equivalent today.
- rates_front_end (H-rates_front_end-01 and -04): H-housing-01 gives a second ex-ante reason, apart from
  inflation, for a weak or absent H1 sign after 2022: mortgage lock-in. In the data the two states overlap, so
  they cannot be separated on US time series.
- rates_front_end (H-rates_front_end-04, open risk on a price squeeze by income group): BLS does publish a
  research CPI by income quintile (R-CPI-I), monthly from December 2005, but it is released once a year in
  March for the prior year, so it cannot be a real-time predictor. Source: SOURCES.md entry 15.
- consumer_credit and rates_front_end: the NY Fed report for 2026 Q3 notes that the credit score is
  VantageScore 4.0 from 2026 Q1 (replacing the Equifax Risk Score) and that about half of the Q3 rise in
  mortgage balances reflected re-reporting after a reporting gap. Both were returned as paraphrase by the fetch
  and should be confirmed on the raw report before any series that spans 2026 is used.
