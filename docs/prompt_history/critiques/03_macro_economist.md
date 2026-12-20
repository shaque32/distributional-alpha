# Critique 03: Senior macroeconomist (ex-central bank research, macro fund)

## Verdict
The prompt is sound on research hygiene but naive on macro. It treats "inequality" as a single causal force and never makes the agent condition on the monetary and fiscal regime, which is the only thing that decides whether distribution pushes rates down (the 2011 Stevenson world) or up (a world of fiscal dominance and sticky inflation). Without a definition of "already priced" and a way to strip out risk premia, it will find artefacts of the 2009-2021 zero-lower-bound sample and label them alpha.

## Top flaws

**1. Mission frames the Stevenson trade as the template (L5-6).**
Why weak: his edge was demand deficiency at the zero lower bound: high-MPC households losing income while rich savers park their wealth in assets, which holds r* down. That sign does not hold automatically when policy is tightening and inflation is above target. The note on L9 is too soft to override the framing.
Replace with: *"Stevenson's 2011 edge depended on its regime: demand deficiency at the ZLB, when the policy reaction function was asymmetric. Treat it as one point in a regime space, not as a template. Every hypothesis must say which regime it holds in and why its sign could flip in another."*

**2. No definition of "already priced" (L8, L84).**
Why weak: "mispricing" means nothing unless you name the information set it is measured against.
Replace with: *"A mispricing is a forecast error that is predictable from distributional variables after conditioning on: the market-implied path, survey expectations (SPF, Blue Chip, primary dealer survey), consensus earnings and credit spreads, and the lagged aggregate macro data (CPI, payrolls, GDP nowcast). The incremental R² and out-of-sample gain over that baseline is the only evidence that counts."*

**3. `market_error = realized - implied` ignores risk premia (L115).**
Why weak: the futures- and swap-implied path includes term and risk premia (Piazzesi-Swanson). A positive average "error" from receiving rates can be premium you were paid for holding duration risk, not an informational edge.
Replace with: *"Decompose implied rates into the expected path plus a premium, using surveys or an affine term-structure estimate (ACM/KW). Test whether distributional variables predict the expectation error separately from excess returns. Report both, and do not call earning the premium alpha."*

**4. Agent 1 assumes distribution maps to rates directly (L17-18).**
Why weak: the Fed reacts to aggregate inflation and employment. Distribution matters only through channels: aggregate demand via MPC heterogeneity (HANK), r* via the saving glut of the rich (Mian-Straub-Sufi), and the strength of the transmission mechanism itself.
Replace with: *"Specify the channel: (a) MPC-weighted demand, (b) r* via top-decile saving, or (c) transmission strength through the cash-flow channel (mortgage fixity, share of floating-rate debt). Show that it moves the reaction-function inputs before the market does."*

**5. No regime model shared across agents (Section 1).**
Why weak: 12 agents siloed by asset class will each fit their own implicit regime. That produces a pile of mono-causal stories that never get reconciled.
Replace with: *"Before Phase I, Agent 10 builds a shared regime classifier (policy stance vs neutral, inflation vs target, fiscal impulse, real-rate sign, stock-bond correlation sign). All hypotheses and backtests report results conditional on regime."*

**6. The sample is dominated by one regime (L118-120, Agent 9).**
Why weak: most usable distributional series (DFA since 1989, quarterly, with lags) are low-frequency. Hit rates mostly come from the 2009-2021 disinflationary ZLB period. With few independent observations, statistical power is minimal.
Replace with: *"Report the effective number of independent observations. Hold out 2022 onward as a separate regime test, not as a random holdout. Reject any result that is significant only inside 2009-2021."*

**7. Agent 6's inflation question has no channels (L42).**
Replace with the channel list under Missing elements below.

**8. Scoring criterion "Robustness across regimes" is unanchored (L123).**
Replace with: *"Score 0 if the sign flips across regimes and nobody predicted it ex ante. Score high only if the regime dependence was stated before testing and confirmed afterwards."*

## Missing elements
- **A regime-aware current-conditions brief, explicitly unverified.** The user describes Fed hikes and CPI near 3.7% in late 2026. Require: *"Agent 1 establishes the current policy rate, CPI/PCE trend, fiscal deficit and term premium from primary sources with dates. Until verified, treat every regime claim as an assumption."*
- **Inequality-to-inflation channels, both signs.** Disinflationary: high-MPC demand losses, saving glut of the rich, debt overhang. Inflationary: fiscal transfers financed by deficits, political pressure for tariffs, wealth effects on top-decile consumption, wage-price dynamics in tight labour markets, fiscal dominance that constrains the central bank.
- **Global confounders.** US term premium, foreign reserve demand, global r*. Distributional signals must survive controls for these.
- **A falsification test against the null that consensus is right.** Require each agent to state the macro outcome that would kill its hypothesis within 6-12 months.
- **Scope cut.** Twelve agents is too many for a signal this slow. Start with rates, credit and the regime module; earn the right to the rest.
