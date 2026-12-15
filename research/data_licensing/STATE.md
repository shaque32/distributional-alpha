# STATE: data_licensing

Updated: Wave 1, 2026-12-15. WebFetch calls used: 25 of 25.

## Done
- 21 draft catalog entries in data/catalog_drafts/ (18 skeleton entries plus FRED_ICE_BOFA_HY_OAS, KFRENCH_FF_DAILY,
  STOOQ_DAILY_EQ), each with an evidence list of quotes and URLs. Nothing merged into data/catalog.yaml.
- data/MARKET_DATA_GAP.md covering H1, H2 and H3.
- research/data_licensing/SOURCES.md.
- ASKS_OUT files of the three domain agents were empty templates when read; nothing to answer.

## Status proposed
- candidate: FRB_H15, FRB_G19, FRB_SEP, FRB_DFA, NYFED_SOFR_EFFR, NYFED_ACM_TP, NYFED_HHDC, BLS_CPI,
  KFRENCH_FF_DAILY, SEC_EDGAR_10K (licence fields still blank).
- BLOCKED-PENDING-HUMAN: ALFRED_VINTAGES, FRED_THREEFYTP10, FRED_ICE_BOFA_HY_OAS, PHIL_RTDSM, PHIL_SPF, BEA_PCE,
  BEA_DIST_PI, UMICH_SOC_TERCILE, ATLFED_WGT_QUARTILE, CME_FF_SOFR_FUT, STOOQ_DAILY_EQ.

## Open questions
- FRED legal page lists storing, caching and archiving content, and AI development or training use, as prohibited.
  Does the lab's design fit? Human decision. No cleared native-vintage source exists until then.
- Philadelphia Fed reuse terms were not found.
- BEA public-domain statement not found; is the distributional income product frequent and timely enough for H1?
- Does the New York Fed report spreadsheet contain any income or ZIP split? The page showed none.
- All quotes are reader fragments; none has been checked against raw text.

## Next step
With a fresh fetch budget: SEC website policy page, a BEA policy page, the Philadelphia Fed SPF and data-set pages,
H.15, G.19 and DFA release pages for lags, CME data terms and academic page, Treasury yield-curve terms, and the
French library guidelines in full. Then code-check every quote and merge approved drafts at Gate 1.
