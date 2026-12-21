# Sources and rights (GROUP B)

## Sources used

| Source | URL pattern | Retrieved (UTC) | Saved file hashes |
|---|---|---|---|
| EDGAR filing index pages (original 10-K filings only, filed 2010-06-01 to 2018-03-31) | https://www.sec.gov/Archives/edgar/data/<cik>/<adsh no dashes>/<adsh>-index.htm | 2026-12-21, per-file times in raw_manifest.csv (mtime of the cache file) | sha256 per file in raw_manifest.csv |
| EDGAR main 10-K documents named on those index pages | https://www.sec.gov/Archives/edgar/data/<cik>/<adsh no dashes>/<document> | same | same |
| SEC privacy and website policy page (terms for automated access and reuse) | https://www.sec.gov/privacy.htm | 2026-12-21T05:28Z | sha256 21282905ef57826818b2045ef544a06c4ed460cff802efa1edaa6c03a99e76ca (saved at /home/user/wgs/raw/edgar/terms/privacy.htm.html) |
| Inputs supplied by the director (not fetched by this worker) | candidates.csv, candidate_10k_filings.csv, PROTOCOL.md | n/a | n/a |

Cache: /home/user/wgs/raw/edgar/10k/<cik>/<adsh>/ (index.htm plus the main document). All filings requested are dated on or before 2018-03-31 by construction (the accession list came from candidate_10k_filings.csv). No data.sec.gov API, no submissions or companyfacts endpoint, no prices, returns, analyst data or BLS series were requested.

## Terms as stated by the source (privacy.htm, section on website use)

- Automated access: "Current guidelines limit users to a total of no more than 10 requests per second, regardless of the number of machines used to submit requests." The SEC reserves the right to block IP addresses that submit excessive requests. This worker kept its own process at or below about 2.5 requests per second (minimum 0.4 s between requests, with backoff on 429/503), leaving headroom for other workers. A User-Agent declared through the SEC_UA environment variable was sent on every request; its value was never printed or written to any file (checked by a byte search of this folder and the terms cache).
- Reuse and storage: "Information presented on www.sec.gov is considered public information and may be copied or further distributed by users of the web site." The SEC name, seal, EDGAR logo and EDGAR names are trademarks and may not be used in a way that implies endorsement. Filings were stored locally in the cache above for analysis only.
- AI processing: the page read does not mention AI, machine-learning or text-mining use. No restriction on it was found on the page read, and no separate statement permitting it was found either. The webmaster FAQ URL tried (https://www.sec.gov/os/webmaster-faq) returned a redirect with no content, so it was not read. Processing here was done with ordinary regular-expression extraction scripts plus the researcher's own reading; no filing text was sent to any outside service.
- Fair-access page (https://www.sec.gov/os/accessing-edgar-data) was not fetched; the policy text relied on is the privacy.htm statement quoted above.
