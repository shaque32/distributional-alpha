# Skeptical economist memo: does X measure current-year realized gains?

Scope: mechanisms, tax law and institutions only; no top-share or gap values consulted. [unverified] marks general knowledge not checked against a source this session. Toda and Walsh define cgdiff(1%) as the Piketty-Saez top 1% share including capital gains minus the share excluding them, and use year-t cgdiff to predict t to t+1 excess returns. Y is that object.

## 1. Safe harbors: June and September payments mostly look backward

Estimated tax is due April 15, June 15, September 15 and January 15 of the next year. The penalty is avoided by paying the smaller of 90% of current-year tax or 100% of prior-year tax (110% if prior-year AGI exceeded $150,000), normally in four equal installments (IRS FAQ; Form 2210 instructions). For high-income households with volatile gains, the prior-year safe harbor is the cheap, riskless choice. For much of the money, O_t/O_{t-1} therefore tracks liability growth from t-2 to t-1, not realizations in t. The current-year channel is the optional annualized method (Schedule AI), with cumulative periods ending March 31, May 31 and August 31. The IRS suggests it after "a sizable capital gain," but it only lowers required payments. It therefore transmits bad news; good news can wait until January or April without penalty.

Bias: X is a lagged change (roughly ΔY(t-1)) plus an asymmetric current-year signal. If L is Y(t-2), the lagged part can earn a positive coefficient unrelated to year-t gains. If L is a preliminary Y(t-1), it duplicates L, and if the gap mean-reverts it pushes the coefficient negative. This can break the prediction. Checks without outcomes: correlate X(t) with X(t-1) and with April 'Other' growth (dominated by final payments on t-1 returns); SOI tabulations of Schedule AI use by AGI, if available; log which Saez vintage defines L at each origin.

## 2. Late-year gains are missed by construction

Realizations from September to December are paid on January 15 or in April. Q4 is where year-end and tax-motivated realizations cluster: loss harvesting, sales ahead of announced rate rises, deal closings. TPC notes that timing responses around rate changes are real, though smaller than raw surges suggest. Bias: attenuation, with the largest errors in the years Y moves most. Diagnostic: compare next-January 'Other' growth with June+September growth. Frequent sign disagreement means the window misses the action.

## 3. Business income, SECA and reallocations inside 'Other'

'Other' includes tax on self-employment, partnership, S-corporation, rental and fiduciary income. These co-move with the cycle and can outgrow wages without any change in the gains gap. SSA states that self-employed people deposit SECA and income tax together "without distinguishing between the tax types." Treasury transfers estimated SECA and corrects it later from certified self-employment income. The original June 2014 MTS footnote to Table 4 shows exactly this: "Individual income taxes, Other" decreased and SECA correspondingly increased to correct estimates for calendar year 2011 and prior, while "Withheld" was increased against FICA for an earlier quarter. Gross June and September O and W thus contain corrections for long-past years. Bias: mostly attenuation, but a single large correction can set the sign in a small sample. Checks: parse every June and September MTS footnote for 2000-2018 and rebuild W and O net of reallocations; rerun with Other+SECA as O.

## 4. Tax-rate changes shift realizations and payments, often in opposite directions

- 2003 (JGTRRA): the maximum gains rate fell for sales on or after May 6, 2003 (CRS RS20250), which rewards deferring early-year sales. Ordinary-rate cuts reached paychecks through mid-year withholding tables [unverified], lowering G and mechanically raising X via the −G term. 1997 and 2001 had analogous mid-year changes [unverified].
- 2010: expiring low rates were extended only in December [unverified]. Any acceleration was in Q4, which June and September miss.
- 2012-13: the 3.8% NIIT took effect January 1, 2013 and is subject to estimated-tax rules (IRS NIIT Q&A). Saez's methodology notes say high earners retimed income, especially gains, from 2013 into 2012. Under the 110% safe harbor, 2013 installments are pegged to the inflated 2012 liability. Add NIIT and the higher top rate, and 2013 O growth is pushed up exactly when the gap is pushed down. The 2012 acceleration was likely late-year (my inference), landing in 2013 payments. These years work against a positive coefficient.

Honesty caveat: my sense of the 2012-13 direction is outcome-adjacent. Any special handling must be fixed before scoring and reported both ways.

## 5. Prior-year and non-estimated items

June and September 'Other' also includes balances on late, extended (due October 15) and amended returns, notices, installment agreements, enforcement collections and fiduciary payments. Refunds are excluded from gross receipts (MTS Table 4), but month-end deposit timing can shift money between September and October. Bias: noise tied to t-1 liability, pointing the same backward way as item 1. Check: if Treasury Bulletin tables split estimated from other nonwithheld receipts by month, use them.

## 6. Common driver: the market and the cycle

The best reason to expect a positive coefficient is also the best reason not to interpret it. January-August equity moves change annualizers' installments and pass-through income, so they move X; they also move year-t realizations and Y. Toda and Walsh themselves note that the rich hold more stock, so prices and gains can drive top shares. In crash years (2001-02, 2008-09) both should fall together, and with under ten scored years those episodes may be the whole result. X would then be a slow, tax-filtered proxy for year-to-date market performance. That is perhaps forecast-useful, but it is not an inequality signal. Check (another role, since I may not read prices): partial out a year-to-date index return, and flag crash years before scoring.

## 7. Definitional quirks in Y

Piketty-Saez (NBER w8467) describe three variants. Only the one ranking by income including full realized gains changes membership. The study should confirm which variant the current file uses [unverified]. The gap mixes re-ranking of gain-heavy units into the top, the gains-inclusive denominator, and gains of a fixed group. Recent-year estimates are projections from IRS filing-season statistics, revised when final SOI data arrive. High-income filers use extensions heavily, so preliminary errors plausibly correlate with gains (Saez 2015 notes). Bias: X could earn positive weight by correcting L's preliminary error rather than forecasting year t. Checks: fix the Y vintage in advance; record whether L is preliminary at each origin.

## 8. Small sample and regime

The setup has about 17 rows, 8-10 scored years, and collinear regressors (G enters X). One year can set the sign. Payment technology, the SECA estimation practice and tax rates (2003, 2013) all changed, and the safe-harbor percentage was altered around 2000-2002 [unverified]. Stability is unlikely. Ridge pushes C toward B, so any C-over-B margin will be small and noisy. Report leave-one-year-out signs alongside the scores.

## What would defeat the interpretation

- An X coefficient ≤ 0, or a sign flip when any single year (especially 2009 or 2013) is dropped.
- X strongly correlated with April-based prior-year growth or with X(t-1), and adding that proxy removes C's gain.
- Signal that vanishes after netting MTS footnote reallocations or using Other+SECA.
- C beating B only through crash years, or only while L is preliminary.

A robust positive result would mean only that mid-year nonwithheld payments relative to withholding help forecast a tax statistic that moves with realizations. It would not isolate current-year gains from market moves or retiming, would not show that inequality changed, and is not causal.

## Prior and pre-mortem

Prior (subjective): about 0.6 that the fitted X coefficient is positive; about 0.3 that C beats both B and carry out of sample with a margin surviving leave-one-out.

Pre-mortem: if C "wins," the likely finding is that two crash years did the work. If it loses, the likely culprits are the 2013 safe-harbor/NIIT spike and Q4 retiming in 2010 and 2012, with SECA corrections adding noise.

## URLs read

- https://mpra.ub.uni-muenchen.de/79009/1/MPRA_paper_79009.pdf
- https://www.irs.gov/faqs/estimated-tax
- https://www.irs.gov/node/40461 (Form 2210 instructions, current edition)
- https://www.ssa.gov/oact/ProgData/taxflow.html
- https://www.fiscal.treasury.gov/files/reports-statements/mts/mts0614.pdf (read from local copy top_income_nowcast/sources/raw/mts/mts0614.pdf)
- https://www.everycrsreport.com/reports/RS20250.html
- https://www.taxpolicycenter.org/taxvox/investors-respond-changes-capital-gains-tax-rates-less-you-think
- https://www.irs.gov/newsroom/questions-and-answers-on-the-net-investment-income-tax
- https://eml.berkeley.edu/~saez/w8467.pdf (methodology only)
- https://eml.berkeley.edu/%7Esaez/saez-UStopincomes-2015.pdf (methodology notes only)
