"""Polite, cached, seal-checked EDGAR client (stdlib urllib).

* User-Agent comes ONLY from env SEC_UA (owner-approved contact); refuses to run without it.
* <= `rate` requests/second (default 5; SEC fair-access maximum is 10/s).
* Cache under raw/sec/<url path>; sidecar <file>.meta.json with url, status, fetched_at, sha256.
* seal.check_url() runs BEFORE cache lookup and BEFORE any network call.
"""
from __future__ import annotations

import datetime as dt
import gzip
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

from . import seal


class SecClientError(Exception):
    pass


def validate_ua(ua: str | None) -> str:
    if not ua or "@" not in ua or len(ua.split()) < 2:
        raise SecClientError(
            "SEC_UA must be set to an owner-approved 'Name email@domain' contact; refusing to contact sec.gov")
    return ua.strip()


class RateLimiter:
    def __init__(self, rate: float, clock=time.monotonic, sleep=time.sleep):
        if rate <= 0 or rate > 10:
            raise ValueError("rate must be in (0, 10] requests/second (SEC fair access)")
        self.min_interval = 1.0 / rate
        self.clock, self.sleep = clock, sleep
        self._last = None

    def wait(self):
        now = self.clock()
        if self._last is not None:
            gap = self._last + self.min_interval - now
            if gap > 0:
                self.sleep(gap)
                now = self.clock()
        self._last = now


def _urllib_transport(url: str, headers: dict, timeout: float = 60.0):
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            if r.headers.get("Content-Encoding", "").lower() == "gzip":
                body = gzip.decompress(body)
            return r.status, body
    except urllib.error.HTTPError as e:
        return e.code, e.read()


class SecClient:
    def __init__(self, cache_dir: str, ua: str | None = None, rate: float = 5.0, transport=None,
                 limiter: RateLimiter | None = None, max_retries: int = 4, sleep=time.sleep,
                 offline: bool = False):
        self.cache_dir = cache_dir
        self.offline = offline
        self.ua = None if offline else validate_ua(ua if ua is not None else os.environ.get("SEC_UA"))
        self.transport = transport or _urllib_transport
        self.limiter = limiter or RateLimiter(rate)
        self.max_retries = max_retries
        self.sleep = sleep
        self.n_network = 0

    def cache_path(self, url: str) -> str:
        p = urllib.parse.urlparse(url)
        rel = (p.netloc + p.path).lstrip("/")
        if ".." in rel.split("/"):
            raise SecClientError(f"unsafe path in {url}")
        return os.path.join(self.cache_dir, rel)

    def get(self, url: str, filing_date: dt.date | None = None) -> bytes:
        seal.check_url(url, filing_date)  # refuse BEFORE cache or network
        path = self.cache_path(url)
        if os.path.exists(path):
            meta = path + ".meta.json"
            if os.path.exists(meta):
                with open(meta) as f:
                    m = json.load(f)
                if m.get("url") != url:
                    raise SecClientError(f"cache collision {path}")
            with open(path, "rb") as f:
                return f.read()
        if self.offline:
            raise SecClientError(f"offline and not cached: {url}")
        headers = {"User-Agent": self.ua, "Accept-Encoding": "gzip, deflate",
                   "Host": urllib.parse.urlparse(url).netloc}
        delay = 2.0
        for attempt in range(self.max_retries + 1):
            self.limiter.wait()
            self.n_network += 1
            status, body = self.transport(url, headers)
            if status == 200:
                break
            if status == 403:
                raise SecClientError(f"403 from SEC (UA rejected or rate abuse); stop and review: {url}")
            if status in (429, 500, 502, 503, 504) and attempt < self.max_retries:
                self.sleep(delay)
                delay *= 2
                continue
            raise SecClientError(f"HTTP {status}: {url}")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".part"
        with open(tmp, "wb") as f:
            f.write(body)
        os.replace(tmp, path)
        with open(path + ".meta.json", "w") as f:
            json.dump({"url": url, "status": status, "bytes": len(body),
                       "sha256": hashlib.sha256(body).hexdigest(),
                       "fetched_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                       "filing_date": filing_date.isoformat() if filing_date else None}, f)
        return body
