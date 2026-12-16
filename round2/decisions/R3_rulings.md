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
