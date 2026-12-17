# Round 3 rules: state and metro panels (director registration, written before any outcome load)

Round 3 follows the Round 2 brief (spec v4, `/mnt/project-files/research-lab-prompt/revised_prompt_v4.md`) in full,
with the changes below. Arsh chose this round on 2026-12-16 ("Start Round 3 with video ideas") and instructed that
there is no human in the loop: the director makes and records every gate decision in `round3/decisions/`
(auto mode has blocked writes under `approvals/` in both earlier rounds, so that path is not used).

## 1. What stays closed
C1, C2, C1x_h15 and C2x_residual_core stay closed (`round2/closed_hypotheses.yaml`). No Round 2 card is re-run.
The trial ledger continues from 4. The 2024 onward holdout stays sealed (`governance/holdout.lock`); no
observation dated 2024 or later is stored (`src/round3/ingest.py` drops those lines before storage).

## 2. Why panels
Round 2's national designs could not reach power (best 0.47 against about 0.82). Round 3 tests the macro channel
(claim level 3) across 50 states and DC, or across CPI metro areas, where the cross-section multiplies the
independent observations. A panel result is a relative statement (which states or metros weaken more), not a
statement about national aggregates or market prices. No panel card has a market stage.

## 3. Order of work
1. Predictor series only are loaded (`python -m src.round3.ingest predictors`).
2. Cards are written (`round3/cards/`), reviewed by a citation verifier and a card adversary (`round3/reviews/`).
3. The power gate runs on every surviving card (`python -m src.round3.gate`), records in `round3/power/`.
4. Gate 1 (director record `round3/decisions/G1_freeze.md`) freezes at most three cards that pass. Only then may
   outcomes be loaded (`python -m src.round3.ingest outcomes` refuses without that file).
5. Each frozen card is run once (`python -m src.round3.run`), adding one trial each to `round2/trial_ledger.csv`.
6. If no card passes, the round stops after step 3 and reports, as spec v4 section 7 provides.

## 4. Panel power gate
### 4.1 Threshold (all clauses, simulated in `src/round3/panel_power.py`)
Walk-forward pooled OLS from the first scored period with Clark-West above the size-adjusted critical value at
alpha / family size and pooled OOS R-squared above zero; full-sample coefficient with normal-equivalent z above 3.0
under the more conservative of Driscoll-Kraay and the non-overlapping period-clustered regression; sign kept in every
subperiod; leave-one-cycle-out (OOS R-squared above zero, Clark-West above the reduced design's critical value at
alpha, sign kept); leave-one-Census-region-out (sign kept). Family size 5 (C1, C2 and at most three Round 3 tests),
fixed here before any gate output.

### 4.2 Registered design rules (all panel cards)
- Time fixed effects: predictor, outcome and baseline terms are demeaned across units each period.
- First scored period: 60 months after the first origin (a panel training window of 60 months holds about 3,000
  unit-months for 51 states; the Round 2 ten-year rule was set for single series).
- Cycles: the Round 2 policy cycles from 1990-07 (`round2/policy_cycles_r2.yaml`), clipped to each card's sample.
- COVID window: origins whose target window touches 2020-03 to 2021-06 are excluded from estimation and scoring.
- Predictor transform: winsorised at the 1st and 99th percentiles of the pooled development-sample predictor
  (after the COVID exclusion). These percentiles use predictor values only.
- Duplicate (series, date) rows in the store are dropped before any panel is built (identical values; the
  `sm.data.0.Current` file overlaps the per-state files).

### 4.3 Simulation assumptions (registered; reported with sensitivity)
Assumed spanning 0.3 (outcome-based baseline terms are not loaded); common-shock share 0.15 with heterogeneous
loadings; Census-division shock share 0.25; AR(1) 0.3 in each one-period shock component; half of the error variance
scales with the period's cross-sectional predictor dispersion; Gaussian shocks; 1,000 draws for the null and for each
effect size, common random numbers across effect sizes. Gate: power at the plausible effect at least
0.8 + 1.645 x sqrt(0.16 / 1000).

### 4.4 Disclosure: what was seen before these rules
The COVID window, the winsorising rule and the heteroskedastic-error assumption were added after the card adversary
(`round3/reviews/card_adversary.md`) ran target-free power checks on the R3-state-01 predictor with its own
illustrative design. Those checks showed that the raw predictor could not pass at any effect size (77 percent of its
variance falls in 2020-21), that winsorising would let it pass easily, and that homoskedastic errors favour passing by
two to three times. The director adopted both the transform (which helps passing) and the heteroskedastic assumption
(which hurts it), and counts this as design version 2 for every panel card. No outcome value was seen.

## 5. National card
R3-national-01 is a single national series, so it runs through the Round 2 gate (`src/round2/power.py`) with the
Round 2 rules (ten-year first origin, quarterly origins, NBER and policy cycles).
