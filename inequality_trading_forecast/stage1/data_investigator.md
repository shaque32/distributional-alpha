# Data investigator report: SCE delinquency-expectation gap x DG/DLTR earnings
Accessed 2026-12-20. Seal respected: no SCE workbook/microdata opened, no prices, no earnings results read. Web content treated as data. Fetch tool returns summarized text (small model), so quotes are as relayed; re-verify critical ones by direct read.

## 1. SCE series
- Name: "Probability of missing a minimum debt payment over the next three months" (SCE Chart 16 "Debt delinquency"). Landing page calls it "average perceived probability of missing a minimum debt payment over the next three months".
- Statistic: MEAN across respondents' point predictions (Chart Guide). Not median.
- Income split: Chart Guide defines three groups by household income past 12 months: <$50k, $50-100k, >$100k; ~50/30/20% of sample in Dec 2013, "may vary slightly over time". WHETHER the delinquency chart is split by income and SINCE WHEN: NOT CONFIRMED (landing page meta says charts report by age, geography, income, education, numeracy; start date of income series not found; 3 routes tried: landing page, Chart Guide, FAQ). Core survey launched June 2013.
- Chart data file: frbny-sce-data.xlsx ("Chart Data"), https://www.newyorkfed.org/medialibrary/interactives/sce/sce/downloads/data/frbny-sce-data.xlsx . Not downloaded. Contents beyond landing-page description not inspected (sheet layout unverified).
- Microdata (not opened): files 2013-16, 2017-19, 2020-24 and "latest"; released with 9-month lag for core survey (FAQ). Note microdata 2013-19 would be pre-2024 files but were not opened; director decides.
- Historical vintages of the chart workbook at dated URLs: NOT FOUND. Tried: landing page links (only a single current file), web search for archived copies, Wayback CDX query (tool blocked: SITE_BLOCKED), FRED/ALFRED search (no SCE delinquency series found). Wayback snapshots may exist but unverified. Contemporaneous press releases (dated URLs, e.g. /newsevents/news/research/2019/20191105) give the headline all-respondent value only, which acts as a vintage for U.
- Revisions/reweighting: SR800 (2016): weights via RIM on income, education, region, age (4/3/4/5 bins), targets from ACS updated yearly. Whether history is revised when targets update: NOT STATED in SR800, FAQ or Chart Guide. Treat as unresolved/possible; real-time vintage matters.
- Release time: monthly findings on "second Monday of every month", 11 a.m. with embargoed copy at 10 a.m. (2014 media advisory; zone not stated there, EST for launch). Current economic calendar lists SCE at 11:00 and states all times Eastern, "tentative and subject to immediate change". Actual dates deviate: Nov 2019 release was Nov 5 (moved up from Nov 12), Oct 2019 release was Oct 15. Press release pages carry no time stamp.
- Scheduling: forthcoming releases on https://www.newyorkfed.org/microeconomics/calendar.html (page text shows no dates; email alerts) and the economic-indicators calendar. Lead time of schedule publication: unverified.
- Precision: panel ~1,200-1,300 household heads/month (FAQ, SR800); 300 new + 1,100 repeat. Group-level n and standard errors NOT published in anything read; micro data would permit SEs (not opened). Income groups ~50/30/20% implies roughly 600/360/240 respondents/month (inference, unverified) so the >$100k mean is noisy.
- Terms of use (https://www.newyorkfed.org/privacy/termsofuse): access "manually or through an automated process or device" allowed if no interference; may copy, distribute and download/store content in any format for personal or business purposes with copyright notice and source identifier; redistribution must pass on the same terms; no implying NY Fed endorsement; blog posts not to be archived publicly. AI/ML processing: not addressed. Attribution form: "(c) [year] Federal Reserve Bank of New York. Content from the New York Fed subject to the Terms of Use at newyorkfed.org."

## 2. Do headlines already state the income split for this series?
- 2019-07-08 release (https://www.newyorkfed.org/newsevents/news/research/2019/20190708): all-respondent level and change only; income not mentioned in debt-payment text (income noted only for inflation).
- 2019-10-15 (…/2019/20191015): all-respondent level; next sentence says increase "broad-based across age and income groups" (no split values).
- 2019-11-05 (…/2019/20191105): all-respondent level only; income groups appear only for other variables.
- 2023-07-10 (…/2023/20230710): level and change; driver stated by education, not income.
- 2022 sample (20220908) was a dead URL; not a valid check. Conclusion: headlines do not state the income-group split for this series in the 4 checked; occasional vague income mentions. Implication: the D value is not in the press text; it would need the workbook.

## 3. DG and DLTR
- DG 10-K FY ended 1 Feb 2019 (https://www.sec.gov/Archives/edgar/data/29534/000155837019002383/dg-20190201x10k.htm): "the low and fixed income households often underserved by other retailers"; risk factor: "Many of our customers have fixed or low incomes and limited discretionary spending dollars." Also "shoppers from a wide range of income brackets".
- DLTR 10-K FY ended 2 Feb 2019 (https://www.sec.gov/Archives/edgar/data/0000935703/000093570319000024/dltr-2019x02x02x10k.htm): "Family Dollar primarily serves a lower than average income customer in urban and rural locations." "Dollar Tree serves a broad range of income customers in suburban locations." Caution: DLTR core brand is NOT low-income per its own text; DLTR owns Family Dollar (acquired 2015) so mixed exposure. Only the first 100k characters of each 10-K were read.
- Earnings timing: DG 8-K (accession 0001157523-19-002327) for Q3 FY2019 results: filing date 2019-12-05, accepted 07:06:16 (EDGAR index; zone presumably ET), period of report listed 2019-12-03 (index quirk), Items 2.02/7.01/9.01. Call time for DG Q4-2019 notice: 9:00 a.m. CT / 10:00 a.m. ET (so release pre-market). Explicit "before market open" wording: not found. DLTR: call 9:00 a.m. ET on the day, release timing not stated in the notice read; DLTR results 8-Ks exist (listed, not opened).
- Date-announcement examples (pre-2024): DG: BusinessWire 2020-02-20 "Announces Webcast of its Fourth Quarter 2019 Earnings Conference Call" for Mar 12, 2020 (https://www.businesswire.com/news/home/20200220005017/en/): 21 days ahead; time of day not given. For DG Q3 2019 the webcast notice URL appears to be BusinessWire 20191107005002 (date inferred from URL only; page content not retrievable, so the Nov 7, 2019 announcement date is UNVERIFIED). DLTR: 8-K Item 7.01 dated 2019-02-20 (https://www.sec.gov/Archives/edgar/data/935703/000093570319000012/a0220198kq4earningsconferenc.pdf); corporate page shows 7:30 am EST on 2019-02-20; call Mar 6, 2019 9:00 a.m. ET; 14 days ahead.
- EDGAR browse pages are robots-disallowed to this tool; used index pages only.

## 4. Execution ($3,500 account, zero commission)
- Fidelity: $0 commissions for online US stock trades; fractional trading for NMS-listed stocks and ETFs, min $1, dollar-based orders, no published eligible list (error if ineligible) (https://www.fidelity.com/trading/fractional-shares). DG/DLTR eligibility specifically: UNVERIFIED (both NYSE/Nasdaq-listed, so likely). Whole shares also feasible: $3,500 buys whole shares of either (prices not looked up).
- Quoted spread bp for DG/DLTR: UNVERIFIED (no source found; generic studies only).
- SEC Section 31: $20.60 per million dollars of sales from April 4, 2026 (was $0.00 through April 3, 2026) (https://www.sec.gov/rules-regulations/fee-rate-advisories/2026-2). Historical rates 2013-2023 not collected; needed for backtest.
- FINRA TAF: $0.000166/share on sales of covered equity, max $8.30/trade (Section 1 Schedule A footnote; year-applicability unclear: https://www.finra.org/rules-guidance/rulebooks/corporate-organization/section-1-member-regulatory-fees). Historical rates unverified.
- Settlement: standard cycle T+1 effective May 28, 2024; before that T+2 (https://www.sec.gov/exams/educationhelpguidesfaqs/t1-faq). For 2013-2023 history T+2 (T+3 before Sept 2017, from general knowledge, unverified here). Cash-account good-faith/freeriding issues for a same-capital re-entry: not investigated.

## 5. Dated decision timeline (DG Q3 FY2019)
Rule: enter at close two trading days before announcement day; exit at close of announcement day.
- Earnings announcement day: Thu 2019-12-05, results 8-K accepted 07:06 (pre-market); call ~10:00 a.m. ET. Venue: NYSE (DG listing; exchange not looked up in a source, unverified), regular session; pre-market release.
- Entry: close of Tue 2019-12-03 (the 2nd trading day before; Dec 4 is the day before). Earliest feasible order: market-on-close order on 2019-12-03 before ~3:50 p.m. ET (NYSE MOC cutoff, unverified); safer decision time: 2019-12-03 morning.
- Exit: close Thu 2019-12-05 (4:00 p.m. ET), market-on-close or just before.
- Earnings-date announcement: unverified for this quarter (inferred Nov 7, 2019 via URL; analogous lead of 21 days in Feb 2020). Required: date public before 2019-12-03 close: plausible but unproven.
- Latest SCE release public before decision: Tue 2019-11-05 (October survey), URL https://www.newyorkfed.org/newsevents/news/research/2019/20191105; time of day: scheduled 11:00 ET by convention, not stamped on the page (unverified). Moved up from Nov 12 per page.
- Previous SCE release ("previous value known"): Tue 2019-10-15 (September survey), https://www.newyorkfed.org/newsevents/news/research/2019/20191015.
- Predictor values (all-respondent U only, from the dated press text): Oct survey 11.6%, Sept survey 12.6% (the Oct 15 text compares to 11.1% for August). D (income gap) values: BLANK, not in headlines. Prices: BLANK.
- REJECTED observation: same DG Q3-2019 event using the November-survey SCE value, released Mon 2019-12-09 (https://www.newyorkfed.org/newsevents/news/research/2019/20191209, exists; second-Monday convention). It is public only after the 2019-12-05 exit, so it must not be used for this decision: reject (look-ahead). Related rule: schedule dates are "tentative"; in Nov 2019 the release moved earlier by a week, so a planned date must never substitute for the realized release date. Second rejection class: any quarter where the webcast/date notice is posted after the entry close.

## SOURCE AND RIGHTS LOG
| URL | Accessed | Supports | Rights note |
|---|---|---|---|
| https://www.newyorkfed.org/microeconomics/sce | 2026-12-20 | landing page, file names, links | NYFed ToU: store/copy ok with notice |
| https://www.newyorkfed.org/privacy/termsofuse | 2026-12-20 | automated access, storage, redistribution; AI silent | public terms |
| .../sce/downloads/glossary/frbny-sce-chartglossary.pdf | 2026-12-20 | mean, income groups | NYFed ToU |
| https://www.newyorkfed.org/microeconomics/sce/sce-faq | 2026-12-20 | sample, microdata lag, launch | NYFed ToU |
| https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr800.pdf | 2026-12-20 | weighting, sample, second Monday | Staff reports: no commercial distribution |
| https://www.newyorkfed.org/newsevents/mediaadvisory/2014/0107_2014 | 2026-12-20 | 11 a.m. release | NYFed ToU |
| https://www.newyorkfed.org/research/calendars/nationalecon_cal | 2026-12-20 | 11:00 ET, tentative | NYFed ToU |
| https://www.newyorkfed.org/microeconomics/calendar.html | 2026-12-20 | CMD calendar (no dates in text) | NYFed ToU |
| NYFed press releases 20190708, 20191015, 20191105, 20191209, 20230710 (path /newsevents/news/research/YYYY/) | 2026-12-20 | headline text, release dates | NYFed ToU |
| DG 10-K FY2018 (sec.gov link above) | 2026-12-20 | customer income | public filing |
| DLTR 10-K FY2018 (sec.gov link above) | 2026-12-20 | customer income | public filing |
| https://www.sec.gov/Archives/edgar/data/29534/000115752319002327/0001157523-19-002327-index.htm | 2026-12-20 | filing date/time only | public; results docs not read |
| https://www.businesswire.com/news/home/20200220005017/en/ | 2026-12-20 | DG date announcement | press release, check BW terms |
| DLTR 8-K pdf + corporate.dollartree.com press release (links above) | 2026-12-20 | DLTR date announcement | public |
| https://www.fidelity.com/trading/fractional-shares | 2026-12-20 | fractional, $0 comm | marketing page |
| https://www.sec.gov/rules-regulations/fee-rate-advisories/2026-2 | 2026-12-20 | Sec.31 rate | public |
| https://www.finra.org/rules-guidance/rulebooks/corporate-organization/section-1-member-regulatory-fees | 2026-12-20 | TAF | public |
| https://www.sec.gov/exams/educationhelpguidesfaqs/t1-faq | 2026-12-20 | T+1 | public |

## Lookup count
About 34 tool lookups (WebFetch/WebSearch), incl. 6 failures or empty (EDGAR browse blocked, Wayback blocked, BusinessWire listing pages x3, 2022 press release dead URL). Unresolved: income-split start date for delinquency series; workbook vintages; revision policy; group SEs; DG/DLTR fractional eligibility and spread; Q3-2019 DG date-announcement date; historical Sec.31/TAF rates.
