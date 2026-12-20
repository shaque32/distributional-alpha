# Critique 10: Hostile Referee (empirical finance)

## Verdict
Round 3 is clean, and it answers a question nobody asked. The one test that ran is a correct, well-executed, claim-level-3 null about a sector-mix proxy predicting a model-based state unemployment rate. The project's question is whether markets misprice inequality, and spec v4 defines the acceptable null as "markets do not misprice this ... by more than X" (revised_prompt_v4.md line 9). After three rounds the lab has not run one market-level test with power. The "well-powered null" survives, but on evidence the report omits, and only for its narrow claim. The AI pivot as proposed moves the goalposts: it swaps the question (technology exposure, not inequality), rests on a power claim that is wrong by an order of magnitude ("6-12 months"), and points at a literature already published and an outcome window the agents have seen in training. My recommendation: Round 4 is a closing round by default, with exactly one forward test allowed, and only if an honest power check says it can reach a verdict by a fixed date.

## What Round 3 got right
- The power gate ran before any outcome was loaded, and the timestamps prove the order (audit finding 1: predictors 02:30, freeze 02:55:11, outcomes 02:55:18, run 02:55:23).
- One run, one trial, holdout sealed (audit finding 7).
- R3-state-02 was not redesigned after a narrow miss (0.810 against 0.821). That is real discipline.
- The independent audit reproduced every statistic and corrected the report's wording.

## Top flaws or risks

**1. The null is well-powered against a number the author made up.** The plausible effect of 0.01 is "author judgement" (R3-state-01.yaml), and the card adversary called it "unanchored". The MDE of 0.005 is the top of a coarse grid; the true MDE lies somewhere in (0.0025, 0.005] (audit finding 5). Sensitivity came after the run and did not vary spanning or tails (audit finding 6). The strongest evidence for the null is the realised confidence bound: an upper bound on incremental population R-squared of about 0.0001 to 0.0002. The auditor computed it in memory, and it appears in no output, facts file or report. So the null holds, but the report cites the weaker argument and leaves out the stronger one.
Fix: *"Every fail reports, computed by committed code and written to the facts file, a realised one-sided 95% upper bound on the registered-sign effect, under both Driscoll-Kraay and non-overlapping standard errors, together with the gate MDE found by bisection to a tolerance of 0.0005. Sensitivity runs (spanning 0 and 0.6, t(4) shocks, real lagged-outcome baselines) are registered and run before the gate decision, never after the outcome run."*

**2. The gate pass was engineered on the predictor side.** The adversary showed that the raw predictor has power near 0 at every effect size, while the winsorised one "passes trivially" (card_adversary.md, R3-state-01). The director then adopted winsorising and a COVID exclusion (SPEC_R3 4.4). The step was target-free, so it does not inflate test size, and I accept that. But the gate now certifies the lab's chosen design rather than the hypothesis.
Fix: *"Any design change made after a target-free diagnostic is a new design version. The report lists every version and its power, and the confirmatory claim names the version. At most one version per card."*

**3. The claim level was never raised, so the program has produced no market evidence.** SPEC_R3 section 2: "No panel card has a market stage." Leisure and hospitality is a sector, not the low-wage workforce. The result rules out one proxy at one horizon. It says nothing about mispricing. The report's headline "the lab's first well-powered null" will be read as more than that.
Fix: *"A claim-level-3 null is reported as 'no evidence that [proxy] predicts [outcome]' and never as a null on the project question. The final report keeps a running line: 'market-level tests run with power to date: N'."*

**4. The program has no stopping rule; it has a habit of reopening.** Round 2's own rule said that if no card passes, stop and report that free data cannot test the question (v4 line 146), and the R2 director did exactly that. Round 3 then opened a new search space (panels plus "video ideas"). That was defensible once, on new data. A fourth search space, chosen after three empty rounds and aimed at the hottest theme in finance, is the program-level garden of forking paths. The trial ledger counts runs. It does not count search spaces.
Fix: *"Round 4 is the last search round. If it produces no market-level test that passes the power gate, the lab writes its terminal report: 'free public data cannot test this question at market level', with every MDE, and stops. Opening a Round 5 requires the owner's written approval of a changed hard limit (for example, paid data)."*

## On the proposed AI / cross-sectional direction

*It changes the question.* AI exposure is a technology shock to firms' cost structure. A pre-registered sort that finds exposed firms outperform shows that markets underpriced AI's productivity effects. It does not show they misprice inequality. The only honest link is the functional distribution of income, meaning labour-cost savings going to capital. If the owner wants that question, the owner must re-state it explicitly. The lab must not slide into it.

*The power claim is wrong.* Cross-sectional breadth does not create power for a priced spread, because the spread's monthly returns are one time series. The expected t-statistic after T years is about (alpha / vol) x sqrt(T). Even at an annual Sharpe ratio of 0.5, which would be excellent, a 12-month forward test has power of about 0.13 at one-sided 5%, and reaching 0.8 needs about 25 years. "Build power in 6-12 months" holds only for designs whose observations are close to independent across firms, such as short-window event returns.

*It is already published and contaminated.* Exposed-firm value effects after ChatGPT are documented (Eisfeldt, Schubert and Zhang, "Generative AI and Firm Values", NBER w31222). The agents have seen 2024-2026 prices in training, so only data after the registration date is clean. Together these rule out any backtest on 2023-2026.

*Paying for data* breaks a hard limit: the owner decides before Round 4, not via a "scoping" step.

**The one design that would convince me either way.** Use short-window earnings-announcement returns, not monthly sorts. A three-day return around an announcement is close to free of risk premia, so predictable announcement returns are the standard way to tell mispricing apart from risk compensation (the approach of La Porta et al. 1997, "Good news for value stocks", J. Finance). The design:
- Freeze and hash a licence-cleared industry exposure file on the registration date.
- The predictor is the exposure tercile. The outcome is the [-1,+1] abnormal return around each US firm's earnings announcement over the next four quarterly seasons. The registered sign is positive: markets under-anticipate AI-driven margin gains, which is a labour-share channel.
- Cluster inference by industry and announcement week.
- Simulate power on pre-2024 announcement seasons, with an automation-exposure placeholder, using the same clustering.
- Fix the verdict date in advance. A pass, or a fail with a realised upper bound below a stated basis-point effect, is decisive in either direction.

This needs a cleared free source for daily prices and announcement dates. EDGAR filing dates are public, but whether daily prices exist under acceptable terms is (unverified). If no such source clears, or simulated power at four seasons is below 0.8, do not register. Stop.

## Must-have clauses for the Round 4 prompt
- "Round 4 is a closing round. Its default deliverable is the terminal report. At most one new confirmatory card may be registered, and only if it is market-level (claim level 4 or higher) and passes the power gate."
- "The owner must ratify in writing any change of question (for example, from inequality to AI exposure) before cards are written."
- "Power for any return test is simulated in calendar time, with cross-sectional correlation estimated from pre-2024 data. Claims that 'breadth builds power' must be shown in the simulation, not asserted."
- "Forward tests: registration date, frozen and hashed inputs, a fixed verdict date, and the verdict rule written before registration. No data dated before registration counts as forward evidence. The 2024 onward holdout is not used for any AI or stock test, because the agents' training covers it."
- "Published effects (for example NBER w31222) are baseline factors, not edge. A card must show incremental prediction beyond them."
- "Automation and robot exposure analogs may be used for design and power only. They are never cited as evidence about AI."
- "Every fail reports a realised confidence bound computed by committed code. 'Well-powered' requires both the gate MDE and the realised bound to sit below the plausible effect."
- "If no card passes the gate, stop and write the terminal report. No Round 5 without a change to the hard limits signed by the owner."
