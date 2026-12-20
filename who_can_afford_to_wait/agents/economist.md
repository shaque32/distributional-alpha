# Household economist: ability to wait and credit-boom fragility

## 1. Definition and what the measure captures

**Ability to wait**: a household's capacity to keep spending on its planned path through an income or credit shock, long enough for the shock to pass, without forced cuts, default or distress sales.

The Findex item is a proxy for this. It captures self-reported *access* to a fixed sum (1/20 of GNI per capita) within a month from *any* source: savings, family or friends, work, borrowing, asset sales.

It does not capture:

- **Own cash buffers.** "Able" through family or credit is conditional liquidity. In an aggregate bust relatives and lenders are hit together, so the item overstates ability to wait exactly when X reverses.
- **Depth or cost.** One threshold, one month, yes/no. Nothing on how long the household can last, or at what price (fire sale, expensive loan).
- **Relative burden.** The sum is the same for everyone in a country, so it is a higher bar relative to own spending for the poorest 40%. D therefore partly measures income inequality.
- **Debt.** Nothing on who holds the credit that X measures.

## 2. Sign, derived before any country data

Groups g = P (poorest 40%), R (richest 60%). c_g is per-capita spending, u_g the share unable. k_g^u and k_g^a are proportional spending cuts per unit of X-reversal for unable and able households. δ_g = k_g^u − k_g^a.

    U = 0.4·u_P + 0.6·u_R,   D = u_P − u_R
    ⇒ u_P = U + 0.6·D,   u_R = U − 0.4·D

Aggregate cut:

    ΔC = X·{ 0.4·c_P·[k_P^a + u_P·δ_P] + 0.6·c_R·[k_R^a + u_R·δ_R] }

Substituting:

    ΔC = X·{ 0.4·c_P·k_P^a + 0.6·c_R·k_R^a
             + U·(0.4·c_P·δ_P + 0.6·c_R·δ_R)
             + 0.24·D·(c_P·δ_P − c_R·δ_R) }

    ∂ΔC/∂D |X,U = 0.24·X·(c_P·δ_P − c_R·δ_R)

Raising D at fixed U relabels people: 0.24·dD more of the population are unable-and-poor, 0.24·dD fewer are unable-and-rich. Each swap changes the cut by the *currency* excess cut of an unable poor person minus that of an unable rich person.

- **Amplifies** iff c_P·δ_P > c_R·δ_R, i.e. δ_P/δ_R > c_R/c_P.
- **Shrinks** iff δ_P/δ_R < c_R/c_P.
- **No effect** at equality.

**Weights.** These are spending weights. If the poorest 40% do a share s of consumption,

    c_R/c_P = [(1−s)/0.6] / [s/0.4] = 2(1−s)/(3s)

Illustration only, not data: s = 0.25 gives 2.0; s = 0.20 gives 2.67. Consumption is less unequal than income (the poor dissave or receive transfers, the rich save), so income weights would overstate c_R/c_P and tilt the result towards "shrinks". I do not substitute them.

So the thesis needs unable poor households to cut proportionally more than unable rich households by a factor above c_R/c_P, plausibly 2 or more. I cannot defend that:

1. **Subsistence floor.** Poor households' spending is mostly necessities, so proportional cuts are bounded.
2. **Debt incidence.** X is household credit. Formal credit sits disproportionately with the top 60%; an unable household there is typically leveraged and illiquid (large δ_R). Where the bottom 40% are largely outside formal credit, δ_P is small because exposure is small.
3. **Informativeness.** With an absolute threshold, "unable" in the top 60% signals unusual illiquidity; in the bottom 40% it is close to mechanical.

**Verdict.** The positive sign cannot be defended, and the one-sided prediction should be withdrawn. Register the test as two-sided. If a direction must be stated, mine is weakly negative: at fixed U, larger D means fewer unable households among those who do most of the spending and borrowing. Expect a small magnitude: a 10 pp change in D moves the cut by 0.024·X·(c_P·δ_P − c_R·δ_R).

**Feasibility bound.** 0 ≤ u_g ≤ 1 implies D ≤ U/0.4 and D ≤ (1−U)/0.6. D is mechanically compressed at extreme U, so "holding U fixed" needs a flexible function of U, not a linear control.

## 3. Regression sign

    e = forecast − outcome = a + b1·X + b2·U + b3·D + b4·X·U + b5·X·D + controls
    b5 = 0.24·φ·(c_P·δ_P − c_R·δ_R)/C

where C is aggregate spending and φ the share of the cut the forecaster misses.

- Thesis: b5 > 0.
- Against the thesis: b5 negative; a zero estimated tightly enough to exclude meaningful positive values; or a positive b5 that vanishes once X·U or X·(income level) is included.
- My expectation: b5 ≤ 0, low confidence.

## 4. Observation that would overturn my prediction

Household micro data for boom economies showing that debt service per person among unable households in the bottom 40% is at least as large *in currency* as among unable households in the top 60%. Equivalently, a past bust in which the currency fall in spending per unable bottom-40% person was at least as large. Either implies c_P·δ_P ≥ c_R·δ_R and restores the positive sign.

## 5. Why a forecaster might overlook D

- Forecast frameworks run on aggregates (credit-to-GDP, debt service, saving rate); a representative-household consumption function has no slot for D.
- Findex is a triennial financial-inclusion survey filed under development, outside the usual macro databases, and D must be built from the income-group breakdown.
- It is one cross-section: no time variation, so it looks like a country fixed effect.
- It is correlated with income level and U, so it appears redundant.
- Possibly rightly: if the sign is ambiguous, ignoring D is not an error.

**Usability.** Findex 2017 was published in spring 2018 (from memory; verify). Only autumn forecasts from 2018 onward could have used it; earlier forecast years are look-ahead.
