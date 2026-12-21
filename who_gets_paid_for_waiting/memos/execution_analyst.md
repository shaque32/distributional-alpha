# Execution analyst memo: counts, cash ledger, hurdles

Written 2026-12-21. No prices, returns or outcomes were retrieved; every price and strike here is a round illustrative number. Required discounts are not observed discounts. No verdict recommendation is made.

> **Director correction, 2026-12-21.** The tables below use the scout's 148 rows. The auditor later removed 10 invalid rows, so the code and `out/execution_output.txt` now run on 138 (7.7 a year, 130 years; strict-cap feasible 92, 5.1 a year, 196 years; less the largest family 78, 4.3 a year, 231 years). Where this memo and the output file differ, the output file is current.

Rerun (standard library, rebuilds both outputs and runs 22 tests):
`python3 -I /mnt/project-files/patient-buyer/code/execution_run.py`

Files: `code/execution_{params,ledger,counts,costs,run}.py`, `code/tests/test_execution.py`, `out/execution_output.txt`, `out/execution_tests.txt`. Every input, with its tag (verified URL / assumption / unknown), is in `code/execution_params.py`.

## 1. Counts

No lead has a verified count of feasible filled bets: fill rates are unknown for all four.

### L2, listed transferable rights, 2001-2018 (148 events)

| Stage | Events | Per year | Years to 1,000 |
|---|---|---|---|
| Raw = unique decisions = observable | 148 | 8.2 | 122 |
| Retail-eligible, conservative (6 foreign-issuer offers out: assumption) | 142 | 7.9 | 127 |
| Feasible cash, ceiling (no loss cap, $250 each) | 148 | 8.2 | 122 |
| Feasible under the $250/$500 caps | 98 | 5.4 | 184 |
| Conservative: the 98 less the largest sponsor family (15) | 83 | 4.6 | 217 |
| Plausible fills | unknown | 50% of 83: 2.3; 25%: 1.2 | 434; 867 |

The by-year table is in output section 1. Observable means the prospectus was filed at least one business day before the assumed last purchase (3 business days before expiry). Feasible cash assumes odd lots of rights and a subscription that can be sized to $250; neither the subscription price nor the ratio is collected per event.

Clusters of the 148 (count; largest; events left after dropping it): issuer 106; 5; 143. Sponsor family 96; 23 (Gabelli); 125. Fund/operating 2; 81; 67. Expiry week 134; 3; 145. Overlapping holding windows 85; 9; 139. The same table for the 98 is in the output. If fund/operating is treated as the binding shock, years run to 269 on the remaining events.

### L1, expiring in-the-money options

- Rules verified: 100 shares a contract; up to 50 weekly classes per exchange (plus classes other exchanges select), 30 series per expiry, intervals of $0.50 or more under $100. Cash, not listings, sets the ceiling: strike at most $35.
- Raw, unique, observable and fills: unknown.
- Ceiling, every lot the cash covers on every Friday, all filled: 52 a year at strike 35, 156 at 10, 364 at 5, 728 at 2.50 (19.2, 6.4, 2.7, 1.4 years).
- With the common Friday deadline as the cluster: 52 a year, 19.2 years, at any strike.
- Conservative (one decision a Friday; share of Fridays filled unknown): 100% gives 19 years, 50% 38, 25% 77, 10% 192. With monthly expiries only, before weeklies, 83 years even at 100%.
- Monday and Wednesday expirations now exist for a few very large companies ([ISE Options 4](https://listingcenter.nasdaq.com/rulebook/ise/rules/ISE%20Options%204)). I did not add them.

Assumed links: a constrained seller exists in a qualifying name that Friday; the put and stock can both be filled below the strike; each lot is a separate issuer.

### Credit (tax certificates) and secondary (non-traded REIT), from the scout memos

| | Tax certificates | REIT offers |
|---|---|---|
| Raw | 181 auctions a year, a ceiling from unsourced county totals; no per-year record | 161 filings, 2001 to 2019 Q1; by year in output section 4 |
| Unique / observable | 181 / 181 (assumed) | 79 issuer names; 106 issuer-years 2010-18 / all filed |
| Retail-eligible, feasible, fills | unknown | unknown |
| Protocol-eligible | 0 (no cash-short seller): no finite duration | no defensible positive number |
| Ceiling years | 5.5 | 64 (filings), 85 (issuer-years) |
| Clustered / drop largest | 3 state deadlines: 333 years; without Iowa 82 auctions 12 years, or 2 windows 500 | one sector: dropping it leaves 0; without the largest issuer 68 / 92 years |

## 2. Cash ledger

**Stock plus put, exercised the same evening.** American-style exercise on any business day and T+1 exercise delivery are verified ([OCC](https://www.theocc.com/clearing/clearing-services/specifications-equity-options.jsp)). That a cash account may exercise on the day of purchase is my **assumption**: no page I opened says it in words and no broker confirmed it.

- Today the premium, the stock payment and the strike receipt all settle the next business day. Cash is reusable then.
- Before 2024-05-28 the stock and strike legs settled T+2, before 2017-09-05 T+3 (exercise following the stock cycle is assumed). Premium T+1.
- Stock paid with settled cash and delivered on exercise is not a violation. Buying on unsettled proceeds and exercising before they settle is a good-faith violation. Selling before paying triggers the 90-day freeze ([Reg T 220.8](https://www.law.cornell.edu/cfr/text/12/220.8), [Fidelity](https://fidelity.com/trading/faqs-trading-restrictions)).
- Upper bound at strike 10, exercising daily: A = $752k a year at T+1, $251k at T+3. This needs a qualifying trade every day; it is capacity, not opportunity.

**Combined ledger, 2017 and 2018 rights calendars plus one L1 lot each Friday.** No negative cash, no violations. L2 funds 6 events a year at $250. L1 funds 52 lots if its worst case is the put premium (put bought first), and 0 if it is the whole package.

**Caps.** New positions must fit realised losses plus the worst case of everything open: $250 a strategy, $500 a year (yearly reset is my reading). Example: after an L2 loss of $180, L2 has $70 left; an L1 put exposure of $97 and an L2 of $70 failing together leave $153 in total for the year. A cap limits what is opened. It does not stop a gap, halt or failed exercise from losing more, and a stop order does not either.

### L1 maximum loss (strike 10, stock 9.00, put 0.95, fees $1.80; "gap" = assumed 20% weekend move)

| State | Max loss | With gap |
|---|---|---|
| Both legs filled, exercise works | 0 (entry above strike would lose the excess plus fees) | 0 |
| Only the put fills | 97 | 97 |
| Only the stock fills | 902 | 182 |
| 2 lots wanted, 1 complete plus 1 orphan put | 97 | 97 |
| Exercise missed or broker files do-not-exercise | 997 | 277 |
| Stock closes at or above strike, held over weekend | 997 | 197 |
| Halt, explicit instruction sent | 0 | 0 |
| Halt, exercise-by-exception suspended, no instruction | 997 | 997 |
| Early close, instruction missed | 997 | 277 |
| Assignment; late delivery | 0 (long only; delay only) | 0 |

- Buy the put first: the half-filled state is then capped at the premium.
- If broken states count toward the cap, strike 10 fails it. The stock leg alone needs a stock price near $2.50 (strict) or $12.50 (20% gap).
- Halts: if OCC learns of one by Monday of expiry week and trading does not resume, automatic exercise is suspended ([2004 filing](https://www.federalregister.gov/documents/2004/01/15/04-855/self-regulatory-organizations-the-options-clearing-corporation-notice-of-filing-and-immediate)). Exercise cut-off 5:30 pm ET, or close plus 90 minutes on early closes ([FINRA 2360](https://www.finra.org/finramanual/rules/r2360)); brokers may be earlier.
- Brokers may sell or block an option the account cannot exercise ([Robinhood](https://robinhood.com/us/en/support/articles/expiration-exercise-and-assignment), [Schwab](https://www.schwab.com/learn/story/options-expiration-definitions-checklist-more)).

**Call version.** Needs 100 x strike in settled cash, then holds stock until at least the next business day. Maximum loss is the whole outlay ($1,106 in the example; $201 with the gap). Under a strict $250 cap it is limited to strikes near $2.50 or less.

## 3. Costs and required discounts

Current schedules: [Schwab](https://www.schwab.com/legal/Schwab-pricing-guide-for-individual-investors) (stock $0, option $0.65, exercise $0, reorganisation $0); [Fidelity](https://www.fidelity.com/bin-public/060_www_fidelity_com/documents/Brokerage_Commissions_Fee_Schedule.pdf) (stock $0, option $0.65, exercise $0, domestic rights fee not listed: unknown); [IBKR](https://www.interactivebrokers.com/en/pricing/commissions-options.php) (option $0.65, min $1; OCC $0.025; exercise $0; stock $0.005 a share, min $1; [voluntary corporate actions free](https://www.interactivebrokers.com/en/pricing/other-fees.php); [rights need withdrawable funds](https://www.interactivebrokers.com/support/faq/content/subscription-right-38465177)). Regulatory: [SEC $20.60 per $1M sold](https://www.sec.gov/rules-regulations/fee-rate-advisories/2026-2), [TAF $0.000195 a share](https://www.finra.org/sites/default/files/2026-09/SR-FINRA-2026-021.pdf), ORF up to $0.04 a contract (Fidelity schedule). These are current fees, not 2001-2018 fees.

Break-even = 1.5 x expected execution cost, plus risk and delay allowances (not multiplied). Entry spread is inside the executable price and is not added again; L2 and the call version add an exit half-spread because their exit price is not fixed.

### L1, per 100-share lot, Schwab or Fidelity (IBKR in brackets)

| Strike | Break-even $ | Rate | Net $100 at 52 lots | at 13 lots | at 13 lots with labour |
|---|---|---|---|---|---|
| 5 | 3.38 (6.20) | 0.68% (1.24%) | 1.06% (1.62%) | 2.22% (2.78%) | 3.22% (3.78%) |
| 10 | 3.95 (6.77) | 0.40% (0.68%) | 0.59% (0.87%) | 1.17% (1.45%) | 1.67% (1.95%) |
| 35 | 6.81 (9.62) | 0.19% (0.28%) | 0.25% (0.33%) | 0.41% (0.50%) | 0.56% (0.64%) |

Unpaid labour (15 minutes at $20 = $5 a lot) is excluded except in the last column. Call version at strike 10: break-even $6.78 (IBKR $9.60) before any weekend-gap allowance.

### L2, per event

| Principal | Break-even $ (rate) | With labour ($20) | Net $100 at 4.6 events | at 2.3 events | at 4.6 with labour |
|---|---|---|---|---|---|
| $250 (strict cap), Schwab | 2.47 (0.99%) | 8.99% | 9.66% | 18.34% | 17.66% |
| $250, IBKR | 4.34 (1.74%) | 9.74% | 10.41% | 19.09% | 18.41% |
| $833 (30% gap assumption), Schwab | 8.21 (0.99%) | 3.39% | 3.59% | 6.19% | 5.99% |

Annual filled principal A at the conservative pace is $1,153 at $250 an event, so $100 needs 8.7% net before costs are added. For L1, 13 lots at strike 10 give A = $13,000 (0.77%); 52 give $52,000 (0.19%). These are not full-account turnover.

### Who bears what, and unknowns

| Item | Allowance | Bearer |
|---|---|---|
| Default, fraud, damage | 0 assumed (cleared, book entry); broker failure above SIPC not priced | buyer beyond the guarantee |
| Missed exercise (0.5% x 20%); broken leg (5% x $0.05 a share) | $1.00 and $0.25 at strike 10 | buyer |
| Cash opportunity cost 4% a year | $0.11 (L1), $0.58 (L2 at $250) | buyer |
| Unpaid labour $20 an hour | $5 (L1), $20 (L2) | buyer |
| Expiry of unexercised rights or options | covered by the loss states and caps | buyer |
| Adverse selection | **unknown** | buyer |

Maximum tolerable values, at illustrative discounts:

- Adverse selection, L1 strike 10: 0.11% of principal at a 0.5% discount, 0.61% at 1%, 1.61% at 2%. L2 at $250: 1.01% at 2%, 4.01% at 5%.
- Fidelity rights fee plus any agent or depositary fee, L2 at $250 (before 1.5x): $1.69 at 2%, $6.69 at 5%, $15.02 at 10%. At $833: $5.63, $22.29, $50.06.
- IBKR option exchange pass-through (assumed $0.50), strike 10: none tolerable at 0.5%; up to $2.66 a contract at 1%.
- Fixed annual cost while still netting $100: L1, 52 lots, $214 at 1% and $734 at 2%. L2, 4.6 events at $250: about $4 at 10%, $119 at 20%.
- A broker charging $38 per voluntary action would add 22.8 points at $250. Check the fee before any L2 design.

## 4. Limits

- Rules and fees are current; pre-2019 broker policies and fees were not verified. Most pages were stored copies.
- L2 eligibility was not checked offer by offer; foreign-issuer exclusion is a rough proxy.
- The ledger assumes every funded order fills, then applies fill sensitivity. It uses no returns: rights exit at cost, L1 receives the strike.
- The holiday calendar is computed in code, with a short list of special closures.
