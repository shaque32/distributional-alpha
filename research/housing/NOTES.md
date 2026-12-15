# NOTES: housing (Wave 2)

Author: housing (claude-fable-5-2). Date: 2026-12-15. Quotes and URLs are in SOURCES.md; numbers in brackets
refer to entries there. Anything marked "recollection" was not fetched and must not be treated as evidence.

## Summary

Housing links distributional stress to market pricing in two ways, and both work against the Stevenson sign in
the present regime.

1. Mortgage fixity (channel iv). Owners are mostly upper- and middle-income and hold fixed-rate debt below
   market; renters and new borrowers are mostly lower-income and face new rates at once. A tightening then
   produces bottom-end stress without the aggregate weakness that would lead to easing. Card H-housing-01.
2. Shelter inflation (channel i). Rent is the largest bottom-weighted price. Rental tightness forecasts both
   the squeeze on low-income renters and measured shelter inflation. Stress that comes from rent is a signal
   for tighter policy, not easier. Card H-housing-02.

A third card (H-housing-03) carries the tenure split into the K-shape equity tests. No card claims a market
error (level 4): no market-implied path and no housing-equity return series is free.

## (a) Rent burden versus locked-in owners; does fixity change how hikes reach bottom versus top?

What was verified:
- Tenure sorts by income. 33 percent of adults with income under 50,000 dollars own, against 86 percent at
  100,000 dollars or more [24]. Census splits the quarterly ownership rate at median family income (Table 17,
  from 1994) [9]; Q2 2026 values were 77.9 and 52.1 percent per the fetch summary [22].
- Rent weighs far more at the bottom: the first quintile's budget share for rent of primary residence is more
  than 10.9 points above the fifth quintile's; for owners' equivalent rent it is 7.4 points smaller [13].
  Lowest-quintile inflation exceeded highest-quintile inflation by 0.28 point a year over 2006 to 2023 [13].
- Rent arrears are concentrated at the bottom: nearly one-third of renters under 50,000 dollars reported being
  behind on rent, against 5 percent at 100,000 dollars or more [24].
- Fixity and lock-in: nearly all of about 50 million active mortgages are fixed-rate and most were far below
  market after 2022 [2]; in May 2024 the 30-year rate was about 7 percent against about 4 percent on the
  outstanding stock [12]. Lock-in cut sales (1.33 million prevented from 2022 Q2 to 2023 Q4) and raised prices
  (5.7 percent in the FHFA paper [2]; 8 percent in a Fed staff paper, which adds that the effect depends on a
  tight starting market, paraphrase only [11]).
- Transmission: a high fixed-rate share dampens transmission to consumption across countries [18]; policy
  potency depends on the pool of refinancing savings and on the earlier rate path [19][3]. Against a strong
  reading: a Fed governor says the dampening is "not as much as previously thought" [12], and Fed staff find
  large pass-through to mortgage payments through borrowers who would buy or refinance anyway, building over
  time [10].
- Owners' substitute for cash-out refinancing: home equity line balances rose by 23 billion dollars in 2026 Q3
  [14] (18th straight rise and largest since 2005, paraphrase only).

Answer: yes, in direction. With high fixity and a positive lock-in gap, hikes reach the bottom (renters,
unsecured and new borrowers) faster than the top (existing owners), and owners can gain from higher house
prices. The size is disputed in the Fed's own work, and the insulation fades with time as mortgages turn over.
I found no source that tests the step this lab cares about: whether household stress data then say less about
the policy path. That step is my inference and is what H-housing-01 registers.

Not verified: rent-to-income burden by income group (American Housing Survey and American Community Survey
were not fetched; both are low-frequency and would be level 1 context only).

## (b) Usable free data (all federal or New York Fed; catalog terms still to be recorded)

| Source | Series | Frequency, history | Stock or flow | Vintages and caveats |
|---|---|---|---|---|
| BLS CPI | Rent of primary residence, owners' equivalent rent, shelter | Monthly; long history (start not checked) | Flow | Not-seasonally-adjusted indexes not revised (recollection). Lags market rents because leases turn over slowly [8] |
| BLS R-CPI-NTR | New-tenant and all-tenant regressed rent | Quarterly; 2005 Q1 and 1999 Q4 | Flow | Prototype; "Perpetually revised"; one-quarter lag; publication PAUSED April 2026; archived files 2023 Q3 to 2025 Q3 [4]. Validation only |
| BLS R-CPI-I | CPI by equivalized income quintile | Monthly values from December 2005, released once a year in March | Flow, but annual release | Research series; too slow for real-time use [15] |
| Census HVS | Rental and homeowner vacancy (1956), median asking rent (1988), ownership by family income (1994) | Quarterly | Flow (market tightness) | Release about four weeks after quarter (2026-07-28 for Q2) [22]; dated press releases online; Q4 2025 used two months of data; inventory re-based in Q2 2026 [9][22] |
| Census Household Pulse / HTOPS | Rent payment status by income | Irregular since 2020; renamed | Flow | Tables page failed to load [25]; not verified. Short history (one episode); not used in any card |
| Census/HUD American Housing Survey | Rent burden by income | Biennial (recollection) | Structural | Not fetched; level 1 context only |
| Fed SHED | Tenure, rent, arrears by income | Annual | Structural | [24]; validation of the tenure-income link only |
| Fed DFA | Wealth by percentile, including real estate (category list not confirmed on the page read) | Quarterly from 1989 Q3 | STOCK | Interpolated between triennial surveys and forecast beyond the last one [16]. Conditioning only; no card uses it as a predictor |
| NY Fed HHDC | Mortgage and HELOC balances and limits, originations by credit score, flows into early and serious delinquency by loan type, mortgage transition rates, foreclosures, select states | Quarterly | Flows and balances | Equifax-based sample; credit score definition changed in 2026 Q1; reporting gap in 2026 Q2 (both paraphrase only) [14]. No income split |
| FHFA NMDB | Outstanding mortgages: average rate, rate bands, fixed and adjustable shares, credit-score bands, states for some series (2013 Q1); performance (2002 Q1); new originations (1998) | Quarterly; new originations also monthly | Stock (outstanding), flow (performance) | 5 percent sample; latest two quarters of performance preliminary; no archive seen; new-origination data only to December 2025 on the page read [1][7] |
| FHFA HPI | Purchase-only house price index | Monthly | Price of a stock | Lag about eight weeks; revised each month [17][23]. For partialling out only |

## (c) Testable predictions and free targets

- Front-end rates through shelter inflation: H-housing-02. Outcome leg (shelter CPI change, free, about 35
  years) is testable with reasonable power. Rates leg uses the Treasury proxy of H-rates_front_end-01 and has
  about one comparable episode. The Fed already says it watches new-lease rents [8], so the expected result is
  "predictable outcome, priced".
- Front-end rates through transmission strength: H-housing-01, a sign rule with one US episode; the usable
  test is a state cross-section of delinquency transitions.
- Listed homebuilder, REIT and mortgage-lender excess returns: NO adequate free target exists.
  - Single-name prices: none with usable terms (data/MARKET_DATA_GAP.md).
  - Kenneth French industry portfolios: daily returns from 1926 for 38 groups [20] (use allowed, redistribution
    not, per data_licensing). I could not read the definitions file, so I cannot say that any group is a clean
    homebuilder, REIT or mortgage-lender portfolio; a broad construction group and a broad finance group are
    what I expect (recollection). Any test on them would be a weak, labelled proxy.
  - SEC EDGAR as-filed revenue for hand-built baskets of homebuilders, apartment REITs and mortgage
    originators gives a revenue-surprise target against a seasonal random walk (a proxy for consensus
    surprise), as equities_kshape does.
  - Candidate considered and not carded: lock-in shifts sales from existing homes to new homes, so builders'
    revenue beats and brokers' and originators' revenue misses a seasonal baseline when the lock-in gap is
    large. Reasons for not carding: one episode; analysts model originations and closings directly from rates;
    not a distributional signal; target would be revenue only. It can be written up if the director wants it.

## (d) Regime and sign-flip conditions

| State | Housing reading | Predicted sign for "stress means lower rates" |
|---|---|---|
| Not inflation-constrained, refinancing pool exists (2009 to 2015, 2020; recollection for dates) | Cuts pass to owners; stress is aggregate | Stevenson sign (as H-rates_front_end-01) |
| Not inflation-constrained, heavy rent burden | Rent crowds out other spending by high-MPC renters | Positive coefficient possible (competing sign in H-housing-02) |
| Inflation-constrained, locked in (2022 to 2026) | Stress concentrated in renters and unsecured credit; shelter inflation lags and is sticky | Zero or opposite sign (both housing cards and H-rates_front_end-04 agree; they cannot be separated in the data) |
| Floating-rate or resetting mortgages at the bottom (2004 to 2007, recollection) | Hikes hit bottom-end mortgage borrowers; stress is collateral-linked and can become systemic | Stevenson sign returns; mortgage delinquency flow kept as a separate, unattenuated term |
| Long period of high rates | Fixed-rate insulation erodes as loans turn over [10][18] | Attenuation fades |

## Candidates rejected or deferred

- BLS new-tenant rent index as a live predictor: paused in April 2026 and perpetually revised [4].
- BLS CPI by income quintile as a real-time squeeze measure: annual release [15].
- DFA housing wealth by percentile as a predictor: STOCK, modelled between surveys [16]; conditioning only.
- Household Pulse rent arrears by income: page not retrieved [25]; one episode; survey redesigned.
- Home equity line growth as a stand-alone predictor of rates: kept only as a secondary term in H-housing-03.

## Process notes

- WebFetch calls: 25 (24 with content, 1 failed). Searches were used only to locate URLs.
- One rule of the common brief was broken at the start: the first action was a single Bash call (cat and ls)
  to read the brief, STATE.md and directory listings, before the no-shell rule had been read. No shell was
  used after that, nothing was written or fetched with it, and no other agent's NOTES.md or SOURCES.md was
  read (the listing showed file names only).
- The regime facts in FACTS.yaml were taken as given; this agent verified none of them.
- The current value of the lock-in gap, the renter squeeze and the asking-rent gap were not computed; the
  cards say "assumed" or "not computed" where that matters.
