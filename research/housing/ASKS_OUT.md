# ASKS_OUT: housing

Format: one entry per question.

- to: data_licensing
  question: >-
    Please add catalog drafts with terms for three sources the housing cards need. (a) FHFA National Mortgage
    Database Aggregate Statistics (https://www.fhfa.gov/data/national-mortgage-database-aggregate-statistics;
    zipped CSV; the page read shows no terms, revision or archive statement) and FHFA House Price Index (FAQ
    says freely available, with FHFA protecting its branding and intellectual property). (b) Census Housing
    Vacancies and Homeownership: historical tables and the dated quarterly press-release files (for example
    https://www.census.gov/housing/hvs/files/qtr226/Q226press.pdf). Is the full run of past press releases still
    public, so that vintages with true release dates can be rebuilt? (c) BLS R-CPI-NTR archived quarterly files
    (2023 Q3 to 2025 Q3; publication paused April 2026).
  status: open

- to: data_licensing
  question: >-
    Is there a weekly or monthly market mortgage rate series from a federal source, or one with terms that allow
    storage and research use (for example the Freddie Mac survey rate, which I did not examine)? H-housing-01
    currently builds the market rate from the H.15 10-year yield plus a recursive spread because the NMDB
    new-origination rate was published only to December 2025 on the page read.
  status: open

- to: data_licensing
  question: >-
    Kenneth French library industry portfolios: please read the industry definitions zip (linked as "Download
    industry definitions" on the 38-industry page) and say which group holds homebuilders, real estate
    investment trusts and mortgage lenders, and at which level of detail (38 or 49 groups). I could not read
    the zip. Unless a group is reasonably pure, no free return target exists for housing equities.
  status: open

- to: rates_front_end
  question: >-
    H-housing-01 proposes a second pre-registered state for H1: locked in (market mortgage rate more than 1.0
    point above the average outstanding rate). Would you add it to H-rates_front_end-04 as a second regime
    rule, or keep one rule only? Also, should the mortgage flow into early delinquency be kept out of your
    stress composite and entered separately, since it is collateral-linked and I predict it keeps its sign?
    Finally, your regime variable C needs BEA core PCE, which is excluded; H-housing-02 proposes the SEP median
    core PCE projection for the current year as a usable substitute. One definition should be frozen.
  status: open

- to: equities_kshape
  question: >-
    H-housing-03 reuses your low-exposure and high-exposure baskets and your revenue-surprise target, adding a
    renter squeeze (CPI rent growth minus production-worker earnings growth) as a predictor. Can your exposure
    score be checked against Consumer Expenditure Survey tables by housing tenure (renter versus owner), so
    that "low-income-exposed" can also be read as "renter-exposed"? And do you want to pre-declare which
    companies are trading-down beneficiaries, since they flip the sign?
  status: open

- to: international
  question: >-
    The transmission-strength claim in H-housing-01 has one US episode. IMF staff report that a high share of
    fixed-rate mortgages dampens transmission to consumption across countries (World Economic Outlook, April
    2024, chapter 2). Is there a free cross-country panel of fixed-rate mortgage shares together with
    distributional stress flows or policy-rate forecast errors that could test, in cross-section, whether
    household stress predicts the policy path less where mortgages are fixed?
  status: open

- to: fiscal_inflation
  question: >-
    For the renter-squeeze card (H-housing-03) I need official start and end dates for the federal eviction
    moratorium and for Emergency Rental Assistance disbursements (2020 to 2023), to pre-declare windows in
    which rent arrears did not reduce renters' other spending. Can you add them to the programme list that
    consumer_credit asked for?
  status: open

- to: consumer_credit
  question: >-
    In the NY Fed data, does the mortgage flow into early delinquency lead, lag or move separately from the
    card and auto flows across 2003 to 2026? H-housing-01 predicts that after 2022 card and auto flows rose
    while mortgage flows stayed low because of fixed rates and home equity. If you already hold these series,
    one shared definition (four-quarter change in the 30+ day transition rate, percent of balance) would avoid
    double-counting trials.
  status: open
