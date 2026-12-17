<!-- template: memo v1 -->
> Exploratory research produced with AI agents. Not investment advice or a recommendation to buy or sell any security. Results are hypothetical, may contain errors, are not validated for trading, and the AI models that produced them were trained on data covering part of the period studied. Past or simulated performance does not predict future returns.

# Decision memo: what it would cost to change the answer

For: the owner. Rendered copy: `reports/rendered/decision_memo.md`. Full record: `reports/report_closeout.md`.

## The question and the answer so far

The goal was an inequality-related mispricing that an independent researcher could trade, proven out of sample after costs. After four rounds on free public data under the lab's licence rules, no design reached a market-level test with power. The programme is closed. The review's reading of why, which is reasoning from the designs tried and not a tested finding: in those designs, the free data with many independent units had no traded price, and the free traded prices were single time series, far too short to prove a spread. One free route was never tried: a sec.gov contact, which is option `1`.

**The default is to do nothing, and that is a sound choice.** The record is closed with its defects disclosed (three licence deviations, stale governance files listed as owner actions), the holdout is still sealed, and two of five error-budget slots are unspent.

## Options, smallest cost first

Prices are public list prices as checked by the review synthesizer on the date shown (not re-fetched by the lab in this session); nothing was bought, no account was opened and no vendor was contacted. Odds are the review synthesizer's judgement, not computed. "Effective units" is the number of independent pieces of inequality variation a design would have; the bar is the smallest effect it could detect.

| # | Option | Cost | What it buys in effective units | Honest odds (judgement) |
|---|---|---|---|---|
| `0` | Stop here | `USD 0` | Nothing further. | Certain |
| `1` | Owner approves a contact for sec.gov | `USD 0`; owner action | Filing dates, XBRL revenue, `10-K` store footprints by state. No prices, so no market test. It triggers one predictor-only pre-screen measuring the effective firm units of a store-footprint exposure. Not computable today; reviewer guesses run from tens to `200` (unverified). Also unlocks auto-ABS loan data, a mechanism test only: about `150` sponsor-months (unverified) gives a floor of 1.255 percent at an assumed `4 percent` noise, far above any plausible effect. | About `1 in 5` that the pre-screen clears the bar with an anchored effect. No external anchor for this signal is known today, and the re-open rule fails any pre-screen without one, so the likely result is a measured no. No trade can come from this step alone. |
| `2` | Option `1` plus a daily price file with delisted stocks | EODHD "Historian" `USD 199` a year (checked `2026-12-16`; personal-use terms; delisted coverage unverified). Norgate Platinum `USD 630` a year or `USD 346.50` for six months (checked `2026-12-17`; delisted from `1990`; lower tiers exclude delisted). Three forward years: about `USD 600 to 1,900`. | About `3,000 to 7,200` announcement events (reviewer estimate, unverified), but these are noise units, not inequality units. A price file adds no inequality variation. Inequality units are set by the signal: about 10 forward quarters for a national signal; `10 to 20` spending categories for category exposure (reviewer range, not computed: no BLS request was made because no approved contact was set in this session); or the firm units that option 1's pre-screen would measure. Buy only after a passed pre-screen. | Changes nothing on its own. Given a passed pre-screen, perhaps `1 in 3` to pass the gate on real volatility. Whole chain to a tradable, proven result: about `1 to 3 in 100`. |
| `3` | Options `1` and `2` plus firm-level customer-income, card-spend or foot-traffic data | Price not public (one reviewer expects five figures or more a year; unverified) | The only option that adds inequality variation at firm level. At the one published anchor a reviewer offered (`0.71 percent` after haircuts, unverified), the lab's normal floor needs about 470 to 1,430 truly independent units at assumed noise of `4 to 7 percent`. The reviewer put the need at about `4,200` events against about `3,000` available in ten quarters (unverified). The two are not reconciled: events within a quarter share news and are not independent, so an event count overstates independent units, and the reviewer's figure is the safer one. | Marginal even then: under `1 in 4` to pass the gate inside `36` months; under `1 in 10` for a proven result. |
| `4` | Firm workforce data | Price not public | Rescues the labour leg only. No traded outcome. | Does not serve the goal. Not recommended. |

How the bars were computed (`closeout/effective_units.json`, predictor only, no data loaded): bar = `3.84` times noise divided by the square root of effective units, with a stricter t-based bar beside it. Noise per unit could not be measured because no price file is cleared, so the noise levels of `4, 6 and 7 percent` over a three-day announcement window are reviewers' assumptions. With ten quarterly units, the floor at `4 percent` noise is 4.860 percent, several times the one anchored effect. The anchor (NBER working paper `w22366`) concerns a proprietary firm-level sales signal, not a public inequality signal; the lab did not read the paper, and its figures are unverified.

## Per-candidate effective units (spec section 5)

Floors are in percent per SD of exposure, shown as normal floor / t-based bar, at assumed `3-day` noise of `4`, `6` and `7` percent. Unit counts marked "unverified" are reviewer guesses, not measurements.

| Candidate | Exposure varies by | Effective units | Floor at `4%` | Floor at `6%` | Floor at `7%` | External anchor | Verdict |
|---|---|---|---|---|---|---|---|
| (a) Customer income by spending category (BLS CE) | category | not computed (no BLS request made; no approved contact set); shown at `10` (unverified) | 4.860 / 6.300 | 7.290 / 9.440 | 8.500 / 11.020 | none public | fails at any plausible effect |
| (a) same, at `20` categories | category | `20` (unverified) | 3.440 / 3.850 | 5.150 / 5.780 | 6.010 / 6.740 | none public | fails |
| (b) Time-identified national signal, quarterly | date | 10 quarters in `36` months (computed; registration assumed early `2027`) | 4.860 / 6.300 | 7.290 / 9.440 | 8.500 / 11.020 | none | fails: below the `12-period` floor |
| (b) same, monthly releases | date | 34 releases (upper bound; one autocorrelated series) | 2.640 / 2.810 | 3.950 / 4.220 | 4.610 / 4.920 | none | fails: not independent units |
| (c) State low-wage earnings shocks before `2020` | state | not computed (no files on disk; new load not allowed) | n/a | n/a | n/a | not assessed | not computed |
| (d) Store footprints by state (`10-K`) | firm | not computable without a sec.gov contact; shown at `30` (unverified) | 2.810 / 3.020 | 4.210 / 4.530 | 4.910 / 5.280 | none | unknown until option `1` |
| (d) same, at `200` firms | firm | `200` (unverified) | 1.090 / 1.100 | 1.630 / 1.650 | 1.900 / 1.920 | none | unknown until option `1` |
| (e) Auto-loan ABS sponsors (Reg AB II) | sponsor-month | about `150` (unverified) | 1.250 / 1.270 | 1.880 / 1.910 | 2.200 / 2.230 | none; mechanism test only | fails as a market test |
| (f) Bank branch-deposit footprints (FDIC) | bank | not computable (host not cleared, no licence record) | n/a | n/a | n/a | none | not computable |
| (g) Firm customer-income or card-panel data | firm | not computable (price not public) | n/a | n/a | n/a | none public | not computable |

The one anchor offered (`0.71 percent`, unverified) is below every floor in this table.

## Read before spending anything

- **Licence terms.** The lab's rule excludes personal-use-only data. EODHD's cheap plans are labelled personal use. The Norgate agreement, as summarised by a fetch tool and not read in full, appears to license one natural person for non-commercial use, to require AI workflows to be started by that person, and to require deletion of the data when the subscription ends (unverified). Read the vendor agreement yourself for storage, automated and AI processing, derived publication, own-account trading and retention. If it does not allow agent processing, option `2` is not available at these prices.
- **Alternative data (option `3`).** Read the vendor's sourcing, privacy and no-material-non-public-information representations first.
- **The staged rule.** Nothing is bought until a free pre-screen shows the purchase would clear the gate. If a later covariance-only check on bought `pre-2022-11` prices shows power below the required level, or below `0.70` under fat tails or the bootstrap, the programme closes for good and no further spend follows.

## What no option fixes

The sealed window from `2024` to registration; a wait of about three years to any verdict (around `2030`); the missing external anchor for a public inequality signal at announcements; and only two error-budget slots left.

## Recommendation

Stop. If you want one more measured answer, take option `1` only: it is free, needs only your approval of a sec.gov contact, and ends in a measured yes or no within one session, most likely no. Buy nothing unless that pre-screen passes. To act, follow `closeout/REOPEN.md`; a chat message is not a trigger.
