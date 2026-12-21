ROLE: Statistical referee, independent reconstruction (requested model Fable, high effort).
Folder: /home/user/wgs/review/referee/recon. Scoring is now permitted: the protocol was frozen
(/home/user/wgs/freeze/FREEZE.txt) and predictions were written and hashed before labels were attached
(/home/user/wgs/model/out/PREDICTIONS_MANIFEST.txt).

Do NOT open /home/user/wgs/model/code/score.py, /home/user/wgs/model/out/score/ or
/home/user/wgs/model/out/diagnostics/ until your own numbers are written. Follow your own plan
/home/user/wgs/review/referee/RECON_PLAN.md and PROTOCOL.md sections 5, 6 and 8.4 (read PROTOCOL.md again: it
was amended to version 2 with your blocking items). Inputs: the 17 files
/home/user/wgs/model/out/predictions_batch_*.csv (verify their sha256 against the manifest) and
/home/user/wgs/acct/labels.csv (label_status, Y). Write your own code (python3, numpy, pandas) that computes:
primary gain, MAE of reference/B/C, % reduction, share of quarters positive, quarter means, the block-bootstrap
interval exactly per PROTOCOL 8.4, leave-one-year-out, leave-one-category-out, count of D x H positive refits
(from /home/user/wgs/model/out/refits.csv), and the section 6 decision. Then (and only then) compare with
/home/user/wgs/model/out/score/results.json and report every difference > 1e-9. Also report: number of distinct D
values among evaluation rows, distinct H values, issuers, categories, scored rows; and your plain-English view of
the biggest threat to the result. Write recon/RECON.md and recon/recon_results.json, with code in recon/code/.
