# Event traces

Amounts, ratios and prices are left out. Times are New York time. "Computed" dates use the settlement cycle of the period (three business days until 2017-09-05). The longest chain found is the blank-check redemption, so it is traced first. None of these events shows a household seller.

## A. Blank-check shares redeemable for trust cash

Rule: earliest filing on each of the first two distinct dates, from 2011 on, in `data/director_spac_events.csv`, plus the earliest-read exclusion. Earlier offers with other wording may exist.

| | Event 1 | Event 2 | Near miss |
|---|---|---|---|
| Issuer | 57th Street General Acquisition Corp, CIK 1476719 | Australia Acquisition Corp, CIK 1499593 | Acquicor Technology Inc, CIK 1337675 |
| Record | SC TO-I, [0000950123-11-015917](https://www.sec.gov/Archives/edgar/data/1476719/0000950123-11-015917.txt) | SC TO-I, [0001144204-12-039898](https://www.sec.gov/Archives/edgar/data/1499593/0001144204-12-039898.txt) | DEFM14A, [0001144204-07-003737](https://www.sec.gov/Archives/edgar/data/1337675/0001144204-07-003737.txt) |
| Where to look | Exhibit (a)(1)(A), cover and "Summary Term Sheet" | Exhibit (a)(1)(A), cover and "Summary Term Sheet" | Cover letter and "Conversion Rights" |
| Public | Accepted Fri 2011-02-18 21:55, filing date 2011-02-22 | Accepted 2012-07-17 17:20 | Filed 2007-01-29 |
| Venue | OTC Bulletin Board, SQTC | Nasdaq Capital Market, AAC | Not recorded |
| First retail order after the signal | 2011-02-22, the next trading day (computed) | 2012-07-18 (computed) | Too late: record date was 2007-01-16 |
| Last purchase that settles in time | 2011-03-17 (computed) | 2012-08-08 (computed) | n/a |
| Last action | 2011-03-22 17:00, unless extended (amendments followed) | 2012-08-13 midnight, unless extended | Vote on 2007-02-15 |
| Further cash call | None | None | None |
| Title and cash | Shares held by the depositary until acceptance; paid "promptly" after expiry if conditions are met | Same | Certificate due the business day before the meeting |
| Cash source | Trust account | Trust account | Trust account |
| If the deal fails | Offer lapses, shares returned, trust paid on liquidation | Same | n/a |
| Seller, buyer, fill | Not in any record | Not in any record | n/a |
| Why in or out | Any holder may tender | Any holder may tender | "You must affirmatively vote against the merger proposal", and only record holders vote |

## B. Listed subscription rights

Two events (Gabelli Equity Trust, filed 2001-01-18; Bay View Capital, filed 2001-04-16) and a near miss (United States Lime & Minerals, filed 2001-01-03, rights not transferable). Full clocks, filing sections and page positions are in `memos/data_rights_auditor.md` section B. The referee rebuilt the Gabelli clock independently in `memos/referee.md` section 3.

## C. Expiring options: where the chain breaks

Only a contract class and an expiry can be documented, for example mini options on SPY expiring 2013-03-22. No series listing was opened, no record names a seller, marks a forced sale or shows the seller's cash. **These are not two real events**, and the selection rule was not met. Details: `memos/data_rights_auditor.md` section C.
