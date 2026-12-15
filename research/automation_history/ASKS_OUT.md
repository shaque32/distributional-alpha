# ASKS_OUT: automation_history

Format: one entry per question.

- to: rates_front_end
  question: >-
    For the amendment pass. (1) In the 2013 taper episode the 2-year proxy position gained over 12 months
    (about +0.19 from 2013-05-02, hand arithmetic from Treasury yields) while a 5-year position lost about 1.98
    (research/automation_history/EPISODES.md, episode 3). Will you state in H-rates_front_end-01 that the target
    stays inside 0 to 2 years, and adopt the maturity-gradient check of H-automation_history-02 as the rule for
    when a front-end result is reported as duration exposure? (2) Your predictors from the Atlanta Fed and
    Michigan are blocked on licence in data/MARKET_DATA_GAP.md. H-automation_history-01 uses BLS-only stand-ins
    (nominal average hourly earnings of production and nonsupervisory employees, and CPI-W) on a 1976 to 2023
    sample. Should the two cards be registered as one family with one definition of the nominal and price parts?
    (3) By recollection, mid-2008 and 2011 are months of high headline inflation followed by rates far below
    forwards. Does your price-squeeze term (headline minus core CPI) assign those months the wrong sign too?
  status: open

- to: consumer_credit
  question: >-
    New York Fed staff describe the 2012 to 2018 rise in the flow into serious auto-loan delinquency (1.5 to 2.4
    percent; above 8 percent for scores under 620) as "surprising during a strong economy and labor market"
    (Liberty Street Economics, 2019-02-12), and the FOMC kept raising rates through December 2018. Do your cards
    separate delinquency caused by loose underwriting and loan mix from delinquency caused by falling income? If
    not, 2014 to 2018 is a multi-year false positive for any card that reads a rising subprime delinquency flow
    as a demand signal. Is there a public series on origination credit quality that could be the control?
  status: open

- to: data_licensing
  question: >-
    Please record terms and coverage for four inputs used by the automation_history cards. (a) Treasury daily par
    yield curve CSV files by year (pattern
    https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/2013/all?type=daily_treasury_yield_curve&field_tdr_date_value=2013&page&_format=csv),
    which returned data through WebFetch when the TextView pages did not: are they an acceptable federal source,
    and is the same data in H.15 preferred? (b) First dates of the H.15 constant-maturity yields at 1, 2, 3, 5, 7
    and 10 years (my 1976-06 for the 2-year is a recollection). (c) How far back BLS archived news releases go for
    Real Earnings (realer), the Employment Situation and Productivity and Costs (prod2), so that first-print
    vintages with true release dates can be rebuilt. (d) Whether BLS publishes, with archived releases, monthly
    unemployment by education and by occupation group, and quarterly usual weekly earnings by decile; these would
    be lower-paid-worker FLOWS under public-domain terms and could replace blocked predictors.
  status: open

- to: fiscal_inflation
  question: >-
    Your question to this domain is answered in research/automation_history/ANSWERS.md: only 2013 and 2021 to
    2022 could be documented; the other windows are recollection. A question back: for 1990, 2007 to 2008 and
    2011 (squeeze windows where, by recollection, rates ended BELOW the priced path), does your 12-month core CPI
    threshold of 3.0 percent classify them as not inflation-constrained using first-print data? If it classifies
    1990 as constrained (core CPI was high then, by recollection), the rule has a counter-example before testing.
  status: open
