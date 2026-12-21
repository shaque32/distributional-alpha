"""Fetch SEC Financial Statement Data Sets 2010q1..2018q4 (development bound).

Seal: refuses any quarter after 2018q4 BEFORE any request (2019q1 mixes sealed dates).
User-Agent comes only from env SEC_UA; nothing about it is written to disk.
Usage: SEC_UA must be set; python3 -I fetch_fsds.py <outdir>
"""
import hashlib, json, os, sys, time, urllib.request, datetime as dt

FIRST, LAST = (2010, 1), (2018, 4)
BASE = "https://www.sec.gov/files/dera/data/financial-statement-data-sets/{y}q{q}.zip"

def quarters():
    y, q = FIRST
    while (y, q) <= LAST:
        yield y, q
        y, q = (y, q + 1) if q < 4 else (y + 1, 1)

def guard(y, q):
    if (y, q) > LAST or (y, q) < FIRST:
        raise SystemExit(f"SEALED/out of bounds: {y}q{q}")

def main(out):
    ua = os.environ.get("SEC_UA", "")
    if "@" not in ua:
        raise SystemExit("SEC_UA not set")
    os.makedirs(out, exist_ok=True)
    log = []
    for y, q in quarters():
        guard(y, q)
        fn = os.path.join(out, f"{y}q{q}.zip")
        if not os.path.exists(fn):
            url = BASE.format(y=y, q=q)
            for attempt in range(4):
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": ua})
                    with urllib.request.urlopen(req, timeout=300) as r:
                        body = r.read()
                    break
                except Exception as e:
                    print("retry", url, e, flush=True); time.sleep(5 * (attempt + 1))
            else:
                raise SystemExit(f"failed {url}")
            with open(fn + ".part", "wb") as f:
                f.write(body)
            os.replace(fn + ".part", fn)
            time.sleep(1.0)
        h = hashlib.sha256(open(fn, "rb").read()).hexdigest()
        log.append({"file": f"{y}q{q}.zip", "url": BASE.format(y=y, q=q), "sha256": h,
                    "bytes": os.path.getsize(fn), "fetched_utc": dt.datetime.utcnow().isoformat(timespec="seconds")})
        print(log[-1]["file"], log[-1]["bytes"], h[:12], flush=True)
    json.dump(log, open(os.path.join(out, "MANIFEST.json"), "w"), indent=1)

if __name__ == "__main__":
    main(sys.argv[1])
