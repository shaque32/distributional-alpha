# SOURCES and rights (accounting analyst)

| source | URL / location | retrieved (UTC) | sha256 | how recorded |
|---|---|---|---|---|
| SEC Financial Statement Data Sets 2010q1..2018q4 (authorized private copies from the earlier development run, read-only) | /mnt/project-files/wage-gap-earnings/raw/fsds/*.zip (origin https://www.sec.gov/files/dera/data/financial-statement-data-sets/<yyyy>q<q>.zip) | per MANIFEST.json (2026-12-21T04:02 onward) | per MANIFEST.json (36 entries) | not copied or modified; read in place; only candidate-issuer rows are cached in acct/data/fsds_cache_root/ |
| EDGAR full-index form.idx, 2010Q1..2018Q4 | https://www.sec.gov/Archives/edgar/full-index/<yyyy>/QTR<q>/form.idx (36 files) | see acct/data/index_sources.csv | see acct/data/index_sources.csv | saved in raw/edgar/xbrl/_fullindex/; every row dated <= 2018-12-31 (last row 2018-12-31; refused otherwise) |
| EDGAR filing index pages (12,000+) and original XBRL instances (196) of the filings analysed | https://www.sec.gov/Archives/edgar/data/<cik>/<accession-no-dashes>/... | per file in acct/data/filings_sources.csv | per file in acct/data/filings_sources.csv | cached in raw/edgar/xbrl/<accession>/; only accessions with filing date <= 2018-12-31 |
| SEC terms pages read for rights (undated policy pages, not data) | see below | see below | see below | saved in acct/data/terms/ |

Terms pages (retrieved with the declared user agent; value not recorded anywhere):

| URL | retrieved UTC | sha256 | HTTP |
|---|---|---|---|
| https://www.sec.gov/privacy.htm | 2026-12-21T06:35:05Z | 21282905ef57826818b2045ef544a06c4ed460cff802efa1edaa6c03a99e76ca | 200 |
| https://www.sec.gov/os/accessing-edgar-data | 2026-12-21T06:35:07Z | acd369968d6cb8ea880e43cb1db552c9e415893f0cee99a18f4c2887252b0122 | 200 |
| https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets | 2026-12-21T06:35:08Z | b48893e727d3524da9a6fca33905f41944c0d01bb221f1ec37bb8f5026973083 | 200 |
| https://www.sec.gov/about/developer-resources | 2026-12-21T06:35:10Z | c7ff5829a3130b784181888f6d753ce30462e79a803d69dd441dc265fa5ea8c7 | 200 |

What the source's own terms say (exact wording from the saved pages):
* Automated access: "The SEC does not allow botnets or automated tools to crawl the site ... Please declare your user agent in request headers" and "Current max request rate: 10 requests/second" (https://www.sec.gov/os/accessing-edgar-data); "Current guidelines limit users to a total of no more than 10 requests per second, regardless of the number of machines used to submit requests" (https://www.sec.gov/privacy.htm). This worker sent requests with a declared user agent from the environment, through one shared limiter at no more than 2.8 requests per second (code/sec_http.py), downloading only the pages and instances needed; no crawling of the site beyond the listed Archives paths. Retries use backoff.
* Copying and storage: "Information presented on www.sec.gov is considered public information and may be copied or further distributed by users of the web site" (https://www.sec.gov/privacy.htm). Copies are stored under raw/edgar/xbrl/.
* AI processing: none of the four pages read addresses processing by AI tools; no restriction is stated there. Nothing here is redistributed.
* FSDS disclaimer (readme.htm in each archive): the data sets are "derived from information provided by individual registrants ... we cannot guarantee the accuracy", "not a substitute for such filings". The FSDS `period` and `ddate` fields are "rounded to nearest month-end" (same readme), which is why true period ends were read from the filings' EDGAR pages.
* BLS and other sources: not used by this worker.
