# Director rulings, Wave R1

R1-1. The D9 contamination scan (src/round2/checks.touched_target_windows) opens saved Round 1 files that contain
Treasury return columns, but only to find which dates hold values; it computes no statistic from them and no value
is printed or stored. It is therefore not a "diagnostic that reads targets" in the sense of spec v4 section 6, and
is not a trial. Wave R1 spent no trials; the ledger stays at four.

R1-2. Both R1 results adversaries (reviews/round2_R1_diagnosis.fable.md, reviews/round2_R1_diagnosis.opus.md)
accepted with corrections. Corrections applied: D4 verdict changed to "not established either way" with subperiod,
Spearman, bootstrap and partial correlations; C2 half of D4 added; D7 reason for C2 corrected; D1 total versus
incremental R-squared; D5 counting note; power table relabelled, one-month-equivalent column and the missing
2001-2023 one-month row added, binding clause shown; the horizon-ratio sentence removed; composition() now takes the
12-month change at any frequency; the features reader is an allow-list.
