# Governance

Proportionate controls for an individual researcher (spec §11). This file is protected: only Arsh changes it.

## Approval mode change (2026-12-15)
On 2026-12-15 Arsh directed that the build run without a human in the loop: "you as the overseer make ur own
approvals i dont want human in the loop in the building of this". From that date `governance/approval_mode.yaml`
is `director_auto`. The director (Claude) approves each gate with a decision record in approvals/ that cites
checker outputs and run directories, and the conductor re-runs the code checks listed for that gate in
governance/waves.yaml before any wave starts. What does not change: pre-registration before target data, the
sealed holdout (no ingestion before Gate 3), trial counting, leakage and known-answer tests, independent
checkers on a different model from authors, shadow and final replication, and every hard limit below. The
weaker point, stated plainly: no person reviews the gates, so the checks guard against error but a director
mistake in judgment is not caught by a human. The table below describes the original human design; in
director_auto mode "Arsh is approving" reads "the director approves, with evidence, and code re-checks".

## Who decides
Arsh is the only person who can pass a gate. A gate passes when Arsh commits `approvals/<file>.yaml` with
`decision: approved` from their own GitHub account. The conductor checks the commit's author login and GitHub's
signature through the API. Agents cannot write to approvals/.

## Gates and what each one unlocks
| Approval file | Unlocks | Arsh is approving |
|---|---|---|
| gate_0.yaml | Wave 1 | Schema, governance, platform verification results and fallbacks |
| checkpoint_1.yaml | Wave 2 | Wave 1 cards and the proposed Wave 2 focus |
| checkpoint_2.yaml | Wave 2b | Wave 2 cards and amendment plan |
| checkpoint_2b.yaml | Wave 3 | Amended cards go to checkers |
| gate_1.yaml | Wave 4 | At most three confirmatory hypotheses and the data list |
| gate_2.yaml | Wave 5 | Preliminary results, before any backtest |
| gate_3.yaml | Wave 6 and holdout ingestion | Backtests and risk memo; names the frozen hypothesis |
| gate_4.yaml | Release of the final report | Final report |

Separately, Arsh approves any paid, authenticated or terms-unclear data source, any labelling of a strategy as
viable, and any sharing of outputs.

## Hard limits
- No real trades, brokerage connections, purchases or external spend.
- Public, aggregated data only; official APIs and bulk downloads; no scraping against terms, logins, paywalls,
  CAPTCHAs or account creation. Unclear terms mean BLOCKED-PENDING-HUMAN.
- Publicly disseminated information only (no MNPI). No individual-level data; no inference of protected characteristics.
- Fable 5.2 runs under 30-day retention. Only public aggregated data and project files go to any model.
- Keys only in .env (gitignored). Never print, log or commit keys.
- Never fabricate data, citations, prices or results. "No robust evidence" is a valid result.

## Disclaimer for every report
"Exploratory research produced with AI agents. Not investment advice. Results may contain errors, are not
validated for trading, and backtested performance does not predict future returns."
