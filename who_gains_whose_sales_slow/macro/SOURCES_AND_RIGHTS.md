# Sources and rights: Macro (BLS Productivity and Costs, nonfinancial corporate sector)

All retrieval with `curl -A "research-bot contact: none"`, sequential, at least 1 s between release downloads.
All times UTC on 2026-12-21. Per-file hashes are in macro/fetch_log.csv (releases) and
raw/bls_pc/terms/terms_fetch_log.csv (terms pages).

## 1. Sources used

| source | URL | retrieved (UTC) | sha256 / where | use |
|---|---|---|---|---|
| BLS archived news releases, Productivity and Costs (index of links) | https://www.bls.gov/bls/news-release/prod.htm | 2026-12-21T04:55:21Z | b8a91eb4648d6e76068688b7cd2499f2cf0d7fca2bdc208f7e2f77e610a45915 (raw/bls_pc/index/prod_archive.htm) | enumerate releases 2010-01-01..2018-12-31 (72 links) |
| BLS news release home (to find the index link) | https://www.bls.gov/bls/news-release/home.htm | about 04:55Z (time not logged separately) | 46373ac64ad3a58ea05f97b3dbbc40c294336b50d9a14080a4ff77ebf4cac730 (raw/bls_pc/index/news_release_home.htm) | navigation only |
| 72 archived P&C releases (htm) | https://www.bls.gov/news.release/archives/prod2_MMDDYYYY.htm, dated 2010-02-04 .. 2018-12-06 | 04:55:39Z .. 04:59:28Z | macro/fetch_log.csv (all HTTP 200) | Table 6 values |
| 2 archived P&C releases (pdf), to test whether the pre-reissue version survives | .../prod2_12052012.pdf, .../prod2_02022017.pdf | logged in macro/fetch_log.csv | raw/bls_pc/pdf/ | both pdfs are also the reissued versions |
| BLS Linking and Copyright Information | https://www.bls.gov/bls/linksite.htm | 05:00:45Z | 4083120d2f633012b0822a57d324a69a35a9dfa2ae02b74376efea9234f6f835 | rights |
| BLS robots.txt | https://www.bls.gov/robots.txt | 05:00:47Z | 42bec9ceaee5b4929ce2a132fff866c5d66e395195825a77996d9d59e78686df | automated access |
| BLS Important Web Site Notices | https://www.bls.gov/bls/website-policies.htm | 05:00:48Z | b175f08f5accd81cfd2ade7b7f75ba8dbd18d90a6258e51d2715de2ab5ac143d | policy index |
| BLS API Terms of Service | https://www.bls.gov/developers/termsOfService.htm | 05:00:49Z | 0467acdb7a5a86f77f97d053a5e58a3df890908bf61a8e34752dd122b9283747 | terms (the API itself was not used) |

Probes (recorded as required; nothing saved except as listed above):
https://www.bls.gov/bls/news-release/prod2.htm -> 404; .../prod2.htm/ -> 301 to the same 404 URL;
https://www.bls.gov/bls/news-release/productivity.htm -> 404; https://www.bls.gov/schedule/news_release/productivity.htm -> 404;
https://www.bls.gov/schedule/news_release/prod2.htm -> 200 (body discarded, not read: it is a current-year schedule page).
No release date was guessed: all 72 URLs came from the archive index page.

Seal note: the archive index and news-release home pages are current pages. They list titles and links of releases
after 2018 but no values. No document dated after 2018-12-31 was requested. No BLS time-series or API endpoint
was used.

## 2. Terms, as stated by BLS's own pages

* Copyright and reuse (linksite.htm, "Last Modified Date: August 5, 2016"): "everything that we publish, both in
  hard copy and electronically, is in the public domain, except for previously copyrighted photographs and
  illustrations. You are free to use our public domain material without specific permission, although we do ask
  that you cite the Bureau of Labor Statistics as the source." The BLS emblem is a registered trademark. The news
  release tables used here are text, not photographs or illustrations.
* Automated retrieval: robots.txt (`User-agent:*`) disallows only /scripts, /crs, /_private, /iisadmin, /srchadm,
  /advisory/members/, /idcf and `/*print*`. /news.release/archives/ and /bls/news-release/ are not disallowed. No
  rate limit is stated for web pages. The API Terms of Service (scope: "All of the content ... made available to
  users through BLS.gov") say that BLS may limit or block use, and that users "may not modify or falsely represent
  content ... and still cite the source as BLS.gov". BLS also asks API users to say that "BLS.gov cannot vouch for
  the data or analyses derived from these data after the data have been retrieved".
* AI processing: none of the pages read says anything about AI or machine processing. No restriction was found.
  Public-domain status applies.
* Storage: no restriction stated. Copies are kept unmodified in raw/bls_pc/ with sha256 hashes. Derived files
  keep the raw row text.
* Citation to use: U.S. Bureau of Labor Statistics, "Productivity and Costs" news releases (archived), Table 6,
  release dates as listed in macro/vintage_D.csv. Retrieved 2026-12-21.
