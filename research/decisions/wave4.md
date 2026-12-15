# Director decisions, Wave 4 (2026-12-15), before any data load

Answers to the builder's open questions (Wave 4 builder B report) and audit follow-ups:
1. Publication lags for the Board zero-coupon curve and H.15 in src/ingestion/sources.yaml are assumptions. Decision: keep them as conservative placeholders, but the first live ingestion must record observed publication timestamps where the source shows them; any change counts as a pipeline fix, not a trial, only if made before target data is loaded.
2. Raw GSW files stored with holdout lines removed: accepted, provided the full-download sha256 and byte count are recorded in MANIFEST.csv so the original can be re-verified. The holdout rule outranks byte-identical storage.
3. Interpretation choices confirmed as registered: C2's second sign condition on the point estimate; price gap enters as gap*K; Holm uses the larger of the Clark-West p and the sign-test p; LOCO drops each cycle's target windows; embargo 7 days; sample starts at the first decision date with every feature available.
4. Payrolls and unemployment enter at latest revision (no free first-print archive is cleared). Recorded as a limitation in every model card; it biases the baseline toward hindsight, which makes C1 and C2 harder to pass, not easier.
5. Stricter inference (max of normal and simulated-null p-values for Clark-West and LOCO): accepted. It is more conservative than registered and cannot create a pass.
6. C2 mapping frozen at hypotheses/frozen/H-fiscal_inflation-02.mapping.yaml (unchanged from the builder's proposal, which matches the referee's registered list).
7. C rule rounding (before data load): the frozen card says "latest published 12-month NSA core CPI-U change", and BLS publishes that figure to one decimal, so C uses the one-decimal published value (C = 1 if it exceeds 3.0). Set features.C.rounding: one_decimal in experiments/C1 and C2 configs. Unrounded is a counted sensitivity trial, not the confirmatory rule.
