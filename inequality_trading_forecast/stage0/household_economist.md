# Stage 0 memo: Household Economist

Question: can the distribution of household income, wealth or liquidity improve a forecast of a specific asset return for a $3,500 long-only US account?
Scope: mechanisms only. No asset returns or strategy performance were looked at or computed. Claims marked "unverified" come from prior knowledge and were not confirmed in this session.

## What the two directive leads look like after checking

**Lead 1, forced selling by poorer households: not supported as stated.** Hoopes et al. (Economic Journal 2022) use US tax-return data on stock sales in 2008-9 and find the extra selling after the turmoil was concentrated in the top 1% and top 0.1% of income, retirees, and the top of the dividend-income distribution. After Lehman, the top 0.1% sold $1.7 billion more than the bottom 75%. Two limits: the data are taxable sales reported to the IRS, so they are gross sales, not net flows (purchases and, to my understanding, retirement accounts are not seen; unverified from the text). So the paper says who traded, not who was a net seller. Either way, "low liquidity households dump stock" is the wrong starting point: they hold little stock to dump.

**Lead 2, scheduled subgroup release: exists, with limits.**
- Core SCE: monthly since June 2013, about 1,200 household heads, rotating panel. Includes household financial situation, spending growth expectations and probability of debt delinquency. The NY Fed states results are reported overall and by age, education, gender and income. The exact three brackets (<$50k, $50-100k, >$100k) are what I recall from the chart data file: unverified this session.
- Credit Access Survey: every four months (Feb/Jun/Oct), fielded since Oct 2013, data from Feb 2014. I recall the public charts split by age and credit score rather than income: unverified.
- Household Spending Survey: every four months (Apr/Aug/Dec), since Dec 2014, first published Feb 2019. The page did not show an income split; chart data needs checking.
- Microdata lag: 9 months (core, Credit Access), 18 months (Spending). So only the published chart-data subgroups are usable in real time.
- A subgroup of roughly a third of 1,200 respondents is noisy. Any signal needs smoothing, and history is about 13 years.

## Mechanisms

### M1. Two-speed consumer: the gap, not the level, sorts winners
Path: low-income households have no buffer, so a squeeze cuts their spending at once; high-income households keep spending. Aggregate spending holds. Revenue shifts between firms with different customer income mixes. Analysts anchored on the aggregate miss on both sides. Prices adjust around the next one or two earnings seasons. Exit: after the second earnings season, or when D mean-reverts.
- D = SCE mean probability of missing a minimum debt payment, <$50k minus >$100k (3-month average). U = the overall SCE series.
- Prediction: when U stays fixed and D widens, I expect a basket of firms selling mainly to high-income households (premium travel, luxury, premium card networks) to outperform cash over 3-6 months, because low-income households cut spending while high-income households do not, and the stable aggregate hides the transfer.
- Opposite case: a widening D can be the first stage of a general downturn (stress moves up the income scale with a lag), in which case the premium basket falls too. Persistent D means permanent customer loss, not temporary pressure.
- Falsifier: in SCE history, changes in D at fixed U do not precede relative revenue surprises between high- and low-income-customer firms; or the D series is indistinguishable from sampling noise.
- Type: widening gap interacted with a fixed exposure (customer income mix). Note: the long leg must not be built from store footprints or consumer lenders (excluded).

### M2. Tax-timed selling by the top (the reverse of the working hypothesis)
Path: equity ownership is concentrated at the top (Fed DFA, quarterly since 1989 Q3, by wealth and income group). These households can wait in general but face fixed tax dates: year-end loss harvesting and April payments on realized gains. Sales are concentrated in thinly traded assets held mostly by wealthy individuals (closed-end funds, municipal funds). Buyers demand a discount; it closes after the date.
- D = top 1% share of corporate equities and mutual fund shares (DFA). U = total household holdings of the same.
- Prediction: when U stays fixed and D widens, I expect a diversified municipal closed-end fund basket to underperform cash in the weeks before year-end and outperform in January, because more of the holding sits with tax-sensitive sellers.
- Opposite case: more concentrated holders have deeper pockets and harvest less under pressure; the seasonal is known and may be gone.
- Falsifier: discount seasonality does not scale with concentration or with the size of prior-year losses.
- Type: rising share at the top (slow, quarterly, lagged). D moves too slowly to time anything; the calendar does the work, so the inequality content is weak.

### M3. Refund-season liquidity pulse
Path: low-income filers receive large refundable credits in a narrow late-February window (unverified: statutory hold on EITC refunds until mid-February). Cash-poor households spend or speculate at once. A published paper reports stimulus payments raised retail Bitcoin purchases (unverified citation: Divakaruni and Zimmerman). Small retail-dominated assets could see a short demand pulse.
- D = share of refund dollars going to refundable-credit filers (IRS filing-season statistics). U = total refunds.
- Prediction: when U is fixed and D rises, I expect a spot Bitcoin ETF to outperform cash over the 2-4 weeks after refunds begin.
- Opposite case: constrained households pay down debt; the dollar amount is tiny against crypto volume; fully anticipated dates should already be priced.
- Falsifier: no retail-flow response on refund dates in published flow data.
- Type: fixed exposure to a scheduled cash shock. Not a widening-gap test.

### M4. Hardship withdrawals from retirement plans
Path: illiquid households take 401(k) hardship withdrawals, plans sell fund units. Rejected: the dollars are trivial against fund size, sales are spread across index funds, and there is no identifiable counterparty discount. Listed only to close it off.

## Ranked shortlist
1. **M1** (SCE income gap at fixed aggregate -> customer-mix earnings transfer). Only candidate with a scheduled, public, inequality-specific D and a matching U. Main risks: subgroup noise, 13 years of data, and the exposure definition drifting toward excluded ideas.
2. **M2** (tax-timed selling by the top). Consistent with Hoopes et al. on who actually sells, but D is slow and the effect is a calendar pattern.
3. **M3** (refund pulse). Testable dates; weak economics.
4. **M4** rejected.

Honest prior: M1 is worth one pre-registered test; none of these is likely to survive costs in a $3,500 account.

## Sources
- https://researchonline.lse.ac.uk/id/eprint/117631 : Hoopes et al., Economic Journal 2022; who sold (top 1%, top 0.1%, retirees, top dividend earners); $1.7bn figure.
- https://www.nber.org/papers/w22209 : NBER WP 22209 citation only (abstract not retrieved).
- https://www.newyorkfed.org/microeconomics/sce/sce-faq : SCE start (June 2013), sample (~1,200), module schedules and first-fielded dates, microdata lags.
- https://www.newyorkfed.org/microeconomics/databank : SCE series list, monthly since June 2013; reported by age, education, gender, income; Credit Access from Feb 2014, Spending from Dec 2014.
- https://newyorkfed.org/microeconomics/sce/household-spending : Spending survey series and downloads; no income split shown in page text.
- https://www.federalreserve.gov/releases/z1/dataviz/dfa : DFA quarterly since 1989 Q3; groupings by wealth percentile, income, age, generation, education, race.
- https://fred.stlouisfed.org/series/WFRBSDEB50 : existence of DFA deposit-share series by wealth group on FRED (search result only, not opened).
