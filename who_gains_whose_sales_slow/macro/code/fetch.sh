#!/usr/bin/env bash
# Download every release in macro/release_list.csv into raw/bls_pc/ (htm; pdf only if htm fails).
# Skips files already saved. Logs to macro/fetch_log.csv. Run from /home/user/wgs: bash macro/code/fetch.sh
set -u
cd "$(dirname "$0")/../.."
UA="research-bot contact: none"
LOG=macro/fetch_log.csv
[ -f "$LOG" ] || echo "release_date,url,http_status,bytes,retrieved_utc,sha256,saved_path" > "$LOG"
tail -n +2 macro/release_list.csv | while IFS=, read -r d title htm pdf sha; do
  f=raw/bls_pc/$(basename "$htm")
  [ -s "$f" ] && continue
  t=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  code=$(curl -sS -A "$UA" -o "$f.part" -w '%{http_code}' "$htm")
  if [ "$code" = "200" ]; then mv "$f.part" "$f"; s=$(sha256sum "$f" | cut -d' ' -f1); b=$(stat -c %s "$f")
  else rm -f "$f.part"; s=""; b=0; fi
  echo "$d,$htm,$code,$b,$t,$s,$f" >> "$LOG"
  if [ "$code" != "200" ]; then
    p=raw/bls_pc/$(basename "$pdf"); t=$(date -u +%Y-%m-%dT%H:%M:%SZ)
    code=$(curl -sS -A "$UA" -o "$p" -w '%{http_code}' "$pdf"); s=$(sha256sum "$p" | cut -d' ' -f1); b=$(stat -c %s "$p")
    echo "$d,$pdf,$code,$b,$t,$s,$p" >> "$LOG"
  fi
  sleep 1
done
