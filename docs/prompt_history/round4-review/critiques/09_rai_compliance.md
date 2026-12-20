# Critique 09: Responsible AI and compliance lead

## Verdict
Round 3 was disciplined where the lab can check itself: one trial, disclaimer, reproduced result, and code drops every 2024+ line before storage. But the holdout is sealed against data, not knowledge: the models know 2024 to 2026 outcomes, and Round 3 pulled holdout-period findings into a card. Order-of-events proof rests on agent-written timestamps, and Round 3 ran outside Round 1's code-enforced gates. The AI and stock direction worsens all three: the best-known AI-exposure results are published and in training data, and no free single-name price source is licence-cleared. Support Round 4 only if look-ahead is impossible by construction: forward-only tests with externally anchored predictions.

## What Round 3 got right
- The holdout filter fails closed, and a second assertion backs it up (`src/round3/ingest.py` `filter_lines`, `main`).
- The report applies the v3 disclaimer and qualifies "well-powered" as "under the registered simulation assumptions".
- AI card R3-state-03 was rejected instead of being forced through.

## Top flaws or risks

**1. The holdout leaks through knowledge, not data.** The citation check for R3-state-03 fetched a Brynjolfsson, Chandar and Chen copy "dated August 2026", which reports June 2026 figures (13 to 19 percent) (`round3/reviews/citations.md` line 29). The card's plausible effect was then justified from it, and the freeze commit added "a later 2026 revision reports ... about 19 percent". The card adversary flagged this; nothing stopped it, because `holdout.lock` governs ingestion only. Spec v4 D9 admits that "every model knows what happened after 2024", but its only remedy is an untouched pre-sample segment. That remedy does not exist for AI questions.
Fix (paste): *"Knowledge seal. Any period before the registration time T_reg is author-known. Only confirmatory evidence dated after T_reg counts, and T_reg is set by an external anchor (fix 2). Sources using 2024+ data go in `governance/contamination_register.csv` and may not set plausible effects or design choices. Backtests on any period before T_reg are design evidence only and never count as confirmation."*

**2. Order-of-events proof is self-attested.** The audit establishes "freeze 02:55:11, outcomes 02:55:18" from file times the agent controls. Commit `ff41851` (freeze, 02:55:16) and commit `1459105` (outcome ingest, 02:55:22) are six seconds apart, and both are local. The working branch has no upstream. `ingest.py` checks only that `G1_freeze.md` exists, and `run.py` checks only that the card name appears in that text. The freeze commit also edited four cards and the loader, and added the never-dry-run `run.py`, after power results.
Fix (paste): *"Before any outcome or price load, push the freeze commit to `origin`. The loader refuses unless the GitHub API shows that SHA on the remote, and it records the API commit timestamp as T_reg. The freeze record is YAML: card ids, the sha256 of each frozen card file, and the sha256 of the run code. The loader and runner refuse if any of these hashes has changed. The run code must pass a dry run on synthetic outcomes before the freeze."*

**3. Self-approval bypasses the controls Round 1 built.** `governance/state.json` still shows `trial_count: 4` and `holdout.locked: false`. `CHECKPOINT_R3.md` is stale Round 2 conductor output. Gates moved to `round3/decisions/` as free prose. `src/round3/` is not a protected path, and the director wrote both the gate code and the decision in the same session. Every commit is authored as `shaque32`, the owner's approver identity in `governance/approvers.yaml`. Agent commits look like human approvals.
Fix (paste): *"Agents commit under a distinct bot identity (for example `lab-agent <noreply>`). Commits under the owner identity are reserved for the owner. The conductor owns `state.json` and the trial ledger, and a round may not report until `lab status` matches the ledger. Round gate and run code is protected from the freeze push. Decision records are YAML that code re-checks; if auto mode blocks `approvals/`, fix the hook, do not move gates to an unprotected folder."*

**4. Observability went dark.** The agent-call log `logs/ledger.csv` ends on 2026-12-15 (Wave 4). Rounds 2 and 3 have no record of which agents ran, on which model, with which brief. Round 3 ran from ingest to report in about 30 minutes; audit and sensitivity came after the run (audit findings 6, 8).
Fix (paste): *"Append to `logs/decisions.jsonl` for every agent launch, gate, data fetch and run: UTC time, role, model and effort, brief sha256, input file hashes, output paths and commit SHA. A report fails lint if any number, model claim or source lacks a matching log line. Sensitivity analyses listed in the spec must run before the freeze."*

**5. Governance config contradicts the hard limits.** `governance/fetch_allowlist.yaml` still lists `stlouisfed.org # FRED, ALFRED`, `umich.edu`, `atlantafed.org`, `oecd.org` and `bis.org`, all of which spec v4 excludes. It allows `arxiv.org` and `ssrn.com`, the main channel for post-2024 AI findings.
Fix (paste): *"Owner action before Round 4: remove the excluded domains from the allowlist. Any fetched document dated 2024 or later is auto-entered in the contamination register."*

**6. Stock data licensing is unresolved, and the obvious free sources are restricted.** Spec v4 caps equities at claim level 3 because "no free single-name or ETF price source was cleared". I checked three candidates:
the yfinance README says the Yahoo API "is intended for personal use only"; the Ken French Data Library says "We do not allow redistribution of the data in any form", that permission "may be rescinded", and it "reconstruct[s] the full history of returns each month" (a vintage problem); SEC EDGAR is free at 10 requests per second with a declared User-Agent. If the repository is public, committing French returns is redistribution. Felten AIOE and Eloundou file licences: unverified.
Fix (paste): *"No price or exposure data is ingested until `data/licences/<source>.md` records: the quoted terms, the URL, the retrieval date, whether storage, AI processing, derived publication and redistribution are permitted, and whether history is revised. Personal-use-only sources are excluded. Licensed or no-redistribution data stays gitignored; only aggregate statistics are committed. Snapshots of revised sources are hashed and stored at each pull."*

**7. Claims language for market results is unspecified.** A stock sort that "works" invites "alpha" and "AI losers to short". Fix: see clauses below.

## On the proposed AI / cross-sectional direction
- **Agree:** forward-only confirmation; pre-2024 automation shocks only for design and power; a small family.
- **Disagree with the order of steps.** "Clear a free stock price source" must come before any power check that uses returns. A power check on 2023 exposed-industry returns is contaminated by construction: the director knows which sorts paid off after ChatGPT.
- **Change: the automation analog is contaminated too.** The models know the published results on robot and IT exposure. Use it to calibrate noise and design shape only.
- **Change: forward predictions must be anchored outside the repository.** A forward "paper-trading-style record" kept only in the lab's own git is not evidence.
- **Paying for firm data breaks a hard limit.** Only the owner may change it; agents may only recommend.

## Must-have clauses for the Round 4 prompt
- *"Contamination rule: every period before T_reg is author-known. Confirmatory evidence comes only from outcomes realised after T_reg, where T_reg is the GitHub remote timestamp of the pushed freeze commit."*
- *"Each forward period, code writes `forward/predictions_<YYYY-MM>.csv` (unit, signal, sort rank), commits and pushes it, and records the remote timestamp, all before the first trading day of the period. Late files are void, never back-filled."*
- *"Plausible effects and priors cite only sources whose data end before 2024-01-01. Later sources go into `governance/contamination_register.csv`, and the field they inform takes the least favourable pre-2024 value."*
- *"Published post-ChatGPT exposed-firm or exposed-industry return results count as known and priced. A Round 4 hypothesis must state what it adds beyond them, and its confirmatory test must control for the published factor."*
- *"No price, fundamentals or exposure data before a licence record exists in `data/licences/`. Exclude personal-use-only terms. Never commit no-redistribution data."*
- *"Agents commit as a bot identity. The conductor owns the ledger and `state.json`. Round code becomes protected at freeze. Outcome loaders verify the freeze SHA on the remote and the hashes of the frozen card and run code."*
- *"Append-only `logs/decisions.jsonl` covers every agent launch, fetch, gate and run. The report linter fails on any claim with no log line."*
- *"Claims language: reports and any shared copy say 'hypothetical, simulated', never 'alpha', 'edge' or 'profitable' without 'before costs' or 'after modelled costs'. No ticker lists to buy or short, no sizing. State the trial count and the forward record length next to every performance figure. A forward record shorter than its pre-registered minimum is labelled 'not evidence'."*
- *"Disclaimer, extended for market results: 'Exploratory research produced with AI agents. Not investment advice or a recommendation to buy or sell any security. Results are hypothetical, may contain errors, are not validated for trading, and the AI models that produced them were trained on data covering part of the test period. Past or simulated performance does not predict future returns.'"*
- *"Long-short results apply the registered cost and borrow model; a fail after costs is a fail."*

Sources checked: yfinance README; Ken French Data Library page; SEC "Accessing EDGAR Data".
