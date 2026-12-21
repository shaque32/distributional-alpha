#!/bin/bash
# Downloads BLS OES national industry-specific (in4) archives, Nov 2002 .. May 2022 only (no 2023+).
cd /home/user/wgt/wage/raw
UA="research-bot contact: none"
for f in oes02in4 oesn03in4 oesm03in4 oesn04in4 oesm04in4 oesm05in4 oesm06in4 oesm07in4 oesm08in4 oesm09in4 oesm10in4 oesm11in4 oesm12in4 oesm13in4 oesm14in4 oesm15in4 oesm16in4 oesm17in4 oesm18in4 oesm19in4 oesm20in4 oesm21in4 oesm22in4; do
  u=https://www.bls.gov/oes/special-requests/$f.zip
  code=$(curl -sS -m 180 -A "$UA" -o $f.zip -w "%{http_code} %{size_download} %{content_type}" "$u")
  echo "$(date -u +%FT%TZ) $u $code"
  sleep 2
done
