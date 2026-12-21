#!/bin/bash
# Referee pre-score audit: reruns every check. Input side only (see each script's header).
set -e
ROOT=/home/user/wgs; OUT=$ROOT/review/referee/out; C=$ROOT/review/referee/code
mkdir -p "$OUT"
python3 -I "$C/check_timing.py" "$ROOT" "$OUT" > "$OUT/check_timing.log"
python3 -I "$C/check_join.py" "$ROOT" "$OUT" "$@" > "$OUT/check_join.log"   # optional args: assignment csv files
python3 -I "$C/check_selection.py" "$ROOT" "$OUT" > "$OUT/check_selection.log"
python3 -I "$C/spot_check.py" "$ROOT" "$OUT" > "$OUT/spot_check.log"
python3 -I "$C/check_asc606.py" "$ROOT" "$OUT" > "$OUT/check_asc606.log"
echo done
