# STATE: international

Updated: 2026-12-15, Wave 2 (claude-fable-5-2).

Done:
- 25 of 25 WebFetch calls used. Sources and quotes in SOURCES.md; findings in NOTES.md.
- Three cards, all conditioning evidence, none a US alpha claim:
  H-international-01 (level 2): euro-area same-shock test, mortgage floating share and transmission strength.
  H-international-02 (level 3, proxy target): cross-currency policy-path errors versus fixity, with an
  inflation-surprise control; about 5 effective observations, descriptive only.
  H-international-03 (level 2): two-sided test, liquidity-constrained share amplifies versus top wealth
  concentration dampens transmission.
- ANSWERS.md: answered the one question addressed here (rates_front_end, neutral-rate channel): no usable
  cross-country panel exists; channel stays untestable; no card written for it.
- ASKS_OUT.md: questions to data_licensing, housing, rates_front_end, consumer_credit.
- Terms read (through the summarizing reader): BIS and ECB allow free reuse with attribution; Bank of England
  database data are under the Open Government Licence; IMF restricts automated bulk download and model training.

Open questions:
- OECD terms not read (three failed fetches). Eurostat and non-EU central banks not checked.
- ECB floating-share series: start date, country list, and whether it stopped in April 2024.
- Whether a country-level liquidity-constrained share exists in official tables, not only in papers.
- Which central banks publish rate-path histories (recollection only).
- All quotes need the code check against raw text.
- No study found linking front-end errors to fixity or inequality across countries.

Next step:
- data_licensing confirms ECB and BIS terms and the series details; then cycle dates for cards 01 and 03 are
  fixed from ECB key-rate data before any outcome data are loaded.
- Amendment pass: rates_front_end decides which inequality sign H-rates_front_end-04 assumes.
- Count the three cards as one family of trials.

Process note: one shell command was run before the brief was read (read-only); none after.
