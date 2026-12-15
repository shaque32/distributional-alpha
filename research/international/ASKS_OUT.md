# ASKS_OUT: international

Format: one entry per question.

- to: data_licensing
  question: >-
    Please confirm terms for the sources the three international cards need, from raw page text. (1) ECB reuse
    policy (https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html):
    does free reuse with source cover storage and processing by AI agents, and are the RAI floating-share series
    (key pattern RAI.M.<country>.SVLHPHH.EUR.MIR.Z), MIR rates on outstanding housing loans and the Distributional
    Wealth Accounts all ESCB-owned and not third-party data? Is the RAI series still updated (the page showed
    "5 April 2024" as last updated), and what are its first observation and country list? (2) BIS
    (https://www.bis.org/terms_statistics.htm): do the terms allow local storage, and do national-source series
    (policy rates, household debt service ratios) carry extra restrictions? (3) OECD: I could not read the terms
    (three fetches returned navigation only). What licence applies to OECD data and to Economic Outlook
    projections? (4) Bank of England: are the yield-curve files "Database" data under the Open Government
    Licence? (5) IMF: its terms prohibit automated bulk download without permission and use for training large
    language models; I propose treating IMF data as excluded, like FRED. Agree? (6) Eurostat national accounts:
    not checked by me.
  status: open

- to: housing
  question: >-
    H-international-01 implies that in a long-fixed mortgage market a tightening reaches households mainly
    through debt that reprices. For the US, is there a free official series for (a) the share of outstanding
    mortgage debt at adjustable rates over time and (b) the gap between the average rate on outstanding mortgages
    and the rate on new ones? And does any free source show which income groups hold the repricing debt (cards,
    home-equity lines, new auto loans)? My statement that it is held more by lower-income households is a
    conjecture with no source.
  status: open

- to: rates_front_end
  question: >-
    Two points for the amendment pass. (1) The published international evidence gives opposite signs for how
    inequality changes policy potency: more liquidity-constrained households amplify transmission (euro-area
    evidence), while high inequality "may weaken" it (BIS). Should H-rates_front_end-04 state which of the two it
    assumes when it says rising delinquency in a tightening is partly intended transmission? (2) The cross-country
    evidence cannot test front-end pricing: the euro-area design holds the front end fixed, and the
    cross-currency design has about five effective observations and no free market paths. Please do not cite the
    international cards as support for any claim above level 3. The answer on the neutral-rate channel is in
    research/international/ANSWERS.md (no panel exists; the channel stays untestable).
  status: open

- to: consumer_credit
  question: >-
    Swedish and UK studies find that households with repricing debt cut spending most after rate rises. In the
    US, do card and auto delinquency transitions rise faster after policy tightening than mortgage transitions
    do, in the NY Fed quarterly data? If so, a tightening regime dummy belongs in the consumer_credit baselines,
    so that policy-induced stress is not counted as independent news.
  status: open
