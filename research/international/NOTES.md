# NOTES: international (Wave 2)

Author: international (claude-fable-5-2, Wave 2), 2026-12-15. Scope set by spec section 4.4: international evidence
is used for cross-sectional conditioning only. Nothing here is a US alpha claim.

Process note: before reading the common brief I ran one shell command (it printed the brief, this domain's STATE.md
and two directory listings). The brief forbids shell use. No shell was used after that, and nothing was written by
shell. WebFetch calls: 25 of 25. All quotes are in SOURCES.md and came through a summarizing reader that caps
quotes near 125 characters; none is verified against raw page text.

## Bottom line

1. Published official research agrees that household balance-sheet structure conditions how strongly policy
   reaches spending: floating-rate mortgages, high debt and many low-liquidity households each go with larger
   responses. This is level 2 evidence about transmission, not about prices.
2. On inequality itself the sign is contested. Euro-area evidence says more liquidity-constrained households means
   a LARGER output response. The BIS says that beyond some point inequality WEAKENS transmission. These imply
   opposite readings for the policy path, which matches the spec's instruction to test both signs.
3. The euro area is the one clean natural experiment: one policy shock, one front end, different mortgage
   structures. It separates transmission strength from the aggregate-surprise and reaction-function channels, but
   only for real outcomes. It says nothing about front-end pricing, because the front end is the same for all
   the countries compared.
4. For pricing or path errors one needs different currency areas. There are about ten, their cycles are global,
   and their market-implied paths are paid. Honest effective sample: about five. That is too few to test.
5. So international data can discipline the sign and the mechanism in the US cards. It cannot raise any card
   above level 3, and I found nothing that supports a level 4 claim.

## (a) Published research

Mortgage fixity and debt:
- IMF World Economic Outlook, April 2024, chapter 2 (33 economies): "A high share of FRMs significantly dampens the
  transmission of monetary policy to consumption relative to when FRMs are rare"; "Transmission is stronger where
  household debt is high."; also stronger with restricted housing supply, recent overvaluation and looser
  loan-to-value limits. It notes "Fixed-rate mortgages have become more prevalent, with the increase driven by low
  rates.", so the spread in fixity across countries was smaller going into 2022 than in earlier samples.
- Corsetti, Duarte and Mann (JEEA 2022; IMF and CEPR working papers): with a common ECB shock, heterogeneity is
  "low in financial variables and output" and "significant in consumption, consumer prices, and variables related
  to local housing and labour markets"; they relate it to "the share of adjustable mortgage contracts,
  homeownership rates". The reader's paraphrase of the IMF version (not verbatim) says mortgage structure explains
  up to about one-third of the cross-country differences in a calibrated model.
- Calza, Monacelli and Stracca (ECB Working Paper 1069): model and cross-country evidence; "the sensitivity of
  both variables to monetary policy shocks increases with lower values of the down-payment rate".
- Floden, Kilstrom, Sigurdsson and Vestman (Riksbank Working Paper 342): Swedish registry data; "monetary policy
  has a stronger effect on real economic activity when households are highly indebted and have ARMs."; "the
  estimated response is equivalent to a marginal propensity to consume of 0.5."
- Cloyne, Ferreira and Surico (Bank of England Working Paper 589): "mortgagors in the United Kingdom and United
  States adjust their spending significantly" "(especially on durable goods) but outright home-owners do not.";
  but "the general equilibrium effect of monetary policy on income is quantitatively more important" than the
  direct cash-flow effect. This cuts against a pure mortgage-contract story.
- Bank Underground, 2019 (staff views): in the UK "the proportion of people taking out variable-rate mortgages
  has fallen from around a third" and mortgagors now "wait almost three times as long" for a rate change to reach
  them. Fixity changes within a country over time.
- Rajan, Rodriguez-Tous and Salgado-Moreno (Bank of England Working Paper 1,158, 2025): lender-side evidence that
  the policy instrument matters for fixation lengths ("directionally opposing"). Used only for a sign-flip
  condition.

Inequality, liquidity constraints and the distribution of marginal propensities to consume:
- Almgren, Gallegos, Kramer and Lima (AEJ Macro 2022): the output response to ECB shocks "is larger in countries
  that have a larger fraction of households that are liquidity constrained".
- Carroll, Slacalek and Tokuoka (ECB Working Paper 1648): "Using new micro data on household wealth from fifteen
  European countries", "the aggregate consumption response ranges between 0.1 and 0.4" and is larger "in
  economies with large wealth inequality, where a larger proportion of households has little wealth".
- Slacalek, Tristani and Violante (NBER 26630, ECB Working Paper 2367): "the indirect labor income channel and
  the housing wealth effect are strong drivers" and help "explain the cross-country heterogeneity in these
  responses."
- BIS Annual Economic Report 2021, chapter II: rising inequality "is largely due to structural factors, well
  outside the reach of monetary policy"; "households at the bottom of the income distribution have higher
  marginal propensity to consume"; and "Beyond a certain point, inequality across households may weaken the
  transmission of monetary policy." Also "Recessions are particularly harmful for the most disadvantaged".

Neutral rate (for the question from rates_front_end):
- Rachel and Smith (Bank of England Working Paper 571): "The co-movement in rates across both advanced and
  emerging economies suggests a common driver"; "the global saving schedule has shifted out in recent decades due
  to demographic forces, higher inequality". The channel is global, so countries are not independent tests.

Not found within the budget: any official or academic study relating front-end forecast errors or excess returns
to mortgage fixity or inequality across countries. Absence in 25 fetches is not proof of absence.

## (b) Free official datasets, terms, and how many independent observations

Terms as read through the summarizing reader. Every line needs confirmation by data_licensing and the human.

| Source | What it offers for a panel | Terms as fetched | Proposed status |
|---|---|---|---|
| BIS statistics | Central bank policy rates; household debt service ratios ("17 countries", quarterly "from 1999 onwards"); credit to households; residential property prices | "The use of the statistics is unrestricted, provided that:" the BIS is cited, use is not misleading and causes no extra charge to users. Most series "rely on national statistics". API use is monitored. No AI clause seen; storage not addressed | Candidate, with attribution. National-source caveat to check |
| ECB / ESCB statistics | Floating share of new housing loans by country (RAI, from MIR); MFI rates on new and outstanding loans; Distributional Wealth Accounts (quarterly from 2009, experimental, five-month lag) | "All publicly available ESCB statistics may be reused free of charge on the condition that the source is quoted" and "the statistics (including metadata) are not modified", "irrespective of any subsequent commercial or non-commercial use". Third-party data excluded. No AI or storage clause seen | Candidate. Check that each series is ESCB-owned and not third-party |
| Bank of England | Statistical database (effective mortgage rates, Bank Rate); yield curves | "Reproduction of data in the Database is subject to the terms of the UK Open Government Licence"; some exchange-rate series excluded; other site content is for personal use and needs permission for reuse | Database data: candidate. Yield-curve files: not verified to be Database data |
| IMF | WEO data; the cross-country mortgage-fixity data behind WEO April 2024 chapter 2 | Data may be used with attribution, but "The IMF prohibits bulk download of information by automated technology without explicit permission", commercial reuse needs permission, and "The IMF does not permit use of its Content or Sites for the training of large language models" | Excluded unless the human clears it (same logic as FRED). Reading the published chapter is fine |
| OECD | Income Distribution Database; Economic Outlook projections; national accounts | NOT VERIFIED. Three fetches returned only navigation or metadata ("has transitioned to an open-access information model") | Blocked pending human |
| Eurostat, national central banks outside the EU | Consumption by country; rate-path projections; national yields; mortgage fixity | Not fetched | Not verified |

How many independent observations:
- Euro-area same-shock panel (cards 01 and 03). About 20 countries (count not verified), but mortgage structure
  and liquidity shares are nearly fixed country traits and countries cluster by region, so perhaps 4 or 5
  independent groups. Time dimension: one policy series, with 2 large tightenings (2005 to 2008, 2022 to 2023) and
  2 or 3 easings since the data begin. The published studies already used the period to about 2016. New
  evidence is one tightening and one easing. My estimate is 8 to 10 effective observations for a
  cross-sectional slope, which detects only large effects.
- Cross-currency panel (card 02). About 10 currency areas with their own policy rate; the euro area is ONE of
  them. Cycles are global and correlated. Official rate-path projections exist for a handful of central banks
  (recollection). My estimate is about 5 effective observations. Untestable with power.
- Wealth-distribution series (ECB DWA) from 2009: quarterly in name, but benchmarked to four or five survey
  waves and revised, so the independent information is the number of survey waves, not the number of quarters.
- Neutral-rate channel: effectively one global episode.

## (c) Natural experiments

1. Euro area, same shock (best). Common policy rate and front end; countries differ in floating share. It
   identifies transmission strength on household interest costs and consumption. It cannot say anything about
   pricing. Card H-international-01.
2. Within-country change in fixity over time. In the UK the variable-rate share of new mortgages fell
   after the financial crisis (Bank Underground); the IMF notes a shift toward fixed rates in many countries. This gives a
   before-and-after comparison of pass-through speed inside one currency area, with one or two cycles on each
   side. Weak, but free of cross-country confounds. Not carded; could be added to card 01 as a robustness check.
3. Household-level variation inside one country (Swedish registry study; UK and US survey study). These are the
   strongest causal evidence that the cash-flow channel exists. They use individual-level data that the lab may
   not use; the lab can only cite them.
4. Cross-currency comparison of path errors in floating versus fixed economies. The only design that speaks to
   the aggregate-surprise versus transmission-strength question for the policy PATH. About five effective
   observations and no free market-implied paths. Card H-international-02, descriptive only.

How these help the US cards: the channels make different predictions. If US front-end errors after bottom-end
stress come from aggregate surprises (H-rates_front_end-01), mortgage structure abroad is irrelevant. If they come
from transmission strength, then (i) the euro-area panel should show consumption responding more where debt
reprices, and (ii) in the US, a long-fixed market, a tightening should show up first in repricing consumer debt.
That second point is a conjecture for housing and consumer_credit to check; it would mean that rising card and
auto delinquency in a tightening is partly the intended effect of policy, which is the regime rule already
written in H-rates_front_end-04.

## (d) Limits

- Every international card is conditioning evidence at level 2 or 3. None names a US market-implied expectation,
  and none can be promoted to level 4.
- The euro-area design holds the front end fixed, so it is blind to pricing by construction.
- Distributional series outside the US are stocks, modelled and revised. They may be used as conditioning
  variables only (spec section 2).
- The author model knows the broad outcomes of 2021 to 2025. Stated signs are not blind.
- Cards 01 and 03 share countries, cycles and outcomes; with card 02 they are one family for multiple testing.
- Three of the five data providers' terms are only partly read; OECD not at all.

## Cards written

- H-international-01: euro-area same-shock test of mortgage fixity and transmission strength (level 2).
- H-international-02: cross-currency policy-path errors versus fixity, with an inflation-surprise control
  (level 3, proxy target, about 5 effective observations, descriptive).
- H-international-03: two-sided test of whether liquidity-constrained share amplifies or top wealth
  concentration dampens transmission (level 2).
No card was written for the neutral-rate channel; see ANSWERS.md.
