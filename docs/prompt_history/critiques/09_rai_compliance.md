# 09 — Responsible AI and Financial Compliance Review

## Verdict
The research design is good: it separates trends from mispricing, adds an adversarial agent, and blocks live trading. Its governance is weak. "Launch immediately, do not stop" (L147-148) runs 12 autonomous agents with no approval gate. "Legally obtainable" (L51) is left for the agent to judge. MNPI, ToS, secrets and the line between research and advice are not mentioned. Add a short governance section and tighten six places in the text.

## Flaws and fixes

**1. Scraping and ToS are left to the agent's judgment.** L51-52: "legally obtainable datasets… Consumer transaction data; Google Trends; Rental listings."
Why: "legally obtainable" is not the same as "permitted by the ToS". US case law on scraping (hiQ v. LinkedIn, Van Buren) is unsettled and fact-specific. I am not certain how it would apply here, and the agent cannot decide this.
Replace with: *"Before you ingest any source, record its licence/ToS, robots.txt status, rate limits and whether redistribution is allowed in `data/SOURCES.md`. Use official APIs or bulk downloads only. Do not scrape sites whose ToS prohibit it, do not get around logins, paywalls or CAPTCHAs, and do not create accounts. If permission is unclear, mark the source BLOCKED-PENDING-HUMAN."*

**2. MNPI is not addressed.** L139: "Do not access private or unlawfully obtained information."
Why: inside information can be lawfully obtained and still be material non-public information (US Rule 10b-5 insider-trading doctrine; UK/EU MAR). Expert calls, leaked decks, unreleased data and paid "channel checks" are the real risks.
Replace with: *"Use only information that has been publicly disseminated. Do not use expert networks, insider contacts, leaked or embargoed material, or data from paid channel checks. If a source might contain material non-public information, stop and flag it. Do not use it."*

**3. There is no human approval gate.** L147-148: "Launch… immediately. Do not stop after producing a plan."
Why: this conflicts with L138 ("without explicit authorization"). It gives the user no checkpoint before data acquisition or before a result is declared.
Replace with: *"Run Phase I-II on your own. Stop for human approval at: (a) the Phase III data list, (b) any new paid, authenticated or ToS-ambiguous source, (c) opening the final holdout, (d) any result labelled 'viable'."*

**4. Research can slide into advice.** L150: "systematically and profitably exploited"; Phase VII "paper-trading experiments".
Why: outputs that name specific instruments, give sizing and say "viable" read as recommendations. If they are shared, advisory regulation may apply (e.g. US Investment Advisers Act; I am uncertain where its exemptions would draw the line here).
Add: *"Every report and dashboard is research, not investment advice. Do not give personalised sizing or buy/sell calls. Each report must open with the disclaimer in GOVERNANCE.md."*

**5. Validation is not set up as governance.** L120: "Where possible, reserve a genuinely untouched final evaluation period."
Why: "where possible" lets the agent skip it. There is no model inventory, no record of how many tests were run, and no stated limitations. Phase VI replication is good but has no pass rule.
Replace with: *"Fix the holdout dates in `governance/holdout.lock` before Phase IV. Pre-register each hypothesis in `hypotheses/registry.csv` (ID, prediction, test, date) before testing it. Record the total number of tests run. A result is 'replicated' only if an independent agent rebuilds it from raw data with the same sign and similar magnitude. Each model card lists its assumptions, data vintages, known failure regimes and the conditions that would invalidate it."*

**6. The log is not auditable.** L140: "Maintain a research log."
Replace with: *"Append-only `logs/decisions.jsonl`: timestamp, agent, action, inputs (file hashes), rationale, outcome, commit SHA. Results not traced to a commit and a data hash are not reported."*

**7. API keys and secrets are not covered.** FRED/BLS/EDGAR keys and licensed raw data in Git.
Add: *"Keys go in `.env` only. Gitignore `.env` and `data/raw/`. Never print, log or commit secrets. Run a secret scan before each commit."*

**8. Framing and personal data.** L5 relies on a real person's "reportedly" strategy. L26 "Companies dependent on financially vulnerable consumers". L52 "sentiment by demographic group".
Why: this risks presenting distress as a target and drifting into individual-level or protected-attribute inference.
Replace with: *"Use aggregated, published statistics only. Do not use individual-level personal data, and do not infer race, ethnicity or other protected characteristics. Describe findings as mispricing of distributional risk, not as profiting from hardship. Treat claims about Gary Stevenson's trades as unverified anecdote, not evidence."*

## Governance block (paste as section 10)
```
10. Governance (proportionate: individual researcher)
APPROVAL GATES: Stop and request human approval before (a) Phase III data list,
  (b) any paid, authenticated, or ToS-unclear source, (c) unsealing holdout,
  (d) labelling any strategy "viable", (e) publishing or sharing outputs.
DATA ETHICS: Public, aggregated data only. Log licence/ToS/robots per source
  in data/SOURCES.md. No scraping against ToS, no auth/paywall circumvention.
  No MNPI, expert networks, leaked or embargoed material. No individual-level
  personal data; no inference of protected characteristics.
LOGGING: Append-only logs/decisions.jsonl (time, agent, action, input hashes,
  rationale, commit). hypotheses/registry.csv pre-registered before testing;
  report total tests run. Holdout dates locked in governance/holdout.lock.
SECRETS: .env only, gitignored with data/raw/. Never echo or commit keys.
UNCERTAINTY: Report effect sizes with intervals, p-values adjusted for
  multiple testing, and sample periods. 0-10 scores are ordinal judgments,
  not probabilities. "No robust evidence" is a valid conclusion.
DISCLAIMER (top of every report): "Exploratory research produced with AI
  agents. Not investment advice. Results may contain errors, are not
  validated for trading, and past/backtested performance does not predict
  future returns."
```
