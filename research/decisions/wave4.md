# Director decisions, Wave 4 (2026-12-15), before any data load

Answers to the builder's open questions (Wave 4 builder B report) and audit follow-ups:
1. Publication lags for the Board zero-coupon curve and H.15 in src/ingestion/sources.yaml are assumptions. Decision: keep them as conservative placeholders, but the first live ingestion must record observed publication timestamps where the source shows them; any change counts as a pipeline fix, not a trial, only if made before target data is loaded.
2. Raw GSW files stored with holdout lines removed: accepted, provided the full-download sha256 and byte count are recorded in MANIFEST.csv so the original can be re-verified. The holdout rule outranks byte-identical storage.
3. Interpretation choices confirmed as registered: C2's second sign condition on the point estimate; price gap enters as gap*K; Holm uses the larger of the Clark-West p and the sign-test p; LOCO drops each cycle's target windows; embargo 7 days; sample starts at the first decision date with every feature available.
4. Payrolls and unemployment enter at latest revision (no free first-print archive is cleared). Recorded as a limitation in every model card; it biases the baseline toward hindsight, which makes C1 and C2 harder to pass, not easier.
5. Stricter inference (max of normal and simulated-null p-values for Clark-West and LOCO): accepted. It is more conservative than registered and cannot create a pass.
6. C2 mapping frozen at hypotheses/frozen/H-fiscal_inflation-02.mapping.yaml (unchanged from the builder's proposal, which matches the referee's registered list).
7. C rule rounding (before data load): the frozen card says "latest published 12-month NSA core CPI-U change", and BLS publishes that figure to one decimal, so C uses the one-decimal published value (C = 1 if it exceeds 3.0). Set features.C.rounding: one_decimal in experiments/C1 and C2 configs. Unrounded is a counted sensitivity trial, not the confirmatory rule.

# Director decisions, Wave 4 resume (2026-12-16), before any data load

Answers to the pipeline re-audit (audit/wave4_pipeline_recheck.md):
8. R1, R2: confirmatory configs must name `features.C.rounding: one_decimal`; preflight refuses a confirmatory config that omits it or names another value. Exploratory variants C1x_h15 and C2x_residual_core also use one_decimal, so each differs from its confirmatory test only in its stated variation. A test drives build_features with core changes 3.04 and 3.06 for both confirmatory configs; the synthetic fixture computes C with the same rule.
9. R3: round half-up in decimal arithmetic (Decimal of the repr of the published value), not binary floating point.
10. R4: keep the refusal when no rule lag exists; an observed lag may only move available_at later than a rule lag, never stand in for one.
11. R5: the C1 first-print gate reads an ingest report that records the store sha256; the report is a hashed input of the run and preflight refuses if the recorded store hash differs from the store the run reads.
12. R6: the first-print gate passes only if every compared first print matches the archived release, or mismatches are under 10 percent and each is listed for hand review in the ingest report; at 10 percent or more the status is `parse_suspect` and the gate fails closed.
13. R7: the interpretation choices recorded in the C1 and C2 configs are confirmed as registered. Code constants quoted in interpretation records must be read from the code objects, not retyped.
14. R8 to R11: the limitations list also flags any source whose store rows carry vintage_mode latest_only; R9 time-zone note goes in the docstring; R10 status reports `unverified` ahead of `downgraded_exploratory` with nonzero exit; R11 fixture comment corrected.
15. Builder follow-ups: R5 compares the deciles source's row hash (source_rows_sha256), not the whole shared store file; accepted, since a whole-file hash breaks on any later rebuild of another source. R8: FRB_GSW_NOMINAL_CURVE gets a vintage_limitation note in sources.yaml so the Board curve is listed. Decision 9 reads "published value" as computing the change from the published index levels in decimal arithmetic; accepted. R10 reuses status precondition_not_met (exit 1); accepted. The first-print gate lists mismatches for hand review; the director reviews that list in the Gate 2 record before any counted C1 run.
