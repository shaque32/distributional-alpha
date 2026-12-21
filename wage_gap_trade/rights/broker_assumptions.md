# Broker assumptions (Interactive Brokers) - access date 2026-12-21

All items come from public IBKR/SEC pages read with WebFetch. The fetch tool sometimes paraphrases; "quote" below means the tool returned quoted text. Pages are 2026 snapshots; historical fee schedules were NOT retrieved.

## 1. Fractional shares and auction orders - CONFIRMED
- URL: https://www.interactivebrokers.com/support/faq/content/order-types-use-fractional-shares-92012440 (FAQ "What order types can I use with fractional shares?", no last-updated date).
- Quote: "At the Opening and At the Close order types are not supported with fractional shares."
- Supported with fractions: Limit, Limit if Touched, Market, Market if Touched, Stop, Stop Limit, Stop-Trailing Stop, Stop-Trailing Stop Limit, Trailing Limit if Touched, Trailing Market if Touched.
- The FAQ does not use the abbreviations MOO/MOC/LOO/LOC; the mapping "At the Opening / At the Close" to those is an inference (plain-language equivalents). Whether IBKR's "Limit-on-Open/Close" variants are also excluded is therefore inferred, not quoted.
- Not established: time-in-force options, or hours for fractional orders (the FAQ, trading-hours FAQ and fractional pages do not say; the .ie fractional page only carries the banner "Access 10,000+ US Stocks and ETFs day and night" without tying it to fractional orders).

## 2. Minimums and eligibility
- https://www.interactivebrokers.ie/en/trading/fractional-trading.php: "Orders submitted in share increments must be entered for at least 0.0001 shares." "Orders submitted in monetary increments must be for a minimum of USD 1."
- https://www.interactivebrokers.com/en/trading/fractional-trading.php: "invest as little as USD 1"; 10,500+ eligible US stocks/ETFs; "IBKR may close positions in stocks that become ineligible." Eligible list "is subject to change without notice" (FAQ 83257314). A delisted/ineligible stock therefore cannot be newly bought in fractions.
- https://ibkb.interactivebrokers.com/fr/node/3416: "the fractional component may not execute until the order becomes marketable (and therefore may not execute at all)"; "Fractional trading is supported via FIX/CTCI but not via API at this time" (page undated, may be old).

## 3. Fill at the regular open - NOT ESTABLISHED
- No IBKR page read says a fractional Market order submitted before 09:30 ET is filled in the opening auction. Auction order types are excluded, so the modeled entry price must NOT be the official opening-auction print or the daily bar's open. Execution is "automatically calculated" by IBKR with smart routing (fractional-trading page), which gives no price guarantee.
- A defensible proxy needs intraday data (first regular-session trade after 09:30, plus a spread/slippage stress). Daily bars cannot supply it. Treat the original "enter at the open" rule as unexecutable as written; a changed rule (e.g. enter at the close of session 1, or a limit order) is a separate proposal, per the directive.

## 4. Fractional availability dates
- https://www.wealthmanagement.com/wealth-management-industry-trends/interactive-brokers-rolls-out-fractional-trading (dated Nov 27, 2019; announcement Nov 25, 2019): clients "can now trade fractional shares of nearly any U.S. stock"; individual customers only, advisors "in the coming weeks".
- So before 2019-11-25 no fractional trading existed at IBKR (inference from launch announcement; the IBKR communique page returned empty).
- Logic, no prices needed: the directive's $15.62 equals $250 / 16 slots. Before late 2019, an order must be a whole number of shares, so a $15.62 slot can only buy a stock whose single share costs at most $15.62 - a tiny, unrepresentative, low-price subset (possibly distressed or micro-cap) - and each purchase has lumpy size error. Any development sample before Nov 2019 therefore cannot execute the "equal $15.62 slot" rule across the eligible universe. The fraction of dev years pre-fractional: if the dev sample is ~2006-2020, roughly 13.9 of ~14.x years. FLAG: results for those years could only be forecast-level, not attainable profit, unless the sizing rule is changed (separate proposal).

## 5. Commissions and fees (current page snapshot only)
- https://www.interactivebrokers.com/en/pricing/commissions-stocks.php (fetch retrieved_at 2026-10-27; page truncated, partly garbled): 
  - Pro Tiered: USD 0.0035/share at the lowest tier; minimum USD 0.35 per order; max 1% of trade value (also stated as 0.5% for tiered in the general notes).
  - Pro Fixed: USD 0.005/share, minimum USD 1.00, max 1% of trade value.
  - Lite: commission-free for qualifying US-listed stocks/ETFs (also https://www.interactivebrokers.com/en/index.php?f=1590&p=stk: "No minimums per order"). Footnote: if OnClose, OnOpen, outside-RTH or sub-USD 1 orders exceed 10% of monthly US stock volume, the lesser of USD 0.005/share or 1% of trade value applies.
  - Fractional: "same rates as whole shares, with a minimum of USD 0.01" (page text garbled; "greater of 1% of trade value or USD 0.01" is the tool's reading - ambiguous, verify).
  - Pass-through (Tiered): SEC transaction fee "USD 0.0000206 x value of aggregate sales" (current rate; the rate changes by fiscal year and earlier rates were not retrieved), FINRA TAF shown as "USD 0.00 x quantity sold" with a fee holiday Oct 1 - Dec 31, 2026 (garbled; the historical TAF was nonzero - not retrieved), CAT fee USD 0.000003/share, NSCC/DTC USD 0.00020/share.
- Arithmetic from quoted minimums only: on a $15.62 slot, a $1.00 Fixed minimum is 6.40% per side (12.8% round trip); the $0.35 Tiered minimum is 2.24% per side (4.5% round trip). Lite has no minimum. Costs for any historical year need that year's schedule (not retrieved), and Lite's historical availability (launched circa 2019) was not verified.
- SEC Section 31 and FINRA TAF apply to sales only; rates must be taken per year from SEC/FINRA fee-rate advisories (not retrieved here).

## 6. Settlement cycle
- T+3 to T+2: https://www.sec.gov/rules-regulations/2017/03/securities-transaction-settlement-cycle: compliance date "September 5, 2017"; the rule shortens the cycle "from three business days after the trade date ("T+3") to two business days after the trade date ("T+2")". So T+3 through Sept 1, 2017 trades (Sept 4 was Labor Day); T+2 from Sept 5, 2017.
- T+1: https://www.sec.gov/news/press-release/2024-62 (dated May 21, 2024): one-business-day cycle takes effect May 28, 2024. Dev period (<2024) therefore uses T+3 then T+2 only.
- In a cash account, sale proceeds are unavailable for new purchases until settlement; this constrains slot reuse (not verified from an IBKR page; model as a conservative assumption).

## Summary flags
1. Auction exclusion: confirmed by IBKR FAQ (quote above).
2. Open fill price for small/fractional orders: not established; do not use daily open.
3. Pre-Nov 25, 2019: no fractions; equal-slot sizing not executable.
4. Fees: only 2026 snapshot; per-year schedules needed; Fixed minimum would dominate a $15.62 ticket.
