# Source and rights log

All work dated 2026-12-21. The full rights table, with retrieval, automation, AI processing, retention, derived use and sharing for each source, is in `memos/data_rights_auditor.md` section D. This file summarises it and adds the sources used after that audit. "Tool copy" means read through a fetch tool, sometimes a stored copy, so wording may be paraphrased unless quoted.

## What each source allows

| Source | Used for | Position |
|---|---|---|
| SEC EDGAR filings and full-text search | Rights offers, REIT tenders, blank-check redemptions | Free access; automated use allowed with a declared agent, up to 10 requests a second. No statement found on AI use, retention or sharing |
| Cboe DataShop option quotes, trades, Open-Close | Documentation only | Paid. Internal use, no redistribution. No AI clause: written permission needed first. Open-Close shows customer type; nothing shows account size |
| NYSE Daily TAQ | Documentation only (rights prices) | Paid licence not opened: unknown |
| OCC | Contract rules | Specifications page read by the analyst; refused (403) for the auditor and referee. Volume and exercise reports not opened |
| FINRA site (bond tape) | Terms only | Terms bar automated collection, databases and AI use |
| Fidelity, Schwab, Interactive Brokers, Robinhood, E*TRADE pages | Current rules and fees | Read as public pages. Fidelity bars automated or repeated collection. Wording is current, not pre-2019 |
| County tax sale platforms | None | Refused automated requests (403); terms unread |
| Central Trade & Transfer | Public terms only | Bidder rules are behind a login; not attempted |
| Academic papers | Mechanism and seller identity | Return estimates not used to rank |

## Added by the director after the audit

| Source | Access | Used for |
|---|---|---|
| [Mitchell and Pulvino](https://conference.nber.org/confer/2010/Risks10/Mitchell_Pulvino.pdf) (NBER conference draft, 2010) | Tool copy | Who sold blank-check shares in autumn 2008 |
| [University of Pennsylvania SPAC paper](https://economics.sas.upenn.edu/sites/default/files/filevault/13-013.pdf); [Exeter SPAC paper](https://ore.exeter.ac.uk/rest/bitstreams/111846/retrieve) | Tool copies | Holders are described as hedge funds and institutions |
| [Andersen and Nielsen](https://cear.gsu.edu/files/2016/11/WP_2016_10_Fire_Sales_MS_FINAL_MAIN_2016_1114.pdf) | Tool copy | Danish estate house sales |
| [Interactive Brokers redemption page](https://www.interactivebrokers.com/support/faq/content/request-special-purpose-acquisition-company-160415308) | Tool copy | $100 fee per request; payment typically in one to three weeks |
| [Schwab pricing guide](https://www.schwab.com/legal/schwab-pricing-guide-for-individual-investors) | Tool copy | $0 voluntary reorganisation; blank-check redemption not named |
| [Cboe Rule 5.32](https://www.sec.gov/files/rules/sro/cboe/2025/34-102615-ex5.pdf) | Tool copy | Customer order priority |
| [Fidelity bond FAQ](https://fidelity.com/fixed-income-bonds/faqs-trading-bonds) | Tool copy | Limit orders to buy in the secondary market |
| 322 EDGAR filings, 2006 to 2018 | Direct download, amounts masked before display; text not kept in this folder | Blank-check count and traces |

## Seal

No observation dated 2019-03-29 or later was collected, and no price or return was used. EDGAR searches set the end date on the server. The final 30% and other protected windows were not touched.

Accidental exposures, all logged where they occurred and none used: prior offers described as fully subscribed; one county's 2007 sale total; REIT redemption counts; the Gabelli 2001 subscription price and share prices; whether one blank-check company traded above or below trust value; shares redeemed in one Arowana extension; outcome figures inside academic papers, including two whose samples run past the seal; post-seal titles in search results.

**Borderline.** The protocol allows published papers. One unpublished working paper (Lopez Avila, 2014 to 2022) was read for who trades options. It did not affect the ranking. One published paper (Bryzgalova and co-authors) uses November 2019 to June 2021 data and is cited only for who sells and when.

## Unresolved permissions and gaps

AI use of DataShop data; TAQ purchase licence; OCC terms; county auction terms; web archive unreachable, so no pre-2019 broker policy could be read first-hand.

Per-scout search logs with failures and exclusions: `memos/securities_scout.md` section 5, `memos/credit_scout.md`, `memos/secondary_scout.md` section 3.
