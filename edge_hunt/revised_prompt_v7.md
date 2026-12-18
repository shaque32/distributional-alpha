# Spec v7: Edge Hunt 1, Kalshi longshot replication (owner-run, zero dollars)

Status: ready to run once Gate 0 is met. This is a NEW programme. It does not re-open Distributional Alpha: do not alter that programme's trial count, sealed holdout, closeout/REOPEN.md or governance files. Keep this work in a new top-level folder `edgehunt1/` with its own ledger. It is not an inequality test; say so in every report.

Read first: `/mnt/project-files/research-lab-prompt/edge-hunt/verdict.md`, `rebuttal_D.md` and `pilot_sampled_tickers.txt`.

## Hard limits
No purchases, no trades, no deposits, no vendor contact by any agent. Agents never request, store or read Kalshi data, from the API or the website. Agents work only on synthetic fixtures they generate. No person's name or email in any file. Odds are labelled judgement.

## Gate 0 (owner only; nothing below runs with data until it is met)
The owner has (a) read the Kalshi Developer Agreement and the Kalshi Data Terms of Use, (b) become a Kalshi member, with no deposit needed, and (c) written one line in `edgehunt1/governance/owner_terms.yaml` choosing a route: `owner_run` (the owner runs the program on their own machine for their own trading; agents see no data) or `written_consent` (Kalshi has agreed in writing to AI-assisted research; the consent is not stored in the repo). Agents may build and test the program on synthetic data before Gate 0.

## Hypothesis (fixed)
A small resting order that sells Yes (buys No) on contracts priced 3 to 10 cents, posted before the outcome can be observed and held to settlement, earns at least 1.5 cents per filled contract after fees under a strict fill rule.

## Families, in order; each family whose outcomes are opened is one trial
1. Daily high-temperature markets for US cities. Required z 3.0.
2. Scheduled economic-release ladders: jobless claims, payrolls, unemployment rate, CPI. Required z 3.2.
Nothing else. Mention markets, sports, politics and crypto are excluded. No third family, no re-specification of bands, times or fill rules after any outcome is opened.

## Order rule
- Family 1: at 14:00 UTC on the day before the measurement date, for every bucket whose last taker-Yes trade is 3 to 10 cents, post a sell-Yes order of 20 contracts at that price. Cancel at 10:00 UTC on the measurement date.
- Family 2: same, posted 24 hours before the scheduled release, cancelled 60 minutes before it.
- Markets without machine-readable times are excluded and counted.

## Fill rule (historical)
Filled only if a taker-Yes trade prints at least 1 cent above the order price inside the window. Filled size is the lesser of 20 and 10 percent of that through-volume. Prints at the order price are not fills. Also report, as diagnostics only, the generous rule (any print at or above the price) and the one-hour markout.

## Fees
The series fee in force on the freeze date, plus a stress maker fee of 0.0175 x P x (1-P) per contract rounded up per fill, charged to every family. The success bar applies to the stressed result.

## Independence
One cluster is one calendar date within a family. Statistic: mean profit in cents per filled contract over its cluster-robust standard error; also a weekly block bootstrap; report the lower z.

## Samples
- Design sample: events settling up to 2025-04-30 (already covered by published work). Used only for debugging, variance and same-day correlation.
- Sealed sample: 2025-05-01 to the freeze date. Exclude every event listed in `pilot_sampled_tickers.txt`, and all events closing 2026-10-09 to 2026-12-16 in the ten series that file names.
- The freeze date and a hash of the code are written to the ledger before the sealed sample is pulled.

## Power gate (counts only, before any sealed outcome is loaded)
Using the sealed sample's count of strict-fill clusters and the design sample's variance and correlation, compute power to detect 1.5 cents at the required z. Pass needs power of at least 0.80, and a null-size check on shuffled outcomes from the design sample showing a false-positive rate at or below nominal. On a fail, sealed outcomes stay unopened; the gate may be re-run on a longer tape at most four times, no sooner than 90 days apart. A failed gate is not a trial.

## Opening the sealed sample
Once, per family. Pass needs: stressed mean of at least 1.5 cents, z at or above the bar, and the most recent six months alone showing at least 1.5 cents. A fail closes the family for good.

## Paper phase (only after a sealed pass; no money)
90 days against the live public order book, run under the same Gate 0 route. Record the queue ahead at posting; count a fill only when later taker-Yes volume at the price exceeds it. Pass needs 300 filled clusters, a mean of at least 1.5 cents after stressed fees, and at least half the sealed estimate.

## Stop rules
Stop and write a negative result if: both families fail; the terms route is withdrawn; New York access to the category ends; or a fee above the stress appears.

## What goes to the owner at the end
A one-page result: pass or fail per gate, the numbers, the count of trials, and, only on a full pass, a funding proposal for the owner to decide: quarter-Kelly on half the paper-phase edge, at most 1 percent of bankroll per cluster and 30 percent in total, stop at a 25 percent drawdown, and a projected annual dollar figure beside the T-bill return on the same bankroll. Tax treatment is flagged as unverified. No agent places any order.

## Build plan
1. Synthetic market generator with known planted edge, known zero edge and planted informed-taker flow; the pipeline must recover each.
2. Owner-run command line program: `pull`, `power-gate`, `open-sealed`, `paper-log`, each printing a short plain-language result and writing to the ledger. `open-sealed` refuses to run without a passed gate and a frozen hash.
3. Tests for look-ahead (no field dated after the cancel time may be read), fee rounding, clustering and the exclusion list.
4. A run guide the owner can follow in under 30 minutes.

Model mix: Fable for design review and the adversary pass on the fill rule; cheaper models for routine code and tests.
