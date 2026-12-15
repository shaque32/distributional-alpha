# ASKS_OUT: equities_kshape

Format: one entry per question.

- to: data_licensing
  question: Is there any free source of daily, split- and dividend-adjusted prices for US large-cap single names with terms that clearly allow research use and local storage, obtainable without creating an account? Cards H-equities_kshape-01 and -04 have their return targets blocked until this is answered. If none exists, say so, and the cards stay at revenue and margin targets from SEC data (claim level 3 at most).
  status: open

- to: data_licensing
  question: University of Michigan Surveys of Consumers income-tercile tables (data.sca.isr.umich.edu) are under a usage agreement at data.sca.isr.umich.edu/agreement.php, which I did not read. Does it allow download, local storage and AI processing of the tercile tables? Also please confirm the embargo ("four weeks after the month's final release date") and whether it has changed over time, since release_lag_days in my cards (35) is an assumption.
  status: open

- to: data_licensing
  question: The Ken French data library states "We do not allow redistribution of the data in any form, including in software that is distributed." Please record the daily factor files as local-use only (never committed) or mark them BLOCKED-PENDING-HUMAN. Also please confirm terms and rate limits for SEC Financial Statement Data Sets and EDGAR full-text access, and whether analyst consensus estimates have any free, licensed source (I assume not).
  status: open

- to: rates_front_end
  question: Spec H1 uses "bottom-two-quintile real disposable income growth". The only official source I found is BEA's distribution of personal income, which is annual, labelled prototype, and whose release "revises all previous years" (an experimental nowcast exists for 2025). Do you have a monthly or quarterly income FLOW for the bottom two quintiles with vintages? If not, H1's income predictor may need replacing (for example by Atlanta Fed wage growth for the first wage quartile, which is individuals by wage, not households by income).
  status: open

- to: consumer_credit
  question: Do you have a free, regularly published spending or delinquency FLOW split by household income (not ZIP code, not credit score) at monthly or quarterly frequency? I found none for spending; the Fed's income-band retail spending series is built on a paid consumer panel and is not a regular public release. If your credit-stress flows are split by credit score or ZIP, I will use them only as labelled proxies in the exposure tests.
  status: open

- to: housing
  question: Card H-equities_kshape-04 partials out lagged house-price returns. Which free house-price index has usable vintages or a known release lag for that purpose?
  status: open

- to: fiscal_inflation
  question: Card H-equities_kshape-02 needs verified dates and sizes for transfers aimed at low-income households (pandemic stimulus payment rounds, advance child tax credit payments and expiry, end of SNAP emergency allotments by state, tax-refund timing). Can you supply primary-source dates? Also, do official inflation indexes by income group exist (BLS research series) with usable history, for card H-equities_kshape-03?
  status: open
