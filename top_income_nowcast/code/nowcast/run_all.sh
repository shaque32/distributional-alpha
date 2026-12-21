#!/usr/bin/env bash
# Tests, coverage build, forecasts (+ hashes + manifest). Does NOT run the scorer.
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTHONPATH="$PWD/code"
mkdir -p out freeze
python3 -m pytest code/nowcast/tests -v -p no:cacheprovider > out/pytest_output.txt 2>&1 || { tail -30 out/pytest_output.txt; exit 1; }
tail -3 out/pytest_output.txt
python3 -m nowcast.build
python3 -m nowcast.forecast
