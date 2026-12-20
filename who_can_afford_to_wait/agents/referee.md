# Referee rules: emergency-funds distribution test

Frozen before the holdout opens; written without sight of data or results.

## 1. Outcome rules

A is the primary metric (Aggregate minus Distribution squared error); positive favours Distribution.

**Minimum useful improvement:** Distribution's year-averaged squared error at least 10% below Aggregate's (about 5% in root-mean-square terms) and below Published's.

**Minimum clusters for inference:** 6 independent scored year-clusters, the fewest at which a two-sided sign test can reach 5%: 2 × (1/2)^6 = 3.1%; five gives 6.25%.

**Not run** (checked first) if any of:
- the four models differ in countries, years, targets or controls;
- any input was published after its forecast date, or the holdout was opened before this file existed;
- fewer than 15 complete countries (Distribution has 10 parameters with the intercept);
- no holdout year has at least 2 year-clusters and 30 country-years of training data. A year below that is not scored.

**Imprecise** if run and any of:
- fewer than 6 clusters: year-by-year numbers only, with no p-value, interval or "significant";
- the 90% year-clustered interval for A contains both zero and the minimum improvement;
- the sign of A flips when 2020, any one country or any one bloc is left out, or one year supplies over half the total advantage.

**Failed** if, with 6 or more clusters, any of:
- A ≤ 0, or the interval's upper end is below the minimum improvement;
- Distribution does not beat Published (no forecaster gains);
- Distribution does not beat Diagnostic (X×D, the hypothesis itself, adds nothing).

The test is exploratory and cannot rescue or overturn the original, whose protocol stands.

## 2. Independence audit

- **Unit:** the target year. Errors in one year share global shocks, so 16 countries are one cluster.
- **Overlap:** consecutive three-year changes share two of three years, and D and U never change, so X×D is nearly the same regressor every year. Origins 2018 to 2021 hold only two non-overlapping windows (2018, 2021).
- **Shared crises:** years driven by one global shock merge. 2020 (collapse) and 2021 (rebound) are one COVID cluster, so targets 2019 to 2022 give at most 3 clusters.
- **Blocs:** members move together; leave-one-bloc-out is mandatory.

**2020, decided now:**
1. It stays in the eligible-year count, so dropping it cannot move the holdout boundary.
2. The headline keeps 2020; a companion run drops it from training and scoring. A pass needs the same sign in both.
3. Each year's advantage is also reported as a share of that year's Aggregate squared error, since gaps grow with the common miss.
4. Any pandemic controls enter all four models before the holdout opens, or not at all.

## 3. Earlier rules

As described to me, all three were referee choices; I could not check for a separate owner requirement.

| Rule | Protects | Costs | Status |
|---|---|---|---|
| 20 countries | One country driving a cross-country slope | The source figure has 16, so the original test cannot run | Design choice; only more countries than country-level parameters is necessary |
| 25% bloc cap | A bloc result passing as general | At most 4 of 16 per bloc | Design choice; leave-one-bloc-out also handles dependence |
| Within-country variation | Exposure standing in for a fixed national trait | Unmeetable with one survey wave | Design choice; mathematical necessity for any within-country claim |

A fixed split gives each country one value, D_i. X moves over time, so the slope of error on X can differ between high-D and low-D countries, and X×D is estimable. But D_i minus its own country mean is always zero: the within-country estimator has no variation to use, and D is collinear with country fixed effects. The new test may claim "countries that looked like this in 2017 had steeper slopes", never "when a country's distribution worsens, fragility rises".

## 4. Arithmetic

- Origins 2018, 2019, 2020, 2021 give targets 2019, 2020, 2021, 2022: 4 eligible years.
- Holdout: ceil(0.30 × 4) = ceil(1.2) = 2 years (2021, 2022).
- Development: 4 − 2 = **2 years** (2019, 2020), or 16 × 2 = 32 country-years.
- Rehearsal: at the autumn 2018 origin no eligible outcome exists; at the autumn 2019 origin the 2019 outcome is unreleased (first release assumed early 2020). Training outcomes at either development origin: 0.

**The expanding-window rehearsal cannot run.** Ignoring release lags gives one fold: 16 observations for 10 parameters, scored on 2020.

In the holdout, origin 2020 trains on 2019 only (16 observations, 1 cluster: not scored); origin 2021 on 2019 and 2020 (32 observations, 2 clusters: scored). One scored year against a minimum of 6: the best attainable status is Imprecise.

Pre-2018 training origins would allow one, but the 2017 survey postdates them: an owner decision.

## 5. Disagreement rule

The alternative explanation wins ties. The strongest result is a finding only if a test named before the holdout opens separates it from its best alternative, and the alternative fails that test on the holdout. Named now:
- D proxies a fixed country trait: Distribution against Diagnostic;
- D proxies income level: swap D for GDP per head;
- one shock: leave 2020 out;
- one bloc: leave one bloc out.

If no separating test exists, both readings are reported with equal prominence as "unresolved", headlined by the smaller claim. Specifications added after the holdout opens settle nothing.
