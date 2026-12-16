# Director rulings, Wave R3

R3-1 (order of checks). Citation verification, two independent card adversaries (Fable and Opus) and the priority
scorer ran on all ten cards before the power gate was read. The power gate then ran on every card test, including
cards both adversaries rejected, so that the final report can state an MDE for every card (spec v4 section 7).

R3-2 (design rules, fixed before any power result). Monthly cards: ten years of training origins before the first
scored origin (the credit cards' own rule of forty quarters, applied to months). Leave-one-cycle-out over the dated
cycles in round2/policy_cycles_r2.yaml that touch the scored span. Subperiods as registered on each card. Holm family
of five. Non-overlapping step equal to the horizon. Spanning is measured on core baseline terms built from macro
series; the lagged Treasury return, the GSW slope and the lagged charge-off change are left out (reading them would
touch the untouched segment or a not-yet-loaded target). Cards that register a residualisation rule (rates-03,
credit-02) were simulated with zero spanning. The full-baseline clause and the Stambaugh correlation were not
simulated. Every one of these simplifications makes passing easier, so the fails do not come from them.

R3-3 (fiscal_inflation-02). The Daily Treasury Statement was not loaded. The card was simulated with assumed
persistence and zero spanning, labelled as assumptions in its design file. Its sample size alone decides the result.

R3-4 (holdout exposure). The credit domain author saw published charge-off rates for 2024 to 2026 in a table header
while checking documentation. No statistic was computed, nothing was saved, and both credit cards record it. No
credit card was frozen, so the exposure affects no test. governance/holdout.lock is unchanged.

R3-5 (quarterly dates for credit). Spec v4 section 5.2 allows quarterly decision dates only when no monthly predictor
exists; the credit cards have a monthly predictor and a quarterly outcome. Ruling: allowed for the power gate,
because no monthly charge-off outcome exists in a cleared source; the result is reported on that basis.

R3-6 (no further design versions). No card passed. The closest test needed an effect between two and three times its
own plausible value. The section 5.2 levers (frequency, horizon, longer history) are already at their limits for
these cards: monthly dates, one- and three-month horizons, and the longest store history each predictor supports.
Raising a plausible effect after seeing power is forbidden. So no second design version was tried for any card.

R3-7 (adversary findings). Both panels rejected rates-02, rates-04, fiscal_inflation-02, fiscal_inflation-04 and
credit-02, and asked for revisions to the other five. None of the revisions would raise power to the gate, so the
cards were not revised. The cross-card issues the panels raised (pre-1983 core CPI, CPI rent bias, base-year term in
12-month-change targets, delinquency missing from the credit baseline, roll-down in Stage B, holdout boundary of the
rates cards) are recorded in the reviews and carried to the final report as open design issues for any future test.

R3-8 (code audit, audit/round2_R3_power_and_ingest.md: pass with fixes). Rulings on its findings:
- Finding 1 (lagged Stage A outcome in the spanning regression). Spec v4 section 5.3 has code regress the predictor
  on the core baseline, and section 5.4 puts the lagged target in that baseline, so past outcome values may enter the
  spanning measure; no forward outcome is read. The check in src/round2/checks.spanning refuses columns by name for
  the confirmatory run, where it guards against a target-derived predictor; it is not the power design. The Stage B
  and credit designs dropped their lagged term only because reading it would touch Treasury returns or a not-yet-
  loaded series. No Stage A test was frozen, so nothing is run on this basis. Any future freeze must state it.
- Finding 2 (month-end dates). Corrected in src/round2/designs.py after the runs; the audit's re-run moved power by
  less than 0.01. The logged records stand as the designs actually simulated; no new version was spent.
- Finding 3 (hand-set design fields). The residualisation setting is now written by the builder from each card's
  registered rule, and the builder never overwrites a design that has a power record. fiscal_inflation-02 stays a
  hand-written design with assumed parameters, as disclosed in R3-3.
- Finding 4. The claim in R3-2 that every simplification favours passing is withdrawn: the audit shows effects in
  both directions, the largest favourable stack reaching about 0.6 against a gate near 0.82. The verdicts stand. The
  MDE in incremental population R-squared depends on the spanning setting; the MDE in out-of-sample R-squared is the
  stable figure and is the one the final report leads with.
- Findings 5 to 10: immaterial to the verdicts; recorded in the audit file. The hardened Census parser was checked
  against the live workbook in memory before the audit: it reproduces all stored pre-holdout rows exactly.

R3-9 (outcome of Wave R3, decided by code under spec v4 section 7). No card test passes the power gate, so no
Round 2 hypothesis is frozen, registered or run, no target is loaded and no trial is spent. The round stops before
Wave R4 and the final report states that the question cannot be tested with power on free public data. The formal
gate file approvals/round2_gate_1.yaml was not written: auto mode blocked the director from writing under approvals/
(a protected path). The record is left for Arsh to commit; nothing downstream depends on it, because the stop needs
no approval to take effect.
