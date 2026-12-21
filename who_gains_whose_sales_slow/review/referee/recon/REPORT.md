# REPORT: Statistical referee, independent reconstruction

Rerun: `bash /home/user/wgs/review/referee/recon/code/run_all.sh`. No network access; no external source read (no sources-and-rights entry).

## Produced
* RECON.md (full report), recon_results.json (+ sha256), code/ (8 scripts), out/ (rows, quarter means, own sample, own refit, comparison).

## Counts and result
* Prediction rows 1004, scored 888, issuers 100 (93 scored), categories 11, distinct D 31, distinct H 11, quarters 17.
* Primary -0.0328; MAE reference 5.8505, B 7.8099, C 7.8427; interval [-0.1945, 0.0577]; D x H positive in 16 of 17 refits (own refit). Decision: No support.
* Comparison with the developer: 102 quantities, 0 differences above 1e-9; same decision.

## What failed or is open
* One plan assertion failed in wording only: the prediction manifest lists the frame and labels hashes, not the protocol and assignment
  hashes. Covered by my own rebuild of the sample and predictions from the frozen files (exact match).
* Plan step 1.2 (synthetic-label dry run of the developer's scorer) not done; see RECON.md section 6 for all departures.
* Biggest threat (RECON.md section 7): low power and an unstable benchmark; "No support" is "not detected", not "refuted".
* Not checked: individual customer assignments, the BLS table parser, the XBRL repairs.
