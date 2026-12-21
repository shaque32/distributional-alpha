# Sources and rights (GROUP_A)

Retrieval date for everything below: 2026-12-21 (sandbox clock, UTC), single-session fetch. All content published before 2018-12-31.

## Sources
- SEC EDGAR filings: 813 HTML documents cached (10-K main documents for all screened and proceed filings, plus 25 EX-13 exhibits, with index pages) in /home/user/wgs/raw/edgar/10k/. Each has a .meta (source URL) and .sha256 (hash of the main document). Used as the document URL in screen.csv and assignments.csv. Only specific filings from the provided lists were fetched (no crawling, no data.sec.gov APIs).
- BLS CE annual news release USDL-11-1395 (released 2011-09-27): https://www.bls.gov/news.release/archives/cesan_09272011.htm, evidence/bls_cesan_09272011.htm, sha256 d71a0109dee09ccb3582d4094012a3dfeb5cedcc5231037b977497060003f2c8.
- BLS copyright page: evidence/copyright-information.htm, sha256 d0930ab10ad1d4c150617171b4ab9be43f62e56d6cb206a5284857bcb8a065ee.
- BLS linking page: evidence/linksite.htm, sha256 4083120d2f633012b0822a57d324a69a35a9dfa2ae02b74376efea9234f6f835.
- SEC Accessing EDGAR Data: https://www.sec.gov/os/accessing-edgar-data, evidence/sec_accessing-edgar-data.htm, sha256 acd369968d6cb8ea880e43cb1db552c9e415893f0cee99a18f4c2887252b0122.
- SEC Privacy and Security: evidence/sec_privacy-information.htm, sha256 d4e1d09f4f25bf3196ef0d67c297a7c328f252f50e07e2eafc7b2a9affbd3e05.
- CE 2010 table (provided): /home/user/wgs/raw/ce/cu-income-quintiles-before-taxes-2010.pdf (and q.txt, xlsx).

## EDGAR terms as read
- Fair access: the SEC page states a maximum request rate of 10 requests per second and "Please declare your user agent in request headers". We sent a declared user agent via the environment (value never printed or stored) and stayed at or below about 2.5 requests per second (0.4 s pause between requests, below the 3 per second project limit).
- Automated use: the page states "The SEC does not allow botnets or automated tools to crawl the site"; we did not crawl, only fetched named filing index and document URLs, no more than once each (cached).
- Storage: no clause restricting local storage or computational analysis of public EDGAR filings was found on the pages read. EDGAR filings are public documents; the SEC privacy page asks that automated searches not degrade access for others.
- BLS: its copyright page says the material is public domain except for previously copyrighted photographs and illustrations; citing BLS is requested. No AI-use or storage restriction found on the pages read.
- Limits of this review: only the pages listed were read; no legal advice. Quotes in assignments.csv are short (<= 300 characters each) extracts for evidence; the cached full filings stay in the local research cache and are not redistributed.
