# Sources and rights: economist review

All times UTC on 2026-12-21. No outcome file was opened. No SEC request was made by this worker.

## 1. Sources used

| source | URL or path | retrieved (UTC) | sha256 / where | use |
|---|---|---|---|---|
| Study inputs already cached by other workers (read-only) | acct/origins.csv (input columns only), macro/vintage_D.csv, customer/GROUP_A/assignments.csv, customer/GROUP_B/assignments.csv, customer/GROUP_A/ce_weights.csv, raw/ce/q.txt and .xlsx, raw/spm/s.txt, raw/bls_pc/prod2_03032016.htm, raw/edgar/10k/1042642_0001104659-12-019207.html | not retrieved by this worker | hashes in the owning workers' logs | design diagnostics; Table 55 income rows; BLS Table 6 footnotes; DISH DBS Item 1 quote |
| Rogers and Gray (1994), Monthly Labor Review, December 1994, pages 32-37 | https://www.bls.gov/opub/mlr/1994/12/art4full.pdf | 06:50:44Z (HTTP 200, 373,147 bytes) | 751166e9d58bcf51f0d09917a5110f4a99dc8037890c62101264286bbf582ff3 (refs/mlr_1994_12_art4full.pdf) | title, authors, date and the argument on pages 32-33 read from page images (refs/mlr_p-1.png, mlr_p-2.png); the PDF is a scan with no text layer |
| Crossref REST API, bibliographic search, 12 queries | https://api.crossref.org/works?query.bibliographic=...&filter=until-pub-date:2018-12-31&rows=3&select=DOI,title,author,container-title,volume,issue,page,issued,type (exact URLs in refs/crossref_raw.jsonl) | 06:49:33Z to 06:50:33Z | per-response sha256 and time in refs/crossref_raw.jsonl (file sha256 24a85abaa497c6ba3358f395696ffd5bdea76c5f1a93631ee9b4761e00963540); table refs/crossref_checked.csv (b4e92e0f575bb77c00fc006c29e816b050d8170a6a78f7bc0a6ede52594a0078) | check title, authors, journal, volume, issue, pages and year of cited papers |
| Crossref REST API documentation | https://www.crossref.org/documentation/retrieve-metadata/rest-api/ | 06:55:11Z | 3095170a245f182c61720e2c9581b2d9f858a7f06052ed5d71490e17eff7dae8 (refs/terms/) | terms |
| Crossref "Tips for using the Crossref REST API" | https://www.crossref.org/documentation/retrieve-metadata/rest-api/tips-for-using-the-crossref-rest-api/ | 06:55:16Z | b7cd3a65c3e2c8e731efb53b12c53d55e1f300553afc1c4fe3b1099d30747ecc (refs/terms/) | terms |

Probes (recorded as required):
* https://api.crossref.org/works/10.1257/aer.20120599 -> 200, about 06:48Z (time not logged). Reachability test. The first 300
  bytes were displayed and the body was deleted, not saved or used. This endpoint returns the full record, so
  it was replaced by the filtered search above.
* Two of the 12 searches (Bils and Klenow; Elsby, Hobijn and Sahin) first failed with an HTTP error and were
  repeated once with backoff (06:50Z). Both then returned 200.
* https://api.crossref.org/robots.txt -> 404 at 06:55:13Z (105-byte error body saved in refs/terms/).

Seal note. Each Crossref search carried the date filter and a field list before retrieval, so only titles,
authors, journal, volume, issue, pages and issue date of works published by 2018-12-31 came back. No abstracts,
citation counts or references were requested. The two Crossref documentation pages are current web pages and
show a 2026 blog headline in their navigation. They hold no study data and were read only for access terms. The
Monthly Labor Review file is a dated 1994 document.

Privacy. The User-Agent was "citation-check-bot (no contact)" for Crossref and "research-bot contact: none" for
BLS. No name, email, project name or other personal detail was sent. Crossref's documentation offers a "polite
pool" for clients that send a mailto address. No address was sent, so requests used the public pool.

Six papers were looked up but are not cited in ECONOMIST.md (Aguiar and Bils 2015, Meyer and Sullivan 2013,
Elsby, Hobijn and Sahin 2013, Attanasio and Pistaferri 2016, Sabelhaus et al. 2015, Rios-Rull and
Santaeulalia-Llopis 2010). Their records stay in refs/crossref_checked.csv.

## 2. Terms, as stated by the sources' own pages

* BLS (Monthly Labor Review PDF). The BLS terms were logged by the macro worker in
  macro/SOURCES_AND_RIGHTS.md from the saved pages in raw/bls_pc/terms/. In short: linksite.htm says BLS
  publications are "in the public domain, except for previously copyrighted photographs and illustrations" and
  asks for citation. The saved robots.txt (`User-agent:*` block) does not disallow /opub/. Nothing on those
  pages mentions AI processing or limits storage. One request was made.
* Crossref. The documentation page describes a public REST API and gives example requests without
  authentication. The tips page says "cache your results. Try to avoid making the same requests repeatedly" and
  "back off if you start seeing 429 statuses, which means you are being rate limited". Both pages carry the
  footer "The content of this site is licensed under a Creative Commons Attribution 4.0" licence (the rest of
  the sentence was cut in the extraction; it covers the website text). A licence statement for the metadata itself, and any statement on
  AI processing or storage, were not found on the two pages read. They are logged as not verified. Requests were
  spaced 1.5 seconds apart and results are cached in refs/.
* Journal articles. No article text was retrieved. Only bibliographic facts are stored.
