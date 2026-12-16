# Director ruling R0-1: what counts as a Round 1 target load (spec v4 section 5.6)

Re-audit finding R-B1 (audit/round2_R0_power_and_checks.md) shows that every Round 1 run with `sample_start: null`
computed quarterly features from 1960-01-01 in memory, including `lag_rx12` (src/run.py, src/features/curve.py), and
then trimmed them to the predictor's span before any estimate or saved output. The final C1 replication did the same
from 1985 (rx12, rxbar). The shadow C1 replication estimated a CP regression on excess returns from 1990.

Ruling. The register distinguishes two levels, and Round 2 reports both:

1. **Estimation-touched**: a Treasury excess return entered an estimate, a test statistic, a figure, or a saved
   artifact of any Round 1 run or replication. This is what "used as a target" means in section 5.6. Earliest window
   from the register: computed by `touched_target_windows` (it includes the final C1 replication's 1985 decision
   dates and lagged target conservatively, although those values were dropped before estimation).
2. **Computed in memory only**: the Round 1 pipeline computed `lag_rx12` (a 12-month 2-year-over-1-year return) and
   curve levels for quarterly decision dates from 1960, never estimated on or saved them. No human or model read them.

The untouched segment of a Round 2 card is the span before level 1. Every Round 2 result that cites it must also say
that Round 1 code computed (but never used) 12-month returns there, and that every model's training data includes
the post-war rate history in general. It is therefore "untouched by any Round 1 estimate", not "unseen". Section
5.6 already treats only forward paper trading as fully clean; this ruling does not change that.

Addendum (third audit, T-B1). For spec section 4 ("tested on data the lab has not seen"), the untouched segment does
NOT count as unseen. A reversed-sign C1 card is therefore exploratory in Round 2 whatever its sample, and can only be
confirmed by forward data. Enforced in src/round2/checks.closed_hypothesis_check.
