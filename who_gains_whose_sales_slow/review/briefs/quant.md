ROLE: Quant developer (requested model Opus, high effort). Folder: /home/user/wgs/model (create it).

Read /home/user/wgs/PROTOCOL.md fully (sections 3-7 are your spec). Inputs (read-only):
* /home/user/wgs/acct/origins.csv (input side; input_status == 'eligible'; g0, g1 are FRACTIONS -> x100),
  /home/user/wgs/acct/labels.csv (outcome side: Y in pp, label_status, label_filed),
* /home/user/wgs/macro/vintage_D.csv (values_public_from, usable; apply PROTOCOL 7.1 override: 2017-02-02
  release public from 2017-02-08),
* /home/user/wgs/customer/GROUP_A/ce_weights.csv (H, necessity), assignments: a merged file
  /home/user/wgs/customer/assignments_final.csv (cik, adsh, filed, category, decision, flags) that the director
  will write after the second customer pass; until it exists use the union of customer/GROUP_A/assignments.csv
  and customer/GROUP_B/assignments.csv. Make the path a command-line argument.

Build in /home/user/wgs/model/code/ (python3, numpy, pandas only):
1. join.py: guarded joins producing model/out/frame.csv (one row per eligible origin with assignment, D vintage,
   controls, H, necessity, features) with a 'reason' log of every exclusion and counts after each filter. Guards:
   every input dated <= T (assert), D release public date <= date(T), assignment 10-K filed <= date(T) and age
   <= 400 days, D release unusable -> not eligible (no substitution).
2. predict.py: expanding ridge per PROTOCOL sec. 4 for Reference, B, C. Refit dates 2014-01-01..2018-01-01 by
   calendar quarter; training rows = origins with T < refit date AND label_filed < refit date AND label_status
   == scored (labels are needed for training; read ONLY those training labels at each refit, via a function
   that refuses labels with label_filed >= refit date). Clip g0, g1, size, m, dm at training 1st/99th pct, build
   interactions (H x 4 controls, D x necessity, and for C: D x H), standardize on training, drop constant
   columns, unpenalized intercept, penalty 0.001 on sum of squared standardized slopes, objective = MEAN squared
   error + penalty (closed form). Predict all eligible origins with T in the refit's quarter. Write
   model/out/predictions_batch_<refit>.csv per batch and a sha256 manifest BEFORE any scoring code reads labels
   of evaluation rows. Record coefficients per refit (incl. D x H in standardized and original units), training
   n, issuers, categories; and the R-squared of D x H on B's columns within each training set.
3. score.py (do NOT run it on real labels; the director runs it after the freeze): primary metric per PROTOCOL
   sec. 5 (issuer mean within quarter -> equal across issuers -> equal across quarters), MAE of Ref/B/C, % reduction,
   share of quarters improved, block bootstrap (10,000 draws, block 4 consecutive calendar quarters on the full
   quarter index 2014Q1..2018Q1 incl. empty quarters, seed 20261221, numpy default_rng), number of full blocks,
   leave-one-year-out and leave-one-category-out (no refit), equal-category sensitivity, largest contributors,
   per-quarter slope of B's signed error on H (>= 3 distinct H) and its correlation with quarter mean D,
   margin-story subset contribution (dm > 0 and g0 <= 0), missing-label rates by category / quarter / H tercile,
   decision per PROTOCOL sec. 6, a rows file with both errors per origin, and a results.json.
4. tests/ (pytest): removing future rows leaves earlier predictions unchanged; a label filed on/after a refit date
   cannot enter that refit; D vintage guard; assignment guard; scorer on a synthetic example with a known answer;
   bootstrap determinism. Also run the whole pipeline end-to-end on SYNTHETIC labels (make_synthetic.py; plant a
   known negative D x H effect and check C recovers it and the scorer favours C).
5. Run join.py and predict.py on the real inputs (predictions only) and write model/out/PREDICTIONS_MANIFEST.txt.
   Do not compute any statistic of real evaluation labels. Document one rerun command in model/README.md.
Report counts after each join filter, refits run, training sizes, sign of D x H per refit is NOT to be reported
yet if it requires labels beyond training (it only uses training labels, so you may report it).
