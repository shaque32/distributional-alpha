#!/usr/bin/env bash
# Rebuild every count, hurdle and test from saved metadata. No network, no prices. Python 3 standard library only.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
python3 code/auditor_count.py  > data/auditor_count_output.txt
python3 code/execution_run.py  > /dev/null
python3 code/director_count.py > out/director_output.txt
python3 code/tests/test_director.py 2>&1 | tee out/director_tests.txt | tail -1
tail -1 out/execution_tests.txt
grep -E 'L2 CEILING|L2 CONSERVATIVE' out/execution_output.txt
sed -n 3,4p out/director_output.txt
