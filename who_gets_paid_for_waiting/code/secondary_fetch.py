#!/usr/bin/env python3
"""Fetch a page, strip it to text, and redact money/percent figures BEFORE display (seal).
Usage: secondary_fetch.py URL [--sec] [--keep-money] [--grep REGEX] [--context N] [--links] [--max N]
--keep-money is only for fee/rule schedules (never for event records or listings).
"""
import argparse, html, os, re, subprocess, sys

def main():
    p = argparse.ArgumentParser()
    p.add_argument("url"); p.add_argument("--sec", action="store_true")
    p.add_argument("--keep-money", action="store_true"); p.add_argument("--grep")
    p.add_argument("--context", type=int, default=1); p.add_argument("--links", action="store_true")
    p.add_argument("--max", type=int, default=12000)
    a = p.parse_args()
    ua = os.environ.get("SEC_UA") if a.sec else "Mozilla/5.0 (research reader)"
    r = subprocess.run(["curl", "-sSL", "--max-time", "60", "--compressed", "-A", ua,
                        "-w", "\n__HTTP__%{http_code} %{url_effective}", a.url],
                       capture_output=True)
    raw = r.stdout.decode("utf-8", "replace")
    body, _, status = raw.rpartition("\n__HTTP__")
    print("STATUS:", status or r.stderr.decode()[:300])
    if a.links:
        for h in sorted(set(re.findall(r'href=["\']([^"\']+)["\']', body))):
            if not re.search(r"\.(css|js|png|jpg|svg|ico|woff2?)(\?|$)", h):
                print(h)
        return
    t = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", body)
    t = re.sub(r"(?i)</(p|div|tr|li|h[1-6]|table)>|<br\s*/?>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t).replace("\xa0", " ")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    if not a.keep_money:
        t = re.sub(r"\$\s?\d[\d,]*(\.\d+)?(\s?(million|billion))?", "[$REDACTED]", t)
        t = re.sub(r"\d+(\.\d+)?\s?(%|percent)", "[PCT REDACTED]", t)
    if a.grep:
        lines = t.split("\n"); keep = set()
        for i, l in enumerate(lines):
            if re.search(a.grep, l, re.I):
                keep.update(range(max(0, i - a.context), min(len(lines), i + a.context + 1)))
        out, last = [], -2
        for i in sorted(keep):
            if i != last + 1: out.append("...")
            out.append(lines[i]); last = i
        t = "\n".join(out)
    print(t[: a.max])

if __name__ == "__main__":
    main()
