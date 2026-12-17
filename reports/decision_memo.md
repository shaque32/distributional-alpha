<!-- template: memo v1 -->
> Exploratory research produced with AI agents. Not investment advice or a recommendation to buy or sell any security. Results are hypothetical, may contain errors, are not validated for trading, and the AI models that produced them were trained on data covering part of the period studied. Past or simulated performance does not predict future returns.

# Decision memo: what it would cost to change the answer

For: the owner. Rendered copy: `reports/rendered/decision_memo.md`. Full record: `reports/report_closeout.md`.

## The question and the answer so far

The goal was an inequality-related mispricing that an independent researcher could trade, proven out of sample after costs. After four rounds on free, licence-clean data, no design reached a market-level test with power. The programme is closed. The reason is structural: free data with many independent units has no traded price, and free traded prices are single time series, too short to prove anything in a lifetime.

**The default is to do nothing, and that is a sound choice.** The record is clean and closed, the holdout is still sealed, and two of five error-budget slots are unspent.

## Options, smallest cost first

Prices are public list prices on the date shown; nothing was bought, no account was opened and no vendor was contacted. Odds are the review synthesizer's judgement, not computed. "Effective units" is the number of independent pieces of inequality variation a design would have; the bar is the smallest effect it could detect.

| # | Option | Cost | What it buys in effective units | Honest odds (judgement) |
|---|---|---|---|---|
| 0 | Stop here | `USD 0` | Nothing further. | Certain |
| 1 | Owner approves a contact for sec.gov | `USD 0`; owner action | Filing dates, XBRL revenue, 10-K store footprints by state. No prices, so no market test. It triggers one predictor-only pre-screen measuring the effective firm units of a store-footprint exposure. Not computable today; reviewer guesses run from tens to `200` (unverified). Also unlocks auto-ABS loan data, a mechanism test only: about `150` sponsor-months (unverified) gives a floor of {{run:closeout/effective_units.json#candidates.e.floor_at_0_04_percent}} percent at an assumed `4 percent` noise, far above any plausible effect. | About `1 in 5` that the pre-screen clears the bar with an anchored effect. No trade can come from this step alone. |
| 2 | Option 1 plus a daily price file with delisted stocks | EODHD "Historian" `USD 199` a year (checked `2026-12-16`; personal-use terms; delisted coverage unverified). Norgate Platinum `USD 630` a year or `USD 346.50` for six months (checked `2026-12-17`; delisted from 1990; lower tiers exclude delisted). Three forward years: about `USD 600 to 1,900`. | About `3,000 to 7,200` announcement events (reviewer estimate, unverified), but these are noise units, not inequality units. Inequality units stay what option 1 measures: about {{run:closeout/effective_units.json#candidates.b.arithmetic.forward_quarters}} forward quarters for a national signal; `10 to 20` spending categories for category exposure (reviewer range, not computed: the BLS tables could not be fetched this session). Buy only after a passed pre-screen. | Changes nothing on its own. Given a passed pre-screen, perhaps `1 in 3` to pass the gate on real volatility. Whole chain to a tradable, proven result: about `1 to 3 in 100`. |
| 3 | Options 1 and 2 plus firm-level customer-income, card-spend or foot-traffic data | Price not public (one reviewer expects five figures or more a year; unverified) | The only option that adds inequality variation at firm level. At the one published anchor a reviewer offered (`0.71 percent` after haircuts, unverified), the normal floor needs about {{run:closeout/effective_units.json#render_aliases.anchor_units_needed.sd4pct}} to {{run:closeout/effective_units.json#render_aliases.anchor_units_needed.sd7pct}} independent units at assumed noise of `4 to 7 percent`; reviewers expect about `3,000` events in ten quarters (unverified). | Marginal even then: under `1 in 4` to pass the gate inside `36` months; under `1 in 10` for a proven result. |
| 4 | Firm workforce data | Price not public | Rescues the labour leg only. No traded outcome. | Does not serve the goal. Not recommended. |

How the bars were computed (`closeout/effective_units.json`, predictor only, no data loaded): bar = `3.84` times noise divided by the square root of effective units, with a stricter t-based bar beside it. Noise per unit could not be measured because no price file is cleared, so the noise levels of `4, 6 and 7 percent` over a three-day announcement window are reviewers' assumptions. With ten quarterly units, the bar at `4 percent` noise is {{run:closeout/effective_units.json#render_aliases.b_floors_quarterly.sd4pct.normal_floor}}, several times the one anchored effect. The anchor (NBER working paper w22366) concerns a proprietary firm-level sales signal, not a public inequality signal; the lab did not read the paper, and its figures are unverified.

## Read before spending anything

- **Licence terms.** The lab's rule excludes personal-use-only data. EODHD's cheap plans are labelled personal use. The Norgate agreement, as summarised by a fetch tool and not read in full, appears to license one natural person for non-commercial use, to require AI workflows to be started by that person, and to require deletion of the data when the subscription ends (unverified). Read the vendor agreement yourself for storage, automated and AI processing, derived publication, own-account trading and retention. If it does not allow agent processing, option 2 is not available at these prices.
- **Alternative data (option 3).** Read the vendor's sourcing, privacy and no-material-non-public-information representations first.
- **The staged rule.** Nothing is bought until a free pre-screen shows the purchase would clear the gate. If a later covariance-only check on bought pre-2022-11 prices shows power below the required level, or below `0.70` under fat tails or the bootstrap, the programme closes for good and no further spend follows.

## What no option fixes

The sealed window from 2024 to registration; a wait of about three years to any verdict (around 2030); the missing external anchor for a public inequality signal at announcements; and only two error-budget slots left.

## Recommendation

Stop. If you want one more measured answer, take option 1 only: it is free, needs only your approval of a sec.gov contact, and ends in a yes or no within one session. Buy nothing unless that pre-screen passes. To act, follow `closeout/REOPEN.md`; a chat message is not a trigger.
