# Director rulings R0-2 and R0-3 (re-audit findings R-B3, R-B4)

R0-2. The Round 2 cap of three confirmatory items counts TESTS, not cards. A two-stage rates card that registers both
Stage A and Stage B as confirmatory uses two of the three. The Holm family therefore never exceeds five (C1 and C2 at
their recorded p-values plus three Round 2 tests), which is the family the power gate simulates by default
(R2Design.family_size = 5). Enforced in src/round2/ledger.register.

R0-3. Design versions are counted per card (at most five per card, across both stages, as spec section 5.1 says;
test ids are fixed to <card>:stage_a, <card>:stage_b or <card>:single), every record after a card's first
must name the section 5.2 lever it changes, records are never overwritten, and each record's sha256 is appended to
round2/power_log.tsv; a count or hash mismatch between the records and the log stops `lab2 power`.
