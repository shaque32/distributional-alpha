# Source and rights log: income data (Piketty-Saez / Saez US top income shares)

Compiled by the income data researcher agent, 2026-12-21. Study root: top_income_nowcast. No terms were accepted, no accounts created, nothing paid, no login or scraping beyond direct file fetches of public files.

## 1. Sources and terms found

| Source | Retrieval | Automation | AI processing | Storage / redistribution | Evidence |
|---|---|---|---|---|---|
| eml.berkeley.edu/~saez/ (Saez homepage, TabFig*.xls, saez-UStopincomes-*.pdf, papers hosted there) | Public, no login; plain HTTPS GET/HEAD worked | https://eml.berkeley.edu/robots.txt returned 'User-agent: * Allow: /' (no restrictions; no robots.txt under /~saez/, 404) | no terms found | no terms found for the xls/pdf files or the homepage (homepage HTML searched for copyright/terms/license/permission: none). Berkeley general terms page not located (https://www.berkeley.edu/terms-of-use returned 404). Raw copies stored locally under sources/raw/ for private development use only | curl logs below; sources/raw/landing/saez_home.html |
| NBER WP 8467 (copy hosted at eml.berkeley.edu/~saez/w8467.pdf) | Public PDF on Saez host; nber.org itself returned 403 to automated fetch (not retried) | not permitted/available via nber.org (403); Saez-hosted copy fetched once | no terms found | Title-page notice: '(c) 2001 by Thomas Piketty and Emmanuel Saez. All rights reserved. Short sections of text, not to exceed two paragraphs, may be quoted without explicit permission provided that full credit, including (c) notice, is given to the source.' Numeric tables extracted privately for development; no text reproduced in reports | w8467.pdf p.1 |
| QJE 2003 article (pikettyqje.pdf, Saez host) | Public PDF on author site | no terms found | no terms found | Notice on first page: copyright 2003 President and Fellows of Harvard College and MIT. No author-site license stated. Used only for numeric table cross-check and dating; do not redistribute | pikettyqje.pdf p.1 |
| OUP 2004 draft chapter (piketty-saezOUP04US.pdf) | Public on Saez host | no terms found | no terms found | no terms found (published book chapter 2007 not accessed) | file |
| EconPapers/RePEc record for NBER 8467 | Public HTML, plain GET 200 | not checked robots.txt of econpapers.repec.org; single page fetch | no terms found | Used only for the dated listing 'Date: 2001-09' | sources/raw/landing/econpapers_w8467.html |
| CBPP pages (cbpp.org/3-29-07inc.htm, 7-10-06inc.htm) | curl returned 403; WebFetch tool read them (answer only, no files stored) | n/a | no terms found | read for dates and data-file names only | see attempt log |
| Wayback Machine (web.archive.org, archive.org) | Blocked by the egress policy (403 'Blocked by egress policy' / connection reset); WebFetch reported SITE_BLOCKED. Not circumvented. | blocked | n/a | n/a | attempts below |
| Saez homepage listing as dated source | Read for link names and dates only. It lists TabFig2024.xlsx ('June 2026') and saez-UStopincomes-2024.pdf: SEALED, never fetched | | | | |

## 2. Seal decisions (files not opened and why)

Seal: any publication dated on/after 2019-03-29, or not shown to be earlier.

- TabFig2018prel.xls (server Last-Modified 2019-06-10), TabFig2018.xls (2020-05-15), saez-UStopincomes-2018.pdf (2020-02-01), TabFig2024.xlsx and saez-UStopincomes-2024.pdf (homepage lists 'June 2026'): sealed. HEAD only for the first three; the latter two only read as link text. Content never downloaded or opened.
- TabFig2017.xls and saez-UStopincomes-2017.pdf: server Last-Modified 2019-03-02, i.e. 27 days before the seal. Last-Modified is a hosting date, not a publication date, and no independent date evidence was found (archive blocked). Treated as 'cannot be shown to be earlier with confidence': HEAD only, NOT downloaded, NOT opened. Director decision needed; opening them is not required for first-release coverage of 2017 because TabFig2017prel.xls (saved 2018-06-28) is pre-seal.
- All other HEAD probes for 2019-2020 TabFig names returned 404, so nothing to withhold.
- Downloaded files all have server Last-Modified and embedded OLE/PDF save dates no later than 2018-06-28 (well before the seal).

## 3. Downloaded raw files (sha256)

| local_file | sha256 | bytes | server Last-Modified (hosting) |
|---|---|---|---|
| sources/raw/saez/TabFig2004.xls | 446e65dff8150417f777f23ee89cfc7d9a1b33c14a55f21c6d6f127c9c284cd8 | 3617280 | Tue, 12 Sep 2006 19:02:25 GMT |
| sources/raw/saez/TabFig2004prel.xls | f5d2c6b5549aaa74bf9cad0235e691d40b19c9ba283327440a3cf9c997eccb72 | 3604480 | Sun, 16 Jul 2006 22:39:28 GMT |
| sources/raw/saez/TabFig2005.xls | cf41e12518b0b51df21771630cb365fee07bc72dfcbea6ac79d1a5e10ad5bf2e | 3777536 | Wed, 12 Sep 2007 00:50:39 GMT |
| sources/raw/saez/TabFig2005prel.xls | 0191e388d7ab2d856044a3b6e42b5c7d33c3b7651552ae297168c46f29c1f05c | 3774976 | Fri, 27 Apr 2007 01:59:10 GMT |
| sources/raw/saez/TabFig2006.xls | 4d53a971415268aa28036e9d55f9174fd7ac01e76737aa1f3cedb5650a146c5b | 3890688 | Fri, 04 Jul 2008 00:17:00 GMT |
| sources/raw/saez/TabFig2006prel.xls | 2a58d2679a2ce8613a6d4c3873e0c4f7aa7715f98953ec0f374eee134807c0d7 | 3889152 | Tue, 17 Jun 2008 22:08:16 GMT |
| sources/raw/saez/TabFig2007.xls | 035b026125718be3f99d025ef906accd3df7bca53d8d33f9be207bb16da7981d | 3998208 | Mon, 03 Aug 2009 22:50:15 GMT |
| sources/raw/saez/TabFig2008.xls | f8cde5dbcdca260c8600a872d0eaa36c24818c57c1f407665ad5e0a8ee59e647 | 4276736 | Sat, 17 Jul 2010 20:41:56 GMT |
| sources/raw/saez/TabFig2010.xls | 1d76e136dcdea35ec710bf030dca6c8474edb74872f4762ec32a260efba3de5a | 4370944 | Sat, 03 Mar 2012 00:10:07 GMT |
| sources/raw/saez/TabFig2011prel.xls | 34dbac7a5152a5a5c0b84371b90fe49a27a2287dbe5d81aea7a98be954cbb09c | 4546048 | Thu, 31 Jan 2013 04:00:22 GMT |
| sources/raw/saez/TabFig2012prel.xls | 23c6f2ca6c201a4e87152835e44eb3a58e6a559ccae85e2e48724dc7cba425f9 | 4566528 | Tue, 03 Sep 2013 19:48:53 GMT |
| sources/raw/saez/TabFig2013prel.xls | 4c39d4dfd33932bd25de5a5303fb587e12f90a6fc782a13c374696a9a3466e02 | 4443136 | Sun, 25 Jan 2015 20:48:30 GMT |
| sources/raw/saez/TabFig2014prel.xls | 690c468014310361532bdd9678ec02ae989279d1c45136c89b5913c6fc4c878d | 4477952 | Sat, 04 Jul 2015 15:40:42 GMT |
| sources/raw/saez/TabFig2015prel.xls | 4ac6b3460d927108b94bcf5cf16473709c1724e60afca4f4dc2a2c6447bbff2c | 4540928 | Wed, 26 Oct 2016 15:24:47 GMT |
| sources/raw/saez/TabFig2016.xls | 2e398d58cb14df0ddb3c044363c57af20ce0719e0dd94cd636679d1cf65ba9e7 | 4572160 | Fri, 19 Jan 2018 02:14:40 GMT |
| sources/raw/saez/TabFig2017prel.xls | 2b5d62d4318e543c64cee159db139e2072c43215625ec3818a34ec34fec11eec | 4600832 | Thu, 28 Jun 2018 23:14:06 GMT |
| sources/raw/saez/atkinson-piketty-saezJEL09series.xls | 9e61db75a837362d4e6a2746c8fe62cc110acbabfd226a92f6083b9215ee4657 | 1848832 | Thu, 14 Jan 2010 00:49:58 GMT |
| sources/raw/saez/saez-UStopincomes-2006prel.pdf | bbaec50ab40435f6b367b4f875ed57c46ddb3f60157a55853d6d5f10a50ac8d4 | 353876 | Sun, 16 Mar 2008 01:19:25 GMT |
| sources/raw/saez/saez-UStopincomes-2007.pdf | e18b935c164df8739fc96a1a78abcb9e312128a01d163b7b0ef17597020177bc | 295532 | Wed, 05 Aug 2009 20:19:40 GMT |
| sources/raw/saez/saez-UStopincomes-2008.pdf | 3b359b904c912d0193253afbe8790cc3ed4e457e4595e76e836569c20f99ab68 | 84349 | Sat, 17 Jul 2010 20:44:52 GMT |
| sources/raw/saez/saez-UStopincomes-2010.pdf | a69d8e48537dc6fb3188f73b567dd666996acb5ca7a4aedb0c04d61d970a5a34 | 138353 | Wed, 07 Mar 2012 06:21:06 GMT |
| sources/raw/saez/saez-UStopincomes-2011.pdf | aa94c9fdd8d1beb9fd955c1550b42243970114041dbe251fd9e4e8ad3a3f5f23 | 298759 | Fri, 25 Jan 2013 00:40:03 GMT |
| sources/raw/saez/saez-UStopincomes-2012.pdf | 09a746a40e315add2c6dabc7b775d0e4da1f983e44e81395d11418f2eb9a6f44 | 296953 | Tue, 03 Sep 2013 19:48:11 GMT |
| sources/raw/saez/saez-UStopincomes-2013.pdf | ca5d80d0c71a559a2d3b91bf80e78fa97244f722eb9920a15898b2fae32a0c9a | 297895 | Sun, 25 Jan 2015 21:03:37 GMT |
| sources/raw/saez/saez-UStopincomes-2014.pdf | 5a3cd240c5754bfa84004f6dee2245e2c46a097b5c48fa054cf2867332c6eb6d | 307155 | Sat, 04 Jul 2015 15:43:10 GMT |
| sources/raw/saez/saez-UStopincomes-2015.pdf | 4a4d24fac66da9c61da60d4144c722aa135862d86b60266bd0a61aa6eca08b31 | 297637 | Tue, 28 Jun 2016 20:20:40 GMT |
| sources/raw/papers/atkinson-piketty-saezJEL10.pdf | 1765f3c4eb0c4210cf8cfc602afe99b9731a8e88c16d4f27b9ef10a8044e6e43 | 1455665 | Fri, 25 Feb 2011 17:41:35 GMT |
| sources/raw/papers/piketty-saezAEAPP06.pdf | 8b5063b1ce68c1d99c8102a33fc8a72614ba9312149481476f17bb383b0f3af5 | 177800 | Sat, 10 Jun 2006 18:35:24 GMT |
| sources/raw/papers/piketty-saezNBER06AEAPP.pdf | dec9e9b8cd4ddcbbde34d775199c4f7b7c7b39f072680d917baec1d7b724b6b8 | 297272 | Sun, 22 Jan 2006 17:00:57 GMT |
| sources/raw/papers/piketty-saezOUP04US.pdf | 102eed3ab2838e873dfe07dfebb2961f046eda81277a586eef9afe20b86a12d9 | 668712 | Fri, 12 Nov 2004 23:14:26 GMT |
| sources/raw/papers/pikettyqje.pdf | 7faa6cf8df4f5d5ec3aa43f9cae68bbe4df8b9763b383bdce195e3d0c52d1abd | 481457 | Tue, 25 Feb 2003 21:46:44 GMT |
| sources/raw/papers/w8467.pdf | 5fc07c8686fa18c580791f02fff920131c4b685cc3c79c69434293cbadd4f66b | 1815129 | Tue, 18 Jun 2002 00:06:49 GMT |
| sources/raw/landing/econpapers_w8467.html | e8b069c11d5cb9a3597951a48974ff5295d90f4c5c4d1e1dd4b45d40bc29aec4 | 13972 |  |
| sources/raw/landing/saez_home.html | 47110e48f917a33885936014dd00df4a45164fa3a0d144868f334e83769b4fca | 63818 |  |

## 4. URL attempt log (every attempt, in order within each group)

### 4a. HEAD probes of eml.berkeley.edu/~saez names (headers only; no content opened)

| time (UTC) | URL | status | Last-Modified (hosting date) | note |
|---|---|---|---|---|
| 2026-12-21T08:09:51Z | https://eml.berkeley.edu/~saez/TabFig2003.xls | 404 |  | not found |
| 2026-12-21T08:09:51Z | https://eml.berkeley.edu/~saez/TabFig2003prel.xls | 404 |  | not found |
| 2026-12-21T08:09:52Z | https://eml.berkeley.edu/~saez/TabFig2003.xlsx | 404 |  | not found |
| 2026-12-21T08:09:53Z | https://eml.berkeley.edu/~saez/TabFig2003prel.xlsx | 404 |  | not found |
| 2026-12-21T08:09:53Z | https://eml.berkeley.edu/~saez/TabFig2003final.xls | 404 |  | not found |
| 2026-12-21T08:09:54Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2003.pdf | 404 |  | not found |
| 2026-12-21T08:09:54Z | https://eml.berkeley.edu/~saez/TabFig2004.xls | 200 | Tue, 12 Sep 2006 19:02:25 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:09:55Z | https://eml.berkeley.edu/~saez/TabFig2004prel.xls | 200 | Sun, 16 Jul 2006 22:39:28 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:09:55Z | https://eml.berkeley.edu/~saez/TabFig2004.xlsx | 404 |  | not found |
| 2026-12-21T08:09:56Z | https://eml.berkeley.edu/~saez/TabFig2004prel.xlsx | 404 |  | not found |
| 2026-12-21T08:09:57Z | https://eml.berkeley.edu/~saez/TabFig2004final.xls | 404 |  | not found |
| 2026-12-21T08:09:57Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2004.pdf | 404 |  | not found |
| 2026-12-21T08:09:57Z | https://eml.berkeley.edu/~saez/TabFig2005.xls | 200 | Wed, 12 Sep 2007 00:50:39 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:09:57Z | https://eml.berkeley.edu/~saez/TabFig2005prel.xls | 200 | Fri, 27 Apr 2007 01:59:10 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:09:58Z | https://eml.berkeley.edu/~saez/TabFig2005.xlsx | 404 |  | not found |
| 2026-12-21T08:09:59Z | https://eml.berkeley.edu/~saez/TabFig2005prel.xlsx | 404 |  | not found |
| 2026-12-21T08:09:59Z | https://eml.berkeley.edu/~saez/TabFig2005final.xls | 404 |  | not found |
| 2026-12-21T08:09:59Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2005.pdf | 404 |  | not found |
| 2026-12-21T08:10:00Z | https://eml.berkeley.edu/~saez/TabFig2006.xls | 200 | Fri, 04 Jul 2008 00:17:00 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:00Z | https://eml.berkeley.edu/~saez/TabFig2006prel.xls | 200 | Tue, 17 Jun 2008 22:08:16 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:00Z | https://eml.berkeley.edu/~saez/TabFig2006.xlsx | 404 |  | not found |
| 2026-12-21T08:10:01Z | https://eml.berkeley.edu/~saez/TabFig2006prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:01Z | https://eml.berkeley.edu/~saez/TabFig2006final.xls | 404 |  | not found |
| 2026-12-21T08:10:01Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2006.pdf | 404 |  | not found |
| 2026-12-21T08:10:02Z | https://eml.berkeley.edu/~saez/TabFig2007.xls | 200 | Mon, 03 Aug 2009 22:50:15 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:02Z | https://eml.berkeley.edu/~saez/TabFig2007prel.xls | 404 |  | not found |
| 2026-12-21T08:10:03Z | https://eml.berkeley.edu/~saez/TabFig2007.xlsx | 404 |  | not found |
| 2026-12-21T08:10:03Z | https://eml.berkeley.edu/~saez/TabFig2007prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:03Z | https://eml.berkeley.edu/~saez/TabFig2007final.xls | 404 |  | not found |
| 2026-12-21T08:10:03Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2007.pdf | 200 | Wed, 05 Aug 2009 20:19:40 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:03Z | https://eml.berkeley.edu/~saez/TabFig2008.xls | 200 | Sat, 17 Jul 2010 20:41:56 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:04Z | https://eml.berkeley.edu/~saez/TabFig2008prel.xls | 404 |  | not found |
| 2026-12-21T08:10:04Z | https://eml.berkeley.edu/~saez/TabFig2008.xlsx | 404 |  | not found |
| 2026-12-21T08:10:04Z | https://eml.berkeley.edu/~saez/TabFig2008prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:04Z | https://eml.berkeley.edu/~saez/TabFig2008final.xls | 404 |  | not found |
| 2026-12-21T08:10:05Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2008.pdf | 200 | Sat, 17 Jul 2010 20:44:52 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:05Z | https://eml.berkeley.edu/~saez/TabFig2009.xls | 404 |  | not found |
| 2026-12-21T08:10:05Z | https://eml.berkeley.edu/~saez/TabFig2009prel.xls | 404 |  | not found |
| 2026-12-21T08:10:05Z | https://eml.berkeley.edu/~saez/TabFig2009.xlsx | 404 |  | not found |
| 2026-12-21T08:10:06Z | https://eml.berkeley.edu/~saez/TabFig2009prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:06Z | https://eml.berkeley.edu/~saez/TabFig2009final.xls | 404 |  | not found |
| 2026-12-21T08:10:06Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2009.pdf | 404 |  | not found |
| 2026-12-21T08:10:06Z | https://eml.berkeley.edu/~saez/TabFig2010.xls | 200 | Sat, 03 Mar 2012 00:10:07 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:07Z | https://eml.berkeley.edu/~saez/TabFig2010prel.xls | 404 |  | not found |
| 2026-12-21T08:10:07Z | https://eml.berkeley.edu/~saez/TabFig2010.xlsx | 404 |  | not found |
| 2026-12-21T08:10:07Z | https://eml.berkeley.edu/~saez/TabFig2010prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:07Z | https://eml.berkeley.edu/~saez/TabFig2010final.xls | 404 |  | not found |
| 2026-12-21T08:10:08Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2010.pdf | 200 | Wed, 07 Mar 2012 06:21:06 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:08Z | https://eml.berkeley.edu/~saez/TabFig2011.xls | 404 |  | not found |
| 2026-12-21T08:10:08Z | https://eml.berkeley.edu/~saez/TabFig2011prel.xls | 200 | Thu, 31 Jan 2013 04:00:22 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:09Z | https://eml.berkeley.edu/~saez/TabFig2011.xlsx | 404 |  | not found |
| 2026-12-21T08:10:09Z | https://eml.berkeley.edu/~saez/TabFig2011prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:09Z | https://eml.berkeley.edu/~saez/TabFig2011final.xls | 404 |  | not found |
| 2026-12-21T08:10:09Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2011.pdf | 200 | Fri, 25 Jan 2013 00:40:03 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:10Z | https://eml.berkeley.edu/~saez/TabFig2012.xls | 404 |  | not found |
| 2026-12-21T08:10:10Z | https://eml.berkeley.edu/~saez/TabFig2012prel.xls | 200 | Tue, 03 Sep 2013 19:48:53 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:11Z | https://eml.berkeley.edu/~saez/TabFig2012.xlsx | 404 |  | not found |
| 2026-12-21T08:10:11Z | https://eml.berkeley.edu/~saez/TabFig2012prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:11Z | https://eml.berkeley.edu/~saez/TabFig2012final.xls | 404 |  | not found |
| 2026-12-21T08:10:11Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2012.pdf | 200 | Tue, 03 Sep 2013 19:48:11 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:11Z | https://eml.berkeley.edu/~saez/TabFig2013.xls | 404 |  | not found |
| 2026-12-21T08:10:12Z | https://eml.berkeley.edu/~saez/TabFig2013prel.xls | 200 | Sun, 25 Jan 2015 20:48:30 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:12Z | https://eml.berkeley.edu/~saez/TabFig2013.xlsx | 404 |  | not found |
| 2026-12-21T08:10:13Z | https://eml.berkeley.edu/~saez/TabFig2013prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:13Z | https://eml.berkeley.edu/~saez/TabFig2013final.xls | 404 |  | not found |
| 2026-12-21T08:10:13Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2013.pdf | 200 | Sun, 25 Jan 2015 21:03:37 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:13Z | https://eml.berkeley.edu/~saez/TabFig2014.xls | 404 |  | not found |
| 2026-12-21T08:10:14Z | https://eml.berkeley.edu/~saez/TabFig2014prel.xls | 200 | Sat, 04 Jul 2015 15:40:42 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:14Z | https://eml.berkeley.edu/~saez/TabFig2014.xlsx | 404 |  | not found |
| 2026-12-21T08:10:14Z | https://eml.berkeley.edu/~saez/TabFig2014prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:15Z | https://eml.berkeley.edu/~saez/TabFig2014final.xls | 404 |  | not found |
| 2026-12-21T08:10:15Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2014.pdf | 200 | Sat, 04 Jul 2015 15:43:10 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:15Z | https://eml.berkeley.edu/~saez/TabFig2015.xls | 404 |  | not found |
| 2026-12-21T08:10:15Z | https://eml.berkeley.edu/~saez/TabFig2015prel.xls | 200 | Wed, 26 Oct 2016 15:24:47 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:15Z | https://eml.berkeley.edu/~saez/TabFig2015.xlsx | 404 |  | not found |
| 2026-12-21T08:10:16Z | https://eml.berkeley.edu/~saez/TabFig2015prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:16Z | https://eml.berkeley.edu/~saez/TabFig2015final.xls | 404 |  | not found |
| 2026-12-21T08:10:16Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2015.pdf | 200 | Tue, 28 Jun 2016 20:20:40 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:17Z | https://eml.berkeley.edu/~saez/TabFig2016.xls | 200 | Fri, 19 Jan 2018 02:14:40 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:17Z | https://eml.berkeley.edu/~saez/TabFig2016prel.xls | 404 |  | not found |
| 2026-12-21T08:10:17Z | https://eml.berkeley.edu/~saez/TabFig2016.xlsx | 404 |  | not found |
| 2026-12-21T08:10:18Z | https://eml.berkeley.edu/~saez/TabFig2016prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:18Z | https://eml.berkeley.edu/~saez/TabFig2016final.xls | 404 |  | not found |
| 2026-12-21T08:10:18Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2016.pdf | 404 |  | not found |
| 2026-12-21T08:10:19Z | https://eml.berkeley.edu/~saez/TabFig2017.xls | 200 | Sat, 02 Mar 2019 19:57:21 GMT | exists; SEALED/seal-adjacent: HEAD only, not downloaded |
| 2026-12-21T08:10:19Z | https://eml.berkeley.edu/~saez/TabFig2017prel.xls | 200 | Thu, 28 Jun 2018 23:14:06 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:10:19Z | https://eml.berkeley.edu/~saez/TabFig2017.xlsx | 404 |  | not found |
| 2026-12-21T08:10:19Z | https://eml.berkeley.edu/~saez/TabFig2017prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:20Z | https://eml.berkeley.edu/~saez/TabFig2017final.xls | 404 |  | not found |
| 2026-12-21T08:10:20Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2017.pdf | 200 | Sat, 02 Mar 2019 19:56:34 GMT | exists; SEALED/seal-adjacent: HEAD only, not downloaded |
| 2026-12-21T08:10:20Z | https://eml.berkeley.edu/~saez/TabFig2018.xls | 200 | Fri, 15 May 2020 16:41:36 GMT | exists; SEALED/seal-adjacent: HEAD only, not downloaded |
| 2026-12-21T08:10:20Z | https://eml.berkeley.edu/~saez/TabFig2018prel.xls | 200 | Mon, 10 Jun 2019 17:38:18 GMT | exists; SEALED/seal-adjacent: HEAD only, not downloaded |
| 2026-12-21T08:10:21Z | https://eml.berkeley.edu/~saez/TabFig2018.xlsx | 404 |  | not found |
| 2026-12-21T08:10:21Z | https://eml.berkeley.edu/~saez/TabFig2018prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:21Z | https://eml.berkeley.edu/~saez/TabFig2018final.xls | 404 |  | not found |
| 2026-12-21T08:10:21Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2018.pdf | 200 | Sat, 01 Feb 2020 01:36:04 GMT | exists; SEALED/seal-adjacent: HEAD only, not downloaded |
| 2026-12-21T08:10:22Z | https://eml.berkeley.edu/~saez/TabFig2019.xls | 404 |  | not found |
| 2026-12-21T08:10:22Z | https://eml.berkeley.edu/~saez/TabFig2019prel.xls | 404 |  | not found |
| 2026-12-21T08:10:22Z | https://eml.berkeley.edu/~saez/TabFig2019.xlsx | 404 |  | not found |
| 2026-12-21T08:10:22Z | https://eml.berkeley.edu/~saez/TabFig2019prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:23Z | https://eml.berkeley.edu/~saez/TabFig2019final.xls | 404 |  | not found |
| 2026-12-21T08:10:23Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2019.pdf | 404 |  | not found |
| 2026-12-21T08:10:23Z | https://eml.berkeley.edu/~saez/TabFig2020.xls | 404 |  | not found |
| 2026-12-21T08:10:23Z | https://eml.berkeley.edu/~saez/TabFig2020prel.xls | 404 |  | not found |
| 2026-12-21T08:10:23Z | https://eml.berkeley.edu/~saez/TabFig2020.xlsx | 404 |  | not found |
| 2026-12-21T08:10:24Z | https://eml.berkeley.edu/~saez/TabFig2020prel.xlsx | 404 |  | not found |
| 2026-12-21T08:10:24Z | https://eml.berkeley.edu/~saez/TabFig2020final.xls | 404 |  | not found |
| 2026-12-21T08:10:24Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2020.pdf | 404 |  | not found |
| 2026-12-21T08:11:00Z | https://eml.berkeley.edu/~saez/TabFig2016prel.xls | 404 |  | not found |
| 2026-12-21T08:11:00Z | https://eml.berkeley.edu/~saez/TabFig2016prel.xlsx | 404 |  | not found |
| 2026-12-21T08:11:00Z | https://eml.berkeley.edu/~saez/TabFig2016final.xls | 404 |  | not found |
| 2026-12-21T08:11:01Z | https://eml.berkeley.edu/~saez/TabFig2016.xlsx | 404 |  | not found |
| 2026-12-21T08:11:01Z | https://eml.berkeley.edu/~saez/TabFig2009.xls | 404 |  | not found |
| 2026-12-21T08:11:01Z | https://eml.berkeley.edu/~saez/TabFig2009prel.xls | 404 |  | not found |
| 2026-12-21T08:11:02Z | https://eml.berkeley.edu/~saez/TabFig2008prel.xls | 404 |  | not found |
| 2026-12-21T08:11:02Z | https://eml.berkeley.edu/~saez/TabFig2007prel.xls | 404 |  | not found |
| 2026-12-21T08:11:02Z | https://eml.berkeley.edu/~saez/TabFig2010prel.xls | 404 |  | not found |
| 2026-12-21T08:11:02Z | https://eml.berkeley.edu/~saez/TabFig2011.xls | 404 |  | not found |
| 2026-12-21T08:11:03Z | https://eml.berkeley.edu/~saez/TabFig2012.xls | 404 |  | not found |
| 2026-12-21T08:11:03Z | https://eml.berkeley.edu/~saez/TabFig2013.xls | 404 |  | not found |
| 2026-12-21T08:11:03Z | https://eml.berkeley.edu/~saez/TabFig2014.xls | 404 |  | not found |
| 2026-12-21T08:11:03Z | https://eml.berkeley.edu/~saez/TabFig2015.xls | 404 |  | not found |
| 2026-12-21T08:11:04Z | https://eml.berkeley.edu/~saez/TabFig2002.xls | 404 |  | not found |
| 2026-12-21T08:11:04Z | https://eml.berkeley.edu/~saez/TabFig2003.xls | 404 |  | not found |
| 2026-12-21T08:11:04Z | https://eml.berkeley.edu/~saez/TabFig2003prel.xls | 404 |  | not found |
| 2026-12-21T08:11:05Z | https://eml.berkeley.edu/~saez/TabFig2002prel.xls | 404 |  | not found |
| 2026-12-21T08:11:05Z | https://eml.berkeley.edu/~saez/TabFig2001.xls | 404 |  | not found |
| 2026-12-21T08:11:05Z | https://eml.berkeley.edu/~saez/TabFig2000.xls | 404 |  | not found |
| 2026-12-21T08:11:05Z | https://eml.berkeley.edu/~saez/TabFig1998.xls | 404 |  | not found |
| 2026-12-21T08:11:05Z | https://eml.berkeley.edu/~saez/TabFig2004final.xls | 404 |  | not found |
| 2026-12-21T08:11:06Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2016.pdf | 404 |  | not found |
| 2026-12-21T08:11:06Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2009.pdf | 404 |  | not found |
| 2026-12-21T08:11:06Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2006.pdf | 404 |  | not found |
| 2026-12-21T08:11:06Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2005.pdf | 404 |  | not found |
| 2026-12-21T08:11:07Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2004.pdf | 404 |  | not found |
| 2026-12-21T08:11:07Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2003.pdf | 404 |  | not found |
| 2026-12-21T08:11:07Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2012.pdf | 200 | Tue, 03 Sep 2013 19:48:11 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:11:07Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2011prel.pdf | 404 |  | not found |
| 2026-12-21T08:11:08Z | https://eml.berkeley.edu/~saez/pikettyqje.pdf | 200 | Tue, 25 Feb 2003 21:46:44 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:11:08Z | https://eml.berkeley.edu/~saez/piketty-saezOUP04US.pdf | 200 | Fri, 12 Nov 2004 23:14:26 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:11:08Z | https://eml.berkeley.edu/~saez/atkinson-piketty-saezJEL09series.xls | 200 | Thu, 14 Jan 2010 00:49:58 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:11:08Z | https://eml.berkeley.edu/~saez/pikettysaezqje03.xls | 404 |  | not found |
| 2026-12-21T08:11:09Z | https://eml.berkeley.edu/~saez/pikettyqje.xls | 404 |  | not found |
| 2026-12-21T08:11:09Z | https://eml.berkeley.edu/~saez/TabFig.xls | 404 |  | not found |
| 2026-12-21T08:11:09Z | https://eml.berkeley.edu/~saez/Table-Fig-QJE.xls | 404 |  | not found |
| 2026-12-21T08:11:09Z | https://eml.berkeley.edu/~saez/atkinson-piketty-saezJEL10.pdf | 200 | Fri, 25 Feb 2011 17:41:35 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:11:10Z | https://eml.berkeley.edu/~saez/piketty-saezNBER06AEAPP.pdf | 200 | Sun, 22 Jan 2006 17:00:57 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:11:10Z | https://eml.berkeley.edu/~saez/piketty-saezAEAPP06.pdf | 200 | Sat, 10 Jun 2006 18:35:24 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:13:42Z | https://eml.berkeley.edu/~saez/w8467.xls | 404 |  | not found |
| 2026-12-21T08:13:43Z | https://eml.berkeley.edu/~saez/w8467appendix.xls | 404 |  | not found |
| 2026-12-21T08:13:43Z | https://eml.berkeley.edu/~saez/w8467data.xls | 404 |  | not found |
| 2026-12-21T08:13:43Z | https://eml.berkeley.edu/~saez/pikettyqjeappendix.xls | 404 |  | not found |
| 2026-12-21T08:13:44Z | https://eml.berkeley.edu/~saez/pikettyqje.xls | 404 |  | not found |
| 2026-12-21T08:13:44Z | https://eml.berkeley.edu/~saez/pikettysaezqje.xls | 404 |  | not found |
| 2026-12-21T08:13:45Z | https://eml.berkeley.edu/~saez/tabfig.xls | 404 |  | not found |
| 2026-12-21T08:13:45Z | https://eml.berkeley.edu/~saez/TabFigQJE.xls | 404 |  | not found |
| 2026-12-21T08:13:45Z | https://eml.berkeley.edu/~saez/TabFig1998.xls | 404 |  | not found |
| 2026-12-21T08:13:45Z | https://eml.berkeley.edu/~saez/TabFig2000.xls | 404 |  | not found |
| 2026-12-21T08:13:46Z | https://eml.berkeley.edu/~saez/TabFig2001.xls | 404 |  | not found |
| 2026-12-21T08:13:46Z | https://eml.berkeley.edu/~saez/TabFig2002.xls | 404 |  | not found |
| 2026-12-21T08:13:46Z | https://eml.berkeley.edu/~saez/TabFig2003.xls | 404 |  | not found |
| 2026-12-21T08:13:47Z | https://eml.berkeley.edu/~saez/piketty-saezOUP04USdata.xls | 404 |  | not found |
| 2026-12-21T08:13:47Z | https://eml.berkeley.edu/~saez/piketty-saezOUP04US.xls | 404 |  | not found |
| 2026-12-21T08:13:47Z | https://eml.berkeley.edu/~saez/piketty-saezappendix.pdf | 404 |  | not found |
| 2026-12-21T08:13:48Z | https://eml.berkeley.edu/~saez/pikettyqjeappendix.pdf | 404 |  | not found |
| 2026-12-21T08:13:48Z | https://eml.berkeley.edu/~saez/piketty-saezNBER06.xls | 404 |  | not found |
| 2026-12-21T08:13:48Z | https://eml.berkeley.edu/~saez/pikettysaezNBER01.pdf | 404 |  | not found |
| 2026-12-21T08:13:49Z | https://eml.berkeley.edu/~saez/nber8467.pdf | 404 |  | not found |
| 2026-12-21T08:13:49Z | https://eml.berkeley.edu/~saez/pikettysaez01.pdf | 404 |  | not found |
| 2026-12-21T08:13:49Z | https://eml.berkeley.edu/~saez/tabfigure.xls | 404 |  | not found |
| 2026-12-21T08:13:49Z | https://eml.berkeley.edu/~saez/Tables.xls | 404 |  | not found |
| 2026-12-21T08:13:50Z | https://eml.berkeley.edu/~saez/TabFig2009.xlsx | 404 |  | not found |
| 2026-12-21T08:13:50Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2009prel.pdf | 404 |  | not found |
| 2026-12-21T08:13:50Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2006prel.pdf | 200 | Sun, 16 Mar 2008 01:19:25 GMT | exists; pre-seal file, downloaded (see section 3) |
| 2026-12-21T08:13:50Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2003.pdf | 404 |  | not found |
| 2026-12-21T08:13:51Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2002.pdf | 404 |  | not found |
| 2026-12-21T08:13:51Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2005.pdf | 404 |  | not found |
| 2026-12-21T08:13:55Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2004prel.pdf | 404 |  | not found |
| 2026-12-21T08:13:56Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2004final.pdf | 404 |  | not found |
| 2026-12-21T08:13:56Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2004-prel.pdf | 404 |  | not found |
| 2026-12-21T08:13:56Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2004_prel.pdf | 404 |  | not found |
| 2026-12-21T08:13:56Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2005prel.pdf | 404 |  | not found |
| 2026-12-21T08:13:57Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2005final.pdf | 404 |  | not found |
| 2026-12-21T08:13:57Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2005-prel.pdf | 404 |  | not found |
| 2026-12-21T08:13:57Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2005_prel.pdf | 404 |  | not found |
| 2026-12-21T08:13:57Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2007prel.pdf | 404 |  | not found |
| 2026-12-21T08:13:58Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2007final.pdf | 404 |  | not found |
| 2026-12-21T08:13:58Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2007-prel.pdf | 404 |  | not found |
| 2026-12-21T08:13:58Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2007_prel.pdf | 404 |  | not found |
| 2026-12-21T08:13:58Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2008prel.pdf | 404 |  | not found |
| 2026-12-21T08:13:59Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2008final.pdf | 404 |  | not found |
| 2026-12-21T08:13:59Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2008-prel.pdf | 404 |  | not found |
| 2026-12-21T08:13:59Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2008_prel.pdf | 404 |  | not found |
| 2026-12-21T08:13:59Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2009prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:00Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2009final.pdf | 404 |  | not found |
| 2026-12-21T08:14:00Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2009-prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:00Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2009_prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:00Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2010prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:00Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2010final.pdf | 404 |  | not found |
| 2026-12-21T08:14:01Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2010-prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:01Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2010_prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:01Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2011prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:01Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2011final.pdf | 404 |  | not found |
| 2026-12-21T08:14:02Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2011-prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:02Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2011_prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:02Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2012prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:02Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2012final.pdf | 404 |  | not found |
| 2026-12-21T08:14:03Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2012-prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:03Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2012_prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:03Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2013prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:03Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2013final.pdf | 404 |  | not found |
| 2026-12-21T08:14:04Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2013-prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:04Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2013_prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:04Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2014prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:04Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2014final.pdf | 404 |  | not found |
| 2026-12-21T08:14:05Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2014-prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:05Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2014_prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:05Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2015prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:05Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2015final.pdf | 404 |  | not found |
| 2026-12-21T08:14:06Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2015-prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:06Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2015_prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:06Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2016prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:06Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2016final.pdf | 404 |  | not found |
| 2026-12-21T08:14:07Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2016-prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:07Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2016_prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:07Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2017prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:07Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2017final.pdf | 404 |  | not found |
| 2026-12-21T08:14:08Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2017-prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:08Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2017_prel.pdf | 404 |  | not found |
| 2026-12-21T08:14:08Z | https://eml.berkeley.edu/~saez/saez-UStopincomes.pdf | 404 |  | not found |
| 2026-12-21T08:14:08Z | https://eml.berkeley.edu/~saez/UStopincomes.pdf | 404 |  | not found |
| 2026-12-21T08:14:09Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2009.pdf | 404 |  | not found |
| 2026-12-21T08:14:09Z | https://eml.berkeley.edu/~saez/saez-UStopincomes-2006.pdf | 404 |  | not found |
| 2026-12-21T08:14:09Z | https://eml.berkeley.edu/~saez/TabFig2017final.xls | 404 |  | not found |
| 2026-12-21T08:14:09Z | https://eml.berkeley.edu/~saez/TabFig2016prel.xls | 404 |  | not found |
| 2026-12-21T08:15:53Z | https://eml.berkeley.edu/~saez/TabFigNBER.xls | 404 |  | not found |
| 2026-12-21T08:15:54Z | https://eml.berkeley.edu/~saez/tabfig2000.xls | 404 |  | not found |
| 2026-12-21T08:15:54Z | https://eml.berkeley.edu/~saez/TabFig2000prel.xls | 404 |  | not found |
| 2026-12-21T08:15:54Z | https://eml.berkeley.edu/~saez/pikettysaezQJE.xls | 404 |  | not found |
| 2026-12-21T08:15:54Z | https://eml.berkeley.edu/~saez/ineqUS.xls | 404 |  | not found |
| 2026-12-21T08:15:55Z | https://eml.berkeley.edu/~saez/IneqUS.xls | 404 |  | not found |
| 2026-12-21T08:15:55Z | https://eml.berkeley.edu/~saez/IneqUS8.pdf | 404 |  | not found |
| 2026-12-21T08:15:55Z | https://eml.berkeley.edu/~saez/pikettyqje-tables.xls | 404 |  | not found |
| 2026-12-21T08:15:56Z | https://eml.berkeley.edu/~saez/USdata.xls | 404 |  | not found |
| 2026-12-21T08:15:56Z | https://eml.berkeley.edu/~saez/tab-fig.xls | 404 |  | not found |
| 2026-12-21T08:15:56Z | https://eml.berkeley.edu/~saez/Tabfig2002.xls | 404 |  | not found |
| 2026-12-21T08:15:56Z | https://eml.berkeley.edu/~saez/TabFig2002update.xls | 404 |  | not found |
| 2026-12-21T08:15:56Z | https://eml.berkeley.edu/~saez/TabFig2003.xls | 404 |  | not found |
| 2026-12-21T08:15:57Z | https://eml.berkeley.edu/~saez/TabFigUS.xls | 404 |  | not found |
| 2026-12-21T08:15:57Z | https://eml.berkeley.edu/~saez/tablesfigures.xls | 404 |  | not found |
| 2026-12-21T08:15:57Z | https://elsa.berkeley.edu/~saez/TabFig2004.xls | 301 |  | redirect |
| 2026-12-21T08:15:58Z | https://emlab.berkeley.edu/users/saez/TabFig2004.xls | curl: (60) SSL: no a |  | failed: curl: (60) SSL: no alternative certificate subject name matches target host name |
| 2026-12-21T08:15:58Z | https://emlab.berkeley.edu/users/saez/piketty-saezOUP04US.pdf | curl: (60) SSL: no a |  | failed: curl: (60) SSL: no alternative certificate subject name matches target host name |
| 2026-12-21T08:15:59Z | http://elsa.berkeley.edu/~saez/TabFig2015prel.xls | 301 |  | redirect |

### 4b. Other fetch attempts

| time (UTC) | URL | status size type | outcome |
|---|---|---|---|
| 2026-12-21T08:09:35Z | https://eml.berkeley.edu/~saez/ | 200 63818 | saved to sources/raw/landing; read for link names/dates only |
| 2026-12-21 | http://web.archive.org/cdx/search/cdx?url=eml.berkeley.edu/~saez/TabFig2017.xls... | 403 | 'Blocked by egress policy'; not retried |
| 2026-12-21 | https://web.archive.org/web/2018/https://eml.berkeley.edu/~saez/ | curl reset (35) | blocked; not retried |
| 2026-12-21 | https://archive.org/ | 000 | blocked |
| 2026-12-21 | https://web.archive.org/web/2016/https://eml.berkeley.edu/~saez/ (WebFetch) | SITE_BLOCKED | blocked |
| 2026-12-21T08:13:32Z | https://www.nber.org/papers/w8467 | 403 425 text/html; charset=utf-8 | blocked/forbidden (403) |
| 2026-12-21T08:13:32Z | https://www.nber.org/system/files/working_papers/w8467/w8467.pdf | 403 425 text/html; charset=utf-8 | blocked/forbidden (403) |
| 2026-12-21T08:13:32Z | https://www.nber.org/papers/w8467.pdf | 403 425 text/html; charset=utf-8 | blocked/forbidden (403) |
| 2026-12-21T08:13:32Z | https://www.nber.org/papers/w11955 | 403 424 text/html; charset=utf-8 | blocked/forbidden (403) |
| 2026-12-21T08:13:33Z | https://elsa.berkeley.edu/~saez/ | 200 63818 text/html | ok |
| 2026-12-21T08:13:34Z | https://eml.berkeley.edu/~saez/pikettysaezQJE03.pdf | 404 146 text/html | 404 |
| 2026-12-21T08:13:34Z | https://eml.berkeley.edu/~saez/w8467.pdf | 200 1815129 application/pdf | ok |
| 2026-12-21T08:15:27Z | https://www.cbpp.org/7-10-06inc.htm | 403 5955 | blocked/forbidden (403) |
| 2026-12-21T08:15:28Z | https://www.cbpp.org/3-29-07inc.htm | 403 5955 | blocked/forbidden (403) |
| 2026-12-21T08:15:29Z | https://econpapers.repec.org/RePEc:nbr:nberwo:8467 | 200 13972 | ok |
| 2026-12-21T08:15:29Z | https://www.nber.org/system/files/working_papers/w11955/w11955.pdf | 403 425 | blocked/forbidden (403) |
| 2026-12-21T08:15:42Z | https://u.demog.berkeley.edu/~jrw/Biblio/Eprints/%20P-S/piketty.saez.2002.pdf | curl: (35) Recv failure: Connection reset by peer | curl: (35) Recv failure: Connection reset by peer |
| 2026-12-21T08:18:10Z | https://eml.berkeley.edu/robots.txt | 200 110 | ok |
| 2026-12-21T08:18:10Z | https://eml.berkeley.edu/~saez/robots.txt | 404 146 | 404 |
| 2026-12-21T08:18:11Z | https://www.berkeley.edu/terms-of-use | 404 47230 | 404 |
| 2026-12-21T08:18:12Z | https://eml.berkeley.edu/ | 200 64108 | ok |
| 2026-12-21 | https://eml.berkeley.edu/~saez/w8467.pdf (GET) | 200 1815129 | downloaded; NBER WP 8467 appendix tables |
| 2026-12-21 | https://www.nber.org/papers/w8467 and /system/files/working_papers/w8467/w8467.pdf, /papers/w8467.pdf, /papers/w11955, /system/files/working_papers/w11955/w11955.pdf | 403 | nber.org forbids automated retrieval; not retried; Saez-hosted copy used |
| 2026-12-21 | https://www.cbpp.org/7-10-06inc.htm, 3-29-07inc.htm (curl) | 403 | blocked for curl; read through WebFetch (dates only) |
| 2026-12-21 | https://www.cbpp.org/3-29-07inc.htm, 7-10-06inc.htm (WebFetch) | ok | page marked 'Revised October 24, 2007' / 'Revised October 13, 2006'; cites TabFig2005prel.xls / TabFig2004prel.xls; no original date printed |
| 2026-12-21 | https://u.demog.berkeley.edu/~jrw/Biblio/Eprints/%20P-S/piketty.saez.2002.pdf | curl (35) reset | failed; not needed |
| 2026-12-21 | https://emlab.berkeley.edu/users/saez/... | TLS name mismatch (60) | failed; not retried (never disabled verification) |
| 2026-12-21 | https://econpapers.repec.org/RePEc:nbr:nberwo:8467 | 200 13972 | saved; 'Date: 2001-09' |
| 2026-12-21 | WebSearch x2 (Piketty Saez TabFig updates; updated to 2002/2003) | ok | returned only already-known URLs; no earlier xls found |
| 2026-12-21 | elsa.berkeley.edu/~saez/ , elsa.berkeley.edu/~saez/TabFig2004.xls, http://elsa.berkeley.edu/~saez/TabFig2015prel.xls | 200 / 301 / 301 | same host redirect (elsa -> eml); cited in Saez notes |
