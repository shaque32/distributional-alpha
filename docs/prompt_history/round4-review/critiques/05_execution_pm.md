# Critique 05: Small- and mid-cap long-short PM and execution specialist

## Verdict
Round 3 was clean macro science with no market stage, and its one well-powered result is a null, so there is no edge yet for costs to erode. The proposed Round 4 direction (AI exposure, cross-sectional stocks) moves the lab toward something an independent trader could act on. As framed, though, it would test a gross-return sort that the account cannot build. The lab has no cleared price source. Small-cap shorts are outside the investor profile it registered. Historical borrow data is licensed. A 6-12 month forward P&L record cannot tell skill from luck at any realistic Sharpe ratio. Proceed only if the cost, borrow, capacity and forward-record rules below are frozen before any return is loaded, and rank long-only tilts and ETF or futures-hedged legs ahead of single small-cap long-short.

## What Round 3 got right
- Power before outcomes, one run, holdout untouched: equity work needs the same order.
- It declined to redesign R3-state-02 after a near miss (0.81 vs 0.82). Equity sorts invite this forking (breakpoints, weighting, rebalance dates).
- R3-state-03 was rejected because the post-shock sample sits in the holdout. The AI stock test faces the same problem.

## Top flaws or risks

**1. The registered investor profile excludes the trade being proposed.** SPEC.md §8 limits the universe to "listed futures ..., listed options, liquid ETFs, large-cap single names" for "$100k to $1M capital, retail margin, no prime broker". Shorting AI-exposed small caps, the obvious short leg, breaks that rule. The coordinator lists ignoring short costs as a don't, but no gate enforces it.
Fix:
> "Any equity card names its implementation tier before Gate 1: T1 long-only tilt against a sector ETF or index benchmark; T2 long and short legs in liquid ETFs or index futures (including micro E-mini contracts); T3 single names, large and mid cap only, short leg restricted to names meeting the borrow rule in §X. Single-name small-cap shorts are research-only and excluded from viability. A card's tier cannot change after its power check."

**2. No price source is cleared, and the free fallback is a gross, untradeable proxy.** `research/data_licensing/ANSWERS.md` (C1, C2) records that no free licence-clear single-stock or ETF price source was found, that Stooq is blocked, and that the French library is local-use only with no redistribution. The industry route therefore falls back on French industry portfolios. Those are gross of costs, not tradeable as units, and do not map one-to-one to ETFs.
Fix:
> "Wave 0 clears, or fails to clear, one free price source for listed ETFs and US single names, recording terms, storage, AI-processing rights, delisting coverage and bid/ask availability. If none clears, equity cards are capped at claim level 3 and backtests use French industry portfolios labelled 'gross proxy, not tradeable', with a registered mapping to the closest listed ETF and an assumed tracking error stated as an assumption, never estimated from unlicensed data."

**3. There is no borrow model, and history cannot provide one.** Historical stock-loan fees and utilisation (for example Markit or S3) are licensed. IBKR publishes current indicative shortable quantities and rebate rates in a public file, but that is a snapshot, not a history, and I could not verify its terms. A backtest that shorts AI-exposed names at zero borrow cost will overstate returns most in exactly the crowded, squeeze-prone names (education services, staffing, call centres) that an exposure sort puts in the short leg.
Fix:
> "Backtests of any short single-name leg charge a registered borrow schedule: an assumed general-collateral fee for names above the mid-cap cut-off, and a penalty fee plus a 'not available' haircut (the position is dropped and the leg is reweighted) for names below it, with both values fixed before Gate 1 and stressed at 3x. Short proceeds earn no rebate (retail assumption). If the result reverses under the 3x borrow schedule, the card is 'not tradeable at profile size'."

**4. A forward P&L test cannot reach significance in 6-12 months.** The t-statistic of a strategy's mean return is roughly its annual Sharpe times the square root of years. Reaching t = 2 in one year needs a Sharpe ratio near 2. At a Sharpe of 0.5 it takes about 16 years. "Power in 6-12 months" can hold only for a per-period cross-sectional statistic, not P&L.
Fix:
> "The forward record's confirmatory statistic is the pooled cross-sectional rank correlation (or Fama-MacBeth slope) between the frozen exposure score and next-period benchmark-relative returns (or the registered fundamental target), with a power check run on the pre-2024 analog before registration that reports the months needed to reach the gate. Paper P&L is reported after the registered costs, but no claim of edge rests on P&L alone until the record covers at least the number of months the power check names."

**5. An exposure sort is a static factor tilt, and the factor is published.** AI-exposure scores (Felten, Raj and Seamans AIOE; Eloundou et al., arXiv 2303.10130) change slowly, so a sort on them is mostly a fixed long-short loading, not a timing signal. Eisfeldt, Schubert and Zhang (NBER w31222, "Generative AI and Firm Values") already build an exposure-sorted portfolio around ChatGPT's release. Returns will also load on technology, growth and size.
Fix:
> "Every equity result is reported after regression on market, size, value, profitability, investment, momentum and a technology or semiconductor industry return, and against a replication of the published exposure portfolio built from the paper's own description. A card passes only if its incremental return over that replication is positive after costs."

**6. Capacity and turnover are not specified.** SPEC §8 says capacity is the "maximum position before impact exceeds 25% of expected edge", but there is no volume or ADV data because there is no price source.
Fix:
> "Each card registers rebalance frequency, an expected one-way turnover from the pre-2024 analog, a half-spread assumption by size bucket, and a maximum position of 1% of 20-day ADV. If ADV cannot be sourced, single names are capped at large cap and costs are charged at 2x the large-cap assumption."

## On the proposed AI / cross-sectional direction
- **Agree** on AI as a cross-unit shock, a pre-2024 automation analog, and a sealed holdout.
- **Disagree** that firm margins and stock returns are the strongest channel for this account. They have the most units, but costs, borrow and the published factor eat most of any return edge. The fundamental target (margins or labour-cost share from free SEC XBRL filings, by exposure) has more independent observations per quarter, no cost model, no borrow and no price-licence problem. Run it first as Stage A. Stage B returns follow only if it passes.
- **Change** the priority of implementations. T1 (long-only tilt against a broad ETF) and T2 (ETF legs hedged with micro index futures) carry almost no borrow risk, little turnover and no capacity limit at $1M. T3 single names come last.
- **Change** the contamination rule. The models know the 2023-2026 AI winners, so any such sort is author-informed; only data after the registration commit is clean.
- One family, at most two cards, each on the ledger.

## Must-have clauses for the Round 4 prompt
- "Before Gate 1, each equity card registers: implementation tier (T1/T2/T3), universe and cut-offs, weighting, rebalance dates, expected turnover, half-spread by size bucket, commission, borrow schedule, ADV cap, benchmark and hedge instrument. All are frozen with the card; changes create a new trial."
- "Costs are charged at 1x, 2x and 3x (stressed exit). A card is 'viable' only if the after-cost edge stays positive at 2x and survives factor and technology-industry regression; otherwise report 'predictive but not tradeable at profile size' and name the binding cost."
- "Gross returns from untradeable indexes or French portfolios are labelled 'gross proxy' and cannot support a claim above level 4."
- "No result counts as edge if it is explained by the published exposure-sorted portfolio (NBER w31222) or a static tilt to technology, growth or size."
- "Forward paper-trading register: at the registration commit, write `forward/register.yaml` with the exposure score file hash, the list of positions and weights, the entry rule, the cost and borrow schedule, the review dates (monthly), the invalidation rule and the confirmatory statistic. Push it so a third-party timestamp exists. Entries are append-only and never edited. Fills are recorded at the next session's official close plus the registered half-spread and a penalty, because the lab has no cleared bid/ask source and may not connect to a broker. Positions the borrow rule would have blocked are recorded as unfilled, not dropped silently."
- "Before registration, the power check reports the number of forward months needed for the confirmatory statistic to reach the gate at the plausible effect. If that number exceeds 36, report the forward test as underpowered and say so in the final report."
- "Paying for firm-level workforce data or a price feed breaks a hard limit. The lab reports what such data would buy, in power terms, and stops; it does not seek approval to pay."
