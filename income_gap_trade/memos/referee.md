# Referee memo: pre-results challenge to the income-gap design

Status: written before any outcome data were examined. No returns, event files or earlier reports were read.
Every number marked HYPOTHETICAL is a placeholder for scale only, not an estimate.

## 0. Verdict in one line

The design counts issuer events, but the hypothesis is tested by survey months. On the incremental terms
(ΔD, S×ΔD) the experiment has at most M ≈ 126 macro draws in total (mid-2013 to 2023), about 88 in
development and 38 sealed (70/30 of 126), each measured with noise. The "1,000 independent bets" standard cannot
be met by this signal and should not be allowed to substitute for it.

## 1. Effective sample size

ΔD takes one value per release. Every event mapped to month t gets the same ΔD_t, so adding events adds
replications of the outcome under the same treatment, not new treatments.

Main effect of ΔD (regressor constant within month, intra-month residual correlation ρ, m events per month):

    DEFF = 1 + (m − 1)ρ        N_eff = M·m / DEFF  →  M/ρ as m → ∞

With unequal month sizes (Moulton): DEFF = 1 + [Var(m)/m̄ + m̄ − 1]·ρ_x·ρ_e, with ρ_x = 1 for ΔD.
Earnings-season months have large m and a common market shock, so ρ is highest exactly where m is largest.

Interaction S×ΔD. S varies within month, so the simple Moulton factor looks benign (ρ_x = ρ_S). That is
misleading. The S-slope plausibly varies by month for reasons other than ΔD: β_t = β + γ·ΔD_t + u_t. Then

    Var(γ̂) ≈ [ σ_u² + σ_e² / (m·σ_S²) ] / ( M·σ_ΔD² )

As m → ∞ the second term vanishes and Var(γ̂) → σ_u² / (M·σ_ΔD²). Evidence on γ is capped by M, regardless of
event count. Equivalent design effect on the interaction: DEFF_γ = 1 + m·σ_S²·σ_u²/σ_e².

Implication: "1,000 independent bets" is unreachable in any sense relevant to γ. The "OR" in "≥8 years OR
1,000 bets" lets the event count pass a test whose information is ≤ M. Require: inference clustered by survey
month (and two-way by issuer), M reported as the sample size, and the 1,000-bet route struck for this signal.
The live rule (≥6 months AND 1,000 bets) delivers six ΔD draws; it validates execution, not the gap effect.

## 2. False independence

- Overlapping holds: any exit horizon h longer than the spacing of events makes labels overlap; with monthly
  ΔD and h near or above one month, adjacent months' returns share days. Purging is specified only for the
  sealed block; it is needed in development t-statistics too.
- Shared macro shocks: ΔD moves with stimulus, inflation, rates and energy, which also move retail returns.
  B contains ΔU but not these; C may be credited for an omitted macro factor. COVID and the 2022 inflation
  episode will supply most of Var(ΔD), so γ̂ may rest on a handful of high-leverage months.
- Recurring issuers: the same names report every quarter; issuer-level persistence in drift makes events
  repeated measures, not draws. Cluster by issuer as well as month.
- Sector/calendar clusters: retail reports concentrate in a few months per quarter, so the usable ΔD values
  are a subset of the M months, perhaps a third to two-thirds of them. Count months-with-events, not months.
- Rotating panel and noise. Observed D_t = D*_t + n_t, Var(n) = σ², successive-month noise correlation r
  (from panel overlap). Then Var(noise in ΔD) = 2σ²(1 − r), and the noise in successive ΔD has autocorrelation
  −(1 − 2r + r₂)/(2(1 − r)), which is −0.5 when levels are serially uncorrelated. Negative autocorrelation in
  ΔD is therefore the signature of noise, not of economics. L and H are bracket subsamples (n_L, n_H well below
  the full panel), and D is a difference of two such means, so σ² is larger than for U.
- Attenuation. Reliability λ = σ²_ΔD* / (σ²_ΔD* + 2σ²(1 − r)). Under classical error, plim γ̂ = λ·γ, and the
  same for the ΔD main effect. Differencing removes persistent signal and keeps noise, so λ can be small. Ridge
  shrinks further. Because B's ΔU is measured more precisely than ΔD, noise also biases the horse race toward
  B. Low λ produces a null that looks like "no effect".
- Timing: the release, not the survey month, must date the signal; any event between survey fieldwork and
  publication must use the prior release. Revisions and vintage must be point-in-time.

## 3. Selection

- Survivorship: retail had many delistings and bankruptcies in 2013–2023. A universe built from today's
  listings removes the names most exposed to low-income stress. Universe must be point-in-time, with delisting
  returns.
- Disclosure selection: traffic and ticket disclosure is voluntary and firms stop when numbers are bad.
  Conditioning on disclosure conditions on the outcome channel. Define the universe by comp-sales disclosure
  only; treat traffic/ticket as optional covariates with explicit missingness.
- Sign: a widening gap can be argued to hurt low-income-exposed sellers or to help trade-down beneficiaries.
  If either sign of γ can be rationalised, the test is two-sided at best and, with an issuer-exposure
  classification chosen later, a garden of forking paths. Fix sign, exposure map, horizon h, processing delay
  and the definition of S in writing before unsealing. "Horizon chosen from mechanism" is a free parameter
  until a number is recorded.
- Informal look-ahead: the team already knows the 2013–2023 macro history. Sealing at 2024 does not seal
  knowledge that shaped the hypothesis.
- Trial count: earlier rounds are not fully documented. Undocumented trials must be assumed, not ignored.
  Default to the strictest tier (t ≥ 2.58) unless a ledger proves fewer; the retired single-retailer test
  (≈42 events) and the diagnostic each count as a trial. "Run once, never promoted" does not stop the
  diagnostic informing the next version; log it as a look.
- The paired test: B and C differ only on events where the buy/cash decision flips. Net-t evidence for C over
  B lives in n_flip trades, which may be far fewer than the event count. Report n_flip and months containing
  flips.

## 4. Costs and loss limits

- A stressed hurdle of a few bp is a large-cap, normal-day number. Consumer issuers with usable disclosures
  include small caps whose quoted half-spread s is a multiple of that, widest in the days after results when
  the entry occurs. 1.5× a wrong baseline is still wrong. Cost per round trip should be 2s_measured + fees +
  slippage, per name, from post-event quotes, then stressed.
- If the hurdle is too low the model trades often on tiny predicted edges; realised net return is then
  dominated by cost error, with the wrong sign.
- Loss cap: $250 is 7.1% of $3,500; $500 is 14.3%. One fully invested position that gaps 7.1% exhausts the
  strategy cap. With k concurrent positions of weight w and a common gap g, loss = k·w·g·$3,500; earnings
  season makes k and correlation rise together.
- Stops are not guaranteed: gaps trade through stop prices. The cap can only be enforced by position size:
  w ≤ cap / (k_max · g_worst · equity), with g_worst a stated stress gap, plus a rule for hitting the annual cap.
- Small account: whole-share or minimum-fee frictions and a low k make realised results lumpy; net t on few
  positions is fragile.

## 5. Minimum detectable effect

Let δ = γ·σ_S·σ_ΔD be the return effect of a one-SD S combined with a one-SD ΔD. With N_eff = M·m̄ / DEFF_γ:

    SE(γ̂) ≈ σ_e / ( σ_S · σ_ΔD · √N_eff )
    MDE_γ (80% power, two-sided 5%)  = (1.96 + 0.84) · SE / λ = 2.80 · SE / λ
    MDE_γ (80% power to reach t ≥ 2.00) = (2.00 + 0.84) · SE / λ = 2.84 · SE / λ
    MDE_δ = 2.80 · σ_e / ( λ · √N_eff ),   with N_eff ≤ M·σ_e² / (σ_S²·σ_u²) however large m is

At the stricter tiers replace 2.00 by 2.33 or 2.58 (multipliers 3.17, 3.42).

HYPOTHETICAL orders of magnitude (placeholders, not estimates): σ_e = 8% over the holding window for a single
retail stock; M = 88 development months; m̄ = 10; ρ = 0.1; λ = 0.5.

- DEFF = 1 + 9·0.1 = 1.9; N_eff = 880/1.9 ≈ 463; MDE_δ ≈ 2.80·8%/21.5 ≈ 1.0% with perfect measurement,
  ≈ 2.1% at λ = 0.5.
- If only half the months contain events (M = 44, same m̄, ρ): ≈ 1.5%, or ≈ 2.9% at λ = 0.5.
- The retired single-retailer design (≈42 events): 2.80·8%/√42 ≈ 3.5% before attenuation.

Under these placeholders the detectable interaction is of the order of one to three percent per event per
one-SD/one-SD move, after costs must also be cleared. Whether that is plausible is the question to answer
first. The sealed block (≈38 months) with "same sign and t ≥ 1" has modest power even for a true effect and a
material pass rate under the null (one-sided t ≥ 1 occurs about 16% of the time by chance).

Low power versus evidence against: a non-significant γ̂ is evidence against the effect only if the confidence
interval, corrected for λ, excludes the smallest economically relevant δ. Otherwise the result is "uninformative".
State the smallest relevant δ now, and report the interval, not just the pass/fail.

## 6. Strongest objection and what would answer it

The incremental claim (C beats B) is identified by fewer than about 90 noisy development-period macro draws,
concentrated in two episodes, while every standard in the brief counts events. The design can pass or fail for
reasons unrelated to the income gap, and a null will not be interpretable.

Evidence that would answer it, all obtainable without seeing returns:

1. λ estimated from survey microdata or published standard errors for L and H, and the autocorrelation of ΔD.
2. A month-clustered power simulation on the real event calendar (dates and S only) with synthetic returns,
   giving MDE_δ at t = 2.00/2.33/2.58 and the count of event months.
3. A placebo size check: block-permuted ΔD across months should reject at the nominal rate.
4. A written pre-registration: sign, exposure map, h, delay, S definition, cost table by name, trial ledger.
5. A stated smallest relevant δ. If MDE_δ exceeds it, label the round exploratory and do not unseal.
