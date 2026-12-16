# Card adversary review (Fable): R2-rates-04

**Verdict: reject.**

**Single strongest reason.** The predictor is rent inflation minus aggregate wage growth, a slow proxy for the inflation regime and the policy stance. It is tested against a core baseline of unemployment terms only, with no inflation, real-wage or policy term. The registered sign is the ordinary sequence "inflation runs ahead of pay, the Fed tightens, unemployment rises", which the card lists as a competing explanation and which before 1984 coincides with the Volcker tightening (the card's own open risk). No published result supports the household channel the card claims; the card calls it "the author's conjecture". A pass could not be told apart from the policy-stance reading.

Inputs read: the card, `reviews/round2/R2-rates-04.citations.md`, SPEC.md sections 1 to 3, v4 sections 4 and 5, `round2/closed_hypotheses.yaml`. No data file was opened. Items marked [recall] are my recollection and were not fetched.

## 1. Is the target a genuine forecasting error?

Stage A only, claim level 3. The 3-month change in the unemployment rate is a genuine outcome and is correctly described as not a consensus surprise. The card registers no rates sign and no Stage B, on the stated ground that the rent leg is itself inflation. That is honest, and it means the card cannot produce a level-4 claim in Round 2 whatever happens.

## 2. Does the baseline already contain the signal?

- Core baseline: two own lags of the target and an unemployment gap. Nothing about inflation, real wages or the stance of policy. The "aggregate counterpart" (all-items real pay growth) and the slope are only in the full baseline, where promotion needs just the sign and a non-negative R-squared.
- The card's flip 4 says the squeeze "may only restate the real-wage and inflation terms of the full baseline". The spanning gate will decide, but the core test is open to that restatement by design.

## 3. Stock versus flow

Flow. No misuse. But the measure is the difference of two 12-month growth rates of smooth series, so it has few independent swings over the sample.

## 4. Construct validity of the distributional split

- There is no split. The measure sets aggregate CPI rent against the aggregate hourly earnings of the large majority of private workers [recall]. The only distributional content is that rent takes a larger budget share at the bottom, which the citation review confirms as a budget-share fact with no forecasting claim attached.
- The pay leg is not fixed-weight. Job losses among the lowest paid raise it and lower the measured squeeze in recessions, which works against the registered sign. The fixed-industry leg is only an exploratory run.
- Rent-index measurement. The card recalls, without a source, that the rent index "is a slow average over all leases" and that "its methods changed over the sample". If the index under-recorded rent increases in the early decades [recall, Crone, Nakamura and Voith], the level of the squeeze is biased down in the first subperiod for measurement reasons, and no trailing-mean adjustment is registered to remove it.

## 5. Effective sample size and testability

Plausible 0.01 against a quoted 3-month minimum detectable effect of 0.092. The author expects a power-gate fail. With a slow predictor the effective number of independent episodes is small.

## 6. Regime dependence and sign flips

The card's flip 1 (rents follow incomes with a lag, so a high squeeze can mark a boom still running) predicts the opposite sign in a nameable state. No interaction can be supported, so the registered sign is one-sided on a net effect.

## 7. Look-ahead, vintage and timing

- Timing table: honest. The rent index is published after the Employment Situation for the same month; no timing advantage is claimed; the target window lies wholly after every input.
- Latest-vintage unemployment rate and hourly earnings.

## 8. Licensing and feasibility

Store series only. No issue.

## 9. Competing explanations

The card names the three that matter: restated real wage and inflation, monetary policy, measurement. The slope is "the only control" for policy and it sits in the full baseline.

## 10. Re-parameterisation of a closed test?

**No.** The predictor is one CPI item against aggregate pay. It uses no expenditure weights and no quintile split, so it is not C2's income-weighted squeeze. It is not a low-wage pay gap, so it is not C1. The target is the unemployment change at three months, and no market target is registered.

## 11. Is plausible_oos_r2 honest?

Yes. 0.01 is described as "a token for small if real", and the citation review confirms the two anchoring sources. The Barnichon and Nekarda item is rated "partially" for the same reason as on R2-rates-03. Nothing above 0.05 is claimed. The reference to the 0.03 on R2-rates-03 is internal, not evidence.

## Overlap

- Same Stage A target as R2-rates-03 and R2-fiscal_inflation-03. Same squeeze concept (rent minus pay) as R2-credit-01, against a different outcome.
- For the unemployment target I would keep **R2-rates-03**.
- Between this card and R2-fiscal_inflation-03, the latter is better controlled (energy and payroll growth in the core baseline, no wage-composition problem).
- For the rent-over-pay squeeze, R2-credit-01 is the better home: it uses a fixed-weight low-wage pay leg and there is level-2 evidence linking rent growth to renter delinquency.
- This card adds a fourth test of an idea the set already covers three ways. I would not spend a trial on it.
