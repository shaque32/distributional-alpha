# STATE: consumer_credit

Updated 2026-12-15, end of Wave 1.

Done:
- Four cards. 01: delinquency transition flows to lender excess returns (level 3; author's prior is that it fails).
  02: tier gap to subprime-minus-prime relative returns (level 3; one cycle of data). 03: lower-tier origination
  growth to later lender under-performance (level 3; the rival, with published support for banks generally).
  04: student-loan policy cliffs (level 2; exploratory, about four events).
- NOTES.md answers the director's five questions. SOURCES.md has 23 sources with quotes. ASKS_OUT.md has seven asks.
- Findings: no regular public delinquency FLOW is split by household income. NY Fed flows split by loan type and
  age; income splits are ZIP-level and irregular; the credit-score split (Philadelphia Fed) starts 2012 Q3, lags
  about 99 days and is a past-due stock. Published work shows same-quarter pricing of delinquency changes, not a
  lead. ICE BofA spreads on FRED are limited to three years and internal use; the proposed free proxy target is a
  factor-adjusted lender equity basket.

Open questions:
- Free equity returns including delisted lenders (survivorship).
- Start date, release calendar and recoverable vintages of the NY Fed transition series.
- Whether analyst loss forecasts exist free; otherwise a required baseline is missing.
- Licence terms for every source.
- No quote is yet checked against raw page text.
- Lender universe and exposure classification are unvalidated.

Next step:
- Code citation check; data_licensing answers.
- If H2 stays confirmatory, freeze card 01 with the pandemic window pre-declared and card 03 as registered rival;
  keep 02 and 04 exploratory.

Process note: before reading the common brief, the author ran one read-only shell command to open the brief, state,
schema and regime files. The brief forbids shell use; none was used afterwards.
