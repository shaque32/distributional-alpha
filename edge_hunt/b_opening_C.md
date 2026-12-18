# Round B opening, Agent C: Polymarket as venue and data source

All URLs read 2026-12-17 through a fetch tool's summaries, several from stored copies dated October to December 2026. I made **zero** Polymarket API calls (reason in section 2). No Kalshi calls. Not legal advice.

## 1. Facts table

| Topic | Finding | Source |
|---|---|---|
| Two venues | International (polymarket.com, crypto, no ID). US (polymarket.us, CFTC-licensed, separate company). | polymarket.com/en/transparency |
| International, US persons | Trading barred. The US heads the restricted list. VPN use "strictly prohibited". | polymarket.com/tos (effective 2026-08-11) |
| US venue in New York | Open to New York adults today. The state sued on 2026-09-24 for an order to stop it operating there. No ruling. The venue has asked a federal court to find state law pre-empted. | ag.ny.gov/press-release/2026/attorney-general-james-and-governor-hochul-announce-lawsuit-against-polymarket ; cryptoslate.com/prediction-markets/polymarket-us-review/ |
| US venue, requirements | App or web. Full KYC with Social Security number. Age 18. Dollars by bank or card. No broker. | cryptoslate review (one source) |
| US venue, categories | About 20,000 markets: sports 13,350, politics 6,350, economics and finance about 227. | cryptoslate review |
| US venue, fees | Taker 0.11 x p x (1 - p): 2.75 cents at 50 cents. Maker zero. | cryptoslate review (schedule itself not read) |
| International, fees | Makers never pay. Taker = rate x p x (1 - p). Economics rate is 0.05 on one docs page, 0.01 on another. Unresolved. | docs.polymarket.com/trading/fees.md ; docs.polymarket.com/programs/fee-and-rebate-changes-november-2026.md |
| Economics depth | 24-hour volume: Polymarket USD 546K, Kalshi 1.2M. Markets: 1,032 against 5,115. US venue economics open interest USD 700K. | defirate.com/prediction-markets/economics/ |

## 2. Data terms

**International Terms of Use**, section 4.2 ("You agree that you will not"):
- "Use any data mining tools, robots, crawlers, or similar data gathering and extraction tools ... to scrape or otherwise remove data from the Site, any other Interface, or Features".
- No carve-out for the APIs. "Data" includes data reached "directly or through an API".
- No clause on AI or machine learning, unlike Kalshi.
- Restricted-place users are "only permitted to use the Content Features". A US person may read. The robot ban still applies.

API verdict: automated research use is **not clearly allowed**. So no calls.

**On-chain data.** The real difference from Kalshi.
- The terms say the company does not own or control "the Protocol or the Polygon blockchain network".
- The bar on Data "including on-chain, whether in raw, derived, aggregated, or anonymized form" applies only to professional capital-markets firms and data distributors.
- Someone who never uses the site has not accepted the terms.
- Contents: every fill (maker, taker, side, token, amounts, fee, time), plus resolutions. True aggressor side. **No resting orders**; the book is off-chain.
- Gap: linking tokens to market questions needs metadata others took from the Gamma API.

**Open archives, free:**
- arXiv 2606.04217 dataset: 1.2 billion fills, 2022-11-21 to 2026-04-28, CC BY 4.0 on its Hugging Face card.
- Envio snapshot: 2.74 billion records, 2020 to 2026-04-24, CC BY 4.0 (envio.dev/blog/polymarket-onchain-data).
- A third Hugging Face set: fills to 2026-10-04 plus metadata, MIT.
- Caveat: an uploader cannot license what it does not own. Fills are public facts; metadata is the soft spot (judgement).

**US venue data.** Participant agreement v1.4: "All data and information available via the System is proprietary" and "may not be redistributed". No AI clause found.

## 3. Thesis-relevant markets (third-party trackers)

- About 251 live economy markets (polymarkets.co.il/en/predictions/economy/).
- Fed: about 15 markets; each decision about USD 1.1M; 8 decisions a year.
- Monthly US unemployment rate, nine buckets: about USD 83K. 12 a year.
- "How high will unemployment go in 2026": USD 613K. One a year.
- US CPI monthly: USD 2K to 4K. Recession by end of 2026: USD 1.8K. Both too thin.
- AI: bubble and credit-downgrade markets only. No AI-and-jobs market found.
- Minimum wage, student loans, layoffs, wealth tax, rebate cheques: **none found**.
- Honest count: about 25 usable clusters a year. Kalshi has about 85.

## 4. Published evidence

- Fed staff paper (September 2026 version): Kalshi macro markets match consensus, no significant longshot bias. No Polymarket results; it calls Polymarket thinner.
- arXiv 2602.19520 (429,000 contracts, both venues): political prices are squeezed toward 50 percent, also on Polymarket. Nothing on economics in the abstract.
- arXiv 2604.24366: Polymarket's public feed gets trade direction right about 59 percent of the time. Use on-chain fills.
- I found **no** study of Polymarket accuracy in economic markets specifically.

## 5. Verdicts

- **Compliant free data route Kalshi lacks: yes, for fills.** Openly licensed on-chain archives carry no site terms and no AI ban. Agents could run a whole back-test. No order book, so maker fill tests are impossible.
- **Trading a proven edge: only on the US venue.** Open in New York today under a pending suit. It is a different, thinner book, so an edge proven on international fills does not carry over automatically. The taker fee kills small edges.

## 6. Best thesis path and power

Path: monthly unemployment-rate buckets. Signal: a distributional labour index built before each release (youth and entry-level unemployment, involuntary part-time work, low-wage-sector claims). Bet: buy the bucket above the favourite when the index shows stress rising faster than the headline.

- Stage 1 needs no market: on decades of free government data, does the index predict the next headline rate beyond its own lag? Several hundred months.
- Stage 2 uses on-chain fills, about 36 monthly markets (depth unverified).

Power:
- 12 bets a year. Per-bet standard deviation about 0.45. Plausible edge 3 cents.
- One year: z = 0.03 x sqrt(12) / 0.45 = 0.23. Three years: z = 0.40.
- z of 3 on 36 bets needs a 22 cent edge. Not credible.

Falsifier: the path fails if, with the market-implied rate (stage 2) or lagged headline (stage 1) in the regression, the index's coefficient is not different from zero, or if profits are unchanged when the headline replaces the index.

**Honest answer: no thesis-based edge is testable to z of 3 on Polymarket.** Too few distribution-sensitive contracts. Stage 1 is still worth doing: free, large, and a direct test of the thesis.

## 7. Odds (judgement)

- On-chain archives lawful for AI-assisted research by the owner: 80 percent.
- Stage 1 shows the index beats the lagged headline: 25 percent.
- Stage 2 reaches z of 3: 2 percent.
- US venue still open to New Yorkers in twelve months: 55 percent.
- A thesis edge on Polymarket pays USD 300 a year: 1 percent.
