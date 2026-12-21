#!/bin/bash
# Usage: fetch_mts.sh YEAR_START YEAR_END
# Fetches mtsMMYY.pdf for June (06) and September (09) from the Fiscal Service "system/files" path.
# Seal: refuses any year > 2018. Logs every attempt to logs/url_attempts.tsv
set -u
ROOT=/home/user/distributional-alpha/top_income_nowcast
OUT=$ROOT/sources/raw/mts
LOG=$ROOT/logs/url_attempts.tsv
y0=$1; y1=$2
[ "$y1" -gt 2018 ] && { echo "SEAL: refusing year > 2018"; exit 1; }
for y in $(seq $y0 $y1); do
  for m in 06 09; do
    yy=$(printf "%02d" $((y % 100)))
    f=mts${m}${yy}.pdf
    [ -s $OUT/$f ] && continue
    u="https://fiscal.treasury.gov/system/files/files/reports-statements/mts/$f"
    tmp=$(mktemp)
    res=$(curl -sS -L -m 90 -A "research-retrieval/1.0" -o $tmp -w "%{http_code}\t%{content_type}\t%{size_download}" "$u" 2>&1)
    if head -c 4 $tmp | grep -q '%PDF'; then
      mv $tmp $OUT/$f; outcome="saved_pdf"
    else
      rm -f $tmp; outcome="not_pdf"
    fi
    printf "%s\t%s\t%s\t%s\t%s\n" "$(date -u +%FT%TZ)" "$u" "$res" "$outcome" "" >> $LOG
    echo "$y $m $res $outcome"
    sleep 0.5
  done
done
