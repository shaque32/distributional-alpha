# Director decision D1: R4-L, no design version 2 or 3

Date: 2026-12-17. Director: claude-opus-5-5 (approval_strength director-auto; not owner approval).

R4-L design version 1 failed its power gate on every gating clause (round4/power/R4-L/v1_power.json): power 0.000
at the plausible effect against 0.821 required, MDE 0.102 log points per SD (about five times the plausible -0.02),
effective independent industries 8.1, Satterthwaite df 3.4 to 7.7. SPEC_R4 s5.3 rule 5 allows up to three design
versions. The director does not spend versions 2 and 3, because:

1. The shortfall is a factor of five in the detectable effect, not a near miss. The estimate's SD at the plausible
   effect is 0.0098, so even a plain z < -3 rule without small-sample penalties gives low power (code audit,
   round4/reviews/code_audit.md).
2. The only levers that move it are removing the sector, routine-task and wage controls or the leave-out clause,
   which the card adversary required so that sector and routine-task trends cannot stand in for AI. Removing them
   would buy power by admitting the confound the test exists to exclude.
3. SPEC_R4 s0 and s7: "Do not redesign to avoid" outcome 2; "A near miss is a miss."

Consequences: no placebo-date run (no exploratory trial spent), nothing frozen, no witness comment, slots 4 and 5
unused, Round 4 ends at outcome 2 (s7, first and second bullets).

Run-contract note: the committed v1 record was re-run at clean commit bd5e031 after the tests were recorded for that
commit (`python -m src.round4.contract check` passed with the outputs stashed); results are identical to the
builder's dirty-tree run (same seed). Manifest: round4/power/R4-L/v1_run_manifest.json. The record's own
`run_contract` field is a static note written by the builder's code and is superseded by this manifest.
