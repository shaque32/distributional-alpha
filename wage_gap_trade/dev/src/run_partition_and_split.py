#!/usr/bin/env python3
"""Task 1 (split) + wage partition. Run: /home/user/wgt/events/.venv/bin/python -I src/run_partition_and_split.py"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wgtdev import cal, config, loaders, split  # noqa: E402
from wgtdev.guard import AccessGuard  # noqa: E402

ok, msg = cal.crosscheck_csv()
print("calendar vs events/out/nyse_sessions_2003_2023.csv:", ok, msg)
assert ok
s = split.build_split()
h = split.write(s)
print("split.json sha256", h)
print(json.dumps({k: s[k] for k in ("eligible_sessions", "dev", "holdout")}, indent=1))
diff = [(w["vintage"], w["sessions"], w["sessions_archivist"]) for w in s["windows"]
        if w["sessions"] != w["sessions_archivist"]]
print("window session counts differing from wage/vintage_windows.csv:", diff)
m = loaders.partition_wage_grid(s)
print("partitioned vintages:", {v: f["rows"] for v, f in m["files"].items()})
g = AccessGuard(s)
rows, refused = loaders.load_wage_dev(g)
print("dev wage rows loaded:", len(rows), "vintages", sorted({r['vintage'] for r in rows}))
print("refused (not opened):", [r[0] for r in refused])
with open(os.path.join(config.OUT, "split_run.txt"), "w") as f:
    f.write(f"calendar {msg}\nsplit sha256 {h}\nwindow diffs {diff}\n")
    f.write(f"dev wage vintages {sorted({r['vintage'] for r in rows})}\nrefused {[r[0] for r in refused]}\n")
