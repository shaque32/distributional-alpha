"""Raw-file loaders with a holdout guard and real-time (release-date) alignment.

Independent final replication of H-fiscal_inflation-02 (C2). Reads only official raw files
under data/raw_ro (paths taken from data/MANIFEST.csv) and the frozen registry entry.

Holdout guard: a data line is inspected only far enough to read its date/period key. If the
key is later than the relevant cutoff, the line is discarded before any value is parsed.
  * yields (targets): cutoff 2023-12-31 (development targets are realised by then)
  * predictors: cutoff = last development decision date (2022-10-31); nothing later is needed
  * release-archive entries dated 2024-01-01 or later are discarded
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import html
import re
from pathlib import Path

HOLDOUT_START = dt.date(2024, 1, 1)
TARGET_CUTOFF = dt.date(2023, 12, 31)
MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August",
     "September", "October", "November", "December"])}
QUARTERS = {"First": 1, "Second": 2, "Third": 3, "Fourth": 4}
CONSERVATIVE_LAG_DAYS = 45  # used only where the release archive has no entry


class RawStore:
    def __init__(self, workspace: Path):
        self.ws = Path(workspace)
        self.raw = self.ws / "data" / "raw_ro"
        self.manifest = {}
        with open(self.ws / "data" / "MANIFEST.csv", newline="") as fh:
            for row in csv.DictReader(fh):
                rel = row["path"].replace("data/raw/", "", 1)
                parts = rel.split("/")
                key = (parts[0], parts[1])
                # keep the latest fetch per (series, kind)
                if key not in self.manifest or rel > self.manifest[key]["rel"]:
                    self.manifest[key] = {"rel": rel, "sha256": row["sha256"], "url": row["source_url"],
                                          "fetched_at": row["fetched_at"]}
        self.used = {}

    def path(self, series: str, kind: str) -> Path:
        ent = self.manifest[(series, kind)]
        p = self.raw / ent["rel"]
        if (series, kind) not in self.used:
            h = hashlib.sha256()
            with open(p, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
            ok = h.hexdigest() == ent["sha256"]
            self.used[(series, kind)] = {"path": "data/raw_ro/" + ent["rel"], "source_url": ent["url"],
                                         "sha256_matches_manifest": ok, "fetched_at": ent["fetched_at"]}
            if not ok:
                raise RuntimeError(f"sha256 mismatch for {p}")
        return p


# ----------------------------------------------------------------------------- dates
def last_business_day(year: int, month: int) -> dt.date:
    d = dt.date(year + (month == 12), (month % 12) + 1, 1) - dt.timedelta(days=1)
    while d.weekday() >= 5:
        d -= dt.timedelta(days=1)
    return d


def month_end(year: int, month: int) -> dt.date:
    return dt.date(year + (month == 12), (month % 12) + 1, 1) - dt.timedelta(days=1)


def parse_href_date(s: str) -> dt.date | None:
    if len(s) == 8:
        m, d, y = int(s[:2]), int(s[2:4]), int(s[4:])
    elif len(s) == 6:
        m, d, y = int(s[:2]), int(s[2:4]), int(s[4:])
        y += 1900 if y >= 50 else 2000
    else:
        return None
    try:
        return dt.date(y, m, d)
    except ValueError:
        return None


def _strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]*>", " ", s))


# ----------------------------------------------------------------------------- release archives
def monthly_release_dates(path: Path, stem: str) -> tuple[dict, dict]:
    """{(ref_year, ref_month): release_date} from a BLS news-release archive page (cpi / empsit)."""
    text = open(path, encoding="utf-8", errors="replace").read()
    out, info = {}, {"entries": 0, "discarded_holdout": 0, "anomalies": []}
    for chunk in re.split(r"<li\b", text):
        m = re.search(r'href="[^"]*/%s_(\d{6}|\d{8})\.(?:htm|txt)"' % stem, chunk)
        if not m:
            continue
        rel = parse_href_date(m.group(1))
        if rel is None:
            continue
        if rel >= HOLDOUT_START:
            info["discarded_holdout"] += 1
            continue
        vis = _strip_tags(chunk.split("</li>")[0])
        mm = re.search(r"(%s)\s+(\d{4})" % "|".join(MONTHS), vis)
        if not mm:
            info["anomalies"].append(f"no reference month for release {rel}")
            continue
        ref = (int(mm.group(2)), MONTHS[mm.group(1)])
        lag = (rel - month_end(*ref)).days
        if not (0 < lag <= 75):
            info["anomalies"].append(f"implausible lag {lag}d for {ref} released {rel}; entry ignored")
            continue
        if ref in out and out[ref] != rel:
            rel = min(rel, out[ref])
        out[ref] = rel
        info["entries"] += 1
    info["first_ref"] = "%d-%02d" % min(out) if out else None
    info["last_ref"] = "%d-%02d" % max(out) if out else None
    return out, info


def quarterly_release_dates(path: Path, stem: str = "wkyeng") -> tuple[dict, dict]:
    """{(ref_year, ref_quarter): release_date} from the Usual Weekly Earnings archive page."""
    text = open(path, encoding="utf-8", errors="replace").read()
    out, info = {}, {"entries": 0, "discarded_holdout": 0, "anomalies": []}
    year = None
    for tok in re.split(r"(?=<h4\b)|(?=<li\b)", text):
        if tok.startswith("<h4"):
            m = re.match(r"\s*(\d{4})\s+Usual Weekly Earnings", _strip_tags(tok.split("</h4>")[0]))
            year = int(m.group(1)) if m else None
            continue
        if not tok.startswith("<li") or year is None:
            continue
        m = re.search(r'href="[^"]*/%s_(\d{6}|\d{8})\.(?:htm|txt)"' % stem, tok)
        if not m:
            continue
        rel = parse_href_date(m.group(1))
        if rel is None:
            continue
        if rel >= HOLDOUT_START:
            info["discarded_holdout"] += 1
            continue
        vis = _strip_tags(tok.split("</li>")[0])
        mq = re.search(r"(First|Second|Third|Fourth)\s+Quarter", vis)
        if not mq:
            info["anomalies"].append(f"no quarter label for release {rel}")
            continue
        ref = (year, QUARTERS[mq.group(1)])
        lag = (rel - month_end(ref[0], ref[1] * 3)).days
        if not (0 < lag <= 75):
            info["anomalies"].append(f"implausible lag {lag}d for {ref} released {rel}; entry ignored")
            continue
        out[ref] = rel
        info["entries"] += 1
    info["first_ref"] = "%dQ%d" % min(out) if out else None
    info["last_ref"] = "%dQ%d" % max(out) if out else None
    return out, info


def ce_annual_release_dates(path: Path) -> tuple[dict, dict]:
    """{survey_year: release_date} for the annual CE news release (cesan); midyear updates excluded."""
    text = open(path, encoding="utf-8", errors="replace").read()
    out, info = {}, {"entries": 0, "discarded_holdout": 0, "anomalies": []}
    for m in re.finditer(r'<a\b[^>]*href="[^"]*/cesan_(\d{6}|\d{8})\.(?:htm|txt)"[^>]*>(.*?)</a>', text, flags=re.S):
        rel = parse_href_date(m.group(1))
        if rel is None:
            continue
        if rel >= HOLDOUT_START:
            info["discarded_holdout"] += 1
            continue
        vis = _strip_tags(m.group(2))
        my = re.match(r"\s*(\d{4})\s*Consumer Expenditures? Surveys?", vis)
        if not my or "Midyear" in vis:
            info["anomalies"].append(f"unparsed link text for release {rel}")
            continue
        yr = int(my.group(1))
        lag = (rel - dt.date(yr, 12, 31)).days
        if not (0 < lag <= 800):
            info["anomalies"].append(f"implausible lag {lag}d for survey year {yr} released {rel}; ignored")
            continue
        out[yr] = rel
        info["entries"] += 1
    return out, info


# ----------------------------------------------------------------------------- BLS flat files
def read_bls_series(path: Path, wanted: set[str], cutoff: dt.date, freq: str) -> tuple[dict, int]:
    """Return {series_id: {(year, period_no): value}}; lines past the cutoff are dropped unparsed.

    freq: 'M' (M01..M12), 'Q' (Q01..Q04) or 'A' (A01). Annual averages (M13, Q05) are ignored.
    """
    out = {s: {} for s in wanted}
    wb = tuple(s.encode() for s in wanted)
    dropped = 0
    with open(path, "rb") as fh:
        for line in fh:
            if not line.startswith(wb):
                continue
            parts = line.split(b"\t")
            sid = parts[0].strip().decode()
            if sid not in out:
                continue
            year = int(parts[1])
            per = parts[2].strip().decode()
            if per[0] != freq:
                continue
            n = int(per[1:])
            if freq == "M":
                if n > 12:
                    continue
                end = month_end(year, n)
            elif freq == "Q":
                if n > 4:
                    continue
                end = month_end(year, n * 3)
            else:
                end = dt.date(year, 12, 31)
            if end > cutoff:
                dropped += 1          # value field not parsed
                continue
            val = parts[3].strip()
            if val in (b"", b"-"):
                continue
            out[sid][(year, n)] = float(val)
    return out, dropped


def read_gsw(path: Path, cutoff: dt.date = TARGET_CUTOFF) -> tuple[dict, int]:
    """{date: {col: float}} for the columns needed. The file is ascending; reading stops at the cutoff."""
    need = ["BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2"] + ["SVENY%02d" % n for n in range(1, 6)]
    out, header, n_after = {}, None, 0
    with open(path, newline="") as fh:
        for line in fh:
            line = line.strip()
            if header is None:
                if line.startswith("Date,"):
                    header = line.split(",")
                    idx = {c: header.index(c) for c in need}
                continue
            if not line:
                continue
            d = dt.date(int(line[0:4]), int(line[5:7]), int(line[8:10]))
            if d > cutoff:
                n_after = 1           # stop: nothing from the holdout is parsed
                break
            parts = line.split(",")
            try:
                out[d] = {c: float(parts[i]) for c, i in idx.items()}
            except ValueError:
                continue              # NA row (no curve that day)
    return out, n_after


# ----------------------------------------------------------------------------- real-time lookup
class RealTimeSeries:
    """Values keyed by reference period, each with a publication date (archive or conservative lag)."""

    def __init__(self, values: dict, release: dict, freq: str, name: str):
        self.values, self.freq, self.name = values, freq, name
        self.pub, self.basis = {}, {}
        for key in values:
            if key in release:
                self.pub[key], self.basis[key] = release[key], "archive"
            else:
                end = month_end(key[0], key[1] if freq == "M" else key[1] * 3)
                self.pub[key], self.basis[key] = end + dt.timedelta(days=CONSERVATIVE_LAG_DAYS), "conservative_lag"
        self.keys = sorted(values)

    def latest_before(self, t: dt.date):
        """Latest reference period whose publication date is strictly before t."""
        best = None
        for key in self.keys:
            if self.pub[key] < t:
                best = key
        return best

    def shift(self, key, k: int):
        per = 12 if self.freq == "M" else 4
        idx = key[0] * per + (key[1] - 1) - k
        return (idx // per, idx % per + 1)
