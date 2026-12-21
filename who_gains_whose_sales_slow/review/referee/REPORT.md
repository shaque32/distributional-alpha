# REPORT: Statistical referee, pre-score audit

Rerun: `bash /home/user/wgs/review/referee/code/run_all.sh` (optionally followed by assignment csv paths; default is
the first-pass union of GROUP_A and GROUP_B). No network access was used and no external source was read, so there
is no sources-and-rights entry for this folder.

## Produced
* REFEREE_PRE.md: audit of timing, dependence and selection; 4 blocking items with protocol text, 10 disclosures,
  6 proposed descriptive statistics, 5 notes.
* RECON_PLAN.md: steps for the independent reconstruction of the primary gain from the prediction rows.
* code/: check_timing.py, check_join.py, check_selection.py, spot_check.py, check_asc606.py, run_all.sh.
* out/: json and csv outputs of those scripts (every number in REFEREE_PRE.md is there).

## Access
* Outcome values (Y, R_q2, O_q2) were not read. From acct/labels.csv only cik, adsh, T, label_status and
  label_filed were loaded. label_status counts were tabulated by quarter and by category (counts only).
* /home/user/wgs/model was not opened. The quant developer's scorer was not read.

## What failed or is open
* Pass 2 of the customer review was unfinished; all sample counts use first-pass assignments and must be rerun
  on customer/assignments_final.csv.
* 184 eligible origins have no q+1 row in the panel, so the "T before q+2 begins" rule could not be checked
  against the actual calendar for them.
* The reconstruction script recon.py is not written yet (by design: after the freeze, from RECON_PLAN.md only).
* Not checked: correctness of individual customer assignments, the macro parser, and the XBRL repairs.
