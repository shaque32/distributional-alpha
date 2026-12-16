"""Filled-in versions of the placeholder in tests/test_leakage.py (director decision 18). The protected file keeps its
skipped placeholder; src/run.py runs this file with it before every counted run and refuses on any skip here.
"""
"""Leakage tests (spec section 7). Must pass, without skips, before any run is recorded (decision 18)."""
import json

import numpy as np
import pandas as pd
import pytest

from src.asof import LeakageError, as_of, assert_embargo, assert_no_lookahead, validate_store
from src.ingestion.registry import INGESTORS


def _store():
    # Two vintages of a monthly series: first release, then a revision published later.
    rows = []
    for m in range(1, 7):
        obs = pd.Timestamp(2020, m, 1)
        first = obs + pd.DateOffset(months=1) + pd.Timedelta(days=14)
        rows.append(dict(series_id="X", obs_date=obs, realtime_start=first, realtime_end=pd.Timestamp("2099-01-01"),
                         ingested_at=first, available_at=first, value=float(m)))
    return pd.DataFrame(rows)














# ---------------------------------------------------------------------------------------------------------------
# Per-source schema contracts fail on drift. Every ingestor in src/ingestion/registry.py is ingested once from the
# SYNTHETIC fixtures (tests/test_pipeline_synthetic.py; the H.15 package fixture of
# tests/test_pipeline_live_formats.py), then fetched again three days later, past the resume window, from a server
# whose files have drifted: a changed column header, a renamed series, or a changed file layout. No network is used.
#
# "Fails closed with nothing stored" is checked as follows:
#   - ingestion raises the contract's own error: SchemaDriftError (required columns, catalog schema_hash, series file
#     missing from the listing, resolved series missing from the data files), ResolutionError (a renamed series no
#     longer resolves) or HoldoutFilterError (the header or date layout that the fail-closed date filter must read is
#     not there);
#   - the store is untouched: every file under data/store is byte-identical to before (the source's earlier rows are
#     neither replaced nor joined by new ones, no new ingest report), except the resolution candidate list that a
#     ResolutionError writes by design (data/store/reports/<source>/resolution_candidates.json);
#   - the raw layer: when the drift is visible in the response itself before storage (pre_storage below), the MANIFEST
#     gains no row at all. Otherwise (the drift is detected only when the stored files are read together) the only rows
#     it may gain are unmodified copies of the drifted responses, which spec section 6 requires to be kept ("store raw
#     responses unmodified"), checked by sha256 against the bytes served (or the full-response sha256 for a file cut at
#     the holdout); and no file is written under data/raw outside the MANIFEST;
#   - after a drifted series file or a renamed series no observation is requested at all.
# ---------------------------------------------------------------------------------------------------------------
DRIFT_NOW = pd.Timestamp("2026-12-15 12:00")
DRIFT_LATER = DRIFT_NOW + pd.Timedelta(days=3)        # past resume_within_hours: every file is requested again
DRIFT_FAMILY = {"frb_gsw": "gsw", "frb_h15": "h15", "bls_cpi": "labstat", "bls_cps_earnings": "labstat",
                "bls_ces_payrolls": "labstat", "bls_cps_unemployment": "labstat", "bls_ce_quintiles": "labstat",
                "bls_round2": "labstat", "round2_misc": "census_hvs"}
# family -> drift -> (error the ingestor must raise, drift visible before storage)
DRIFTS = {
    "labstat": {"series_file_header_renamed": ("SchemaDriftError", False),
                "series_renamed": ("ResolutionError", False),
                "series_file_moved": ("SchemaDriftError", False),
                "data_file_header_renamed": ("HoldoutFilterError", True),
                "data_file_columns_reordered": ("HoldoutFilterError", True),
                "data_file_comma_delimited": ("HoldoutFilterError", True),
                "data_file_series_ids_renamed": ("SchemaDriftError", False)},
    "gsw": {"yield_column_renamed": ("SchemaDriftError", True),
            "date_header_renamed": ("HoldoutFilterError", True),
            "semicolon_delimited": ("HoldoutFilterError", True),
            "column_added_with_pinned_schema_hash": ("SchemaDriftError", True)},
    "h15": {"time_period_header_renamed": ("HoldoutFilterError", True),
            "series_description_row_missing": ("SchemaDriftError", True),
            "semicolon_delimited": ("HoldoutFilterError", True),
            "series_renamed": ("ResolutionError", False)},
    # Census HVS Table 1 workbook (src/ingestion/round2_misc.py): parsed in memory, so every drift is caught before
    # anything is stored
    "census_hvs": {"header_renamed": ("SchemaDriftError", True),
                   "columns_reordered": ("SchemaDriftError", True),
                   "quarter_labels_changed": ("SchemaDriftError", True),
                   "year_rows_missing": ("SchemaDriftError", True),
                   "values_as_text": ("SchemaDriftError", True),
                   "not_a_workbook": ("SchemaDriftError", True)},
}


def _drift_family(source: str) -> str | None:
    return DRIFT_FAMILY.get(INGESTORS[source].__module__.rsplit(".", 1)[-1])


DRIFT_CASES = [(s, d) for s in INGESTORS for d in (DRIFTS[_drift_family(s)] if _drift_family(s) else
                                                   ["NO_DRIFT_CASES_FOR_THIS_INGESTOR"])]
_DRIFT_BASE: dict = {}


def _h15_body() -> bytes:
    from tests.test_pipeline_live_formats import _ddp
    return _ddp(pd.bdate_range("2023-11-01", "2024-01-31"))


def _drift_world(family: str):
    from tests.test_pipeline_synthetic import World
    world = World(seed=5)
    if family == "gsw":
        world.make_curve(pd.Series(dtype=float))
    return world


def _serve(body: bytes):
    requests = []

    def transport(req, timeout):
        requests.append(req.full_url)
        return 200, {}, body
    transport.requests = requests
    return transport


def _hvs_workbook(drift: str | None = None) -> bytes:
    """SYNTHETIC Census HVS Table 1 workbook (layout of the live file: two title rows, a blank row, the header row,
    then a year row followed by its quarter rows; years from 1956 past the holdout start). Values are seeded draws."""
    import io
    rng = np.random.default_rng(11)
    head = ["Year and Quarter", "United States", "Inside MSAs"]
    rows = [["Table with row headings in column A and column headings in row 4.", None, None],
            ["Table 1. Quarterly Rental Vacancy Rates: 1956 to Present (SYNTHETIC)", None, None], [None, None, None]]
    if drift == "header_renamed":
        head[1] = "U.S. total"
    rows.append(head)
    for y in range(1956, 2026):
        if drift != "year_rows_missing":
            rows.append([f"{y}3" if y == 1956 else str(y), None, None])
        for q, suf in enumerate(("st", "nd", "rd", "th"), 1):
            v = round(float(5 + rng.normal(0, 1)), 1)
            label = f"Q{q}" if drift == "quarter_labels_changed" else f"{q}{suf}......"
            rows.append([label, "(X)" if drift == "values_as_text" else v, round(v - 1, 1)])
    df = pd.DataFrame(rows)
    if drift == "columns_reordered":
        df = df[[0, 2, 1]]
    if drift == "not_a_workbook":
        return df.to_csv(index=False, header=False).encode()
    buf = io.BytesIO()
    df.to_excel(buf, header=False, index=False)
    return buf.getvalue()


def _ingest_kw(family: str) -> dict:
    from tests.test_pipeline_live_formats import PKG
    return {"overrides": {"package_url": PKG}} if family == "h15" else {}


def _drift_base(tmp_path_factory, source: str, family: str):
    """A root with the source ingested cleanly from the fixtures (built once per source, then copied per case)."""
    from src.ingestion.registry import get
    from tests.test_pipeline_synthetic import FakeTransport, fetcher, make_root
    if source not in _DRIFT_BASE:
        root = make_root(tmp_path_factory.mktemp(f"drift_base_{source}"))
        tr = (_serve(_h15_body()) if family == "h15" else _serve(_hvs_workbook()) if family == "census_hvs"
              else FakeTransport(_drift_world(family)))
        get(source, root=root, fetcher=fetcher(tr), now=DRIFT_NOW, **_ingest_kw(family)).ingest()
        _DRIFT_BASE[source] = root
    return _DRIFT_BASE[source]


def _rename_text_columns(content: bytes) -> bytes:
    """Prefix every value of the descriptive columns (*_title, *_name, *_text) of a LABSTAT table: the publisher has
    renamed its series and items."""
    lines = content.decode().split("\n")
    head = [c.strip() for c in lines[0].split("\t")]
    cols = [i for i, c in enumerate(head) if c.endswith(("_title", "_name", "_text"))]
    out = [lines[0]]
    for ln in lines[1:]:
        parts = ln.split("\t")
        if ln.strip():
            for i in cols:
                parts[i] = "Renamed " + parts[i]
        out.append("\t".join(parts))
    return "\n".join(out).encode()


def _swap_year_period(content: bytes) -> bytes:
    out = []
    for ln in content.decode().split("\r\n"):
        parts = ln.split("\t")
        if len(parts) > 2:
            parts[1], parts[2] = parts[2], parts[1]
        out.append("\t".join(parts))
    return "\r\n".join(out).encode()


def _rename_ids(content: bytes, ids: list[str]) -> bytes:
    """The data file now carries other series IDs (first letter changed, same width) than the series file."""
    for i in ids:
        content = content.replace(i.encode(), b"X" + i[1:].encode())
    return content


def _add_column(content: bytes, name: str) -> bytes:
    lines = content.decode().split("\n")
    head = next(i for i, ln in enumerate(lines) if ln.startswith("Date,"))
    lines[head] += f",{name}"
    for i in range(head + 1, len(lines)):
        if lines[i].strip():
            lines[i] += ",0.000000"
    return "\n".join(lines).encode()


def _drifted_server(source: str, family: str, drift: str, base, tmp_path):
    """(transport, {logical raw name: drifted bytes served}, extra ingestor kwargs) for one drift case."""
    import yaml

    from src.ingestion import common as C
    from src.ingestion.registry import get
    from tests.test_pipeline_synthetic import DATA_FILES, FakeTransport
    kw = _ingest_kw(family)
    if family == "labstat":
        world = _drift_world(family)
        tr = FakeTransport(world)
        p = get(source, root=base).prefix
        meta = [k for k in tr.files if k.startswith(f"{p}/{p}.")]
        data = [k for k in [*DATA_FILES, "cx/cx.data.1.AllData"] if k.startswith(f"{p}/")]
        assert f"{p}/{p}.series" in meta and data
        changed = {}
        if drift == "series_file_header_renamed":
            changed[f"{p}/{p}.series"] = tr.files[f"{p}/{p}.series"].replace(b"series_id", b"series_code", 1)
        elif drift == "series_renamed":
            changed = {k: _rename_text_columns(tr.files[k]) for k in meta}
            changed = {k: v for k, v in changed.items() if v != tr.files[k]}
            assert f"{p}/{p}.series" in changed
        elif drift == "series_file_moved":
            changed[f"{p}/"] = tr.files[f"{p}/"].replace(f"{p}.series\"".encode(), f"{p}.series.v2\"".encode()) \
                .replace(f">{p}.series<".encode(), f">{p}.series.v2<".encode())
        else:
            ids = sorted(set(world.ids.values()))
            mutate = {"data_file_header_renamed": lambda b: b.replace(b"value", b"obs_value", 1),
                      "data_file_columns_reordered": _swap_year_period,
                      "data_file_comma_delimited": lambda b: b.replace(b"\t", b","),
                      "data_file_series_ids_renamed": lambda b: _rename_ids(b, ids)}[drift]
            changed = {k: mutate(world.data_file(k)) for k in data}
        for k, v in changed.items():
            assert v != (tr.files.get(k) or world.data_file(k)), f"{drift}: fixture {k} unchanged"
            tr.files[k] = v
        logical = {("listing" if k.endswith("/") else k.split("/")[1].replace(".", "_")): v for k, v in changed.items()}
        return tr, logical, kw
    if family == "census_hvs":
        drifted = _hvs_workbook(drift)
        assert drifted != _hvs_workbook()
        return _serve(drifted), {"table1_preholdout": drifted}, kw
    if family == "gsw":
        body = _drift_world(family).gsw_csv()
        if drift == "yield_column_renamed":
            drifted = body.replace(b",SVENY05,", b",SVENY5,", 1)
        elif drift == "date_header_renamed":
            drifted = body.replace(b"\nDate,", b"\nDATE,", 1)
        elif drift == "semicolon_delimited":
            drifted = body.replace(b",", b";")
        else:
            # the catalog pins schema_hash to the clean file's columns (as recorded by the clean ingest); a column the
            # required-column list does not name then changes the hash
            from src.ingestion import frb_gsw
            pinned = json.loads((base / "data" / "store" / "reports" / source / "ingest_report.json").read_text())[
                "schema_hash"]
            cat = yaml.safe_load((C.ROOT / "data" / "catalog.yaml").read_text())
            (entry,) = [e for e in cat["entries"] if e["series_id"] == source]
            entry["schema_hash"] = pinned
            kw["catalog_path"] = tmp_path / "catalog_with_pinned_schema_hash.yaml"
            kw["catalog_path"].write_text(yaml.safe_dump(cat, sort_keys=False))
            ing = get(source, root=base)
            frb_gsw.parse_csv(ing.raw.read(ing.raw.latest(source, "feds200628")), ing.columns(), pinned)  # control
            drifted = _add_column(body, "SVENY11")
        assert drifted != body
        return _serve(drifted), {"feds200628": drifted}, kw
    body = _h15_body()
    drifted = {"time_period_header_renamed": lambda: body.replace(b'"Time Period"', b'"Date"', 1),
               "series_description_row_missing": lambda: body.split(b"\r\n", 1)[1],
               "semicolon_delimited": lambda: body.replace(b",", b";"),
               "series_renamed": lambda: body.replace(b"constant maturity", b"fixed maturity")}[drift]()
    assert drifted != body
    return _serve(drifted), {"ddp_package": drifted}, kw


def _tree_digest(d) -> dict:
    from src.ingestion import common as C
    return {p.relative_to(d).as_posix(): C.sha256_bytes(p.read_bytes()) for p in sorted(d.rglob("*")) if p.is_file()}


def _manifest_rows(root) -> list[dict]:
    import csv
    p = root / "data" / "MANIFEST.csv"
    if not p.exists():
        return []
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


@pytest.mark.parametrize("source,drift", DRIFT_CASES)
def test_schema_contract_drift(tmp_path, tmp_path_factory, source, drift):
    import shutil

    from src.ingestion import common as C
    from src.ingestion.registry import get
    from tests.test_pipeline_synthetic import fetcher

    family = _drift_family(source)
    assert family is not None and drift in DRIFTS[family], \
        f"no schema drift cases for ingestor {source} ({INGESTORS[source].__module__}): add them before using it"
    error_name, pre_storage = DRIFTS[family][drift]
    error = getattr(C, error_name)
    base = _drift_base(tmp_path_factory, source, family)
    root = tmp_path / "root"
    shutil.copytree(base, root)
    store_before = _tree_digest(root / "data" / "store")
    manifest_before = _manifest_rows(root)
    assert "store.parquet" in store_before and (C.read_store(root)["source"] == source).any(), "clean ingest failed"

    transport, served, kw = _drifted_server(source, family, drift, base, tmp_path)
    with pytest.raises(error) as raised:
        get(source, root=root, fetcher=fetcher(transport), now=DRIFT_LATER, **kw).ingest()
    assert type(raised.value) is error

    # the store is untouched (a resolution failure writes only its candidate list)
    store_after = _tree_digest(root / "data" / "store")
    changed = {k for k in store_before.keys() | store_after.keys() if store_before.get(k) != store_after.get(k)}
    expected = {f"reports/{source}/resolution_candidates.json"} if error is C.ResolutionError else set()
    assert changed == expected, f"store changed on drift: {sorted(changed)}"

    # the raw layer: append-only MANIFEST; nothing new when the drift is visible before storage, otherwise only
    # unmodified copies of drifted responses; no file outside the MANIFEST
    manifest_after = _manifest_rows(root)
    assert manifest_after[:len(manifest_before)] == manifest_before
    new = manifest_after[len(manifest_before):]
    if pre_storage:
        assert not new, f"drifted response stored: {[r['path'] for r in new]}"
    for r in new:
        logical = r["path"].split("/")[3]
        assert r["series_id"] == source and logical in served, f"stored on drift: {r['path']}"
        sha = C.sha256_bytes(served[logical])
        assert sha in (r["sha256"], json.loads(r["notes"]).get("full_response_sha256")), r["path"]
    on_disk = {p.relative_to(root).as_posix() for p in (root / "data" / "raw").rglob("*") if p.is_file()}
    assert on_disk == {r["path"] for r in manifest_after}

    # a drifted series file or renamed series stops ingestion before any observation is requested
    if drift in ("series_file_header_renamed", "series_renamed", "series_file_moved"):
        assert not [u for u in transport.requests if ".data." in u or "/news.release/" in u]


def test_run_contract_runs_the_filled_in_tests_strictly():
    """Decision 18: src.run runs these files before every counted run and treats a skip as failure."""
    import src.run as R
    assert set(R.STRICT_PRE_RUN_TESTS) == {"tests/test_known_answer_published.py", "tests/test_schema_contracts.py"}
    assert set(R.PRE_RUN_TESTS) == {"tests/test_leakage.py", "tests/test_known_answer.py"}


@pytest.mark.parametrize("rc,out,ok", [
    (0, "....\n============ 59 passed in 28.81s ============\n", True),
    (0, "59 passed, 1 warning in 3.00s", True),
    (0, "58 passed, 1 skipped in 3.00s", False),
    (0, "SKIPPED [1] x.py:1: r\n58 passed in 3.00s", False),
    (0, "57 passed, 1 xfailed in 3.00s", False),
    (0, "57 passed, 2 deselected in 3.00s", False),
    (1, "1 failed, 58 passed in 3.00s", False),
    (0, "no tests ran in 0.01s", False),
    (0, "", False),
])
def test_strict_pre_run_predicate(rc, out, ok):
    import src.run as R
    assert R.strict_tests_ok(rc, out) is ok
