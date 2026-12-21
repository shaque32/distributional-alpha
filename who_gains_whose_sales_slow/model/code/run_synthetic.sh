#!/usr/bin/env bash
# End-to-end check on SYNTHETIC labels for the real input frame (planted D x H effect, beta = -40).
set -euo pipefail
cd "$(dirname "$0")"
OUT=/home/user/wgs/model/out_synth
mkdir -p "$OUT"
python3 make_synthetic.py labels --frame /home/user/wgs/model/out/frame.csv --out "$OUT/labels_synth.csv" --beta -40 --seed 1
python3 predict.py --frame /home/user/wgs/model/out/frame.csv --labels "$OUT/labels_synth.csv" --out "$OUT"
python3 score.py --pred-dir "$OUT" --labels "$OUT/labels_synth.csv" --out "$OUT/score"
