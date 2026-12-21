#!/usr/bin/env bash
# Exact reproduction sequence for the wage-gap earnings forecast (PROTOCOL.md).
#
# Usage (from anywhere):
#   bash code/run_all.sh real        # accounting on raw/fsds -> out/acct, then features/forecast/score -> out/model
#   bash code/run_all.sh synthetic   # SYNTHETIC end-to-end check -> out/synthetic/{plant,null}/model (no real data)
#
# Real mode expects code/accounting.py (accounting worker) to write out/acct/inputs.csv, out/acct/labels.csv and
# the frozen E (max `filed` of the 2018q4 sub.txt) to out/acct/E.txt; override with E=YYYY-MM-DD if needed.
# Steps are strictly ordered: predictions.csv is written before score.py ever joins labels to predictions.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
MODE="${1:-}"
PY="${PY:-python3}"

pipeline () {   # $1 acct dir (inputs/labels/E), $2 map, $3 wage cells, $4 model outdir, $5 E
  mkdir -p "$4"
  $PY code/features.py --inputs "$1/inputs.csv" --map "$2" --wage "$3" \
      --releases wage/release_timestamps.csv --E "$5" --out "$4/model_frame.csv"
  $PY code/forecast.py --frame "$4/model_frame.csv" --labels "$1/labels.csv" \
      --out "$4/predictions.csv" --log "$4/forecast_log.csv"
  $PY code/score.py --pred "$4/predictions.csv" --labels "$1/labels.csv" \
      --frame "$4/model_frame.csv" --outdir "$4" --log "$4/forecast_log.csv" --E "$5"
}

case "$MODE" in
  real)
    $PY code/accounting.py raw/fsds out/acct
    E="${E:-$(python3 -c "import json;print(json.load(open('out/acct/E.json'))['E'])")}"
    pipeline out/acct industry/sic_to_wage.csv wage/wage_dev_cells.csv out/model "$E"
    ;;
  synthetic)
    for name in plant null; do
      g=0.3; [ "$name" = null ] && g=0
      D=out/synthetic/$name
      $PY code/make_synthetic.py --outdir "$D" --gamma "$g" --seed 1 --n-issuers 400
      pipeline "$D" "$D/sic_to_wage.csv" "$D/wage_dev_cells.csv" "$D/model" "$(cat "$D/E.txt")"
    done
    ;;
  *) echo "usage: $0 real|synthetic" >&2; exit 2 ;;
esac
