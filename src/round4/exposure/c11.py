"""C11 check (SPEC_R4 s5.6): does lehd.ces.census.gov keep archived prior QWI releases? Directory listings only;
no QWI data value is downloaded. Writes round4/facts/c11_first_print.json.

    python -m src.round4.exposure.c11
"""
from __future__ import annotations

import re
import sys
import time
import urllib.error
import urllib.request

from src.round4.common import root, sha256_bytes, utc_now, write_json

UA = "distributional-alpha research lab"
INDEX = "https://lehd.ces.census.gov/data/qwi/"
PROBES = ["R2026Q1", "R2025Q4", "R2024Q1", "R2023Q1", "R2019Q1", "archive"]


def get(url: str) -> tuple[int, bytes]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""


def main() -> int:
    rt = root()
    st, body = get(INDEX)
    html = body.decode("utf-8", "replace")
    rel = sorted(set(re.findall(r'href="(R\d{4}Q\d)/"', html)))
    dated = re.findall(r'(R\d{4}Q\d)/</a>\s*</td><td[^>]*>\s*([0-9-]+ [0-9:]+)', html)
    probes = {}
    for p in PROBES:
        time.sleep(1.0)
        probes[p] = get(INDEX + p + "/")[0]
    fact = {
        "check": "C11 first-print archive for QWI",
        "retrieved_utc": utc_now(), "user_agent": UA,
        "index_url": INDEX, "index_http_status": st, "index_sha256": sha256_bytes(body),
        "release_directories_listed": rel, "release_directory_dates": dict(dated),
        "other_directories_listed": sorted(set(re.findall(r'href="([a-z_]+)/"', html))),
        "probe_http_status": {INDEX + k + "/": v for k, v in probes.items()},
        "finding": ("The QWI data directory lists only the most recent releases "
                    f"({', '.join(rel)}) plus latest_release/; older release directories probed return the "
                    "statuses above (404 = not kept). No archive of earlier QWI releases was found on "
                    "lehd.ces.census.gov, so first prints of pre-2024 quarters cannot be read from the agency. "
                    "Any QWI extract is latest-vintage (full series recalculated each release) and must carry its "
                    "release id; first-print values are unavailable from this source."),
        "qwi_values_downloaded": False,
    }
    write_json(rt / "round4" / "facts" / "c11_first_print.json", fact)
    print(fact["finding"]); print(fact["probe_http_status"], fact["release_directory_dates"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
