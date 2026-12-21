# Survey auditor memo: NY Fed SCE "probability of missing a minimum debt payment"
Accessed 2026-12-21 (fetch tool returned some stored copies, noted). Exploratory research, not trading advice.

## (i) Verdict on the first decision: NO
Not reconstructable from what I could reach. First exact missing cell: L (lowest income bracket, under $50,000) mean for July 2019 (Aug 12 2019 release). The release says only that the increase "was most pronounced for respondents under the age of 40 and those with household incomes under $50,000." No group level is printed. H (over $100,000) is also missing for every month examined. U and the preceding-month U are recovered (below), but D, dD cannot be computed. dU is computable.
Measurement vs availability: none of my routes even established measurement of L/H pre-2024. A later reconstruction from microdata (or the current chart workbook) would establish measurement only, not what was public at each date.

## (iii) Recovered numbers (all aggregate U, all-respondent mean)
| Ref month | Release date | U | Prior | URL | Exact quote |
|---|---|---|---|---|---|
| Jun 2019 | (not fetched) | 10.6% | | via Aug 12 page | "a series low of 10.6% in June" |
| Jul 2019 | 2019-08-12 | 11.7% | 10.6% | https://www.newyorkfed.org/newsevents/news/research/2019/20190812 | "...increased... from a series low of 10.6% in June to 11.7% in July", 12-mo avg 11.9% |
| Aug 2019 | 2019-09-09 | 11.1% | 11.7% (Jul) | https://www.newyorkfed.org/newsevents/news/research/2019/20190909 | "average perceived probability of missing a minimum debt payment over the next three months", 12-mo avg 11.9% |
| Sep 2019 | 2019-10-15 | 12.6% | 11.1% (Aug) | https://www.newyorkfed.org/newsevents/news/research/2019/20191015 | "increased to 12.6%... from 11.1% in August, exceeding its trailing 12-month average of 11.8%." Group text: "The increase was broad-based across age and income groups." No group numbers. |
| Oct 2019 | 2019-11-05 | 11.6% | (director-verified) | https://www.newyorkfed.org/newsevents/news/research/2019/20191105 | per director |

Reconciliation: Sep 2019 12.6% to Oct 2019 11.6% is exactly -1.0 point (dU = -1.0), consistent with the claimed monthly change. Note the Oct 2019 prior-month is 12.6% as first published; I did not verify whether Nov 5 text restates Sep. Also note Aug 2019 prior-month (Jul) was shown as 11.7%, same as first published, so no revision seen in these three pairs. The 12-month average moved 11.9 to 11.8 between releases, which is not itself evidence of revision.
Chain of releases pre-2024 with page-per-month: URL pattern /newsevents/news/research/YYYY/YYYYMMDD (found for Jan 14, Feb 11, Apr 8, Jun 10, Jul 8, Aug 12, Sep 9, Oct 15, Nov 5 2019).

## (ii) Definitions
| Item | Definition | Source quote |
|---|---|---|
| U | All-respondent mean perceived probability (0-100%) of missing a minimum debt payment over the next three months | Press releases: "average perceived probability of missing a minimum debt payment over the next three months". Glossary (Chart 16) per fetch summary: respondents give percent chance of being unable to make one debt payment over next three months (cards, auto, student, mortgage, other); a single point prediction; chart reports the mean, not median. Exact question wording NOT confirmed (fetch summary was a paraphrase). |
| L | Mean for lowest bracket: household income under $50,000 (past 12 months) | Glossary demographics section: three groups, under $50,000, $50,000-$100,000, over $100,000. The glossary does not state that Chart 16 is split by them; press releases use "household incomes under $50,000". |
| H | Mean for household income over $100,000 | same; Armantier et al. EPR 2017 Table 3 uses "$100,000 or more" |
| D | L - H (definition by director; not published) | n/a |
| dD, dU | month-over-month change in D, U | n/a |
Notes: Statistic is a mean (a Liberty Street post of 2023-10-18 uses "median probability... 11.3 percent", a different statistic; do not mix). Perceived probability is an expectation, not actual default or delinquency. Glossary: no smoothing described for this chart; missing handling not stated there. EPR 2017 says weights use income, education, region, age (RIM weighting, ACS targets); FAQ says statistics are weighted to the US population of household heads. EPR: "do not delete or recode outliers". Panel: respondents "participate in the panel for up to twelve months" (FAQ); about 300 new and 1,100 repeat per month (EPR 2017); 2019 releases say about 1,300 household heads. Date convention: reference month is the fieldwork month ("capture consumers' expectations throughout a given month", FAQ); publication is the following month. Revisions: not covered in FAQ, glossary or EPR.

## Release calendar
Releases observed: Aug 12, Sep 9, Oct 15, Nov 5 2019 (Mon, Mon, Tue, Tue). Jan 14, Feb 11, Apr 8, Jun 10, Jul 8 (Mondays). So typically a Monday around the 8th-15th of the following month, not a fixed rule. Nov 5 2019 was early (director: page says it came out then rather than the scheduled date). https://www.newyorkfed.org/microeconomics/calendar.html describes itself as "A calendar of forthcoming CMD report and survey releases" and showed no SCE dates in the stored copy; no pre-2024 dated calendar found. Release time of day not established.

## Measurement uncertainty
No published standard errors for this series found. EPR 2017 reports no standard errors and no subgroup sample sizes (overall N 3,853 in Tables 1-2; Table 3 gives only SDs of monthly sample proportions). No subgroup n for under-$50k or over-$100k found. No SE is constructed here.

## (iv) Route log
| Route | URL | Accessed | Result | Failure |
|---|---|---|---|---|
| Glossary PDF | .../FRBNY-SCE-ChartGlossary.pdf | 2026-12-21 | definitions (stored copy 2026-10-15) | no exact question text, no weights/missing detail for Chart 16; current version, not dated pre-2024 |
| FAQ | /microeconomics/sce/sce-faq | 12-21 | panel, weights, microdata lag | no income brackets, revisions, SEs |
| (a) Dated press releases | 20190812, 20190909, 20191015 | 12-21 | U values only | group numbers never printed; Oct 15 says only "broad-based across age and income groups" |
| (b) Liberty Street | 2013/12 intro post; 2023/10 health of consumer; search | 12-21 | all-respondent only (13-17% range, 2013; median 11.3, 2023) | no group means for this question; 2013 income split is for spending |
| (b) EPR 2017 Armantier | epr_2017_survey-consumer-expectations_armantier.pdf | 12-21 | design/weights | no debt-payment content |
| (c) Archived workbook | web.archive.org/web/2020*/...frbny-sce-data.xlsx | 12-21 | | SITE_BLOCKED (one attempt used) |
| (d) News with exact group numbers | search (one query) | 12-21 | results all 2024 (Fortune, CNN, money.com etc.) | outside seal; not opened; no pre-2024 hit |
| (e) Microdata | /sce/sce-microdata, /sce/sce-data-terms | 12-21 | | both "Page Not Found"; coverage start and terms not stated by me. FAQ only: core survey microdata "posted with a nine-month lag", other modules eighteen months, "publicly available for download" |
| Calendar | /microeconomics/calendar.html | 12-21 | empty | no SCE dates, no archive |
| Current chart workbook | not downloaded | | by rule | n/a |

## (v) Rights table
| Source | Automated access | AI processing | Storage | Reuse |
|---|---|---|---|---|
| newyorkfed.org content (https://www.newyorkfed.org/privacy/termsofuse; stored copy 2026-10-26) | allowed "manually or through an automated process or device, provided your access does not have the effect of disabling" the site | not stated | "Download, store, and use Content in any format or media" | "Copy and distribute the Content in any format or media"; "Modify and create derivative works" (label modifications, do not attribute to NY Fed); attribution "(c) [year] Federal Reserve Bank of New York. Content from the New York Fed subject to the Terms of Use at newyorkfed.org."; blog posts distributed regularly/serially need a separate written license |
| SCE microdata | not stated (terms page not found) | not stated | not stated | not stated |
| Liberty Street posts | as above; blog serial distribution carve-out | not stated | as above | as above |
Caveat: terms were read via fetch summaries, not verbatim page text; recheck before relying.

## Suggested next step (not done)
The decisive missing input is any pre-2024 dated artifact printing L and H. Candidates not reached: the SCE chart PDFs/workbook vintages (archive blocked), and the microdata, whose terms and coverage must be read from a working page first.

## (vi) Lookups used: 19 of about 22 (WebSearch 5, WebFetch 14).
