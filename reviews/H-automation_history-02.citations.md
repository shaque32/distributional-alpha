# Citation review: H-automation_history-02

- Card: H-automation_history-02, version 1
- Date: 2026-12-15
- Reviewer model: claude-opus-5-5 (Wave 3 citation verifier; did not author the card)
- Limitation: the spec's code step (quote checked against raw cached page text) was not possible in this environment. Each cited page was re-fetched independently through WebFetch, whose summarizing reader returns quotes and paraphrases, not raw page text. Several fetches were served from a stored copy with a retrieval time earlier than this review, so independence from the author's own fetches is not guaranteed. Hand arithmetic in the card was not recomputed here; it must be recomputed by code.

| # | Evidence (short) | URL | quote_found | supports | primary | unit_match | Reasoning |
|---|---|---|---|---|---|---|---|
| 1 | 2013-05-02 curve before the taper tantrum | Treasury daily par yield CSV 2013 | yes | supports | yes | n/a | Row matches verbatim; 2013 header has no 2-month or 4-month column, so the card's column mapping is correct. |
| 2 | 2013-09-05 curve, move grew with maturity | Treasury daily par yield CSV 2013 | yes | supports | yes | n/a | Row matches verbatim; the word "peak" was not checked against the other days of 2013. |
| 3 | 2014-05-02 curve, one year later | Treasury daily par yield CSV 2014 | yes | supports | yes | n/a | Row matches verbatim; the 2-year and 5-year proxy returns are hand arithmetic and were not recomputed here. |
| 4 | Fed attributed part of 2013 rise to duration risk | Fed MPR July 2013 | yes | supports | yes | n/a | Exact sentence found in the financial developments discussion. |
| 5 | First increase still expected years away | Fed MPR July 2013 | yes | supports | yes | n/a | Phrase found in the summary on FOMC participants' expectations. |
| 6 | 1994: long end moved far more than first-day reaction | FEDS Note 2015-09-24 | yes | supports | yes | n/a | The note says the 10-year yield rose modestly on the announcement day and about 200 basis points over the next nine months. |
| 7 | Long-Treasury fund duration up to 25 years; 2022 loss | SEC 497K, Wasatch-Hoisington U.S. Treasury Fund | yes | partially | yes | n/a | Duration sentence found and the filing's 1-year return to end-2022 matches the card's figure; that the loss was "mainly a duration loss" is the author's inference, not stated in the filing. |

Speculation item (1) not checked; no URL.

citations: pass
