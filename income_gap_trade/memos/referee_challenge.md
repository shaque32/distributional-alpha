# Referee challenge round: objections to the intended REJECT verdict

No outcome exists; nothing was scored. No web lookups. Arithmetic is illustrative.

## 1. Three strongest objections

**O1. Leg (a) reports a failed search as a finding.** The auditor used 19 lookups; the archived-workbook route was SITE_BLOCKED after one attempt and the microdata page returned Not Found. The 2019-08-12 release names "household incomes under $50,000", so the split was measured then; a dated chart package printing L and H is plausible and untested. Leg (a) supports "not verified", which is a reason to park, not to reject. It binds only the backtest, not a forward-only study.

**O2. Leg (b) is right in substance but argued against the wrong standard.** The first referee memo already struck the 1,000-bet route for this signal, so failing it is uninformative. The honest statement: the treatment (dD) takes at most 12 values a year and fewer in practice, because quarterly reporters bunch into a few months; (b) is, if anything, understated. One qualification: the other half of the standard (8 years, roughly 96 readings) is reachable in calendar time. So (b) rejects this account on Shayan's horizon, not the hypothesis.

**O3. Leg (c) is an artefact of the spec's own sizing rule and has no number behind it.** Spec item 9 limits open notional to the remaining loss budget (all positions to zero), so at most $250 of $3,500 is ever invested. Sizing by a stated stress gap instead (first referee memo) would admit about $1,000 under a 25% gap assumption. "Tens of dollars" also needs an edge estimate, and none exists. The leg is directionally sound but should be a formula conditional on an assumed edge and gap; it disappears if the user changes the cap.

**Reject or park.** Reject is defensible for this implementation on this account on (b) and (c) alone. Park is the right label for the hypothesis: there is no evidence against the effect, and the rejection must not be recorded as a null. Recommended: reject the implementation; park the untested hypothesis.

**Routes not tried.** (i) Dated vintages of the SCE chart workbook or PDF, or microdata vintages. (ii) A forward-only paper study from the first verified publication of L and H. (iii) The first referee memo's returns-free checks (reliability, power simulation on the real event calendar, placebo size) were not run. None touches (b).

## 2. SPEC defects

1. **No availability provenance for L/H.** survey.csv has no vintage or source-date field, so a workbook reconstructed today passes with historical release dates attached. Nothing in code blocks this leak. Revisions are unrepresentable: dD uses whatever prior value the file holds, not the first print.
2. **Label is excess over cash, not over market or sector** (interpretation F, cash default 0), and the ridge intercept is unpenalized. Predictions are dominated by the training mean of retail returns, so buy/cash largely reflects equity drift against the hurdle and dD can be credited for market timing.
3. **Likely unexecutable on verifiable data.** If dated L/H begins in 2024, there are about 36 release months; sealing ceil(30%) = 11 leaves about 25, and item 7 needs 24 distinct training months before any forecast. Development would contain almost no decisions.
4. **Seal is not pinned to a date.** The boundary is a fraction of the months in survey.csv; appending new months moves it later and unseals rows. The spec states no sealed-block pass criterion.
5. **Horizon.** 20 trading days against the economist's 60 to 65. The spec does not record that it tests diffusion only; a null would be misread as rejecting persistence.
6. **Pooled S x dD.** The economist expects opposing signs by issuer type; the spec has no exposure map, and dL and dH are reported but no secondary model is specified.
7. **S and x_conv_* are undefined.** The surprise benchmark and the predictors are free input-time choices: unlogged forking paths.
8. **Trial ledger incomplete.** trials.csv counts 4 (implied 2.33, applied 2.58). The lower-risk B variant is a fifth specification and is not listed. The applied threshold is unaffected.
9. **Inference.** Clustering is by survey month only, not two-way with issuer; 20-day windows overlap across adjacent month blocks, so clusters and bootstrap blocks are not independent. n_flip is not a required output.
10. **Dedup discards timed releases.** A date-only copy sorts as midnight, wins the key, and is then excluded as no_time; the timed wire release the same day is dropped as a duplicate. The key also lacks the researcher's metric period, so monthly releases within a quarter can collapse.

As-of join (strictly before; a release on the t_public date is neither used nor excluded, which is conservative but asymmetric), training-only standardization and label maturity are correct as written.

## 3. Evidence that would reverse the verdict

All of these, none requiring returns:
- A dated pre-2024 artefact (archive capture date or publication date) printing L and H as first published, covering about 96 consecutive months, with usable terms.
- A month-clustered power simulation on the real event calendar showing the minimum detectable effect at t = 2.58 is below a smallest relevant effect written down in advance, with reliability estimated from microdata or published standard errors.
- A sizing rule and cap, confirmed by the user, under which that effect clears a stated minimum dollar profit after stressed, per-name costs.

The first alone only moves reject to park.
