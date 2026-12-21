#!/bin/bash
# Fetch May (05) and August (08) MTS PDFs for 1998-2018 (prior-month statements used ONLY for a vintage-consistency check:
# FYTD(Jun) - FYTD(May) should equal This-Month(Jun) as originally printed). Seal: years <= 2018 only.
ROOT=/home/user/distributional-alpha/top_income_nowcast
OUT=$ROOT/sources/raw/mts_prior_month; LOG=$ROOT/logs/url_attempts.tsv
for y in $(seq 1998 2018); do for m in 05 08; do
  yy=$(printf "%02d" $((y % 100))); f=mts${m}${yy}.pdf; [ -s $OUT/$f ] && continue
  u="https://fiscal.treasury.gov/system/files/files/reports-statements/mts/$f"; tmp=$(mktemp)
  res=$(curl -sS -L -m 90 -A "research-retrieval/1.0" -o $tmp -w "%{http_code}\t%{content_type}\t%{size_download}" "$u" 2>&1)
  if head -c4 $tmp | grep -q '%PDF'; then mv $tmp $OUT/$f; o=saved_pdf; else rm -f $tmp; o=not_pdf; fi
  printf "%s\t%s\t%s\t%s\t%s\n" "$(date -u +%FT%TZ)" "$u" "$res" "$o" "prior-month consistency check" >> $LOG; sleep 0.4
done; done
