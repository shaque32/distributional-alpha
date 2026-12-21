# Data rights audit - RESULT

Role: Data rights auditor. Model: Sonnet 5.5 (claude-sonnet-5-5). Effort: the directive assigns "Sonnet, high"; my runtime does not expose the effort setting, so I cannot confirm it. Access date: 2026-12-21. Work was single-session; no independence from other roles was tested.

## Bottom line
No lawful source was found that an AI agent may use now, at no cost and without creating an account, for dated daily US stock prices that include exited stocks, splits and dividends for 2003-2023. This is a finding about rights, not about the signal. Prices stay unopened; the forecast-only route is not affected by this.

Missing permission, stated exactly: written permission (in terms or from the vendor) to retrieve, store and process, with an AI agent in a private local workspace, daily raw and adjusted closes, split and dividend records and delisting events for all US-listed common stocks including exited issuers, 2003-2023, without a fee and without agent-side account creation. No free source read grants all of that.

Single precise request that would resolve it (for Shayan): decide whether to personally open one individual-use account with a vendor whose terms expressly cover authorised AI agents (Massive, formerly Polygon, Individuals ToS section 3.3 and section 7 are the only such terms I read) on the plan the vendor documents as having 20+ years of history, and obtain the vendor's written answer to two questions: (a) are delisted tickers included back to 2003, and (b) is processing by an AI agent in a private workspace within "Individual Use" (model training is barred by Market Data ToS section 5(g)). That needs money and an account, which the directive forbids to me, so I did not do it. If he declines, the price route stays closed.

## What I checked (full detail in rights_ledger.csv, 20 rows)
Tools: WebFetch and WebSearch only; no price, return or volume observation was fetched and no file was downloaded. No accounts, keys or payments. Stooq could not be read at all: both the site and its robots.txt were refused by the fetch tool as robots_disallowed, so its terms are unknown.

| Source | Verdict | Deciding fact |
|---|---|---|
| Stooq | unclear | terms unreadable; fetch refused (robots_disallowed) |
| Yahoo Finance | prohibited | Terms 2(d)(ix): no "automated means" without express prior permission; no commercial use |
| Alpha Vantage | prohibited (rule) | key sign-up ("Get Free API Key"); full history and adjusted series are premium |
| Tiingo | prohibited (free tier) | token/registration; Starter/Trial plans may not persist data; AI/ML use restricted (1.6, 1.7); delisted coverage not stated |
| Nasdaq Data Link / WIKI | unclear | terms and WIKI page unreadable (client_error); docs call WIKI public domain but examples end 2015; end date not verified |
| Polygon/Massive | unclear | personal use and authorised AI agents addressed, ML training barred; account/key; 20+ years only on Advanced plan; delisted not stated |
| EODHD | unclear (paid) | personal storage/analysis allowed, AI not addressed; subscription and account |
| Financial Modeling Prep | unclear | personal AI analysis allowed, training barred, storage restricted, account; delisted not stated |
| Marketstack | unclear | operative terms not read |
| Alpaca | unclear | per directive; terms PDF unread; historical "Since 2016"; auth required |
| IEX Cloud | unavailable | retired Aug 31, 2024 (secondary source only) |
| Nasdaq.com | prohibited | Terms: no "process, whether automated or manual, to capture data"; /api/v1 disallowed in robots.txt |
| SEC | n/a | public information, no prices; 10 requests/second; no unclassified bots |
| CRSP/WRDS | prohibited | licensed only; WRDS: loading data into LLMs "is prohibited" |
| Ken French | n/a | portfolios/factors only; no redistribution |
| Hugging Face mirror | prohibited | licence "other", derived from a paid vendor |

One search found no permissively licensed academic release of daily stock prices; not exhaustive.

## Cash benchmark
Series: DTB3, 3-Month Treasury Bill Secondary Market Rate, Discount Basis (daily, from 1954-01-04) and DGS3MO, 3-Month Treasury Constant Maturity, investment basis (daily, from 1981-09-01); both are Federal Reserve H.15. FRED terms (https://fred.stlouisfed.org/legal/): personal non-commercial use allowed, but the API needs a registered key, "Store, cache, or archive any portion of the FRED Services or FRED Content" is barred, and use in "development or training of any software program or system or machine learning" is restricted. DTB3 carries a copyright notice; DGS3MO is tagged "Public Domain: Citation Requested". So FRED is a usable benchmark choice but not cleared for an agent to fetch and store; observations were not downloaded.
Cleaner route: Treasury Fiscal Data API is explicitly open ("does not require a user account or registration for a token"; data may be copied, adapted and redistributed for commercial and non-commercial use), but I did not confirm that it hosts a daily 3-month bill series. The Treasury "Daily Treasury Bill Rates" and the Fed H.15 Data Download Program are the primary sources; their pages show no use terms and the policy pages could not be fetched. One further read (Treasury Site Policies, Fed Website Policies) would settle it.

## Broker assumptions (broker_assumptions.md)
- Confirmed: IBKR FAQ 92012440: "At the Opening and At the Close order types are not supported with fractional shares." The FAQ does not name MOO/MOC/LOO/LOC; the mapping is inference.
- Minimums: USD 1 monetary or 0.0001 share. Fractional trading launched Nov 25, 2019 (WealthManagement, Nov 27, 2019); nothing earlier. The $15.62 slot equals $250/16. Before late 2019 it can only buy whole shares of stocks priced at or below it, so equal-slot sizing is not executable across the universe for roughly 13.9 of a ~2006-2020 development window; forecast-only for those years.
- Fees (2026 snapshot only): Pro Fixed USD 0.005/share, minimum USD 1.00; Pro Tiered from USD 0.0035/share, minimum USD 0.35; Lite commission-free on qualifying US listings. From the minimums alone, Fixed is 6.40% per side of a $15.62 order. SEC Section 31 current rate USD 0.0000206 x sales; FINRA TAF text was garbled. Historical schedules and rates were not retrieved.
- Open fill: not established. I found no IBKR page saying how a small or fractional market order at the open is filled; daily-bar open and auction prints must not be credited. Entry would need intraday data and a stressed spread.
- Settlement: T+3 until Sept 4, 2017; T+2 from Sept 5, 2017 (SEC rule page); T+1 from May 28, 2024 (SEC press release 2024-62). Dev window sees only T+3 and T+2.

## Local-workflow note
Only Massive's terms contemplate this. Its Market Data ToS section 5(c) lets you share "analyses that don't contain the data", so an owner-run local script producing aggregated outputs could be compliant if the owner holds the account. Unverified for delisted coverage and plan depth, and it needs spending, so it stays a proposal.

## Remains / what I could not do
- Stooq, Nasdaq Data Link, Nasdaq.com terms-of-use, Tiingo about/terms, WRDS terms, Alpaca T&C PDF, Marketstack operative terms: unreadable or unread.
- Fractional order hours and open-fill mechanics at IBKR; historical fee schedules.
- Academic/open releases: one search only.
- Whether any vendor covers delisted US stocks back to 2003: stated nowhere in the terms/docs read.

## Files and hashes (sha256)
- rights_ledger.csv af7e57284f618c9117bd9ea86771d6a75d42e33d4bd14d9621435cb7332de4a3
- broker_assumptions.md d198ceb000c1ec489aea12118ec58f8328e4f7e60944bf462f885745b58ebe2d
- scripts/make_ledger.py 2de5b629b4ec8cb222b4e6bdd1acb2360561c209f8a53d7c188b1cb9b6fbb087
Rebuild: `python3 -I scripts/make_ledger.py rights_ledger.csv`
