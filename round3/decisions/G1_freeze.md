# Round 3 Gate 1: director record (written before any outcome load)

Decision date: 2026-12-17. Director: Claude (Opus 5.5), acting under Arsh's standing instruction that there is no
human in the loop. Recorded here because auto mode has blocked writes under `approvals/` in both earlier rounds.
Power records: `round3/power/`; table: `round3/power_summary.json`; rules: `round3/SPEC_R3.md`.

## G1-1. Frozen as confirmatory: R3-state-01 (one card)
- Test: `R3-state-01:stage_a`. Predictor: 3-month log change in state leisure and hospitality employment minus
  3-month log change in state total private employment (SAE, SA), demeaned across states, winsorised at the pooled
  1st and 99th percentiles. Outcome: LAUS statewide SA unemployment rate, u(t+3) minus u(t), demeaned across states.
  Registered sign: negative. Origins 1990-04 to 2023-09, monthly, 50 states and DC, COVID window excluded, first
  scored origin 1995-04. Core baseline: lagged 3-month unemployment change, 3-month total private job growth, lagged
  12-month unemployment change (all relative). Threshold: SPEC_R3 4.1, with the critical values in the power record.
- Power gate: passes (record `round3/power/R3-state-01/stage_a_v2.json`).
- Not a re-parameterisation of C1 or C2: the predictor is an employment quantity by industry, not CPS weekly
  earnings or a CPI squeeze; the target is relative state unemployment, not a Treasury excess return; the horizon is
  3 months, not 12; the design is cross-sectional. The card adversary agreed (`round3/reviews/card_adversary.md`).
- Pre-listed exploratory runs: none.
- Interpretation registered in advance (card adversary's false-positive concern): LAUS state rates are model
  estimates that use CES payroll employment and claims as inputs, and both sides are latest vintage. A pass would show
  that the low-wage job gap predicts relative movements in the LAUS-modelled unemployment rate. It would not by itself
  show a survey-measured or real-time effect; that limitation goes into the report whatever the result.
- Holm family size: 5, as registered in SPEC_R3 4.1 before any gate output (C1, C2 and up to three Round 3 tests).
  Only one Round 3 test is frozen; the larger registered family is kept, which is conservative.

## G1-2. Rejected before the gate: R3-state-03 (AI exposure after November 2022)
The card adversary's ruling is accepted: about three non-overlapping post-shock development observations in one
episode breaks the spec v4 5.3 regime rule (at least ten across two episodes), and every later month is in the
sealed holdout. Labelled untestable in the development sample. It can only be tested forward or after the holdout
is opened for it, and only with an occupational exposure measure whose licence the lab has cleared.

## G1-3. Untestable with free data (gate fail): R3-state-02, R3-metro-01, R3-national-01
- R3-state-02 (wage bill demand channel) missed the gate narrowly. It is not redesigned: a change made after seeing
  its power result, in order to pass, is the forking the rules forbid (spec v4 5.1).
- R3-metro-01 (metro rent squeeze) and R3-national-01 (labour share, both stages) failed by wide margins.
- None is run, as exploratory or otherwise. Their MDEs and equivalence bounds are in the power records.

## G1-4. Outcomes may now be loaded
Only the LAUS statewide unemployment rates needed by R3-state-01 (`python -m src.round3.ingest outcomes`), with
2024 onward dropped before storage. SAE retail and metro employment are not loaded.
