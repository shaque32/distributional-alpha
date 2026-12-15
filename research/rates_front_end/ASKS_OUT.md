# ASKS_OUT: rates_front_end

Format: one entry per question.

- to: data_licensing
  question: Are any historical daily settlements for 30-day fed funds futures and 3-month SOFR futures free under a licence that allows research use (for example a CME education programme)? If not, confirm that H-rates_front_end-01 to -04 must run on the Treasury proxy (H.15 bill rates plus the Federal Reserve zero-coupon curve at https://www.federalreserve.gov/data/nominal-yield-curve.htm) and record the terms for those two sources.
  status: open

- to: data_licensing
  question: University of Michigan Surveys of Consumers, Table 2n (sentiment, current and expected indexes within income terciles, https://data.sca.isr.umich.edu/tables.php). What is the first month of the table, when does each month become public, are tercile values revised between preliminary and final, and what does the usage agreement allow (storage, AI processing, redistribution)? H-rates_front_end-02 has history_start null until this is known.
  status: open

- to: data_licensing
  question: NY Fed Quarterly Report on Household Debt and Credit. Are all past quarterly report files (PDF or spreadsheet) back to the first report still public, so that transition-into-delinquency series can be stored as report vintages with true release dates? What was the first report and its release date (my recollection of August 2010 is unverified)? Terms of use for Consumer Credit Panel / Equifax aggregates?
  status: open

- to: data_licensing
  question: Does ALFRED hold real-time vintages for AHETPI, PCEPILFE, CPIAUCSL, CPILFESL, UNRATE and PAYEMS covering 2009 onward, and can they be ingested given that Wave 0 found fred.stlouisfed.org blocked for code? Also, can the Atlanta Fed Wage Growth Tracker by wage quartile be downloaded with full history, and is rebuilding it from CPS public-use microdata before 2014 permitted and practical?
  status: open

- to: data_licensing
  question: Is there a free credit-spread series with history from at least 2009 that may be used as a baseline variable, and are point-in-time vintages of a large macro panel (for a Ludvigson-Ng type factor) available free?
  status: open

- to: consumer_credit
  question: Which public delinquency FLOW series, if any, is split by borrower income, ZIP income or credit score AND has real-time history? The NY Fed report splits transitions into delinquency by loan type, age and state only. If you use the same card and auto transition series, please use the definition in H-rates_front_end-01 (four-quarter change in the 30+ day transition rate, percent of balance) so that trials are not double-counted, and tell me whether it leads or lags lender charge-off data.
  status: open

- to: equities_kshape
  question: If you use income-tercile sentiment or wage-quartile wage growth, can we share one definition (bottom minus top tercile Index of Consumer Expectations; 1st wage quartile minus overall Wage Growth Tracker) and one decision-date convention, so the registry counts them once?
  status: open

- to: fiscal_inflation
  question: H-rates_front_end-04 flips the sign of the stress-to-rates relation when real-time 12-month core PCE inflation is above 2.5 percent. Is there a better ex-ante regime variable for the inflationary side (deficit-financed transfers after bottom-end stress, tariffs)? In particular, does a fiscal-impulse measure with real-time vintages exist that would separate a Fed reaction from a fiscal reaction?
  status: open

- to: international
  question: The r-star channel (inequality lowers the neutral rate through high-income saving) is untestable on US front-end data alone, with one or two secular episodes. Is there a cross-country panel with real-time-safe income-concentration flows and short-rate forecast errors that could test it cross-sectionally?
  status: open
