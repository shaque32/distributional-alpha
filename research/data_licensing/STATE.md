# STATE: data_licensing

Updated: Wave 2b, 2026-12-15. WebFetch calls this wave: 25 of 25. No shell used; nothing tested by code.

## Done
- Terms read from each source's own pages; drafts in data/catalog_drafts/ updated or added. Nothing merged.
- ANSWERS.md answers all 19 questions addressed to this domain (7 domains).
- MARKET_DATA_GAP.md has a "Wave 2b follow-up" section; SOURCES.md has a Wave 2b part.

## Status proposed
- candidate (new or changed): BEA_PCE, BEA_DIST_PI (public domain; file download only, no API key); PHIL_SPF,
  PHIL_RTDSM (research use only, never redistributed); TREAS_FISCALDATA_DTS, TREAS_FISCALDATA_MTS;
  FRB_GSW_NOMINAL_CURVE; SEC_EDGAR_10K (licence fields filled); SEC_FSDS; CENSUS_DATA; ECB_STATS.
- BLOCKED-PENDING-HUMAN: ATLFED_WGT_QUARTILE (derivative-works clause), OECD_DATA (terms unreadable), BIS_STATS
  (permission sentence only paraphrased). Wave 1 blocks unchanged: FRED and ALFRED, Michigan, CME, Stooq.

## Open questions
- Philadelphia Fed terms allow use "for research purposes only" and do not mention storage. Accept or keep blocked?
- BEA distribution of personal income is annual, late and fully revised: licence-clear, not a flow predictor.
- Census: no public-domain sentence found on the pages read.
- Treasury Fiscal Data publishes no rate-limit number; monthly statement page and PDF archives unread.
- Code reachability of bea.gov, federalreserve.gov and treasury.gov hosts is untested.
- SEC User-Agent contact value must be chosen by the human.
- Several factual questions from other agents stay unverified (see ANSWERS.md).
- All quotes are reader fragments, unchecked against raw text.

## Next step
Code-check every quote; test one download per candidate; read the Philadelphia Fed data-set page and SPF dates
file, the Treasury monthly statement page, the H.15 page, the Board's inflation-indexed curve page, FHFA and CFPB
terms; read OECD and BIS terms as raw HTML.
