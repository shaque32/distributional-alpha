# Round 5 review synthesis: ten critiques into a close-out (spec v6)

## Outcome

Outcome (b). The free-data programme ends as failed: after four rounds, 43 cards and 24 card tests, the lab has run no market-level test with power, and all ten reviewers answered "none" to the question of whether any free, licence-clean theme could pass the power gate and serve the owner's goal. There is no Round 5. Spec v6 is a close-out: an accurate final report, record fixes, a dormant re-open path that only the owner can trigger, and a costed decision memo. The smallest step that could change the answer is free but needs the owner: approving a contact for sec.gov, which buys only a predictor-only pre-screen of firm-level exposure. Paid prices (USD 199 to 630 a year at public list prices) make a market test computable, not passable, and both vendors' terms look like a poor fit for an agent lab. The only purchase that adds the missing inequality variation is firm-level customer-income data, whose price is not public. My honest odds that any of these paths ends in a tradable result proven out of sample after costs are low single digits in percent. The power gate, the sealed holdout and the trial count are unchanged.

## Where the ten agreed

- Round 4 was honest. It failed R4-L on real noise before any outcome, dropped R4-M on correct arithmetic, spent no trial and refused to buy power by dropping controls.
- "None." The structural reason is the same in every critique: where free data has many independent units (states, cells, occupations, banks, loans) there is no free price an independent researcher can trade; where there is a free price (Treasury curve, Ken French industries) it is one time series.
- Effective units are set by the level at which the inequality variable varies. Industry-assigned or category-assigned exposure caps units near the industry count, whatever the number of cells, firms or events. Prices alone buy events, not inequality variation (01, 02, 05, 06, 08, 10).
- sec.gov contact approval is the first step of every paid or approval-only path, and on its own it gives no market test (all ten).
- The costed proposal in report_4 oversells: item 1's "thousands of effective units" is asserted, item 2 has no power figure, and neither names the firm-specific inequality signal that the event design needs.
- Any future work needs a written owner instruction and a predictor-only pre-screen before any card, review panel or spend.

## What I verified

In the repository (read-only):

- **Plain z above 3 arithmetic (02, 10): confirmed.** `round4/power/R4-L/v1_power.json` gives SD of the estimate 0.009818. MDE = (3 + 0.8416) x 0.009818 = 0.0377, about 1.9 times the plausible 0.02. Power = Phi(0.02/0.009818 - 3) = 0.168 at 0.020, and 0.186 at the record's 0.0207. So 02's "about 0.17" and 10's "about 0.19" are the same result at two effect values. The 5.1x headline comes from the NAICS3 clause (critical t 7.81 at df 3.42, in the record). The fail stands under both rules. I did not reproduce 02's per-clause MDEs (0.055, 0.061, 0.098).
- **Bootstrap scenario (02): confirmed.** Median effective units 27.5, df 12.3, power 0.039. Tripling effective industries does not rescue the design. The report omits the 27.5.
- **Search count 24 vs 26: confirmed, and 24 is right.** `round4/facts/search_count.json` lists 26 "card tests", including the header string `utc` and both R4-L run timestamps. Removing the header and the duplicate rerun gives 24, which is what `src/round4/report_facts.py` reports. The same file counts 44 cards (R4-F stub included) against the report's 43. Two code paths write the count.
- **Ken French cleared against the lab's own rule (09): confirmed.** `data/licences/README.md` says "Unverified terms mean excluded". `ken_french.md` marks automated download and AI processing "unverified", rules "cleared-with-conditions", and says French is excluded if unverified download counts as exclusion. `src/round4/r4m_years.py` then downloads the zip by script. Not disclosed as a deviation in report_4.
- **dartmouth.edu missing from the allowlist (07): confirmed.** `governance/fetch_allowlist.yaml` has no dartmouth.edu entry, and nothing under `src/round4/` references the allowlist, so Round 4 fetch code does not consult it. The file still lists stlouisfed.org, umich.edu, atlantafed.org, oecd.org and bis.org. sec.gov is on line 16 (10's point: R4-F was blocked by a missing contact approval, not by the allowlist).
- **BEA wording (09): confirmed.** The licence record says the bridge path is "not on the part of the list read" and its location was "not independently confirmed this session". "Barred by robots.txt" should read "treated as barred; location and robots status unverified".
- **Pre-screen evidence existed (08): confirmed.** `round4/cards/R4-L.yaml` line 55 records a target-free proxy of 14 weighted effective units before any power run.
- **Other items confirmed:** 7 `agent_launch` rows in `logs/decisions.jsonl` are marked "logged retrospectively"; `governance/state.json` shows trial_count 4 and holdout.locked false; `holdout.lock` says `holdout_end: present`; the contamination register has two rows; the Felten score is dated March 2023; the "under-25 households are about 3 percent of spending" figure in `card_adversary.md` is marked "recalled ... verify"; QWI redistribution is flagged unverified.

On public web pages (fetched 2026-12-16 and 17; no sign-up, purchase or contact):

- **Norgate tiers (05): confirmed.** Silver USD 270 and Gold USD 360 a year do not include delisted securities. Platinum (USD 630 a year, USD 346.50 for 6 months, from 1990) and Diamond (USD 787.50, from 1950) do. The survivorship-free floor is USD 630 a year, not USD 270, and reviewer 06's "Stage 1 from USD 148.50" is wrong for the same reason.
- **Norgate licence: a likely blocker, read only through a fetch tool's summary of the agreement page, so (unverified) until the owner reads it.** The summary reports a licence to one natural person for non-commercial use, AI workflows that must be started by the licensee as a human user, a bar on using a public AI service through a personal account, and deletion of content when the subscription ends.
- **EODHD (05): prices confirmed.** Historian USD 19.99 a month or USD 199 a year under a "Personal use" tab; earnings calendar only on the USD 599.90 and 999.90 plans. Delisted coverage is not stated on the pricing page (unverified). Spec v5 section 5.6 excludes personal-use-only terms.

Not verified by me: 07's host and robots checks; 03's MSRB EMMA terms quote; 04's Regulation AB II field list; 01's Froot et al. figures; every count of firms, sponsors, banks and events; every event-window volatility (all are reviewer assumptions); the `brief_sha256` claim in 08.

## Disagreements and how I decided

| Issue | Positions | Decision |
|---|---|---|
| Order of the staged path | 06: buy a 6-month price file first and run a covariance-only gate. 08: sec.gov approval, pre-screen effective firm units, buy prices only if about 30 or more | 08's order, with 06's caps and pre-committed closure. The binding unknown is the effective units of the exposure, and that can be measured free once sec.gov is approved. Five reviewers' arithmetic (01, 03, 04, 06, 10) has the price-only design failing by 2 to 9 times, so buying first pays to confirm a likely fail. 06's covariance-only gate stays as the step after a passed pre-screen. |
| Which firm-level exposure | 02, 03, 08: retailer store footprint by state from 10-Ks. 04: Reg AB II auto ABS. 07: FDIC branch-deposit bank exposure. 01, 05: only bought customer-income data works | Store footprint is the one re-open candidate for the free step: most firms, liquid names, a direct low-wage-income link. Its effective units are unknown (guesses run from "tens" to 200), which is why it gets a pre-screen and not a card. ABS fails on its author's own numbers (about 6 listed sponsors, MDE 1.25 percent, power under 5 percent). The bank design has no external anchor, an uncleared host and costly small-cap legs; kept on file. 01 and 05 are right that bought customer-income data is the only route to thousands of units; it is ranked last because its price is unknown and it is still marginal (about 3,000 events against about 4,200 needed on 01's arithmetic). |
| Does sec.gov approval change the answer | 10: no. 02, 08: cheapest step that breaks the industry ceiling | Not by itself: no prices, so no market test. Its value is information: it lets a pre-screen decide whether any spend is worth making. |
| Slots 4 and 5 | 10: lapse. 02, 08: reserved for an owner-triggered design | Reserved and unspent. Never assigned after an outcome is seen. They are a ceiling, not a reason to search. |
| Re-open as Round 5 or a new programme | 10: new programme, fresh Gate 0 | A re-open continues the same programme. It inherits the ledger, the search count, the holdout and the two slots. A fresh start would reset the trial count by another name. |
| Do the review's themes count as search | 10: all go into Gate 0 | Listed in the close-out as desk-rejected themes on their own line. They ran no predictor and no power test, so the deflated-Sharpe count stays 24. Every future pre-screen is logged and counted (02, 08). |
| Pre-screen bar | 3.84 standard errors under a normal rule (01, 02, 04, 06, 07); t-based with df (05, 08, 09) | Both. The normal rule is the floor: a design that fails it is dead. A design that clears it must also clear the t-based bar at its Satterthwaite df. About 30 effective units after controls is the minimum to proceed, not a pass. |
| Cheapest price file | 05: EODHD USD 199. Others: Norgate | List both at verified prices. Both carry personal-use style terms, which v5 5.6 excludes. Whether the owner's own licence can cover agent processing is the owner's reading and decision, not the lab's. |
| Close-out headline | 09: narrow, name the designs. 03, 05, 07: a structural statement about free data | Narrow headline. The structural explanation follows, labelled as reasoning from the designs tried and the review, not as a tested finding. |
| Null-size check | 02: no gate may pass without one | Not retrofitted to R4-L (the fail stands). Mandatory for any future gate. |
| External anchor for the manifest | 08: PR comment | Attempt it. github.com is not readable from sessions, so the fallback is the hash in the final message to the owner plus an owner action. |

## Rejected, and why

- Any Round 5, any new card, any use of the two slots. Nobody proposed loosening the gate, the holdout or the trial count, and nothing here does.
- 06's "under USD 450" first stage. The cheapest file with delisted stocks is USD 346.50 for six months, the order is wrong (see above), and the vendor terms may not allow it.
- 04's Reg AB II design as a market test. Kept as a note on what sec.gov approval also unlocks (a mechanism test only).
- CPS occupation-by-age designs (08, 10) and 07's bank charge-off design as cards: claim level 3 with no trade path.
- 03's forward policy shocks (SNAP cost share, Medicaid work requirements) as tests. Kept on file with no registration.
- 02's 0.8 percent success prior as a fact. It is a judgement; I report odds as judgement too.
- Rewriting report_4. It stays as filed; corrections go in the close-out as an errata table.
- New probing of hosts with no licence record during close-out (07's inventory). Existing records are relabelled by evidence; new sources wait for a re-open.

## What each critique contributed

| Critique | Adopted in v6 |
|---|---|
| 01 Equity factor quant | Effective units equal the number of independent values of the signal; window-volatility formula; day-0 reaction is pricing, not mispricing; prices need a firm-specific signal; haircut anchor arithmetic for the memo |
| 02 Quant skeptic | Plain z above 3 figures beside the CR2 figures; binding clause named; bootstrap scenario stated; single search-count generator; null-size table for any future gate; predictor-only screen |
| 03 Inequality economist | Structural statement (shocks vary across places, free prices only over time); non-AI shocks covered; EMMA exclusion; forward shocks on file |
| 04 Household finance | Credit leg never tested, stated plainly; check host approval before any card; Reg AB II note; calm-period dispersion caveat; MDE with design effect in the memo |
| 05 Execution PM | Norgate tier correction; EODHD option; trade path named before any slot; level-3 cards never registered; customer-income data as the only unit-changing purchase |
| 06 Risk officer | Staged, capped spend with closure decided in advance; breadth claims computed before purchase; streaming cut of vendor files; no zombie state; governance clean-up list |
| 07 Data scout | Effective units at the data gate; dartmouth.edu allowlist gap; robots, User-Agent and key fields in licence records; no time-cluster identification under 12 periods; anchor required for the bank design |
| 08 Agent architect | Close-out manifest; dormant re-open file written only by the owner; pre-screen before any panel; append-only launch log; require-clean refusal; spec-authoring rule that the synthesizer pre-screens seeded cards |
| 09 RAI and compliance | Narrow headline; licence deviations table; "verified barred" vs "treated as barred"; exposure vintage; contamination statement; no contact identifier in any file; vendor licence and MNPI checks before spend |
| 10 Hostile referee | R4-F blocked by approval, not data; both power figures printed; mission-chain arithmetic (even a passing R4-L could not move consumer prices); sunk-cost arguments answered; no director-initiated round |
