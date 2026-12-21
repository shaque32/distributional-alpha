#!/bin/bash
# Statistical referee, independent reconstruction: reruns every step. No network access.
# Order matters: steps 1-4 never open model/code/score.py, model/out/score/ or model/out/diagnostics/.
set -e
ROOT=${1:-/home/user/wgs}; R=$ROOT/review/referee/recon; C=$R/code; OUT=$R/out
mkdir -p "$OUT" "$OUT/check_join"
python3 -I "$C/recon.py" --selftest > "$OUT/selftest.log" 2>&1                                    # 1 known answer
python3 -I "$C/build_frame.py" "$ROOT" "$OUT" > "$OUT/build_frame.log"                            # 2 own sample (inputs only)
python3 -I "$ROOT/review/referee/code/check_join.py" "$ROOT" "$OUT/check_join" "$ROOT/customer/assignments_final.csv" \
    > "$OUT/check_join/check_join.log" 2>&1                                                         #   pre-score audit script, final assignments
python3 -I "$C/refit.py" "$ROOT" "$OUT/referee_frame.csv" "$OUT" > "$OUT/refit.log"               # 3 own refit of B and C
(cd "$R" && python3 -I "$C/recon.py" "$ROOT" out --frame out/referee_frame.csv --refit-signs out/own_refit_signs.csv > "$OUT/recon.log" 2>&1)  # 4 own numbers + sha256
cp "$OUT/recon_results.json" "$R/recon_results.json"; cp "$OUT/recon_results.json.sha256" "$R/recon_results.json.sha256"
python3 -I "$C/compare.py" "$ROOT" "$OUT" > "$OUT/compare.log"                                    # 5 only now: developer's results
python3 -I "$C/threats.py" "$OUT" > "$OUT/threats.log"                                            # 6 supplementary descriptives
python3 -I "$C/macro_check.py" "$ROOT" "$OUT/referee_frame.csv" "$OUT" > "$OUT/macro_check.log"   #   national part of B's forecast
python3 -I "$C/make_report.py" "$ROOT" "$R"                                                       # 7 RECON.md (all numbers from the json files)
echo done
