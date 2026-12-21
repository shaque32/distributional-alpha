# Does Wage Inequality Change Earnings Drift?

**For Shayan. Research round of 21 December 2026. Exploratory and unvalidated for trading. No outcome, price or return was opened.**

## Decision on page one

**Reject this implementation.** The hypothesis is untested, not refuted. The wage input is real and correctly timed, but under the frozen design it cannot reach the coverage gate with data published before 2024. That is a structural limit, not a missing download.

| First-page question | Answer |
|---|---|
| What did we recover? | Actual BLS cells for 11 vintages (May 2012 to May 2022), all-occupations row, hourly. Restaurants (722500): P10 $8.37 and P50 $10.86 in May 2018, so D = 0.2604; P10 $8.47 and P50 $11.42 in May 2019, so D = 0.2988. Nursing care (623100): D = 0.4177 (2018) and 0.4266 (2019). The May 2019 file was public at 10:00 a.m. ET on 31 March 2020. |
| Coverage after forming G | Strict comparability: G exists for only 3 vintages (2015, 2016, 2020), 830 industry-vintage cells, 3.00 usable years. Ignoring every coding and method break: 8 vintages, 1,998 cells, 7.76 years. Both fall short of 8 years. |
| How much does the gap move? | Within-industry movement is 1.1% (2012 to 2016) and 1.9% (2017 to 2020) of the variance of D. The rest is persistent industry difference. G has a standard deviation of 0.024 to 0.039 log points. |
| What could we buy? | One fully traced qualifying event (Target, Q2 2021) and one more (Ensign, Q2 2021), two exclusions, a $15.62 fractional position, and a 20-session holding window with exact dates. |
| How much evidence is there? | 3 independent wage releases (strict) or 8 (lenient). Firm disclosures, affordable positions and years to 1,000 qualifying bets are **unmeasured** because the historical issuer universe was not built (see Section 2). |
| What does inequality change? | **Unmeasured.** No authorization covers scoring this study, so paired forecast errors, changed positions and incremental net dollars were not computed. |
| What would change my mind | A pre-2024 industry lower-tail wage series with at least 8 comparable annual releases. Alternatively, a written BLS statement that the 2017 and 2021 breaks leave the 4-digit all-occupations P10 and P50 comparable, plus a built event calendar that shows at least 1,000 bets whose S × G variation is not dominated by 8 shared release dates. |

Every number in this report is printed by `code/director_calcs.py`. The output is in `out/director_calcs_output.txt`.

---

## 0. Audit of the last report (one page)

**Rejection history.** The previous test interacted company news with a national household survey gap. This round interacts operating-income change with an industry wage gap. The input, the population and the variation are different, so it is not an equivalent test. Dollar General and every rejected strategy stayed closed. I did not search again for the survey workbook.

**Facts and assumptions, separated.**

1. *Missing subgroup values.* The status is **unavailable in the dated sources verified**. The New York Fed's 2016 post describes income charts and lagged microdata. That does not show the exact delinquency series was public at each decision date. Survey fieldwork started in 2013 and public reporting started in 2014. Those are different dates and only the second can gate a trade.
2. *Independent evidence.* A monthly survey supplies at most 12 new readings a year. Company disclosures are separate, genuinely fresh information. An interaction uses both, but repeated firms observed under the same macro reading do not create new macro experiments.
3. *Capacity.* Twelve 20-session positions a year average 0.96 positions open at once. Splitting $250 across positions spreads risk. It does not add dollars at risk, remove common shocks or make fractional execution free.
4. *Profit.* 12 × $250 × 2% = $60. This is an illustration under constant reinvestment. It is not a forecast and not an upper bound.

**Disclosure leads, verified from EDGAR.** The document date and the first moment a trader could know are different things.

| Lead | What the document contains | When it was first knowable |
|---|---|---|
| Target Q1 2019, 8-K Exhibit 99 | Transactions +4.3%, average transaction amount +0.5%. Operating income $1,135M vs $1,041M; revenue $17,627M vs $16,781M. | 8-K accepted 22 May 2019 at 06:49:21 ET, before the open. Earlier wire release not checked. |
| Lowe's Q1 2019, Form 10-Q | Comparable transactions +2.2%, comparable average ticket +1.3%, comparable sales +3.5%. | 10-Q accepted 3 June 2019 at 08:05:24 ET. That is the latest possible date. Whether the earlier earnings release carried the split is **unmeasured**. |
| Home Depot Q1 2022, Form 10-Q | Comparable transactions −8.4%, comparable average ticket +11.2%. | 10-Q accepted 23 May 2022 at 17:52:20 ET (filing date 24 May). The earlier earnings release is **unmeasured**. |

All three figures match the leads. Two of the three were confirmed only in 10-Qs filed weeks after earnings. These remain audit leads, not proof of coverage or tradability.

---

## 1. Recovering wage inequality

**First decision: yes, the lower tail is observable by industry and dated.** The BLS national industry files (`oesm{yy}in4.zip`) downloaded intact for May 2012 to May 2022. I used the four-digit file, the all-occupations row (00-0000), hourly P10 and median, and no occupational averaging. May 2023 was excluded because it was released in 2024.

**Source cross-check.** The May 2019 restaurant row reproduces the published page: 10,816,680 jobs and a median of $11.42. The file also gives P10 = $8.47.

**Timing.** All 11 national news releases were retrieved and each states 10:00 a.m. Eastern. Release dates run from 29 March 2013 (May 2012) to 25 April 2023 (May 2022). The internal file dates in every ZIP fall before the matching release, and none fall after it. So the hosted files show no sign of later revision. That is consistent with release-day content but does not prove byte identity.

**Eligibility example.** On 14 February 2020 the eligible restaurant observation is May 2018 (public 29 March 2019). The May 2019 observation becomes eligible only at 10:00 ET on 31 March 2020.

**Four consecutive releases, restaurants.**

| Window | Latest D | Mean of prior three | G | First usable |
|---|---|---|---|---|
| 2012 to 2015 (strict) | 0.1410 | 0.1404 | 0.0006 | 30 Mar 2016 |
| 2017 to 2020 (strict) | 0.3375 | 0.2580 | 0.0795 | 31 Mar 2021 |
| 2016 to 2019 (crosses NAICS 2017 break) | 0.2988 | 0.2170 | 0.0819 | not allowed under strict rule |

**Breaks that the history rule must respect.**
- *NAICS 2017.* The May 2017 release states all six panels were mapped from 2012 to 2017 NAICS. Published four-digit rows fell from 290 to 250. Target's industry, for example, moved from 452100 and 452900 to a combined 452000.
- *MB3.* The May 2021 release introduced model-based estimation. May 2022 added wage-processing updates and moved to NAICS 2022 (247 rows).
- *Overlapping panels.* Each vintage pools six semiannual panels over three years, and adjacent vintages share four of them. Only a third of each vintage is new sample, so year-to-year changes in D are partly smoothing and partly sampling noise.
- *Wage intervals.* Responses without point wages are placed into 12 intervals. Tips are included. P10 for low-wage industries therefore sits close to legal minimums: 109 of 290 industries had P10 at or below $9.25 in 2012.

**Coverage of G (industries with four comparable consecutive vintages).**

| Rule | Vintages with G | Cells | Usable years | Development / holdout |
|---|---|---|---|---|
| Strict | 2015, 2016, 2020 | 830 | 3.00 | 2.10 / 0.90 |
| Lenient (all breaks ignored) | 2015 to 2022 | 1,998 | 7.76 | 5.43 / 2.33 |

**Within-industry variation.** Inside each strict regime, after removing industry and year means, D varies with a standard deviation of 0.0175 (2012 to 2016) and 0.0215 (2017 to 2020). The industry means vary with a standard deviation of 0.167 and 0.155. Persistent industry differences carry 98% to 99% of the variance. The S × G term therefore runs on a thin slice of the signal.

**Independent check, national weekly earnings.** BLS Table 5 (Q2, full-time workers 16 and over) verified: P10 $426 to $454, P50 $876 to $908, P90 $2,112 to $2,270. P10 grew 6.57% and P50 grew 3.65%, so P50/P10 fell from 2.0563 to 2.0000. P90 grew 7.48%, faster than P10, so P90/P10 rose from 4.9577 to 5.0000. The lower half compressed while the top pulled away. These national weekly figures were not substituted for industry hourly pay.

---

## 2. Event calendar and real bets

**The historical universe was not built. That is the main gap in this section.** SEC EDGAR requires automated clients to declare a contact email in the User-Agent. The bulk index refused an undeclared client (HTTP 403). I would not send your personal email to an outside service without your explicit approval. Individual documents were read one at a time. The exact missing fact is: **the count of domestic nonfinancial issuers with a timed Item 2.02 release in each strict-G window**, built from the quarterly EDGAR form indexes. Once you approve a contact string, that index can be built.

**Traced events.** EDGAR acceptance times are in Eastern time.

| Event | Industry and vintage | S | D, G | Signal frozen | Entry open | Exit close | Status |
|---|---|---|---|---|---|---|---|
| Target Q2 2021 (8-K accepted 18 Aug 2021, 06:49) | 452000; May 2020 | 0.00727 | 0.2993, 0.0330 | 18 Aug 2021 | 19 Aug 2021 | 16 Sep 2021 | Qualifies |
| Ensign Q2 2021 (accepted 28 Jul 2021, 16:11) | 623100; May 2020 | 0.01611 | 0.4363, 0.0163 | 29 Jul 2021 | 30 Jul 2021 | 26 Aug 2021 | Qualifies, with flag |
| Target Q1 2019 (accepted 22 May 2019, 06:49) | 452000; May 2018 | 0.00560 | 0.2684, none | 22 May 2019 | 23 May 2019 | 20 Jun 2019 | Excluded: G undefined, since 452000 has fewer than 4 comparable vintages |
| Darden Q1 FY2017 | 722500; May 2015 | 0.01606 | 0.1410, 0.0006 | — | — | — | Excluded: release timestamp not resolved, and prior-year figure is "as reclassified" |

*Target Q2 2021 traced in full.* The issuer is CIK 27419, and SIC 5331 appears on the filing header. Under the 2017 NAICS manual it falls in 4522 or 4523, both inside BLS aggregate 452000. Operating income was $2,467M against $2,300M, on prior-year revenue of $22,975M. The release mentions updated guidance but no preliminary figures. The May 2020 wage vintage (P10 $9.63, P50 $12.99) was public on 31 March 2021. The holding period skips Labor Day.

*Ensign flag.* The release says Q2 2021 includes no CARES Act Provider Relief Fund benefit. The prior-year quarter's treatment was not verified. If it included relief funds, S is not comparable and the event is excluded.

**Mapping ambiguities.** Target spans department stores and supercenters, which is resolved only because BLS publishes the combined 452000 row. Franchise labor, overseas payroll and outsourcing were not examined beyond these issuers. Exclusion rules are frozen in the specification.

**Three counts.**

| Count | Value |
|---|---|
| Distinct wage releases supplying G | 3 (strict) or 8 (lenient), one national date each |
| Industry-vintage G cells | 830 (strict) or 1,998 (lenient) |
| New firm disclosures per year | **Unmeasured** (universe not built) |
| Fundable positions | **Unmeasured.** At 200 a year, 16 would be open on average, at $15.62 each under the $250 cap |
| Years to 1,000 qualifying bets | Raw positions at 200 a year take 5.0 years. For the S × G claim the wage variation repeats across all firms in an industry for a full year, and every industry updates on the same date. Effective independent wage information is therefore closer to 3 or 8 dates than to 1,000. |

**Dependence.** Target and Ensign already overlap from 19 to 26 August 2021. Earnings seasons bunch, so the 16-position average understates peak demand on the $250 cap. Common market, sector and release-date shocks hit every position at once.

**Order and execution.** A $15.62 position requires fractional shares. Whether a fractional order can receive the official opening price was not verified, because that requires a broker account, which is outside this round's boundary. Executability at the opening price is **unmeasured**.

---

## 3. What wage inequality would add (design only)

**Mechanism (labor economist pass).** A wider gap below the median at a fixed median means a lower P10 relative to typical pay. That points to more low-wage, high-turnover staffing. In those industries a change in operating income may persist longer, because labor costs reprice slowly and in steps (annual minimum-wage changes, wage contracts). Investors anchored on seasonal patterns may underreact. The predicted sign of S × G is positive and frozen.

**The opposite case.** A widening gap can also mean the median rose while the floor stayed put, which signals labor tightness for mid-skill staff and faster margin compression. That would shorten drift.

**What G actually measures.** G is negatively correlated with the change in ln P10 (−0.41) and positively correlated with the change in ln P50 (+0.47). Both legs contribute about equally. In 2012, P10 sat at or below $9.25 for 109 of 290 industries, so minimum-wage law changes move G directly.

**Rival explanation (strongest).** Ordinary drift varies by industry, size and trading cost. Bhushan (1994, *Journal of Accounting and Economics* 18:45 to 65) finds drift rises with trading costs. Low-wage industries also tend to hold smaller, less liquid issuers, and G's correlation with W changes sign across vintages (+0.23 in 2015, −0.05 in 2016, −0.31 in 2020). Industry slopes on S in Model B absorb persistent differences. With only 1% to 2% of D's variance left inside industries, any C − B gain would be hard to separate from noise. The labor-intensity diagnostic is specified but not run.

**Frozen comparison.** B uses S, W, S × W, industry intercepts and industry slopes, plus controls. C adds G and S × G. The diagnostic drops only S × G. Ridge uses λ = 10, warm-up 250, and identical eligibility for both models. One version, one trial.

---

## 4. Incremental profit

**Not scored.** No documented authorization covers this study, data and version. `guard.load_returns()` refuses without a hash-matched authorization record, refuses any 2024 date, and refuses the final 30% holdout even when authorized.

**Planning arithmetic, with stated assumptions.**
- *Minimum detectable improvement.* At t = 2, the per-position C − B difference must exceed 2σ/√N. With a 20-session σ of 8% (an assumption) and 1,000 independent paired differences, that is 0.51% per position. On a $15.63 position that is $0.079, or $15.81 a year at 200 positions. With N = 200 it is 1.13%, or $35.36 a year.
- *Break-even cost.* A forecast edge e trades only if the round-trip cost is below e ÷ 1.5. For e = 0.50% that is 33.3 basis points.
- *Coverage gate.* Even ignoring every break, 7.76 years is below 8. The development span after the 30% holdout is 5.43 years. The 1,000-independent-bets route fails for the wage claim, because S × G variation rests on 3 to 8 shared release dates.

So a positive C − B result could not clear the gates on this input, and incremental dollars would be on the order of tens of dollars a year even if it did.

---

## 5. Decision

**Reject this implementation.**

Three facts decide it:
1. G exists for 3.00 comparable years before 2024. It reaches 7.76 years only if every break is ignored.
2. Within-industry movement is about 1% to 2% of the variance of D.
3. The wage claim rests on 3 to 8 national release dates.

The result is not a finding that wage inequality has no effect. It says that this measure, at annual frequency, cannot test the effect inside the gates.

**What would change my mind.** A dated, pre-2024 industry lower-tail wage series with at least 8 comparable releases, or with sub-annual releases. Second-best: written BLS guidance that the 2017 and 2021 breaks leave the 4-digit all-occupations percentiles comparable, plus a built calendar that shows enough independent variation in S × G.

**Referee's strongest objection.** Because adjacent vintages share four of six panels, most of G is mechanical smoothing and sampling noise. A forecast improvement from S × G would be indistinguishable from industry-level drift differences already in Model B.

---

## Appendix A. Source and rights ledger

| Source | Use | Rights and automation |
|---|---|---|
| BLS OES/OEWS `oesm12in4.zip` to `oesm22in4.zip` (bls.gov/oes/special-requests) | Wage cells | US government statistical release; the BLS copyright page was not fetched. BLS terms say it "reserves the right to block robots that do not contain information that can be used to contact the owner". A browser-style client was refused (403); a plain research agent without contact details was served. Eleven files were fetched with 2-second spacing. SHA-256 for 2016 to 2019: 7a205e37…, 0623dabc…, 8967869a…, 384b7dff…. |
| BLS news releases ocwage_*.pdf (11) | Release timestamps and method notes | Same as above. |
| BLS wkyeng 17 Jul 2018 and 17 Jul 2019, Table 5 | Arithmetic check | Same as above. |
| SEC EDGAR documents and index pages (12 reads via fetch tool) | Event timing and fundamentals | Public filings. Bulk index access requires a declared contact; this was not done. |
| Census 2017 NAICS Manual | Industry mapping | Public. |
| Bhushan (1994), ScienceDirect abstract page | Cost evidence | Abstract only. |

No Kalshi data, restricted household records, prices or returns were used.

## Appendix B. Frozen specification and trials

`FROZEN_SPEC.md`, SHA-256 `a07a3b1f85861cd6d94e4a98a6cfd7c528a6a362cbf8578d71b49d50faba3dbc`. `TRIALS.csv` records one trial (strict regime, C vs B), frozen and unscored. The lenient regime is counted for coverage only and may not be scored as a second version.

## Appendix C. Code, run commands, tests

```
python3 -I code/wage_panel.py <dir with oesm12in4.zip..oesm22in4.zip> data/wage_panel.csv
python3 -I code/director_calcs.py > out/director_calcs_output.txt
cd code && python3 -m pytest -q tests      # 20 passed
```

Modules: `wage_panel.py` (cells, availability, G by regime), `tradecal.py` (rule-based NYSE sessions, sealed from 2024), `events.py` (timing to exit and wage join), `model.py` (B, C and diagnostic designs; expanding ridge), `ledger.py` (paired cash ledgers and caps), `guard.py` (blocks outcomes). The tests use the verified cells, hand-counted exit dates and synthetic identities only.

## Appendix D. Agent contributions and failures

- **Roles.** One Claude Opus 5.5 session ran every role as a separate pass: wage auditor, market researcher and referee first, then economist, rival and developer. No subagents were launched. The requested Sonnet and Fable roles were substituted by Opus 5.5.
- **Lookups.** About 49 distinct lookups, failures included.
- **Failures.**
  - The first BLS download attempt was refused (403).
  - The EDGAR company browse page is disallowed by robots.txt.
  - The EDGAR full index requires a declared contact.
  - Darden's 8-K was not located.
  - The Lowe's and Home Depot earnings-release dates were not verified.
  - The Ensign prior-year comparability was not verified.
  - The historical universe was not built.
  - Opening-auction fractional execution was not verified.
