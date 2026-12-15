# SOURCES: equities_kshape (Wave 1)

All fetches were made with WebFetch on 2026-12-15 (UTC date). The tool does not report a clock time for the
call. Where the tool said it served a stored copy, its `retrieved_at` is given. WebFetch passes pages through a
summarizing model and limits quotes to about 125 characters, so every quote below must be re-checked by code
against raw page text before use. Quotes are copied exactly as the tool returned them.

WebFetch calls used: 25 of 25. That is 19 cited pages, 2 repeat reads (items 2 and 15), and 4 calls that
produced nothing usable (listed at the end).

## Data sources

1. url: https://data.sca.isr.umich.edu/tables.php
   fetched_at: 2026-12-15 (stored copy, retrieved_at 2026-10-24 13:53 UTC)
   quotes:
   - "The Index of Consumer Sentiment, Current, and Expected Within Income Terciles"

2. url: https://data.sca.isr.umich.edu/faq.php
   fetched_at: 2026-12-15 (read twice, two prompts; second read returned the sentences below)
   quotes:
   - "The data on this site is updated after a public embargo that ends four weeks after the month's final release date."
   - "Each month, consumers in the sample are divided into three equal-sized groups based on their reported incomes."
   - "As of 2025, the final reading each month typically reflects approximately 1,000 interviews."
   paraphrase only (no verbatim text returned): preliminary reading targets about 420 cases; stock-holding
   terciles are also published; reprint is governed by a usage agreement at data.sca.isr.umich.edu/agreement.php.

3. url: https://www.bea.gov/data/special-topics/distribution-of-personal-income
   fetched_at: 2026-12-15 (stored copy, retrieved_at 2026-12-15 04:21 UTC)
   quotes:
   - "Prototype statistics showing how personal income and disposable personal income are distributed"
   - "The distribution of personal income release revises all previous years and provides provisional data for 2024."
   - "BEA has developed an experimental nowcast for 2025"

4. url: https://www.newyorkfed.org/microeconomics/sce/sce-faq
   fetched_at: 2026-12-15
   quotes:
   - "The survey officially launched in June 2013."
   - "The SCE is a nationally representative, internet-based survey of a rotating panel of approximately 1,200 household heads."
   - "The SCE Household Spending survey is fielded every four months."
   - "For the SCE core survey and SCE Credit Access module, microdata are posted with a nine-month lag."
   not confirmed by this page: the household-income categories of the published breakdowns.

5. url: https://www.bls.gov/cex/tables-getting-started-guide.htm
   fetched_at: 2026-12-15
   quotes:
   - "BLS publishes calendar year tables once a year in the fall."
   - "Consumer units (CUs) are groups of individuals who live together and share major expenses."

6. url: https://www.bls.gov/cex/tables/calendar-year/aggregate-group-share.htm
   fetched_at: 2026-12-15 (stored copy, retrieved_at 2026-12-09 06:49 UTC; first 100,000 of 107,688 characters read)
   quotes:
   - "Below are tables and discontinued tables listed back to 1989."
   - "Quintiles of income before taxes"
   - "Deciles of income before taxes"

7. url: https://www.bls.gov/news.release/pdf/cesan.pdf
   fetched_at: 2026-12-15
   quotes:
   - "For release 10:00 a.m. (ET) Thursday, October 29, 2026"
   - "Every year, BLS constructs income quintiles by sorting consumer units in the sample"
   - "Average annual expenditures for all consumer units in 2025 were $81,905, a 4.3-percent increase from 2024"

8. url: https://www.atlantafed.org/chcs/wage-growth-tracker
   fetched_at: 2026-12-15
   quotes:
   - "The Atlanta Fed's Wage Growth Tracker is a measure of the nominal wage growth of individuals."
   - "It is constructed using microdata from the Current Population Survey (CPS)."
   - "The final step is to smooth the data using a three-month moving average."
   - "The Wage Growth Tracker is updated once the Atlanta Fed's CPS dataset is constructed."
   paraphrase only: usually updated by the second Friday of the month; 1st quartile is the bottom 25 percent of
   average wages.

9. url: https://www.federalreserve.gov/econres/notes/feds-notes/a-better-way-of-understanding-the-u-s-consumer-decomposing-retail-spending-by-household-income-20241011.html
   fetched_at: 2026-12-15
   authors: Sinem Hacioglu Hoke, Leo Feler, Jack Chylak (FEDS Notes, 2024-10-11)
   quotes:
   - "we use data from a panel of 150,000 representative US households from Numerator, a consumer data company."
   - "middle- and high-income households have been fueling the strong demand for retail goods in the economy"
   - "As of August 2024, real average spending by low-income households is up 7.9% relative to January 2018,"
   - "real average spending by high-income households is up 16.7%."
   - "The Numerator series is available for academic research from 2018 onwards."
   - "Our analysis and inflation adjustment likely undercounts the extent to which low-income households experienced inflation."

10. url: https://www.federalreserve.gov/econres/notes/feds-notes/tracking-consumer-sentiment-versus-how-consumers-are-doing-based-on-verified-retail-purchases-20250424.html
    fetched_at: 2026-12-15 (stored copy, retrieved_at 2026-12-14 06:22 UTC)
    authors: Sinem Hacioglu Hoke, Leo Feler, Samantha Mitchell, Jack Chylak (FEDS Notes, 2025-04-24)
    quotes:
    - "what consumers have been saying differs from what they have been doing during the post-pandemic period"
    - "the link between overall consumer sentiment and sentiment regarding income seems to have broken in mid-2022"
    - "consumer sentiment surveys on their own have become weaker indicators of future consumer behavior"
    - "consumers say they feel worse, but through the end of 2024, they are buying more"

11. url: https://www.sec.gov/dera/data/financial-statement-data-sets
    fetched_at: 2026-12-15 (stored copy, retrieved_at 2026-12-11 06:37 UTC)
    quotes:
    - "This data is extracted from corporate financial reports filed with the Commission"
    - "Data sets will be updated quarterly."
    - "we cannot guarantee the accuracy of the data sets"

12. url: https://www.sec.gov/Archives/edgar/data/29534/000155837025003413/dg-20250131x10k.htm
    fetched_at: 2026-12-15 (stored copy, retrieved_at 2026-06-05 11:50 UTC; first 100,000 of 120,000 characters read)
    document: Dollar General Corporation Form 10-K for the fiscal year ended 2025-01-31
    quotes:
    - "the low and fixed income households often underserved by other retailers (including grocers)"
    - "Many of our customers have fixed or low incomes and limited discretionary spending dollars."
    - "Consumables is our largest merchandise category"
    - "tax law changes that negatively affect credits and refunds"

13. url: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
    fetched_at: 2026-12-15 (stored copy, retrieved_at 2026-12-15 04:45 UTC; first 100,000 of 120,000 characters read)
    quotes:
    - "We do not allow redistribution of the data in any form, including in software that is distributed."
    - "Fama/French 5 Factors (2x3) [Daily]"
    - "Momentum Factor (Mom) [Daily]"
    - "49 Industry Portfolios [Daily]"

14. url: https://www.cbpp.org/blog/end-of-snaps-temporary-emergency-allotments-resulted-in-substantial-benefit-cut
    fetched_at: 2026-12-15
    author: Lauren Hall, Center on Budget and Policy Priorities, 2023-09-21 (secondary source, not a statistical agency)
    quotes:
    - "ended after February 2023 benefits were issued in 32 states"
    - "an average decrease of $86 per person or $163 per household"
    - "the other 18 states had discontinued them earlier"

## Research papers

15. url: https://finance.business.uconn.edu/wp-content/uploads/sites/723/2023/03/SSRN-id4386368.pdf
    fetched_at: 2026-12-15 (read twice; first 100,000 of 120,820 characters read)
    paper: Husna Memon and Amir Rubin, "Sentiment Inequality, Relative Performance of Firms, and the Stock Market",
    dated 2023-03-12 (working paper; publication status not checked)
    quotes:
    - "is indicative of the future performance of high-end product firms compared with low-end product firms."
    - "yields annual alphas in the range of 7%-16%, depending on whether the strategy is run"
    - "the change in sentiment inequality is a leading indicator of systematic changes"
    - "We partition all stocks each year (starting in the year 2000) into four portfolios according to the magnitude of their beta."
    - "We use Compustat and CRSP data from January 2001 to December 2021."
    - "sentiment data by income demographic is available starting in 1980"
    - "ICS cut-offs to three equal income groups (top, medium, and bottom) are based on respondent data"
    note: the tool returned the definition phrase as "sentiment inequality, defined as the consumer sentiment
    difference between highand low-income groups" (a PDF hyphenation artefact), so that phrase is not used as a quote.

16. url: https://ideas.repec.org/a/inm/ormnsc/v67y2021i11p7167-7183.html
    fetched_at: 2026-12-15 (stored copy, retrieved_at 2026-10-02 02:55 UTC)
    paper: Sumit Agarwal, Wenlan Qian, Xin Zou, "Disaggregated Sales and Stock Returns", Management Science 67(11), 2021
    quotes:
    - "disaggregated sales provide accurate and persistent signals of customer demand relevant to a firm's stock pricing."
    paraphrase only: bank credit-card spending during a fiscal quarter predicts 60-day post-earnings abnormal returns
    after controlling for earnings and sales surprises; prices respond more slowly than to earnings news.

17. url: https://www.nber.org/papers/w22366
    fetched_at: 2026-12-15 (stored copy)
    paper: Kenneth Froot, Namho Kang, Gideon Ozik, Ronnie Sadka, NBER Working Paper 22366 (2016)
    quotes:
    - "our post-quarter measure is related negatively to announcement returns, and positively to post-announcement returns."

18. url: https://www.nber.org/papers/w11211
    fetched_at: 2026-12-15 (stored copy)
    paper: Stefano DellaVigna and Joshua M. Pollet, "Attention, Demographics, and the Stock Market", NBER WP 11211 (2005)
    quotes:
    - "Do investors pay enough attention to long-term fundamentals?"
    note: only the opening question was returned verbatim. The description of its method in NOTES.md is from the
    author agent's memory and is labelled unverified.

19. url: https://econpapers.repec.org/RePEc:nbr:nberwo:8417
    fetched_at: 2026-12-15 (stored copy, retrieved_at 2026-11-06 03:10 UTC)
    paper: Yacine Ait-Sahalia, Jonathan Parker, Motohiro Yogo, "Luxury Goods and the Equity Premium", NBER WP 8417 (2001)
    quotes:
    - "This paper evaluates the return on equity using novel data on the consumption of luxury goods."
    - "For the very rich, the equity premium is much less of a puzzle."

## Fetches that produced nothing usable

- https://www.federalreserve.gov/econres/notes/feds-notes/tracking-consumer-sentiment-versus-how-consumers-are-doing-based-on-verified-retail-purchases-accessible-20250424.htm
  (accessible data tables only; no narrative text). Not cited.
- https://www.nber.org/papers/w9539 (author-agent error: a paper number recalled from memory; it is an unrelated
  paper). Not cited.
- https://nber.org/papers/w8417 (citation details only, no abstract). Not cited; the econpapers page above is used.
- https://www.usda.gov/node/52572 (client error, nothing retrieved). Not cited. This call is included in the 25.
