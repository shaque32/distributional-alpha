# Appendix: reproduction, files and hashes

Study: Who Gains, and Whose Sales Slow Down? (development only). Repository folder: who_gains_whose_sales_slow/.
Paths below are relative to that folder; the working root during the run was /home/user/wgs. Large raw caches
(SEC FSDS archives, EDGAR documents and XBRL instances, extracted 10-K text) are not committed; their sources,
retrieval logs and sha256 values are in the logs listed here. FSDS archives 2010q1..2018q4 are the authorized
private copies from the earlier wage-gap study (manifest: wage_gap_earnings/raw/fsds/MANIFEST.json on that branch).

## Precise rerun command (scoring stage, from committed inputs)

    cd model/code && python3 join.py && python3 predict.py && cd .. && python3 -m pytest tests -q \
      && python3 code/score.py --pred-dir out --labels ../acct/labels.csv --out out/score \
      && python3 code/diagnostics.py && python3 code/subsets.py

Upstream stages (need network and SEC_UA in the environment, never written to disk):
* Macro: `python3 -I macro/code/list_releases.py; bash macro/code/fetch.sh; python3 -I macro/code/parse.py;
  python3 -I macro/code/vintage.py; python3 -I macro/code/verify_examples.py`
* Accounting: `bash acct/code/run_all.sh` (30 tests: 12 reused, 18 new)
* Customer: customer/GROUP_A/code, customer/GROUP_B/scripts, customer/PASS2/code; merge with
  `python3 -I code/make_assignments_final.py`
* Referee reconstruction: `bash review/referee/recon/code/run_all.sh`

Note: scripts carry absolute paths under /home/user/wgs; restore the folder there (or edit ROOT in
model/code/common.py) before rerunning.

## Contents

| Item | File(s) |
|---|---|
| Protocol v2 and freeze record | PROTOCOL.md, freeze/FREEZE.txt |
| Source and rights logs | macro/SOURCES_AND_RIGHTS.md, customer/GROUP_A/SOURCES_AND_RIGHTS.md, customer/GROUP_B/SOURCES_AND_RIGHTS.md, acct/SOURCES.md, review/economist/SOURCES_AND_RIGHTS.md |
| Release chronology | macro/RELEASE_CHRONOLOGY.md, macro/vintage_D.csv, macro/release_rows.csv, macro/revisions.csv, macro/episodes.csv |
| CE weights and necessity | customer/GROUP_A/ce_weights.csv, raw/ce/ (BLS table 2010), raw/spm/ (BLS SPM presentation) |
| Category assignments with evidence | customer/assignments_final.csv, customer/*/screen.csv, customer/PASS2/pass2_decisions.csv, customer/PASS2/pass2_audit.csv, customer/GROUP_A/darden_2015_audit.md, customer/GROUP_A/feasibility.md |
| Exclusion counts | acct/COUNTS.md, model/out/join_counts.csv, model/out/join_exclusions.csv, customer/*/counts.md |
| Gap and repairs | acct/GAP_REPORT.md, acct/repaired_filings.csv |
| Timelines audit | acct/TIMELINES.md (two complete timelines and one exclusion) |
| Panel, origins, outcomes | acct/panel.csv.gz, acct/origins.csv.gz, acct/labels.csv.gz |
| Forecast rows | model/out/predictions_batch_*.csv, model/out/PREDICTIONS_MANIFEST.txt, model/out/score/rows.csv |
| Results | model/out/score/results.json, model/out/diagnostics/, model/out_sens_dbs/score/, review/referee/recon/ |
| Reviews | review/economist/ECONOMIST.md, review/referee/REFEREE_PRE.md, review/referee/recon/RECON.md |
| Agent briefs and contributions | review/briefs/, each role's REPORT.md |
| Pre-freeze run (disclosure) | model/out_prefreeze_firstpass/ (first-pass assignments; training-only coefficients) |

## Hashes (sha256; CSVs committed gzipped are hashed uncompressed)

    53cfe73ffd11f28316a78891cc413abd41fd784e5e84c0759cb11d1637c8bb6b  PROTOCOL.md
    f408c1ab55d90163c5624617bb6a690b3e64aeaab0895daf4352965072a8a143  freeze/FREEZE.txt
    cde74f21b10557956f1b9ed13e34f62383706e2ff30836e9a1da803de13170cd  customer/assignments_final.csv
    abeedad42000254768c159b7a5eb3e8176beddde1cbeb655bee09e7bf8318e0e  macro/vintage_D.csv
    14bd28be21a8442712961f5169d413da6ce316e316dc9f6c03f54f80658b1a65  customer/GROUP_A/ce_weights.csv
    f9a33660ad6cb673babcd9c1aeb54bbda7dfd42ff4684a1b49985bd1091c91b7  acct/origins.csv
    9e7fa4f6d53f322bb69d2cbb6be61c1768d596df4093d8e569c12a38d38928d1  acct/labels.csv
    a895e22857ac7fe5f469c39ad24dd57579df237df2b2c75898149f42d75ce4e8  model/out/frame.csv
    907fb7aaacd2c3c3a7f07d3bbdd309c3b37dfd39f2e8f9c9811ace36ea42bef7  model/out/PREDICTIONS_MANIFEST.txt
    ae9d3f4d9192bc20d725308797441afe2f28092e45a40a9091cf7f5263e87927  model/out/score/results.json
    5cc1a96da7a6a89e502c42380eef0b0fcea12127dd7578edddea52709880d47b  model/out/score/rows.csv
    d340e027303bfe1cd2e0c380b708e950258987ca308b1b306c1ec6ee18b118ad  model/out/diagnostics/diagnostics.json
    e0efecd141b09edeba3815dbdcbcd5bb895deb1fa8fbfc115e4f476e0a45c9b6  review/referee/recon/recon_results.json
