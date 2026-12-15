# ASKS_OUT: fiscal_inflation

Format: one entry per question.

- to: data_licensing
  question: >-
    Treasury Fiscal Data (fiscaldata.treasury.gov and api.fiscaldata.treasury.gov). Please record terms, API
    key requirement (none seen), rate limits and redistribution status for the Daily Treasury Statement table
    "Deposits and Withdrawals of Operating Cash" and the Monthly Treasury Statement tables. Wave 0 recorded
    treasury.gov as blocked for code in this container: can code reach api.fiscaldata.treasury.gov? Are the
    archived daily PDF issues (fiscaldata.treasury.gov/static-data/published-reports/dts/) and monthly PDF
    issues (fiscal.treasury.gov/files/reports-statements/mts/) complete back to 2005 and 1998 or earlier, so
    that they can serve as native vintages? All four H-fiscal_inflation cards depend on this.
  status: open

- to: data_licensing
  question: >-
    Please verify from the Federal Reserve Board: the first date of H.15 inflation-indexed constant-maturity
    yields (5, 7, 10, 20, 30 years), and whether the Board's fitted nominal and inflation-indexed zero-coupon
    curve files are public-domain and how far back they go. Also BLS: are CPI-U item-level indexes (food at
    home, energy, rent of primary residence, commodities less food and energy commodities) available without
    registration, and does BLS revise past R-CPI-I values at each annual release? H-fiscal_inflation-02 and -03
    have unverified history_start values until this is known.
  status: open

- to: rates_front_end
  question: >-
    The regime rule of H-rates_front_end-04 uses core PCE, a BEA series that is excluded from the build. A CPI
    stand-in gives a different answer today (core PCE 3.3 percent, core CPI 2.9 percent in FACTS.yaml). Can we
    freeze one rule computable from usable data for all cards? H-fiscal_inflation-02 proposes 12-month core
    CPI above 3.0 percent; H-fiscal_inflation-01 proposes a slack rule (three-month average unemployment rate
    0.5 point above its 12-month low) for the transfer channel. Also: my cards reuse your rx12 definition
    exactly so the registry counts one target; please tell me if you change it.
  status: open

- to: consumer_credit
  question: >-
    After legislated transfer cliffs that can be dated from cash data (end of advance Child Tax Credit payments
    in December 2021; end of SNAP emergency allotments after the February 2023 benefit), with what lag, if any,
    do new delinquency transitions rise? If the transfer cash flow leads your delinquency flows, the two are one
    signal and should be registered once.
  status: open

- to: housing
  question: >-
    H-fiscal_inflation-02 weights CPI rent of primary residence heavily for the lowest income quintile. How many
    months does CPI rent lag market rents, and is there a usable (federal, free) rent series that leads it? If
    the lag is long, the weighted squeeze is partly a lagged housing-cycle variable and needs a housing control.
  status: open

- to: automation_history
  question: >-
    For the episodes where necessities prices outran core prices (1973 to 1974, 1979 to 1980, 1990, 2007 to
    2008, 2011, 2021 to 2022) and for dated transfer contractions (2013, 2021 to 2023), did the policy path end
    above or below what was priced at the start, and were any practitioners documented as losing on the
    "squeeze means lower rates" view? I have these only as recollections and used them to shape regime rules,
    which is a look-ahead risk that an independent reading would reduce.
  status: open
