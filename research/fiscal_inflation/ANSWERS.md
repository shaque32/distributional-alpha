# ANSWERS: fiscal_inflation (Wave 2, 2026-12-15)

Three questions were addressed to this domain (from rates_front_end, consumer_credit, equities_kshape).
Source numbers refer to research/fiscal_inflation/SOURCES.md. "Recollection" means not fetched: do not use it
as a fact until someone reads a primary source.

## 1. From rates_front_end

Question: H-rates_front_end-04 flips the sign of the stress-to-rates relation when real-time 12-month core PCE
inflation is above 2.5 percent. Is there a better ex-ante regime variable for the inflationary side
(deficit-financed transfers after bottom-end stress, tariffs)? Does a fiscal-impulse measure with real-time
vintages exist that would separate a Fed reaction from a fiscal reaction?

Answer.
1. A problem with the current variable first. Core PCE is a BEA series and BEA data are excluded from the
   build, so the rule cannot be computed from usable data. A CPI stand-in does not give the same answer today:
   FACTS.yaml has core PCE at 3.3 percent and core CPI at 2.9 percent, so a CPI threshold at or above 2.9
   classifies December 2026 as not inflation-constrained while the PCE rule classifies it as constrained. One
   rule must be frozen for all cards before target data is loaded. H-fiscal_inflation-02 proposes core CPI
   above 3.0 percent as the stand-in and flags the conflict; I do not claim it is better, only computable.
2. Fiscal reaction variable: yes, one can be built from official cash data, and it is close to real time. The
   Daily Treasury Statement (S14, S15) reports daily cash withdrawals by programme (SNAP, WIC, TANF, SSI,
   unemployment benefits, individual tax refunds, Medicaid grants) and daily customs deposits, published the
   next business day, from 2005-10-03. Proposed variables, defined in H-fiscal_inflation-01 and -04:
   - m(t): 12-month real growth of the trailing three-month sum of means-tested withdrawals. A fiscal offset
     to bottom-end stress shows up here within weeks of the cash going out.
   - z(t): 12-month growth of customs deposits, for tariffs.
   These separate a fiscal reaction from a Fed reaction because they are cash actually paid under legislation,
   not yields or forecasts. They do not separate discretionary from automatic transfers; unemployment benefits
   must be kept as a separate control.
3. Slack rather than inflation as the regime variable for the transfer channel. Proposed in
   H-fiscal_inflation-01: S(t) = 1 if the three-month average unemployment rate is at least 0.5 point above
   its 12-month low. Transfers paid when S = 1 are a symptom of weakness; transfers paid when S = 0 add to
   demand. This rule was written with knowledge of 2008 and 2021, so treat it as a proposal, not as ex ante.
4. A published fiscal-impulse series with real-time vintages: none found from an official source within my
   fetch budget. I did not check the Brookings Hutchins Center fiscal impact measure (not an official source;
   terms unknown) or CBO baseline vintages (published a few times a year, not a monthly flow). The closest
   thing to native vintages is the Treasury statements themselves: each monthly issue of the Monthly Treasury
   Statement and each daily issue of the Daily Treasury Statement is a dated document, and archived PDF issues
   exist (URL patterns seen in search results; not fetched).

Sources: S13 to S17; research/regime/FACTS.yaml; data/MARKET_DATA_GAP.md.

## 2. From consumer_credit

Question: a dated, ex-ante list of household transfer and forbearance programmes (start, end, announced date)
for 2020 to 2026, including the federal student-loan pause, on-ramp, default and collections dates from
official sources, to define the regime in which reported delinquency flows are not informative.

Answer. Partial. Dates below are to the month unless the source gave a day. Announcement dates were not
obtained for any programme.

| Programme | Start | End | Status and source |
|---|---|---|---|
| Federal student loan payment pause (payments and interest) | March 2020 | Interest from September 2023; payments from October 2023 | Verified, GAO (S20): "In March 2020, in response to the COVID-19 pandemic, Education paused several aspects of student loan repayment"; "interest began accruing on loans again in September 2023, and monthly payments resumed in October 2023." |
| Student loan on-ramp (missed payments not reported to credit bureaus) | 2023-10-01 | 2024-09-30 | Verified, GAO (S20): "October 1, 2023, to September 30, 2024."; "financially vulnerable borrowers who missed monthly payments were not reported as delinquent to credit bureaus" |
| Resumption of involuntary collections on defaulted federal student loans (Treasury offset, wage garnishment) | Not verified | n/a | The Education Department press release exists (title read in a search result: "U.S. Department of Education to Begin Federal Student Loan Collections, Other Actions to Help Borrowers Get Back into Repayment") but the page failed to load. News headlines in the same search give 5 May 2025; that is not a primary source. The first quarter in which missed payments reappeared in credit-bureau data (2025 Q1 per the consumer_credit question) was not verified by me. |
| Economic Impact Payments, round 1 | March 2020 (law); cash from April 2020 is recollection | one-off | Verified month and amount, PRAC (S18): "Round 1, March 2020"; "$1,200 per income tax filer, $500 per child" |
| Economic Impact Payments, round 2 | December 2020 | one-off | Verified, PRAC (S18): "Round 2, December 2020"; "$600 per income tax filer, $600 per child" |
| Economic Impact Payments, round 3 | March 2021 | one-off | Verified, PRAC (S18): "Round 3, March 2021"; "$1,400 per income tax filer, $1,400 per child". All rounds: "More than 476 million payments totaling $814 billion." |
| Advance Child Tax Credit payments | 2021-07-15 | December 2021 | Verified, IRS (S19): "payments were disbursed on a monthly basis through December 2021."; "early payments from the IRS of 50 percent of the estimated amount of the Child Tax Credit." Start day is from the same page, paraphrased. |
| SNAP emergency allotments | March or April 2020 | After the February 2023 benefit; 17 States earlier | Verified, USDA ERS (S21): "Monthly issuance began in most States in March or April 2020."; "From April 2021 through the end of September 2022, 17 States stopped issuing emergency allotments."; "the remaining States, Washington, DC, and territories ended them after the February 2023 benefit" |
| SNAP 15 percent increase in maximum benefits | January 2021 | September 2021 | Verified end, ERS (S21): "maximum benefits were temporarily increased through June 2021 by 15 percent"; "This was later extended through September 2021." Start month is from the paraphrase. |
| SNAP Thrifty Food Plan re-evaluation (permanent) | October 2021 | permanent | Verified, ERS (S21): "permanently increased by about 23 percent above FY 2021 levels in October 2021" |
| Federal pandemic unemployment supplements and extensions | Not verified | Not verified | Recollection only (a 600 dollar weekly supplement to July 2020, a 300 dollar supplement to early September 2021, about half the States ending early in June to July 2021). Needs a Department of Labor source. |
| Mortgage forbearance and foreclosure moratorium (CARES Act), eviction moratorium | Not verified | Not verified | Not researched; belongs with housing. |
| Medicaid continuous enrolment and its unwinding | Not verified | Not verified | Recollection only (unwinding from April 2023). |
| 2025 reconciliation law (Public Law 119-21): Medicaid and SNAP reductions | Not verified | n/a | CBO (S10) projects losses at the bottom "mainly attributable to reductions in in-kind transfers, such as Medicaid and SNAP." Effective dates by provision were not obtained. |

Practical suggestion. Rather than rely only on a list, date the regime with cash data: the Daily Treasury
Statement programme lines (section d of NOTES.md) show when transfer cash actually rose and fell, and the
Department of Education line ("Dept of Education (ED)" in S15) shows net student-loan cash. A pre-declared rule
such as "delinquency flows are treated as policy-distorted from March 2020 until four quarters after the
on-ramp ended (2025 Q3)" can be written from the verified rows above; the end date is a judgement and must be
frozen before testing.

Sources: S10, S18, S19, S20, S21, S15.

## 3. From equities_kshape

Question: verified dates and sizes for transfers aimed at low-income households (stimulus payment rounds,
advance child tax credit payments and expiry, end of SNAP emergency allotments by State, tax-refund timing);
and do official inflation indexes by income group exist (BLS research series) with usable history?

Answer.
1. Dates and sizes: see the table in answer 2 (rows for stimulus rounds, advance Child Tax Credit, SNAP).
   Not obtained: per-round dollar totals for the stimulus payments (only the three-round total of 814 billion
   dollars), monthly Child Tax Credit amounts per child (the IRS page read did not state them), the State-by-
   State list of early SNAP exits (only the count of 17 and the window April 2021 to September 2022). SNAP
   spending level for scale: "Federal spending on SNAP totaled $112.8 billion in FY 2023" (S21).
2. Tax-refund timing: no primary source was fetched on refund calendar rules. The realized timing is directly
   observable: the Daily Treasury Statement has a daily line "Taxes - Individual Tax Refunds (EFT)" (S15), so
   the refund season of every year since 2005 can be dated from cash without a calendar assumption. It covers
   all filers, not low-income filers.
3. Inflation by income group: yes. BLS publishes "The research CPI by equivalized income quintiles (R-CPI-I)";
   "Quintile (five) cohorts are based on equivalized income"; "Monthly indexes are available from December 2005
   for the R-CPI-I and R-C-CPI-I." (S13). Limits for H-equities_kshape-03: "BLS plans for an annual release in
   March using data from the prior year.", so the series reaches the public up to about 15 months after the
   month it describes, and "These research series also may have larger measurement error than the official
   published indexes." It is usable as a validation or conditioning series, not as a real-time flow. A
   real-time proxy can be built from monthly CPI item indexes and the quintile relative-importance file
   (December 2005 to December 2024 per the page); that construction is the predictor of H-fiscal_inflation-02
   and should be shared rather than rebuilt. Whether past R-CPI-I values are revised at each annual release
   was not verified.

Sources: S13, S15, S18, S19, S21.
