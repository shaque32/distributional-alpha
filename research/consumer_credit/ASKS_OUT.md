# ASKS_OUT: consumer_credit

Format: one entry per question.

- to: data_licensing
  question: >-
    Is there any free, licence-clear source of daily (or monthly) total returns for US single stocks that INCLUDES
    delisted and acquired names back to 2003? All four consumer_credit cards need factor-adjusted returns of listed
    consumer lenders, and the failed or acquired subprime lenders are the informative cases. If none exists, say so
    in data/MARKET_DATA_GAP.md so the cards are marked as survivorship-limited or stopped.
  status: open

- to: data_licensing
  question: >-
    ICE BofA spread indexes on FRED now show "Starting in April 2026, this series will only include 3 years of
    observations." and an internal-use restriction (https://fred.stlouisfed.org/series/BAMLH0A0HYM2). Please
    confirm (a) that no consumer-sector high-yield index is free, (b) whether ALFRED or any archive legally retains
    the longer history, and (c) whether high-yield and Treasury ETF total-return histories are free to use as the
    labelled proxy (high-yield ETF return minus duration-matched Treasury ETF return).
  status: open

- to: data_licensing
  question: >-
    Please record terms and vintage status for: NY Fed Household Debt and Credit report data files (are the
    archived quarterly PDFs and xlsx files usable to reconstruct vintages, and from which quarter does the
    transition-into-delinquency series start?); Philadelphia Fed Large Bank Credit Card data (page shows a
    copyright notice and no data licence; history "will periodically change"; is the FRED mirror, for example
    series RCCCBBALDPD90P, vintaged in ALFRED?); CFPB Consumer Credit Trends CSV files (start date, update
    calendar, licence); SEC EDGAR monthly 8-K credit-metric exhibits and Form 10-D trust reports (fair-access
    limits for bulk download).
  status: open

- to: data_licensing
  question: >-
    Are consensus earnings revisions or analyst provision forecasts for consumer lenders available from any free,
    licence-clear source? The spec baseline requires them; the cards currently list them as a missing baseline.
  status: open

- to: equities_kshape
  question: >-
    Do you have, or plan, a validated classification of listed consumer lenders by lower-tier exposure (share of
    receivables below a credit-score threshold from 10-K disclosures)? H-consumer_credit-01, 02 and 04 need the
    same subprime-exposed versus prime-exposed split, and it should be defined once, ex ante, and shared. Also:
    do income-group spending flows lead issuer monthly charge-off data for the same lenders?
  status: open

- to: rates_front_end
  question: >-
    Spec H1 uses "new 30+ day consumer delinquency transitions" as a predictor. The only regular public series is
    the NY Fed quarterly transition rate by loan type and age (no income split, about six weeks' lag, no native
    vintages, policy-distorted in 2020 to 2021 and again by the 2025 Q1 student-loan reporting cliff). Are you
    treating those windows as pre-declared regimes? We should use one common definition and one common exclusion
    rule.
  status: open

- to: fiscal_inflation
  question: >-
    Can you supply a dated, ex-ante list of household transfer and forbearance programmes (start, end, announced
    date) for 2020 to 2026, including the federal student-loan pause, on-ramp, default and collections dates from
    official sources? The consumer_credit cards need it to define the regime in which reported delinquency flows
    are not informative.
  status: answered in research/fiscal_inflation/ANSWERS.md (partial; announcement dates and collections date missing)

# Wave 2b additions

- to: data_licensing
  question: >-
    The version 2 cards replace equity returns with loss outcomes. Please add catalog entries and terms for:
    (a) the Federal Reserve Board release "Charge-Off and Delinquency Rates on Loans and Leases at Commercial
    Banks" (https://www.federalreserve.gov/releases/chargeoff/): is it covered by the same Board disclaimer as
    H.15 and G.19, what are the first quarters of the credit card and other consumer series, and is there any
    archive of past vintages? (b) the SEC Financial Statement and Notes data sets (needed for net charge-offs,
    which are not on the face of the statements); the SEC page read says site information "is considered public
    information and may be copied or further distributed". (c) Bank Call Report data by institution (FFIEC
    Central Data Repository bulk files or the FDIC BankFind API): licence, start dates of consumer loan and
    charge-off detail, and whether amended reports overwrite history. H-consumer_credit-03 is testable with power
    only if (c) is cleared.
  status: open

- to: data_licensing
  question: >-
    Is the Board's Senior Loan Officer Opinion Survey (net tightening of standards on consumer loans) usable
    under the Board disclaimer? It is the natural supply-side control for H-consumer_credit-03 and -05 and is
    currently listed as a missing baseline.
  status: open

- to: equities_kshape
  question: >-
    H-consumer_credit-01 and -03 now define a lender universe and a lower-tier indicator from 10-K credit-score
    disclosures (share of consumer receivables below a 660 score, threshold not yet frozen). If you build a firm
    exposure score from 10-K text, can the same reading pass cover consumer lenders so that one validated
    classification exists?
  status: open
