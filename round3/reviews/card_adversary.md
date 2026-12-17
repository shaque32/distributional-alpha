# Round 3 card adversary review

Written before any outcome is loaded. No outcome series was loaded, downloaded or computed. Evidence beyond the assigned reading: the
predictor-only store (`data/store/round3/predictors.parquet`). Sensitivity runs used the real R3-state-01 predictor with
my own illustrative design (first scored period 60, cycles 2001 / 2007-09 / 2020, two half-sample subperiods, 100 to 120
simulations); they are indicative, not the gate. `round3/SPEC_R3.md`, which the code cites, does not exist.

| Card | Verdict | Strongest reason |
|---|---|---|
| R3-state-01 | revise | 77% of the predictor's pooled variance is March 2020 to June 2021; the gate cannot pass as built, and passes trivially once the predictor is winsorised |
| R3-state-02 | revise | Half the predictor is the low-wage pay-growth gap (C1's related concept); tourism and minimum-wage shocks move predictor and outcome together |
| R3-state-03 | reject | Breaks the spec 5.3 regime rule (about three non-overlapping post-shock observations, one episode); plausible effect is too high by one to two orders of magnitude |
| R3-metro-01 | revise (near reject) | 14 metros, no unit effect: permanent coastal versus Sun Belt differences give the registered sign without any squeeze channel |
| R3-national-01 | reject | Single national series, the design Round 2 showed untestable; the panel gate cannot run it; it costs the other cards a family slot |

## Findings from the predictor store (measured)

- R3-state-01 predictor: 69% of pooled sum of squares falls in 2020 and 77% in 2020-03 to 2021-06; pooled kurtosis 105. Before 2020 the lag-3 autocorrelation is -0.09 (it behaves like sampling noise) and its R-squared on relative private job growth is 0.00, against 0.195 with 2020 included.
- R3-state-02 predictor: 192 months (2008 to 2023), 51 units; 47% of sum of squares in 2020-21; DC alone 15%; R-squared on the hourly-earnings gap alone 0.49; lag-12 autocorrelation -0.18 (base effects).
- Metro rent: 14 areas run continuously from 1997-98 (11 from January 1997) and all are monthly in the store, so the card's "bimonthly" entry rule does not apply.
- The store holds 206,547 duplicate (series, date) rows in the state employment data (no conflicting values). Any panel built without de-duplication double-counts.

## Per card

### R3-state-01: revise
- Closed test: no. Employment quantity, not CPS earnings; state unemployment, not Treasury returns; 3 months, not 12.
- Mechanical channels. (1) LAUS state rates are model estimates that take CES payroll employment and claims as inputs and are smoothed and re-estimated annually, so latest-vintage u(t+3) is partly built from the predictor's own source. (2) Both sides are latest vintage; benchmark revisions spread later information across earlier months. The card says no first-print archive exists; check ALFRED, which I believe carries state unemployment vintages. (3) The 2020 collapse and rebound: the gap was most negative where unemployment then fell fastest, against the registered sign. (4) Residual state seasonality (ski and beach states) survives cross-sectional demeaning. (5) Tourism states (NV, HI, DC) carry the leverage.
- Baseline: three terms, adequate in count. With total private growth in the baseline the coefficient isolates leisure and hospitality growth, which answers Round 2's "low-wage leg never isolated". Missing: any unit effect or leisure-share term.
- Plausible effect 0.01: unanchored. The risk is not low power but that channels (1) and (2) alone can produce 0.005.
- Power assumptions: see code review. Raw predictor: power about 0 at every effect size. Winsorised at 1/99%: power about 0.98 at 0.005. The pass or fail therefore depends on a transform the card does not register.
- Required: register a transform rule (winsorise or rank per month) and the COVID treatment before the gate runs; add a real-time or lagged-publication check; add a 12-month-change robustness run.

### R3-state-02: revise
- Closed test: no by the three-part rule (target and horizon differ), but the card's closed check is incomplete. The predictor is 49% the low-wage pay-growth gap, which is listed as a related concept of C1. The Gate 1 record must say so.
- Mechanical channels. Tourism and local booms move leisure pay and retail jobs together (common cause, not a spending-propensity channel). State minimum-wage rises lift leisure pay and hit retail jobs directly, with a 12-month step in the predictor each January. Retail is inside the total-private leg being subtracted. The "wage bill" omits weekly hours, so it is not the wage bill of spec 5.3.
- Baseline: three terms, adequate. Spanning measured on the total wage bill term is about 0.01, so the assumed 0.3 binds.
- Plausible effect: Mian and Sufi concerns housing net-worth shocks in one episode; it does not anchor a monthly out-of-sample gain. 0.01 is a guess, probably high.
- Power: 192 months, about 64 non-overlapping; one of two cycles is COVID, so leave-one-cycle-out leaves little. Less leverage than state-01 but the same transform issue. Unfavourable assumptions would roughly double the detectable effect.

### R3-state-03: reject
- Closed test: no.
- Spec 5.3: a regime term needs at least 10 non-overlapping development observations across two episodes. The post-shock regime has about three, in one episode. That alone refuses the card as a test.
- Not a difference in differences: no unit effect, and the predictor is zero before December 2022, so it is a ten-month cross-section. High-exposure states (DC, MA, CA, WA) were also the states hit by the 2022-23 technology and rate-hike layoffs.
- Plausible effect: a 13% decline for ages 22 to 25 in exposed occupations is roughly 0.1 to 0.2 points of national employment over three years; the cross-state differential in a 3-month all-age unemployment change is a small fraction of that. 0.005 is too high by 10 to 100 times. The cited 2025 paper also rests on 2024-25 data, which is inside the sealed holdout.
- Power: the placeholder is independent across states, but real exposure is regionally clustered, which the division shock (0.25) would punish. Spanning 0.0 is favourable. With ten or fewer scored origins, `wf` returns NaN (line 200) and power is 0 by construction. Report it as untestable, outside the family.

### R3-metro-01: revise (near reject)
- Closed test: no.
- Mechanical channels. Supply-constrained metros (SF, NY, LA, Boston) have persistently higher rent inflation and slower job growth; pooled OLS with only time effects reads that as the registered sign. CPI rent is a six-month panel sample, so the 12-month change lags market rents by about a year. Local booms raise rents and jobs together, against the sign.
- Baseline: two terms, both lags of the outcome; allowed, but a unit effect (expanding-window metro mean) is needed.
- Plausible effect 0.01: the card itself says no study supports it.
- Power: 14 units, about 50 non-overlapping 6-month periods. Region drop-out removes up to 6 of 14 metros; several divisions hold one metro, so the division shock acts as noise only. The technology-metro shock (SF, Seattle, Boston) crosses divisions and is not modelled: favourable. I expect a fail at 0.01; the detectable effect is probably 3 to 5 times that.

### R3-national-01: reject
- Closed test: no. Different predictor concept; Stage B target is a 3-month return over the bill, not 12-month 2-year over 1-year. Same theme as C1, so the Gate 1 record should say why it differs.
- Mechanical channels: the labour share is countercyclical in the short run (output falls before pay), which opposes the registered Stage A sign; it shares GDP and hours revisions with the outcome and is latest vintage, though real-time vintages exist.
- Baseline: three terms per stage, adequate. Assumed spanning 0.2 where other cards use 0.3, without a reason.
- Plausible effect 0.01: the card calls it generous and expects failure.
- Power: `panel_power.py` divides by zero for one unit (line 105). It needs the Round 2 gate, where every national time-series test failed. Keeping it and state-03 sets the family at 5 (critical value 2.33) instead of 3 (2.13). Decide family size before any gate output is seen.

## Simulation assumptions: favourable or not

Measured with the state-01 predictor, winsorised, power at population effects 0.001 / 0.0025 / 0.005:
- Registered assumptions: 0.24 / 0.78 / 0.98.
- AR(1) 0.7, common share 0.3, division share 0.5: 0.23 / 0.65 / 0.94. These three assumptions barely matter (detectable effect up by about 1.3 times), because the predictor has almost no persistence at lag 3.
- Half the error variance scaling with the predictor's monthly dispersion: 0.06 / 0.27 / 0.58 (detectable effect up 2 to 3 times). Homoskedastic Gaussian errors are the favourable assumption that matters.
- Spanning 0.3 is neutral by construction: the effect unit is already incremental R-squared.
- Subperiod and region drop-out clauses are not binding for 51 units; the Clark-West clause is.
- Not modelled: unit effects, baselines that are lags of the outcome, any spurious channel. The gate measures power only; it says nothing about false-positive risk from the mechanical channels above, which is the larger danger for the state cards.

## Code review of panel_power.py

1. Lines 210-212 (power down, to zero): Clark-West uses the equal-weighted time series of per-period means. With a fat-tailed predictor a few months dominate and the statistic saturates: median 1.72 at effect 0.01 and 1.74 at 0.2, below the 2.33 critical value, while pooled out-of-sample R-squared (line 213) is positive and the coefficient clause passes 100%. Power is not monotone in the effect, yet the scan (304-310) and bisection (312-322) assume it is.
2. Lines 137-150 (power up): errors are homoskedastic and independent of predictor dispersion. Raw predictor, effect 0.01: coefficient clause 1.00 falls to 0.53 with the heteroskedastic variant.
3. Lines 103-105 (crash): one unit, or a predictor constant within period, gives zero variance and a division by zero.
4. Lines 200-201 and 203: fewer than 10 scored periods returns NaN and the clause fails silently; a predictor that is zero throughout training is fitted as 0 by the 1e-10 ridge with no warning. State-03 hits both.
5. Lines 251-252 (power slightly down): the critical value is the larger of the normal value and a simulated 0.99 quantile from 400 draws (four tail points), which is biased upward.
6. Lines 177-178 (latent): the non-overlapping sample always starts at period 0, so units published only in off-grid months would be dropped. Not triggered by the current store.
7. Line 175 (power slightly up): Driscoll-Kraay p-value from the normal with no small-sample correction; negligible at 190 periods or more.
8. Minor: demeaning runs over all units, not the unmasked ones (119, 146); each effect uses fresh draws, so the bisection is noisy and returns the upper bracket (298-322).
9. Docstring line 1 cites `round3/SPEC_R3.md` section 4, which is absent; first scored period, cycles and subperiods are not registered anywhere I could find.
