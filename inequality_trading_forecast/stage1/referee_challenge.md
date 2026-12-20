# Stage 1 referee challenge: frozen spec v1 (SCE debt-stress gap before DG earnings)

Inputs read: FROZEN_SPEC.md, data_investigator.md, rival.md, DIRECTOR_LOG.md, my stage-0 memo. No prices, returns or earnings results. No web lookups. Values marked [assumed] are my assumptions, not data.

## 1. Challenges

**Independence: the effective sample is at most 17, not 42.** About 42 events, fewer after the pre-market, date-notice and 45-day-age exclusions. Development is 70%, so 29 events. Model B needs 12 training events before the first scored decision, which leaves 17 scored development decisions. The paired series C minus B is exactly zero wherever the two agree, so the real sample is the disagreement count, at most 17. Failure condition (a) demands at least 10 disagreements, so D must flip 59% of scored decisions. The spec does not say whether the 70/30 split applies to eligible or scored events; if scored, it is 21 development and 8 holdout. That ambiguity is an unfrozen choice. Expanding-window refits also share training data, so the sign and size of beta_D persist from one decision to the next: disagreements arrive in runs, and Newey-West with one lag does not capture this.

**Sign restriction.** The restriction does not bias the mean of C minus B under the null, but it does three things.
- The test is one-sided. 2.58 is then p = 0.005, which is acceptable only if no one later reads the unrestricted estimate two-sidedly.
- Under a true beta_D of zero, the fitted beta_D is negative in about half the refits. C then trades on a noise coefficient half the time and equals B otherwise, a zero-inflated series for which a normal t with 17 observations is unreliable.
- With beta_D <= 0, C departs from B mainly by going to cash when dD > 0. Every such event saves the cost with certainty and gives up the announcement return. If DG's development-window announcement returns happen to average below cost, any exposure-reducing noise term "wins". Placebo (c) is the only defence and must be decisive.
- Failure condition (d) does not say which fit's unrestricted beta_D counts (final, each, average). That is unfrozen.

**Sizing.** The t-statistic is scale-free, so the $250 position does not hurt the statistics. It makes the result economically trivial at any t (section 2: about $1 to $3 a year). The position also only shrinks: it equals the remaining loss budget, and gains do not restore it.

**DG-only selection.** Choosing from 10-K text and not returns is necessary but not enough.
- The 10-K read is fiscal 2018, mid-sample, and only its first 100k characters were read.
- The belief that DG is the low-income-strain stock is public knowledge formed largely by DG's own late-sample earnings disappointments (my general knowledge, no data opened), and the rival's source [4] is recent press. That is holdout-period knowledge shaping the target and the sign, which is my stage-0 item 14.
- Dropping DLTR removes a second ticker but no macro states, so it costs nothing in independence. It is still one more fork.
- The ridge lambda scaling and grid are unfrozen in units (penalty against a sum or a mean loss).

**D beyond U.** With a within-group SD of 20 pp [assumed] and group sizes of about 600 and 240 (inferred by the investigator, unverified):
- SE of the >$100k mean = 20/sqrt(240) = 1.29 pp; SE of the <$50k mean = 20/sqrt(600) = 0.82 pp.
- SE(D) = sqrt(1.29^2 + 0.82^2) = 1.53 pp before any design effect.
- SE(dD) = 1.53 x sqrt(2(1 - rho)) = 2.16 pp at rho = 0, 1.53 pp at rho = 0.5.
- For comparison, SE(U) = 20/sqrt(1250) = 0.57 pp, and the cited headline moves in U were about 1 pp.

So dD is plausibly mostly sampling noise, which attenuates beta_D toward zero. The spec dropped my stage-0 rule 7 (D is non-zero only beyond 2 SE). Group n and SE are unpublished, the vintage is not as-first-published, and the revision policy is unknown. By stage 0 these were fatal if unchecked. Bracket creep (nominal cut-offs over 10 years) is acknowledged but uncorrected.

**Always long.** The hurdle is about 15 bp over two days. If the intercept (the announcement premium) exceeds that and ridge shrinks the slopes, B and C are both always long and D never changes a decision, which fails (a). If the shrinkage is weak, six slopes fitted on 12 to 29 events flip decisions through estimation noise, not through D. Neither regime tests the claim.

## 2. Audit: power and dollars (my arithmetic)

t = IR_event x sqrt(N). Annual IR = IR_event x sqrt(4) = 2 x IR_event.

| Case | N | Required IR per event | Annualised |
|---|---|---|---|
| Development, t >= 2.58, all 29 events | 29 | 2.58/5.385 = 0.479 | 0.96 |
| Development, t >= 2.58, 17 scored | 17 | 2.58/4.123 = 0.626 | 1.25 |
| Development, t >= 2.58, 21 (if split on scored) | 21 | 2.58/4.583 = 0.563 | 1.13 |
| Holdout, t >= 1, 12 events (13 less purge) | 12 | 1/3.464 = 0.289 | 0.58 |
| Holdout, t >= 1, 8 events | 8 | 1/2.828 = 0.354 | 0.71 |

Per changed decision: with k disagreements out of N, t = sqrt(k) r / sqrt(1 + r^2 (1 - k/N)), where r is mean/SD of the edge on changed decisions. At k = 10, t = 2.58 needs r = 0.96 (N = 17) or 1.09 (N = 29). The mean edge must be about one standard deviation of a two-day earnings return on every changed decision.

Power if the true annual IR is 0.3 (0.15 per event): expected development t = 0.15 x sqrt(17) = 0.62, P(t >= 2.58) = 2.5% (3.8% at N = 29). Holdout: expected t = 0.52, P(t >= 1) = 31.6%. Joint: 0.8% (1.2%). Under the null the joint pass rate is 0.5% x 15.9% = 0.08%.

Dollars at a $250 position and 50 bp gross edge per changed decision:
- Gain per changed decision = 250 x 0.0050 = $1.25. k = 1: $1.25 a year; k = 2: $2.50 a year, which is 0.036% and 0.071% of $3,500.
- Round trip: spread 10 bp x $250 = $0.25; Section 31 at $20.60 per million (2026 rate; historical rates not collected) = $0.005; TAF under $0.001. Total about $0.255; at 1.5x = $0.38, or 15.3 bp.
- Cost is 31% of the gross edge. Net per changed decision is $0.87 if C pays the cost (long where B is in cash) or $1.63 if C saves it (cash where B is long). Per year: $0.87 to $1.63 at k = 1; $1.74 to $3.26 at k = 2.

## 3. Strongest unresolved objection and decision

**Objection.** The experiment cannot be informative. After the 12-event burn-in there are 17 scored development decisions. The spec needs at least 10 of them to differ and needs an annualised incremental IR of about 1.25 (an edge of about one standard deviation per changed decision) from a single survey term whose quarterly change is probably smaller than its own sampling error of 1.5 to 2.2 pp [assumed SD] and whose real-time vintage cannot be reconstructed. Power against a plausible effect is about 1%, so a fail says nothing about the claim, and a pass would more likely reflect the exposure artefact or DG-specific hindsight than D. Either way the stake is $1 to $3 a year.

**Decision: Park.** Not Submit: the spec is unscored, has no price permission, and has no clean route to D. Not Reject: no evidence against the claim exists.

**Smallest change that would alter my view.** A no-returns check on documented pre-2024 SCE files, giving as-first-published D with group n and standard errors and showing at least 10 development-window dD beyond 2 SE with |corr(dD, dU)| well below 1. If that passes, I would support one scored run. If it fails, Reject.
