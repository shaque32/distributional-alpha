# model/ : Quant developer (study "Who gains, and whose sales slow down?")

Rerun (input side + predictions; reads only training labels through the guard in predict.py):

    cd /home/user/wgs/model/code && python3 join.py && python3 predict.py && cd .. && python3 -m pytest tests -q && bash code/run_synthetic.sh

* `join.py [--assignments PATH ...]` -> out/frame.csv, out/join_counts.csv, out/join_exclusions.csv, out/join_meta.json.
  Default assignments: /home/user/wgs/customer/assignments_final.csv if it exists, else the union of
  customer/GROUP_A/assignments.csv and customer/GROUP_B/assignments.csv. After the director writes the merged file,
  rerun the same command (or pass `--assignments /home/user/wgs/customer/assignments_final.csv`).
* `predict.py` -> out/predictions_batch_<refit>.csv (17 batches), out/PREDICTIONS_MANIFEST.txt (sha256 per batch,
  frame, labels file and code hashes), out/refits.csv / refits.json (training n, issuers, categories, D x H
  coefficient standardized and original units, R-squared of D x H on B's columns, clip bounds), out/coefficients.csv.
* `score.py --pred-dir out --labels <labels.csv> --out out/score` : DIRECTOR ONLY, after the freeze. --labels has no
  default; the manifest is verified before labels are opened. Writes score/rows.csv and score/results.json.
* `make_synthetic.py`, `run_synthetic.sh` : synthetic labels with a planted D x H effect (beta = -40) on the real
  input frame -> out_synth/ (predictions and score on synthetic labels only). out_synth_null/ is the beta = 0 run.
* tests/ (pytest): future-row invariance, label-filed-on-refit-date refusal, label horizon, D vintage guard,
  assignment guard (incl. 400-day staleness and same-day conflicts), growth units, ridge objective, scorer known
  answer, bootstrap determinism/structure, manifest verification, synthetic end-to-end recovery.
