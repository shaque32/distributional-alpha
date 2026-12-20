# Critique 05: Chief Risk Officer

## Verdict
The prompt asks "is there mispricing?" in depth and barely asks "can anyone survive holding it?" The trade it is modelled on reportedly took years to pay and bled carry along the way. Yet the prompt never sets capital, instruments, sizing, drawdown tolerance or holding cost, so any "alpha" it finds will be unexecutable or will be term-premium harvesting under another name.

## Top flaws

**1. L115: `market_error = realized_future_rate - market_implied_future_rate`**
Weak: the implied rate includes a term or risk premium. A consistently positive "error" can be pay for bearing duration risk, not something the market missed. Rate cuts in a crisis and long-duration positions are the same tail.
Replace:
> Decompose market_error into (a) term/risk premium (estimate it with at least one published model, e.g. ACM or a survey-based model, and cite it), and (b) the residual. Distributional signals must predict (b) after controlling for (a), for lagged market_error, and for a naive "always receive/always carry" benchmark. Report the strategy's correlation to that benchmark and to equity drawdowns.

**2. L89: "Capital and liquidity requirements" (one item in a list of sixteen)**
Weak: nothing to judge it against. There is no defined trader.
Replace with the Investor Profile block under Missing elements and add: "Every hypothesis states the exact instrument, contract size, margin per contract, and the minimum account size needed to hold it at the prescribed risk."

**3. L132: "realistic position sizing ... leverage constraints"**
Weak: none of this is defined, so the agent will invent it to suit the backtest.
Replace:
> Size every strategy to a fixed ex-ante volatility (default 10% annualised per strategy, 15% portfolio). Maximum loss per idea is 2% of capital at a 99% 1-day historical VaR. Gross notional must not exceed the broker's stated margin limits, with a 50% buffer. Report results at 0.5x, 1x and 2x size.

**4. L123: "Retail execution feasibility" and "Scalability" are scored 0-10 next to "Novelty"**
Weak: feasibility is pass/fail, not a score you can add up. A 9 on novelty can cancel a 2 on executability. Scalability does not matter for an independent trader, but capacity limits do.
Replace:
> Retail executability is a hard gate. Any opportunity that cannot be expressed in listed, exchange-cleared instruments available to the defined investor profile is labelled "research only" and excluded from the trading-viability ranking. Replace "Scalability" with "Capacity: estimated max position before market impact exceeds 25% of expected edge."

**5. L21, L31, L36: consumer ABS, subprime lending, HY credit, sovereign bonds**
Weak: an independent trader cannot trade ABS tranches, CDS or cash off-the-run sovereigns. The only proxies are ETFs (with tracking error and borrow costs) or single-name equities.
Add to each agent:
> Name the tradable proxy, its tracking error to the underlying signal, the borrow cost and availability for shorts, and squeeze history (short interest, days to cover).

**6. L69: adversarial list includes "Leverage and margin risk" but no stress testing**
Weak: a list of words is not a stress test.
Replace:
> Replay every strategy through at least these windows: Sept-Dec 2008, May-June 2013, Mar 2020, the 2022 hiking cycle, and Mar 2023 (regional bank stress). Report peak-to-trough loss, any margin calls, and whether the position would have been forcibly closed at the profile's capital.

**7. L134: "Proposed paper-trading experiments" (no rules attached)**
Weak: with no pre-commitment, a paper trade is a story told after the fact.
Replace:
> Each paper trade is pre-registered in hypotheses/ before entry with: entry rule, size, expected carry per month, stop (price and time), thesis-invalidation signal, and review date. Nothing may be edited after entry. Log fills at the observed bid/ask, not the mid.

**8. L5: Stevenson framing**
Weak: the trade's details, P&L and timing come from his own account and are not verified. The agent should not calibrate horizons or expected payoff to them.
Add: "Treat all claims about Stevenson's trades as unverified anecdote. Do not use them as a calibration point."

## Missing elements (insist on all)
- **Investor profile:** jurisdiction and tax treatment; account type; capital base (state an assumption, e.g. $100k-$1M, and test at both ends); no prime broker; retail margin rates.
- **Instrument universe:** listed futures (SOFR, Fed funds, Treasury and micro futures; verify DV01 and margin from exchange specs, do not assume them), listed options, liquid ETFs, large-cap single names. Anything else is research only.
- **Carry accounting:** monthly P&L split into carry/roll-down, financing, borrow fees, roll costs and mark-to-market. Report cumulative carry paid before the thesis pays off.
- **Holding-period realism:** expected time to payoff, and the probability that the trade is still underwater at 12, 24 and 36 months.
- **Drawdown:** maximum drawdown, time to recovery, longest underwater period, and Calmar ratio. Reject anything with an underwater stretch above 24 months at profile size, or a maximum drawdown above 25% of allocated capital.
- **Tail and correlation:** skew, kurtosis, worst month, and correlation to SPX and to other lab strategies. Several "distributional" trades may be one hidden duration or recession bet. Aggregate by risk factor.
- **Kill criteria:** stop at -1.5x the expected annual vol in loss, or when the thesis indicator reverses, or after a set review date with no convergence.
- **Costs:** commissions, slippage at half the spread or worse, roll costs, and option bid/ask, with sensitivity tests at 2x costs.
- **Liquidity:** position as a share of ADV and open interest. Model exit under stress at 3x normal spreads.
