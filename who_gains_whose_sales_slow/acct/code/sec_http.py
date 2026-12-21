"""Polite SEC HTTP client: User-Agent from env SEC_UA (never printed or stored), <= 2.5 requests/second,
retry with backoff on 429/503/5xx, only EDGAR Archives URLs, refuses anything that is not a sec.gov Archives path."""
import os, time, threading, hashlib
import requests

_lock = threading.Lock()
_last = [0.0]
MIN_GAP = 0.36         # seconds between requests => at most 2.8 per second
_sess = requests.Session()
_sess.headers.update({"User-Agent": os.environ["SEC_UA"], "Accept-Encoding": "gzip, deflate"})


def get(url, max_bytes=80_000_000):
    if not url.startswith("https://www.sec.gov/Archives/edgar/"):
        raise ValueError("refusing non-Archives URL: " + url.split("?")[0][:80])
    err = None
    for attempt in range(6):
        with _lock:
            wait = _last[0] + MIN_GAP - time.time()
            if wait > 0:
                time.sleep(wait)
            _last[0] = time.time()
        try:
            r = _sess.get(url, timeout=60)
        except requests.RequestException as e:      # message never contains headers
            err = type(e).__name__
            time.sleep(2 ** attempt)
            continue
        if r.status_code in (429, 503, 500, 502, 504):
            err = str(r.status_code)
            time.sleep(5 * 2 ** attempt)
            continue
        if r.status_code == 404:
            return 404, b""
        if r.status_code != 200:
            return r.status_code, b""
        if len(r.content) > max_bytes:
            return 413, b""
        return 200, r.content
    return -1, (err or "").encode()


def sha256(b):
    return hashlib.sha256(b).hexdigest()
