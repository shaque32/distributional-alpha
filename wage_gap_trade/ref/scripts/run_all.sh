#!/bin/sh
# Reruns every referee calculation. Reads wage/grid.csv and events/out/nyse_sessions_2003_2023.csv only.
set -e
PY=/home/user/wgt/events/.venv/bin/python
$PY -I /home/user/wgt/ref/scripts/independence.py > /home/user/wgt/ref/out/independence_stdout.txt
$PY -I /home/user/wgt/ref/scripts/reliability.py  > /home/user/wgt/ref/out/reliability_stdout.txt
$PY -I /home/user/wgt/ref/scripts/power.py        > /home/user/wgt/ref/out/power_stdout.txt
cd /home/user/wgt/ref && sha256sum scripts/*.py out/*.json out/*.csv > out/SHA256SUMS.txt
