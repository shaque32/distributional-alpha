"""Generic BLS LABSTAT ingestor (CPI, CPS earnings deciles, CES payrolls, CPS unemployment, CE quintile tables).

Steps, each stored raw with sha256 in the MANIFEST:
1. Directory listing of https://download.bls.gov/pub/time.series/<prefix>/ and the series file <prefix>.series plus the
   mapping files named in sources.yaml (code -> text tables). These hold metadata only, no observations.
2. Resolution: each canonical series (sources.yaml) is matched against the series file by decoded fields and title
   patterns. Exactly one match is required; otherwise the candidates are written to
   data/store/reports/<source>/resolution_candidates.json and the ingestor stops. A `pin:` entry overrides (it must
   exist in the series file). The resolved IDs are recorded in every store row and in the ingest report.
3. Values: with values_via: flatfile (the setting since the first live run), the LABSTAT data file(s) named by
   flatfile_data_regex (one pattern, or a list of patterns, each matching exactly one file of the directory listing)
   with holdout lines dropped before storage (full-response sha256 recorded); every resolved series must be found in
   the stored files and a series found in two files must carry the same values; or, with values_via:
   api, the BLS public API (v1 without key; v2 only if BLS_API_KEY is already set) in chunks within the documented
   limits, end year bounded by the holdout, responses stored unmodified.
4. Release calendar: the news-release archive index (src/ingestion/release_calendar.py; release_archive_url if the
   source sets one, else bls.release_archive_index for its release code) gives the documented release date of each
   period; undated periods use the lag rules in common.Availability.
5. Store: build_vintages() over all stored value versions (snapshot vintages: a value that changes between
   snapshots becomes a new vintage at the later ingest time; an observation first seen in a later snapshot although an
   earlier snapshot covered its period cannot have been available before that earlier fetch, see
   common.build_vintages). The ingest report records the store written (common.store_record: sha256 of this
   source's rows, director decision 11).

Date filters fail closed (audit wave4_pipeline findings 1 and 11): in flat-file mode the first line must be the header
and every data line must carry a recognised year and period code (common.period_end_of_code; a period that touches
the holdout is dropped); API responses are refused, before storage, if a data point has an unrecognised year or period
or (while the holdout is sealed) a period touching the holdout. Every raw file's MANIFEST note records the HTTP
Last-Modified, Date and ETag the server sent (director decision 1); release dates themselves come from the archive.
"""
from __future__ import annotations

import datetime as dt
import io
import json
import math
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from src.ingestion import common as C
from src.ingestion import release_calendar as RC

PERIOD_FREQ = {"M": "M", "Q": "Q", "A": "A"}
OPEN_COVERAGE = pd.Timestamp("2262-01-01")    # flat file stored whole (holdout open): every period covered


# ---------------------------------------------------------------------------------------------------------------
# parsing helpers
# ---------------------------------------------------------------------------------------------------------------
def read_labstat_table(content: bytes) -> pd.DataFrame:
    """Tab-delimited LABSTAT file with a header row; whitespace stripped; empty trailing columns dropped."""
    df = pd.read_csv(io.BytesIO(content), sep="\t", dtype=str, keep_default_na=False, na_filter=False)
    df.columns = [str(c).strip() for c in df.columns]
    df = df[[c for c in df.columns if c and not c.startswith("Unnamed")]]
    for c in df.columns:
        df[c] = df[c].str.strip()
    return df


def listing_files(html: bytes, prefix: str) -> list[str]:
    text = html.decode("utf-8", errors="replace")
    names = set()
    for href in re.findall(r"""href\s*=\s*["']?([^"'>\s]+)""", text, re.I):
        base = href.rstrip("/").split("/")[-1]
        if base.startswith(prefix + "."):
            names.add(base)
    return sorted(names)


def bls_period(year: int, period: str) -> tuple[pd.Timestamp, str] | None:
    """BLS period code -> (period start, frequency). Annual averages (M13, Q05) and semiannual codes are skipped."""
    p = period.strip().upper()
    if re.fullmatch(r"M(0[1-9]|1[0-2])", p):
        return pd.Timestamp(year, int(p[1:]), 1), "M"
    if re.fullmatch(r"Q0[1-4]", p):
        return pd.Timestamp(year, 3 * (int(p[2]) - 1) + 1, 1), "Q"
    if p == "A01":
        return pd.Timestamp(year, 1, 1), "A"
    return None


def decode_series(series: pd.DataFrame, mappings: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Join each mapping table on the *_code columns it shares with the series table (adds the text columns)."""
    out = series.copy()
    for name, m in mappings.items():
        keys = [c for c in m.columns if c.endswith("_code") and c in out.columns]
        if not keys:
            continue
        add = [c for c in m.columns if c not in out.columns]
        if not add:
            continue
        out = out.merge(m[keys + add].drop_duplicates(subset=keys), on=keys, how="left")
    return out.fillna("")


def _column(desc: pd.DataFrame, col: str) -> str | None:
    """Column name in desc, allowing the LABSTAT *_name / *_text naming variants of mapping tables."""
    if col in desc.columns:
        return col
    for a, b in (("_text", "_name"), ("_name", "_text")):
        if col.endswith(a) and col[: -len(a)] + b in desc.columns:
            return col[: -len(a)] + b
    return None


def _rx(col: pd.Series, rx: str) -> pd.Series:
    pat = re.compile(rx)
    return col.astype(str).map(lambda v: bool(pat.search(v))).astype(bool)


def _match_spec(desc: pd.DataFrame, spec: dict) -> pd.DataFrame:
    m = pd.Series(True, index=desc.index)
    for col, rx in (spec.get("fields") or {}).items():
        c = _column(desc, col)
        if c is None:
            return desc.iloc[0:0]
        m &= _rx(desc[c], rx)
    for rx in spec.get("title_all") or []:
        if "series_title" not in desc.columns:
            return desc.iloc[0:0]
        m &= _rx(desc["series_title"], rx)
    for col, rx in (spec.get("exclude") or {}).items():
        c = _column(desc, col)
        if c is not None:
            m &= ~_rx(desc[c], rx)
    hits = desc[m]
    for pref in spec.get("prefer") or []:
        if len(hits) <= 1:
            break
        sub = hits
        for col, rx in pref.items():
            c = _column(sub, col)
            if c is not None:
                sub = sub[_rx(sub[c], rx)]
        if len(sub) >= 1:
            hits = sub
    return hits


def resolve_series(desc: pd.DataFrame, specs: dict[str, list[dict]], pins: dict[str, str] | None = None
                   ) -> tuple[dict[str, str], dict[str, dict]]:
    """Resolve canonical name -> BLS series_id. Raises ResolutionError (with candidates) unless exactly one match."""
    resolved, info, problems = {}, {}, {}
    ids = set(desc["series_id"])
    for name, alts in specs.items():
        pin = (pins or {}).get(name)
        if pin:
            if pin not in ids:
                problems[name] = {"reason": f"pinned id {pin} not in the series file", "candidates": []}
                continue
            resolved[name] = pin
            info[name] = {"series_id": pin, "rule": "pinned",
                          "title": desc.loc[desc["series_id"] == pin, "series_title"].iloc[0]
                          if "series_title" in desc.columns else ""}
            continue
        seen = []
        for i, spec in enumerate(alts):
            hits = _match_spec(desc, spec)
            seen.append(hits)
            if len(hits) == 1:
                sid = hits["series_id"].iloc[0]
                resolved[name] = sid
                info[name] = {"series_id": sid, "rule": f"spec[{i}]",
                              "title": hits["series_title"].iloc[0] if "series_title" in hits.columns else ""}
                break
        else:
            cand = pd.concat(seen) if seen else desc.iloc[0:0]
            cols = [c for c in ("series_id", "series_title") if c in cand.columns]
            problems[name] = {"reason": "no match" if cand.empty else f"{cand['series_id'].nunique()} candidates",
                              "candidates": cand[cols].drop_duplicates().head(50).to_dict("records")}
    if problems:
        err = C.ResolutionError("series resolution failed: " + "; ".join(f"{k}: {v['reason']}"
                                                                         for k, v in problems.items()))
        err.problems = problems
        raise err
    return resolved, info


def parse_api_response(content: bytes) -> pd.DataFrame:
    js = json.loads(content.decode("utf-8"))
    status = str(js.get("status", ""))
    if status != "REQUEST_SUCCEEDED":
        raise C.FetchError(f"BLS API status {status}: {js.get('message')}")
    recs = []
    for s in (js.get("Results") or {}).get("series", []):
        for d in s.get("data", []):
            try:
                C.period_end_of_code(d.get("year"), d.get("period"))
            except ValueError as exc:
                raise C.HoldoutFilterError(f"BLS API series {s.get('seriesID')}: {exc}; nothing stored") from None
            recs.append({"bls_id": s.get("seriesID"), "year": int(d["year"]), "period": d["period"],
                         "value": d.get("value")})
    return pd.DataFrame(recs, columns=["bls_id", "year", "period", "value"])


def check_api_holdout(content: bytes, cut: pd.Timestamp | None) -> pd.DataFrame:
    """parse_api_response, then refuse (HoldoutFilterError) any data point whose period touches the cut."""
    df = parse_api_response(content)
    if cut is not None and len(df):
        ends = [C.period_end_of_code(y, p) for y, p in zip(df["year"], df["period"])]
        if max(ends) >= pd.Timestamp(cut):
            raise C.HoldoutFilterError(f"BLS API response holds periods on or after {pd.Timestamp(cut).date()}; "
                                       "not stored")
    return df


def flatfile_line_dates(what: str):
    """Line classifier of the flat-file holdout cut: header first (series_id, year, period, value), then one
    (year, period) per data line, dated by the end of its period. The (year, period) -> date map is memoised (the
    data files hold millions of lines but few distinct pairs); an unrecognised pair still raises on every line."""
    def is_header(ln: str) -> bool:
        cols = [c.strip().lower() for c in ln.split("\t")]
        return cols[:3] == ["series_id", "year", "period"] and "value" in cols

    seen: dict[tuple[str, str], pd.Timestamp] = {}

    def parse(ln: str) -> pd.Timestamp:
        parts = ln.split("\t")
        if len(parts) < 4:
            raise ValueError(f"{len(parts)} tab-separated fields")
        key = (parts[1], parts[2])
        d = seen.get(key)
        if d is None:
            d = seen[key] = C.period_end_of_code(parts[1], parts[2])
        return d
    return C.dated_lines_after_header(is_header, parse, what, sep="\t", header_first=True)


def parse_flat_data(content: bytes, wanted: set[str]) -> pd.DataFrame:
    """Rows of the wanted series from a LABSTAT data file. The file's lines are first narrowed to the header and the
    wanted series (the CPS and CE files hold several hundred megabytes of other series), then parsed as a table."""
    lines = C._decode(content).splitlines()
    h = next((i for i, ln in enumerate(lines) if ln.strip()), 0)          # the header (flat-file cut: header first)
    keep = [ln for ln in lines[h + 1:] if ln.split("\t", 1)[0].strip() in wanted]
    df = read_labstat_table("\n".join(lines[h:h + 1] + keep).encode("utf-8"))
    df = df[df["series_id"].isin(wanted)]
    return pd.DataFrame({"bls_id": df["series_id"], "year": df["year"].astype(int), "period": df["period"],
                         "value": df["value"]})


def to_obs(raw: pd.DataFrame, id_to_name: dict[str, str], freq: str) -> pd.DataFrame:
    recs = []
    for r in raw.itertuples(index=False):
        name = id_to_name.get(r.bls_id)
        if name is None:
            continue
        pr = bls_period(int(r.year), str(r.period))
        if pr is None or pr[1] != freq:
            continue
        try:
            v = float(str(r.value).replace(",", ""))
        except ValueError:
            continue                    # "-" and footnote-only cells: missing
        recs.append({"series_id": name, "obs_date": pr[0], "period_end": C.period_end(pr[0], freq), "value": v,
                     "source_series_id": r.bls_id})
    out = pd.DataFrame(recs, columns=C.OBS_COLUMNS)
    return out.drop_duplicates(subset=["series_id", "obs_date"], keep="last")


# ---------------------------------------------------------------------------------------------------------------
# ingestor
# ---------------------------------------------------------------------------------------------------------------
@dataclass
class LabstatIngestor:
    catalog_id: str
    root: Path = C.ROOT
    fetcher: C.Fetcher | None = None
    catalog_path: Path | None = None
    overrides: dict | None = None
    settings_path: Path | None = None
    now: pd.Timestamp | None = None
    report: dict = field(default_factory=dict)

    def __post_init__(self):
        self.s = C.source_settings(self.catalog_id, self.overrides, self.settings_path)
        self.raw = C.RawStore(self.root)
        self.prefix = self.s["prefix"]
        self.freq = self.s["frequency"]
        self.name = f"src.ingestion.{self.__class__.__module__.split('.')[-1]}:{self.catalog_id}"

    # specs --------------------------------------------------------------------------------------------------
    def specs(self) -> dict[str, list[dict]]:
        return dict(self.s.get("series") or {})

    # fetch helpers -----------------------------------------------------------------------------------------
    def _get(self, logical: str, filename: str, url: str, notes: dict | None = None, data: bytes | None = None,
             headers: dict | None = None, transform=None, validate=None) -> C.RawFile:
        within = float(self.s["defaults"].get("resume_within_hours", 20))
        rec = self.raw.recent(self.catalog_id, logical, within, self.now)
        if rec is not None:
            return rec
        if self.fetcher is None:
            raise C.FetchError(f"{self.catalog_id}: {logical} not stored and no fetcher given (offline)")
        resp = self.fetcher.request_full(url, data=data, headers=headers)
        fetched_at = self.now or C.utcnow()
        content = resp.body
        if validate is not None:
            validate(content)          # a refused response (for example the API daily limit) is never stored
        extra = {}
        if transform is not None:
            content, extra = transform(content)
        pub = C.publication_info(resp.headers, fetched_at)
        rf, _ = self.raw.save(source=self.catalog_id, logical=logical, filename=filename, content=content, url=url,
                              ingestor=self.name, notes={**(notes or {}), **extra, **pub}, fetched_at=fetched_at)
        return rf

    def _base(self) -> str:
        return self.s["bls"]["labstat_base"].rstrip("/") + "/" + self.prefix + "/"

    def fetch_metadata(self) -> list[C.RawFile]:
        out = [self._get("listing", "listing.html", self._base())]
        files = listing_files(self.raw.read(out[0]), self.prefix)
        need = [f"{self.prefix}.series"] + [f"{self.prefix}.{m}" for m in self.s.get("mapping_files") or []]
        for fn in need:
            if files and fn not in files:
                raise C.SchemaDriftError(f"{self.catalog_id}: {fn} not in the directory listing {self._base()}")
            out.append(self._get(fn.replace(".", "_"), fn, self._base() + fn))
        return out

    def fetch_calendar(self) -> C.RawFile:
        code = self.s["release_code"]
        url = self.s.get("release_archive_url")
        if url:                         # the release's archive list lives on another page (sources.yaml)
            return self._get(f"release_archive_{code}", "news_release_archive.htm", url)
        url = self.s["bls"]["release_archive_index"].format(code=code)
        return self._get(f"release_archive_{code}", f"{code}.htm", url)

    def fetch_values(self, bls_ids: list[str], end_date: dt.date) -> list[C.RawFile]:
        hs = C.holdout_start(self.root)
        mode = self.s["bls"].get("values_via", "api")
        if mode == "flatfile":
            listing = self.raw.latest(self.catalog_id, "listing")
            files = listing_files(self.raw.read(listing), self.prefix)
            names = []
            for rx in self.data_file_patterns():
                hit = [f for f in files if rx.search(f)]
                if len(hit) != 1:
                    raise C.ResolutionError(f"{self.catalog_id}: data file regex {rx.pattern!r} matched {hit}")
                names += hit
            sealed = not C.holdout_open()
            out = []
            for fn in names:
                classify = flatfile_line_dates(f"{self.catalog_id}:{fn}")

                def transform(content, classify=classify, fn=fn):
                    # fails closed: header first, every data line dated; while sealed the file (which runs to the
                    # present) must lose at least one holdout line
                    stored, note = C.holdout_cut_lines(content, classify, hs if sealed else OPEN_COVERAGE,
                                                       require_drop=sealed, what=f"{self.catalog_id}:{fn}")
                    if not sealed:
                        note["holdout_cut"] = None
                    return stored, note
                out.append(self._get(fn.replace(".", "_"), fn, self._base() + fn, transform=transform))
            return out
        key = os.environ.get(self.s["bls"].get("api_key_env", "BLS_API_KEY"), "").strip()
        ver = "v2" if key else "v1"
        lim = self.s["bls"]["api_limits"][ver]
        url = self.s["bls"][f"api_{ver}"]
        start = int(self.s["start_year"])
        end_year = end_date.year
        if not C.holdout_open() and end_year >= hs.year:
            end_year = hs.year - 1
        out = []
        ids = sorted(bls_ids)
        for i in range(0, len(ids), int(lim["series"])):
            chunk = ids[i:i + int(lim["series"])]
            tag = C.sha256_bytes(",".join(chunk).encode())[:10]
            for y0 in range(start, end_year + 1, int(lim["years"])):
                y1 = min(y0 + int(lim["years"]) - 1, end_year)
                body = {"seriesid": chunk, "startyear": str(y0), "endyear": str(y1)}
                payload = dict(body, registrationkey=key) if key else body
                cut_api = None if C.holdout_open() else hs
                rf = self._get(f"api_{ver}_{tag}_{y0}_{y1}", "response.json", url, notes={"query": body},
                               data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"},
                               validate=lambda b, c=cut_api: check_api_holdout(b, c))
                out.append(rf)
        return out

    def data_file_patterns(self) -> list[re.Pattern]:
        rx = self.s["flatfile_data_regex"]
        return [re.compile(r) for r in ([rx] if isinstance(rx, str) else list(rx))]

    def is_value_file(self, rf: C.RawFile) -> bool:
        """API responses, and stored LABSTAT data files whose file name matches the configured data file patterns
        (a data file stored under an earlier setting is kept in the MANIFEST but no longer read)."""
        if rf.logical.startswith("api_"):
            return True
        if not rf.logical.startswith(f"{self.prefix}_data_"):
            return False
        fn = Path(rf.path).name.split("__", 1)[-1]
        return any(rx.search(fn) for rx in self.data_file_patterns())

    # parse --------------------------------------------------------------------------------------------------
    def load_metadata(self) -> pd.DataFrame:
        sf = self.raw.latest(self.catalog_id, f"{self.prefix}_series")
        if sf is None:
            raise C.FetchError(f"{self.catalog_id}: series file not stored")
        series = read_labstat_table(self.raw.read(sf))
        C.SchemaContract(f"{self.catalog_id}:{self.prefix}.series", ("series_id",)).check(series.columns)
        self.report["series_file_schema_hash"] = C.schema_hash(series.columns)
        maps = {}
        for m in self.s.get("mapping_files") or []:
            rf = self.raw.latest(self.catalog_id, f"{self.prefix}_{m}")
            if rf is not None:
                maps[m] = read_labstat_table(self.raw.read(rf))
        return decode_series(series, maps)

    def resolve(self) -> tuple[dict[str, str], dict[str, dict]]:
        desc = self.load_metadata()
        try:
            resolved, info = resolve_series(desc, self.specs(), self.s.get("pin") or {})
        except C.ResolutionError as err:
            self.raw.write_sidecar(self.catalog_id, "resolution_candidates.json", getattr(err, "problems", {}))
            raise
        self.report["resolved_series"] = info
        return resolved, info

    def calendar(self) -> pd.Series:
        code = self.s["release_code"]
        rf = self.raw.latest(self.catalog_id, f"release_archive_{code}")
        if rf is None:
            self.report["release_calendar"] = {"status": "not stored"}
            return pd.Series(dtype="datetime64[ns]")
        cal = RC.parse_archive_index(self.raw.read(rf).decode("utf-8", errors="replace"), code, self.freq,
                                     self.s.get("release_skip_regex"))
        hs = C.holdout_start(self.root)
        ser = RC.calendar_series(cal, before=hs)          # fails closed on an unreadable date
        # the stored page also lists releases dated in the holdout (titles and link dates, audit wave4_live_ingestion
        # finding 6): nothing about them leaves this function, the counts below included
        kept = cal[pd.to_datetime(cal["release_date"]) < hs] if len(cal) else cal
        self.report["release_calendar"] = {
            "raw": rf.path, "n_periods": int(len(ser)),
            "first_period": str(ser.index.min().date()) if len(ser) else None,
            "last_period": str(ser.index.max().date()) if len(ser) else None,
            "n_period_from_text": int((kept["period_rule"] == "text").sum()) if len(kept) else 0,
            "n_period_inferred": int((kept["period_rule"] == "inferred").sum()) if len(kept) else 0}
        return ser

    def availability(self, entry: dict) -> C.Availability:
        return C.Availability(frequency=self.freq, release_dates=self.calendar(),
                              catalog_max_lag_days=entry.get("max_release_lag_days"),
                              assumed_max_lag_days=self.s.get("assumed_max_release_lag_days"),
                              assumed_basis=self.s.get("assumed_basis"),
                              release_time=self.s.get("release_time_et",
                                                      self.s["defaults"].get("release_time_et", "10:00")))

    def value_versions(self, resolved: dict[str, str]) -> list[tuple[pd.Timestamp, str, pd.DataFrame]]:
        """Group stored value files into snapshots: files fetched within resume_within_hours of each other form one
        snapshot (a resumed run), in fetch order."""
        id_to_name = {v: k for k, v in resolved.items()}
        files = [rf for rf in self.raw.versions(self.catalog_id) if self.is_value_file(rf)]
        if not files:
            raise C.FetchError(f"{self.catalog_id}: no value files stored")
        within = pd.Timedelta(hours=float(self.s["defaults"].get("resume_within_hours", 20)))
        groups: list[list[C.RawFile]] = []
        for rf in files:
            if groups and rf.fetched_at - groups[-1][0].fetched_at <= within:
                groups[-1].append(rf)
            else:
                groups.append([rf])
        versions, snaps = [], []
        for g in groups:
            # within a snapshot, the latest file per logical name wins
            last = {}
            for rf in g:
                last[rf.logical] = rf
            frames = []
            for rf in last.values():
                b = self.raw.read(rf)
                frames.append(parse_api_response(b) if rf.logical.startswith("api_")
                              else parse_flat_data(b, set(id_to_name)))
            raw = pd.concat(frames, ignore_index=True)
            flat = [rf for rf in last.values() if not rf.logical.startswith("api_")]
            if flat:
                missing = sorted(set(id_to_name) - set(raw["bls_id"]))
                if missing:
                    raise C.SchemaDriftError(f"{self.catalog_id}: resolved series {missing} not found in the stored "
                                             f"data file(s) {[rf.path for rf in flat]}")
            dup = raw[raw.duplicated(subset=["bls_id", "year", "period"], keep=False)].copy()
            dup["num"] = pd.to_numeric(dup["value"].astype(str).str.replace(",", "").str.strip(), errors="coerce")
            if len(dup) and (dup.groupby(["bls_id", "year", "period"])["num"].nunique() > 1).any():
                raise C.SchemaDriftError(f"{self.catalog_id}: a series carries different values for one period in "
                                         "two stored value files")
            obs = to_obs(raw, id_to_name, self.freq)
            obs, _ = C.drop_holdout_rows(obs, "obs_date", self.root)
            sha = C.sha256_bytes("".join(sorted(rf.sha256 for rf in last.values())).encode())
            versions.append((g[-1].fetched_at, sha, obs))
            snaps.append(self._coverage(list(last.values()), resolved))
        self._snapshots = snaps
        return versions

    def _coverage(self, files: list[C.RawFile], resolved: dict[str, str]) -> dict | None:
        """Obs-date range in which a snapshot is complete for every resolved series (first-seen floor, decision 1):
        API mode, the common year range of the queries that hold all resolved IDs; flat-file mode, before the cut."""
        observed_from = min(rf.fetched_at for rf in files)
        hs = C.holdout_start(self.root)
        api = [rf for rf in files if rf.logical.startswith("api_")]
        if api:
            ids = set(resolved.values())
            years: dict[str, set] = {}
            for rf in api:
                q = (rf.notes or {}).get("query") or {}
                try:
                    ys = set(range(int(q["startyear"]), int(q["endyear"]) + 1))
                except (KeyError, TypeError, ValueError):
                    return None
                for sid in q.get("seriesid") or []:
                    years.setdefault(sid, set()).update(ys)
            if not ids or any(i not in years for i in ids):
                return None
            common = set.intersection(*(years[i] for i in ids))
            if not common:
                return None
            y0, y1 = min(common), max(common)
            if set(range(y0, y1 + 1)) != common:
                return None
            until = min(pd.Timestamp(y1 + 1, 1, 1), hs) if not C.holdout_open() else pd.Timestamp(y1 + 1, 1, 1)
            return {"observed_from": observed_from, "published_at": None,
                    "covered_from": pd.Timestamp(y0, 1, 1), "covered_until": until}
        notes = [rf.notes or {} for rf in files]
        if not notes or not all("holdout_cut" in n and "complete_response" in n for n in notes):
            return None            # files stored before the fail-closed filter: no coverage claimed
        cuts = [pd.Timestamp(n["holdout_cut"]) if n["holdout_cut"] else OPEN_COVERAGE for n in notes]
        return {"observed_from": observed_from, "published_at": None, "covered_from": None,
                "covered_until": min(cuts)}

    def extra_versions(self, resolved, entry) -> list[tuple[pd.Timestamp, str, pd.DataFrame]]:
        """Hook for documented first prints (see bls_cps_earnings)."""
        return []

    def build_rows(self, entry: dict) -> pd.DataFrame:
        resolved, info = self.resolve()
        avail = self.availability(entry)
        extra = self.extra_versions(resolved, entry)
        values = self.value_versions(resolved)
        versions = extra + values
        snaps = [None] * len(extra) + list(getattr(self, "_snapshots", [None] * len(values)))
        mode = "snapshot+reconstructed"
        rows = C.build_vintages(versions, avail, self.catalog_id, mode, snapshots=snaps)
        self.report["availability"] = avail.report
        self.report["rows"] = int(len(rows))
        self.report["rules"] = rows["available_at_rule"].value_counts().to_dict() if len(rows) else {}
        self.report["history_start"] = {k: str(rows.loc[rows["series_id"] == k, "obs_date"].min().date())
                                        for k in resolved if (rows["series_id"] == k).any()}
        return rows

    # entry points ---------------------------------------------------------------------------------------------
    def fetch(self, end_date: dt.date | None = None) -> list[C.RawFile]:
        entry, end = C.begin(self.catalog_id, end_date, self.catalog_path, self.root)
        out = self.fetch_metadata()
        resolved, _ = self.resolve()
        out.append(self.fetch_calendar())
        out += self.fetch_values(list(resolved.values()), end)
        out += self.fetch_extra(resolved, end)
        return out

    def fetch_extra(self, resolved, end) -> list[C.RawFile]:
        return []

    def rebuild(self, store_file: Path | None = None) -> pd.DataFrame:
        entry, _ = C.begin(self.catalog_id, None, self.catalog_path, self.root)
        rows = self.build_rows(entry)
        C.write_source(rows, self.catalog_id, self.root, store_file)
        self.report["store"] = C.store_record(self.catalog_id, self.root, store_file)   # director decision 11
        # a rebuild into another store file (a reproduction) writes its report beside that file and leaves the hashed
        # report of the canonical store unchanged (audit wave4_live_ingestion finding 10)
        self.raw.write_sidecar(self.catalog_id, "ingest_report.json", self.report, store_file=store_file)
        return rows

    def ingest(self, end_date: dt.date | None = None) -> pd.DataFrame:
        self.fetch(end_date)
        return self.rebuild()
