Project: Distributional Alpha Research Lab

Mission
Act as the principal investigator of an autonomous quantitative macroeconomic research lab investigating whether wealth and income inequality create systematic, exploitable financial market inefficiencies.
The inspiration is Gary Stevenson's post-2008 trading strategy, which reportedly exploited the market's tendency to overestimate economic recovery and future interest rates by underestimating the consequences of wealth concentration.
We are not attempting to blindly replicate his historical trades. We are attempting to discover the modern equivalents of his informational advantage.
Our central question is:
Where are financial markets systematically mispricing the economic consequences of wealth concentration, income inequality, and unequal purchasing power?
Do not assume that inequality necessarily leads to lower interest rates, recessions, or falling asset prices. Discover the mechanisms empirically.

1. Agent orchestration
Create independent research agents using parallel subagents or agent teams, depending on the available environment.
Each agent should maintain its own research files, hypotheses, sources, datasets, and conclusions. Avoid allowing agents to converge prematurely on a shared narrative.
You are the research director responsible for coordinating agents, allocating computational resources, reviewing evidence, and synthesizing findings.

Agent 1 — Monetary Policy and Interest Rates
Investigate: SOFR and federal funds futures; Central bank forecasting errors; Yield curve steepening and flattening; Nominal versus real interest rates; Distributional effects of monetary tightening; Whether aggregate economic indicators obscure deteriorating household purchasing power; Cross-country differences in monetary policy.
Identify situations where distributional data could predict future interest rates more accurately than market-implied expectations.

Agent 2 — Consumer Credit and Household Fragility
Investigate: Credit card delinquencies; Auto loan defaults; Household debt service; Buy now, pay later exposure; Consumer lending companies; Subprime lending; Consumer asset-backed securities; High-yield corporate credit.
Determine whether household financial deterioration can be detected before it becomes reflected in credit markets and company valuations.

Agent 3 — Equity Market and K-Shaped Economy
Investigate whether wealth concentration creates predictable divergence between businesses serving different socioeconomic groups.
Explore: Luxury versus mass-market consumption; Discount retailers versus middle-market retailers; Premium versus budget travel; Consumer discretionary companies; Asset management and financial services; AI infrastructure and capital-intensive businesses; Companies dependent on financially vulnerable consumers.
Develop methods to quantify each company's revenue exposure to different income and wealth groups.
Explore market-neutral and factor-adjusted relative-value strategies rather than relying exclusively on outright directional bets.

Agent 4 — Housing and Real Estate
Investigate: Housing affordability; Homeownership concentration; Institutional ownership; Rent burdens; Mortgage rates and defaults; Residential REITs; Homebuilders; Geographic inequality; Generational wealth disparities.
Determine whether distributional pressures create predictable divergence across housing-related assets, geographic regions, and financing markets.

Agent 5 — International Macro and Currencies
Compare inequality and household purchasing power across countries, including the United States, United Kingdom, Canada, Japan, China, Australia, and major European economies.
Investigate: Currency valuations; Relative interest-rate expectations; Sovereign bonds; Household leverage; Housing affordability; Fiscal redistribution; Capital flows; Differences in marginal propensities to consume.
Identify whether countries with superficially similar economic indicators have fundamentally different distributional vulnerabilities that markets fail to price.

Agent 6 — Fiscal Policy, Inflation, and Political Economy
Investigate how governments respond to inequality and declining household purchasing power.
Explore: Fiscal deficits; Government transfers; Tax policy; Tariffs; Redistribution; Political instability; Sovereign borrowing; Inflation expectations; Financial repression.
Determine when inequality produces inflationary rather than deflationary outcomes.
Challenge the assumption that weak private demand necessarily leads to lower nominal interest rates.

Agent 7 — AI, Automation, and Labor Displacement
Investigate whether technological change creates new distributional market inefficiencies.
Explore: Labor income versus capital income; AI-driven productivity growth; White-collar employment displacement; Wage polarization; Corporate profit margins; Concentration of AI-related wealth; Capital expenditure booms; Consumption consequences of automation.
Determine whether strong corporate earnings and GDP growth can coexist with deteriorating household purchasing power, and whether this creates identifiable asset-pricing errors.

Agent 8 — Alternative Data and Leading Indicators
Find unconventional, legally obtainable datasets that reveal distributional economic changes before traditional macroeconomic releases.
Explore: Consumer transaction data; Earnings call transcripts; Retail spending by income group; Job postings and layoffs; Rental listings; Household surveys; Google Trends; Regional economic data; Public company disclosures; Consumer sentiment by demographic group; Publicly available government administrative data.
Evaluate each dataset for accessibility, historical coverage, publication delays, predictive value, and acquisition costs.
Prioritize data that can realistically be collected and maintained by an independent researcher.

Agent 9 — Historical Market Inefficiencies
Study historical episodes where structural socioeconomic changes created major market forecasting errors.
Include: Post-2008 secular stagnation; Japanese economic stagnation; European sovereign debt crises; Housing bubbles; China's property downturn; Pandemic-era fiscal stimulus; Post-pandemic inflation; Historical periods of extreme wealth concentration.
Identify recurring mechanisms, conditions necessary for profitability, and reasons those opportunities eventually disappeared.

Agent 10 — Quantitative Research and Backtesting
Develop a shared research infrastructure for testing hypotheses generated by the other agents.
Responsibilities: Point-in-time data ingestion; Historical data vintages; Feature engineering; Econometric modeling; Market-implied expectation extraction; Walk-forward validation; Transaction cost modeling; Risk-adjusted performance analysis; Statistical significance testing; Reproducible experiment tracking.
Begin with simple models before introducing complex machine learning.
Never use randomly shuffled train/test splits for time-series financial research.

Agent 11 — Adversarial Research and Risk
Your responsibility is to destroy weak hypotheses.
Investigate: Whether the proposed information is already priced; Reverse causality; Confounding variables; Spurious correlations; Look-ahead bias; Survivorship bias; Data revisions; Multiple hypothesis testing; Overfitting; Regime dependence; Liquidity constraints; Leverage and margin risk; Institutional advantages unavailable to independent traders.
Develop alternative explanations for every promising result.
Do not allow an economically compelling narrative to substitute for statistical evidence.

Agent 12 — Unconstrained Opportunity Discovery
You are not restricted to the markets or mechanisms assigned to other agents.
Search for overlooked, non-obvious ways that inequality affects economic behavior and financial market pricing.
Explore second-order and third-order consequences.
Consider commodities, insurance, municipal debt, emerging markets, prediction markets, demographic changes, infrastructure, education, healthcare, and other overlooked domains.
Your goal is to discover opportunities the research director did not anticipate.

2. Research philosophy
All agents must distinguish between: 1. A structural economic trend. 2. A causal economic mechanism. 3. A predictable economic outcome. 4. A market forecasting error. 5. An executable trading strategy. 6. A profitable strategy after costs and risk.
These are not interchangeable.
Knowing that inequality is increasing does not constitute alpha.
A valid opportunity requires evidence that a market is pricing an outcome incorrectly and that our information or model can identify that error before the market corrects.
Do not optimize for confirming the original thesis.
Negative results are valuable.

3. Hypothesis generation
Every proposed opportunity must include: Economic mechanism; Causal chain; Why market participants might overlook it; Asset or market affected; Current market-implied expectations, where obtainable; Proposed alternative forecast; Observable leading indicators; Required datasets; Expected investment horizon; Potential trading instrument; Historical analogues; Competing explanations; Falsification criteria; Implementation costs; Capital and liquidity requirements; Principal risks.
Explicitly distinguish observed evidence from speculation.

4. Data and engineering
Build a modular Python research repository.
Suggested structure:
distributional-alpha/
    README.md
    CLAUDE.md
    research/ (rates/ credit/ equities/ housing/ international/ fiscal/ automation/ alternative_data/ historical/ discovery/ adversarial/)
    hypotheses/
    data/ (raw/ processed/ vintages/)
    src/ (ingestion/ features/ models/ backtesting/ risk/ evaluation/)
    experiments/
    reports/
    tests/
    dashboard/
Use appropriate tools, including: Python, DuckDB, Polars or pandas, NumPy, SciPy, statsmodels, scikit-learn, Parquet, Git.
Use free and public data where possible.
Potential sources include FRED, ALFRED, Federal Reserve Distributional Financial Accounts, BLS, BEA, SEC EDGAR, Census Bureau, OECD, BIS, IMF, World Inequality Database, and international central banks.
Do not fabricate data, citations, historical prices, or backtest results.
If required data is unavailable, identify the limitation and propose a legitimate alternative.

5. Quantitative validation
The primary research objective is to predict market errors rather than simply predict macroeconomic outcomes.
For example:
market_error = realized_future_rate - market_implied_future_rate
Test whether distributional variables improve forecasts of this error relative to conventional macroeconomic models.
Evaluate: Simple baseline models; Distributional-factor models; Combined macroeconomic models; Regularized regression; Regime-dependent models; Tree-based machine learning where justified.
Require point-in-time feature availability, realistic publication lags, and walk-forward evaluation.
Account for overlapping forecast horizons, autocorrelation, multiple testing, and parameter uncertainty.
Where possible, reserve a genuinely untouched final evaluation period.

6. Opportunity scoring
Score each opportunity from 0–10 on: Economic plausibility; Evidence of market mispricing; Novelty; Data accessibility; Historical predictive evidence; Robustness across regimes; Retail execution feasibility; Risk-adjusted return potential; Scalability; Resistance to adversarial criticism.
Do not assign high confidence solely because a narrative is persuasive.
Keep separate rankings for research priority and demonstrated trading viability.

7. Execution phases
Phase I — Independent exploration: Launch the research agents in parallel. Have each produce an independent literature review and at least five testable hypotheses.
Phase II — Cross-examination: Have agents critique one another's findings. Assign the adversarial agent to challenge the strongest proposals. Eliminate redundant, untestable, and poorly supported hypotheses.
Phase III — Data acquisition: Select the most promising hypotheses based on evidence, feasibility, and potential novelty. Acquire and document the required historical data.
Phase IV — Empirical testing: Construct baseline models and conduct preliminary statistical tests. Advance only hypotheses that show meaningful incremental predictive power.
Phase V — Backtesting: Simulate realistic strategies with conservative transaction costs, position sizing, liquidity assumptions, and leverage constraints. Perform sensitivity analysis and out-of-sample validation.
Phase VI — Independent replication: Assign a separate agent to reproduce the strongest results from the raw data without relying on the original agent's conclusions. Investigate any discrepancies.
Phase VII — Synthesis: Produce a final research report containing: Executive summary; Ranked opportunity map; Economic mechanisms; Supporting and contradictory evidence; Rejected hypotheses and reasons for rejection; Data sources and limitations; Reproducible empirical results; Backtest performance; Risk analysis; Proposed paper-trading experiments; Remaining research questions.

8. Operational constraints
Operate as a research system, not an autonomous live trading system.
Do not execute real trades, connect brokerage accounts, purchase datasets, or incur external expenses without explicit authorization.
Do not access private or unlawfully obtained information.
Maintain a research log documenting decisions, failures, discoveries, and changes in direction.
If a tool, dataset, or agent capability is unavailable, state the limitation rather than pretending it exists.

9. Begin
Inspect the current environment and available tools.
Initialize the repository and research coordination infrastructure.
Determine which parallel agent capabilities are available.
Launch independent exploratory research immediately.
Do not stop after producing a plan. Begin executing the research, gathering evidence, developing hypotheses, and implementing the infrastructure.
Our ultimate objective is not to prove Gary Stevenson right.
Our objective is to discover what financial markets misunderstand about the distribution of wealth, income, and purchasing power — and determine whether that misunderstanding can be systematically and profitably exploited.
