"""Ingestion tests on SYNTHETIC fixtures (tests/test_pipeline_synthetic.py); no network is used."""
import csv
import datetime as dt
import json
import os
import stat

import numpy as np
import pandas as pd
import pytest
import yaml

from src.asof import as_of, validate_store
from src.ingestion import bls_cps_earnings as E
from src.ingestion import common as C
from src.ingestion import guard
from src.ingestion import release_calendar as RC
from src.ingestion.bls_labstat import resolve_series
from src.ingestion.registry import get
from tests.test_pipeline_synthetic import (BLS_SOURCES, CPI_ITEMS, DATA_FILES, HOLDOUT, REPO, SYNTHETIC_LABEL,
                                           FakeTransport, World, api_mode, fetcher, make_root,
                                           synthetic_world)  # noqa: F401

NOW = pd.Timestamp("2026-12-15 12:00")


def _manifest(root):
    with open(root / "data" / "MANIFEST.csv", newline="") as f:
        return list(csv.DictReader(f))


def test_ingest_from_fixture_writes_raw_manifest_and_store(synthetic_world):
    root, world, tr = synthetic_world
    rows = _manifest(root)
    assert rows and list(rows[0]) == C.MANIFEST_COLUMNS
    for r in rows:
        p = root / r["path"]
        assert p.exists()
        assert C.sha256_bytes(p.read_bytes()) == r["sha256"]
        assert int(r["bytes"]) == p.stat().st_size
        assert not (p.stat().st_mode & stat.S_IWUSR), "raw files are read-only"
        assert r["ingestor"].startswith("src.ingestion.")
    store = C.read_store(root)
    validate_store(store)
    assert set(store["source"]) == set(BLS_SOURCES) | {"FRB_GSW_NOMINAL_CURVE"}
    bls = store[store["source"] != "FRB_GSW_NOMINAL_CURVE"]
    # resolved IDs are recorded, and decoys were not resolved
    assert bls["source_series_id"].str.startswith("SYNTH").all()
    decoys = {"SYNTHCU9001", "SYNTHCU9002", "SYNTHCU9003", "SYNTHLE9001", "SYNTHLE9002", "SYNTHLE9003",
              "SYNTHLE9004", "SYNTHLE9005", "SYNTHCE9001", "SYNTHCE9002", "SYNTHCE9003", "SYNTHCE9004",
              "SYNTHLN9001", "SYNTHLN9002", "SYNTHLN9003"}
    assert not bls["source_series_id"].isin(decoys).any()
    assert not bls["source_series_id"].str.startswith("SYNTHCX9").any()
    assert not bls["source_series_id"].str.startswith("SYNTHCX8").any()
    assert set(bls.loc[bls["series_id"] == "CPI_U_NSA_ALL", "source_series_id"]) == {world.ids["CPI_U_NSA_ALL"]}
    # every row says how its availability was set
    assert store["available_at_rule"].notna().all()
    assert {"release_calendar", "lag:max_observed_release_lag"} <= set(bls["available_at_rule"])
    assert set(store.loc[store["source"] == "FRB_GSW_NOMINAL_CURVE", "available_at_rule"]) == {
        "lag:assumed_max_release_lag_days"}


def test_holdout_rows_never_reach_raw_files_or_store(synthetic_world):
    root, world, tr = synthetic_world
    store = C.read_store(root)
    assert (store["obs_date"] < HOLDOUT).all()
    # BLS values come from the LABSTAT flat files: each stored data file lost its holdout lines before storage and
    # every line kept is dated before the holdout (API queries, used only in API mode, must end before it too)
    assert all(int(b["endyear"]) < HOLDOUT.year for b in tr.bodies)
    flat = [r for r in _manifest(root) if r["series_id"] in BLS_SOURCES and "_data_" in r["path"].split("/")[3]]
    assert {r["series_id"] for r in flat} == set(BLS_SOURCES)
    for r in flat:
        note = json.loads(r["notes"])
        assert note["holdout_lines_dropped"] > 0 and pd.Timestamp(note["last_kept_date"]) < HOLDOUT
        assert note["holdout_cut"] == str(HOLDOUT.date()) and note["complete_response"] is False
        body = (root / r["path"]).read_text().splitlines()
        assert body[0].startswith("series_id")
        assert all(C.period_end_of_code(*ln.split("\t")[1:3]) < HOLDOUT for ln in body[1:] if ln.strip())
    gsw = [r for r in _manifest(root) if r["series_id"] == "FRB_GSW_NOMINAL_CURVE"]
    assert len(gsw) == 1
    note = json.loads(gsw[0]["notes"])
    assert note["holdout_lines_dropped"] > 0 and note["stored_is_byte_prefix"]
    assert note["full_response_sha256"] != gsw[0]["sha256"]
    text = (root / gsw[0]["path"]).read_text()
    assert SYNTHETIC_LABEL in text
    dates = pd.to_datetime([ln.split(",")[0] for ln in text.splitlines() if ln[:2] in ("19", "20")])
    assert dates.max() < HOLDOUT


def test_guard_refuses_holdout_end_date():
    with pytest.raises(guard.IngestionRefused):
        C.begin("BLS_CPI", dt.date(2024, 1, 1))
    entry, end = C.begin("BLS_CPI", None)
    assert end < HOLDOUT.date()


def test_uncleared_catalog_entries_are_refused(tmp_path):
    cat = yaml.safe_load((REPO / "data" / "catalog.yaml").read_text())["entries"]
    uncleared = [e["series_id"] for e in cat if not str(e.get("status", "")).startswith("cleared")]
    assert uncleared
    for sid in uncleared:
        with pytest.raises(guard.IngestionRefused):
            C.begin(sid, dt.date(2020, 1, 1))
    base = {"license": "synthetic licence text", "tos_url": "https://example.invalid/terms",
            "redistribution_allowed": "yes (synthetic)", "cost": None}
    entries = [dict(base, series_id="SYN_CANDIDATE", status="candidate"),
               dict(base, series_id="SYN_BLOCKED", status="BLOCKED-PENDING-HUMAN"),
               dict(base, series_id="SYN_PAID", status="cleared-gate1", cost="1000 USD"),
               dict(base, series_id="SYN_NOLICENCE", status="cleared-gate1", license=""),
               dict(base, series_id="SYN_OK", status="cleared-gate1")]
    p = tmp_path / "catalog.yaml"
    p.write_text(yaml.safe_dump({"entries": entries}))
    for sid in ("SYN_CANDIDATE", "SYN_BLOCKED", "SYN_PAID", "SYN_NOLICENCE", "SYN_MISSING"):
        with pytest.raises(guard.IngestionRefused):
            C.begin(sid, dt.date(2020, 1, 1), catalog_path=p)
    C.begin("SYN_OK", dt.date(2020, 1, 1), catalog_path=p)
    # an ingestor pointed at an uncleared entry refuses before any request
    root = make_root(tmp_path / "r")
    tr = FakeTransport(World())
    ing = get("BLS_CPI", root=root, fetcher=fetcher(tr), catalog_path=p)
    with pytest.raises(guard.IngestionRefused):
        ing.fetch()
    assert tr.requests == []


def test_idempotent_and_resumable(tmp_path):
    root = make_root(tmp_path)
    world = World(seed=3)
    tr = FakeTransport(world)
    rows1 = get("BLS_CPI", root=root, fetcher=fetcher(tr), now=NOW).ingest()
    n_req, n_man = len(tr.requests), len(_manifest(root))
    # rerun within the resume window: nothing fetched, store unchanged
    rows2 = get("BLS_CPI", root=root, fetcher=fetcher(tr), now=NOW + pd.Timedelta(hours=2)).ingest()
    assert len(tr.requests) == n_req and len(_manifest(root)) == n_man
    pd.testing.assert_frame_equal(rows1.reset_index(drop=True), rows2.reset_index(drop=True))
    # rerun later: refetched, identical bytes stored nowhere new, store unchanged
    rows3 = get("BLS_CPI", root=root, fetcher=fetcher(tr), now=NOW + pd.Timedelta(days=3)).ingest()
    assert len(tr.requests) > n_req and len(_manifest(root)) == n_man
    pd.testing.assert_frame_equal(rows1.reset_index(drop=True), rows3.reset_index(drop=True))

    # resumable: an outage on one API chunk stops the run; the rerun fetches only what is missing (API mode)
    root2 = make_root(tmp_path / "resume")
    bad = FakeTransport(world, fail={"publicAPI": 3})
    bad.fail = {}
    calls = {"api": 0}
    inner = bad.__call__

    def flaky(req, timeout):
        if "publicAPI" in req.full_url:
            calls["api"] += 1
            if calls["api"] == 3:
                return 503, {}, b"synthetic outage"
        return inner(req, timeout)
    f = fetcher(flaky)
    f.max_retries = 0
    with pytest.raises(C.FetchError):
        get("BLS_CPI", root=root2, fetcher=f, now=NOW, overrides=api_mode()).ingest()
    stored = {r["path"].split("/")[3] for r in _manifest(root2)}
    assert "cu_series" in stored and sum(s.startswith("api_") for s in stored) == 2
    before = len(bad.requests)
    get("BLS_CPI", root=root2, fetcher=fetcher(bad), now=NOW + pd.Timedelta(hours=1), overrides=api_mode()).ingest()
    again = bad.requests[before:]
    assert not any(u.endswith("/cu/") or u.endswith("cu.series") for u in again)
    assert sum("publicAPI" in u for u in again) == 3       # the failed chunk and the two never reached


def test_resume_after_a_failed_fetch_of_one_of_several_flat_files(tmp_path):
    """Audit wave4_live_ingestion finding 9: in flat-file mode a source with several data files (CPI) stops when one
    file cannot be fetched, before anything is built; the rerun within the resume window fetches only the files not
    yet stored (the failed one and those never reached) and builds the store from all of them."""
    root = make_root(tmp_path)
    world = World(seed=12)
    names = sorted(k.split("/")[1] for k in DATA_FILES if k.startswith("cu/"))
    failing = "cu.data.14.USTransportation"
    assert failing in names
    bad = FakeTransport(world, fail={failing: 10 ** 6})
    with pytest.raises(C.FetchError):
        get("BLS_CPI", root=root, fetcher=fetcher(bad), now=NOW).ingest()
    stored = {r["path"].split("/")[3] for r in _manifest(root)}
    tried = [u.rsplit("/", 1)[1] for u in bad.requests if "/cu/cu.data." in u]
    done = sorted(set(tried) - {failing})
    assert done and {n.replace(".", "_") for n in done} <= stored and failing.replace(".", "_") not in stored
    assert not (root / "data" / "store" / "store.parquet").exists()
    ok = FakeTransport(world)
    rows = get("BLS_CPI", root=root, fetcher=fetcher(ok), now=NOW + pd.Timedelta(hours=1)).ingest()
    again = [u.rsplit("/", 1)[1] for u in ok.requests if "/cu/cu.data." in u]
    assert sorted(again) == sorted(set(names) - set(done)) and failing in again
    assert not any(u.endswith("/cu/") or u.endswith("cu.series") or "news-release" in u for u in ok.requests)
    assert set(rows["series_id"]) == set(CPI_ITEMS) and (rows["obs_date"] < HOLDOUT).all()


def test_snapshot_revision_becomes_new_vintage_and_leaves_earlier_features(tmp_path):
    root = make_root(tmp_path)
    world = World(seed=4)
    tr = FakeTransport(world)
    get("BLS_CPS_UNEMPLOYMENT", root=root, fetcher=fetcher(tr), now=NOW).ingest()
    s = world.series["CPS_UNEMPLOYMENT_RATE_SA"]
    d = pd.Timestamp("2010-05-01")
    old = float(s[d])
    s[d] = old + 1.0
    later = NOW + pd.Timedelta(days=5)
    store = get("BLS_CPS_UNEMPLOYMENT", root=root, fetcher=fetcher(tr), now=later).ingest()
    rev = store[(store["obs_date"] == d)]
    assert len(rev) == 2 and set(rev["available_at_rule"]) == {"release_calendar", "observed_revision"}
    assert rev.loc[rev["available_at_rule"] == "observed_revision", "available_at"].iloc[0] == later
    validate_store(store)
    assert as_of(store, "CPS_UNEMPLOYMENT_RATE_SA", pd.Timestamp("2015-01-01"))[d] == old
    assert as_of(store, "CPS_UNEMPLOYMENT_RATE_SA", later)[d] == old + 1.0


def test_schema_contracts_fail_on_drift(tmp_path):
    root = make_root(tmp_path)
    world = World(seed=5)
    world.make_curve(pd.Series(dtype=float))
    tr = FakeTransport(world)
    tr.gsw_drop = "SVENY02"
    with pytest.raises(C.SchemaDriftError):
        get("FRB_GSW_NOMINAL_CURVE", root=root, fetcher=fetcher(tr), now=NOW).ingest()
    assert not (root / "data" / "raw" / "FRB_GSW_NOMINAL_CURVE").exists(), "nothing stored on drift"
    c = C.SchemaContract("x", ("a", "b"))
    h = c.check(["a", "b", "c"])
    assert c.check(["c", "b", "a"], catalog_hash=h) == h
    with pytest.raises(C.SchemaDriftError):
        c.check(["a", "b", "d"], catalog_hash=h)
    with pytest.raises(C.SchemaDriftError):
        c.check(["a"])


def test_series_resolution_is_unambiguous_or_refused(tmp_path):
    desc = pd.DataFrame({"series_id": ["S1", "S2", "S3"],
                         "series_title": ["(Unadj) Unemployment Rate", "(Seas) Unemployment Rate",
                                          "(Seas) Unemployment Rate"]})
    spec = {"UR": [{"fields": {"series_title": r"(?i)^\(seas\)\s*unemployment rate$"}}]}
    with pytest.raises(C.ResolutionError) as e:
        resolve_series(desc, spec)
    assert len(e.value.problems["UR"]["candidates"]) == 2
    assert resolve_series(desc, spec, pins={"UR": "S2"})[0] == {"UR": "S2"}
    with pytest.raises(C.ResolutionError):
        resolve_series(desc, spec, pins={"UR": "NOPE"})
    with pytest.raises(C.ResolutionError):
        resolve_series(desc, {"X": [{"fields": {"series_title": "nothing matches"}}]})
    # through an ingestor: a duplicated title stops ingestion and writes the candidate list
    root = make_root(tmp_path)
    world = World(seed=6)
    tr = FakeTransport(world)
    tr.files["ln/ln.series"] += b"SYNTHLN9999\t40\tM\t(Seas) Unemployment Rate\t00\tS\n"
    with pytest.raises(C.ResolutionError):
        get("BLS_CPS_UNEMPLOYMENT", root=root, fetcher=fetcher(tr), now=NOW).ingest()
    cand = root / "data" / "store" / "reports" / "BLS_CPS_UNEMPLOYMENT" / "resolution_candidates.json"
    assert "SYNTHLN9999" in cand.read_text()
    assert not any("publicAPI" in u or ".data." in u for u in tr.requests), \
        "no values fetched for an unresolved series"


def test_release_calendar_parsing():
    html = f"""<!-- {SYNTHETIC_LABEL} --><ul>
    <li>Consumer Price Index for March 2001 <a href="/news.release/archives/cpi_04172001.htm">HTML</a>
        <a href="/news.release/archives/cpi_04172001.pdf">PDF</a></li>
    <li>Consumer Price Index for March 2001 (reissued) <a href="/news.release/archives/cpi_04202001.htm">HTML</a></li>
    <li>Untitled <a href="https://www.bls.gov/news.release/archives/cpi_05152001.htm">HTML</a></li>
    <li>Consumer Price Index for June 2001 <a href="/news.release/archives/cpi_06012001.htm">HTML</a></li>
    </ul>"""
    cal = RC.parse_archive_index(html, "cpi", "M")
    got = dict(zip(cal["period"], cal["release_date"]))
    assert got[pd.Timestamp("2001-03-01")] == pd.Timestamp("2001-04-17")       # earliest of the two releases
    assert got[pd.Timestamp("2001-04-01")] == pd.Timestamp("2001-05-15")       # inferred from the date
    assert pd.Timestamp("2001-06-01") not in got                               # released before period end
    assert set(cal.loc[cal["period"] == pd.Timestamp("2001-04-01"), "period_rule"]) == {"inferred"}
    q = RC.parse_archive_index('<li>Usual Weekly Earnings Fourth Quarter 2019 '
                               '<a href="/news.release/archives/wkyeng_01172020.htm">x</a></li>', "wkyeng", "Q")
    assert q["period"].iloc[0] == pd.Timestamp("2019-10-01")
    a = RC.parse_archive_index('<li>Consumer Expenditures--2019 <a href="/news.release/archives/cesan_09092020.htm">'
                               'x</a></li><li>Consumer Expenditures for July 2019 through June 2020 '
                               '<a href="/news.release/archives/cesan_04012021.htm">x</a></li>', "cesan", "A",
                               skip_regex="(?i)through")
    assert list(a["period"]) == [pd.Timestamp("2019-01-01")]


def test_availability_rules():
    obs = pd.DataFrame({"obs_date": pd.to_datetime(["2000-01-01", "2000-02-01"]),
                        "period_end": pd.to_datetime(["2000-01-31", "2000-02-29"])})
    rel = pd.Series(pd.to_datetime(["2000-02-17"]), index=pd.to_datetime(["2000-01-01"]))
    a, r = C.Availability("M", rel, release_time="10:00").resolve(obs)
    assert a.iloc[0] == pd.Timestamp("2000-02-17 10:00") and r.iloc[0] == "release_calendar"
    assert a.iloc[1] == pd.Timestamp("2000-02-29") + pd.Timedelta(days=17) + pd.DateOffset(months=1) + pd.Timedelta(
        hours=10)
    assert r.iloc[1] == "lag:max_observed_release_lag"
    a, r = C.Availability("M", rel, catalog_max_lag_days=40).resolve(obs)
    assert r.iloc[1] == "lag:catalog_max_release_lag_days"
    with pytest.raises(C.AvailabilityError):
        C.Availability("M", None).resolve(obs)


def test_fetcher_backoff_and_no_retry_on_forbidden():
    calls, sleeps = [], []

    def t503(req, timeout):
        calls.append(req)
        return (503, {"Retry-After": "7"}, b"") if len(calls) < 3 else (200, {}, b"ok")
    f = C.Fetcher(transport=t503, settings={"defaults": {"min_interval_seconds": {"default": 0.0},
                                                         "max_retries": 5, "backoff_base_seconds": 2.0}},
                  sleep=sleeps.append)
    assert f.request("https://example.invalid/x") == b"ok"
    assert len(calls) == 3 and sum(s >= 7 for s in sleeps) == 2
    assert calls[0].headers["User-agent"].startswith("distributional-alpha-research-ingestor/")
    calls.clear()

    def t403(req, timeout):
        calls.append(req)
        return 403, {}, b""
    f = C.Fetcher(transport=t403, settings={"defaults": {"min_interval_seconds": {"default": 0.0}}},
                  sleep=lambda s: None)
    with pytest.raises(C.FetchError):
        f.request("https://example.invalid/x")
    assert len(calls) == 1
    # polite spacing per host
    clock = {"t": 0.0}
    slept = []
    f = C.Fetcher(transport=lambda r, t: (200, {}, b""), settings={"defaults": {"min_interval_seconds": {
        "example.invalid": 2.0, "default": 0.0}}}, sleep=lambda s: slept.append(s), clock=lambda: clock["t"])
    f.request("https://a.example.invalid/1")
    f.request("https://a.example.invalid/2")
    assert slept and abs(slept[0] - 2.0) < 1e-9


def test_first_print_check_archives_revised_values(tmp_path):
    root = make_root(tmp_path)
    world = World(seed=8)
    per = [pd.Timestamp("2005-04-01"), pd.Timestamp("2010-07-01")]
    for p in per:
        world.first_print_overrides[("LE_D1_USUAL_WEEKLY_EARNINGS", p)] = world.series[
            "LE_D1_USUAL_WEEKLY_EARNINGS"][p] - 5
    tr = FakeTransport(world)
    ing = get("BLS_CPS_WEEKLY_EARNINGS_DECILES", root=root, fetcher=fetcher(tr), now=NOW)
    store = ing.ingest()
    fpc = ing.report["first_print_check"]
    assert fpc["status"] == "revisions_found_first_prints_archived"
    assert len(fpc["mismatched"]) == 2 and fpc["hand_review"]["required"] is True      # decision 12: listed
    assert all(x["archived_page"].startswith("data/raw/") for x in fpc["mismatched"])
    assert fpc["mismatch_share"] < E.MAX_MISMATCH_SHARE and E.first_print_gate(fpc)[0]
    validate_store(store)
    for p in per:
        rows = store[(store["series_id"] == "LE_D1_USUAL_WEEKLY_EARNINGS") & (store["obs_date"] == p)]
        assert set(rows["available_at_rule"]) == {"archived_first_print", "observed_revision"}
        first = rows.loc[rows["available_at_rule"] == "archived_first_print"].iloc[0]
        mid = first["available_at"] + pd.Timedelta(days=30)
        assert as_of(store, "LE_D1_USUAL_WEEKLY_EARNINGS", mid)[p] == world.series["LE_D1_USUAL_WEEKLY_EARNINGS"][p] - 5
        assert as_of(store, "LE_D1_USUAL_WEEKLY_EARNINGS", NOW)[p] == world.series["LE_D1_USUAL_WEEKLY_EARNINGS"][p]


def test_first_print_check_is_parse_suspect_at_ten_percent_mismatches(tmp_path):
    """Director decision 12 (audit R6): at 10 percent or more mismatches the parser is suspect, nothing from it is
    stored and the gate fails closed (the earlier rule passed with up to half mismatching)."""
    root = make_root(tmp_path)
    world = World(seed=8)
    periods = [p for p, _ in world.releases("wkyeng") if p < HOLDOUT - pd.DateOffset(months=3)]
    undocumented = [p for p in periods if p >= pd.Timestamp("2003-01-01")]   # outside decision 16's documented window
    for p in undocumented[: len(periods) // 4]:                       # one series in a quarter of the quarters
        world.first_print_overrides[("LE_D1_USUAL_WEEKLY_EARNINGS", p)] = world.series[
            "LE_D1_USUAL_WEEKLY_EARNINGS"][p] - 5
    ing = get("BLS_CPS_WEEKLY_EARNINGS_DECILES", root=root, fetcher=fetcher(FakeTransport(world)), now=NOW)
    store = ing.ingest()
    fpc = ing.report["first_print_check"]
    assert fpc["status"] == "parse_suspect" and fpc["matched"] >= 0.5 * fpc["compared"]
    assert fpc["mismatch_share"] >= E.MAX_MISMATCH_SHARE
    assert "archived_first_print" not in set(store["available_at_rule"])
    ok, why = E.first_print_gate(fpc)
    assert ok is False and "parse_suspect" in why


def test_ingest_report_records_the_store_rows_it_wrote(synthetic_world, tmp_path):
    """Director decision 11 (audit R5): each BLS ingest report records the sha256 of its source's rows in the store; the
    hash ignores row order, other sources and the parquet round trip, and sees any change to the source's rows. The
    canonical report records the canonical store: a rebuild into another store file writes its report beside that
    file (audit wave4_live_ingestion finding 10; see test_rebuild_into_another_store_leaves_the_canonical_report)."""
    root, world, tr = synthetic_world
    store = C.read_store(root)
    for s in BLS_SOURCES:
        rep = json.loads((root / "data" / "store" / "reports" / s / "ingest_report.json").read_text())
        assert rep["store"]["path"] == "data/store/store.parquet" and rep["store"]["source"] == s
        assert rep["store"]["source_rows_sha256"] == C.source_rows_sha256(store, s), s
        assert rep["store"]["source_rows"] == int((store["source"] == s).sum())
    h = C.source_rows_sha256(store, "BLS_CPI")
    assert C.source_rows_sha256(store.sample(frac=1.0, random_state=0), "BLS_CPI") == h
    assert C.source_rows_sha256(store[store["source"] == "BLS_CPI"], "BLS_CPI") == h
    store.to_parquet(tmp_path / "s.parquet", index=False)
    assert C.source_rows_sha256(pd.read_parquet(tmp_path / "s.parquet"), "BLS_CPI") == h
    changed = store.copy()
    i = changed.index[changed["source"] == "BLS_CPI"][0]
    changed.loc[i, "available_at"] = changed.loc[i, "available_at"] + pd.Timedelta(microseconds=1)
    assert C.source_rows_sha256(changed, "BLS_CPI") != h


def test_rebuild_into_another_store_leaves_the_canonical_report(synthetic_world, tmp_path):
    """Audit wave4_live_ingestion finding 10: a rebuild into another store file (as a reproduction does) writes its
    ingest report beside that file and leaves the canonical, hashed report byte for byte unchanged."""
    root, world, tr = synthetic_world
    src = "BLS_CPS_WEEKLY_EARNINGS_DECILES"
    canonical = root / "data" / "store" / "reports" / src / "ingest_report.json"
    before = canonical.read_bytes()
    out = tmp_path / "repro.parquet"
    get(src, root=root).rebuild(out)
    assert canonical.read_bytes() == before
    rep = json.loads((tmp_path / "repro_reports" / src / "ingest_report.json").read_text())
    assert rep["store"]["source_rows_sha256"] == json.loads(before)["store"]["source_rows_sha256"]
    assert rep["store"]["path"] == str(out)                           # the report names the store it was written for
    assert C.RawStore(root).sidecar_dir(src, C.store_path(root)) == canonical.parent


def test_stored_index_pages_are_used_only_after_the_holdout_filter(synthetic_world, monkeypatch):
    """Audit wave4_live_ingestion finding 6: the stored archive index pages list releases dated in the holdout (titles
    and link dates). While every BLS source's store rows are rebuilt from raw files, those pages are read only by the
    two calendar readers, which return, and report, only releases dated before the holdout."""
    import sys
    root, world, tr = synthetic_world
    for s in BLS_SOURCES:                              # the stored pages do list releases dated in the holdout
        ing = get(s, root=root)
        code = ing.s["release_code"]
        rf = ing.raw.latest(s, f"release_archive_{code}")
        cal = RC.parse_archive_index(ing.raw.read(rf).decode("utf-8"), code, ing.freq, ing.s.get("release_skip_regex"))
        assert (pd.to_datetime(cal["release_date"]) >= HOLDOUT).any(), s
    readers = []
    read = C.RawStore.read

    def spy(self, rf, verify=True):
        if rf.logical.startswith("release_archive_"):
            readers.append(sys._getframe(1).f_code.co_name)
        return read(self, rf, verify)
    monkeypatch.setattr(C.RawStore, "read", spy)
    for s in BLS_SOURCES:
        ing = get(s, root=root)
        rows = ing.build_rows(C.begin(s, None, None, root)[0])            # nothing written
        rc = ing.report["release_calendar"]
        assert pd.Timestamp(rc["last_period"]) < HOLDOUT
        assert rc["n_period_from_text"] + rc["n_period_inferred"] == rc["n_periods"]     # kept releases only
        cal = ing.calendar()
        assert len(cal) and (cal.index < HOLDOUT).all() and (pd.DatetimeIndex(cal.values) < HOLDOUT).all()
        rel = rows.loc[rows["available_at_rule"] == "release_calendar", "available_at"]
        assert len(rel) and (rel < HOLDOUT).all()
    e = get("BLS_CPS_WEEKLY_EARNINGS_DECILES", root=root)
    frame = e._calendar_frame()
    assert len(frame) and (pd.to_datetime(frame["release_date"]) < HOLDOUT).all()
    assert readers and set(readers) == {"calendar", "_calendar_frame"}, set(readers)


def test_h15_requires_configured_package_and_parses_ddp_csv(tmp_path):
    root = make_root(tmp_path)
    with pytest.raises(C.IngestionError):
        get("FRB_H15", root=root, fetcher=fetcher(lambda r, t: (404, {}, b"")), now=NOW).fetch()
    days = pd.bdate_range("2019-01-01", "2019-03-29")
    rng = np.random.default_rng(1)
    desc = {"S3M": "Market yield on U.S. Treasury securities at 3-month   constant maturity (synthetic)",
            "S1Y": "Market yield on U.S. Treasury securities at 1-year   constant maturity (synthetic)",
            "S2Y": "Market yield on U.S. Treasury securities at 2-year   constant maturity (synthetic)",
            "S3Y": "Market yield on U.S. Treasury securities at 3-year   constant maturity (synthetic)",
            "S5Y": "Market yield on U.S. Treasury securities at 5-year   constant maturity (synthetic)"}
    lines = ['"Series Description",' + ",".join(f'"{d}"' for d in desc.values()),
             '"Unit:",' + ",".join('"Percent:_Per_Year"' for _ in desc),
             '"Multiplier:",' + ",".join('"1"' for _ in desc),
             '"Currency:",' + ",".join('"NA"' for _ in desc),
             '"Unique Identifier:",' + ",".join(f'"{k}"' for k in desc),
             '"Time Period",' + ",".join(f'"{k}"' for k in desc)]
    for d in days:
        vals = ["ND" if d.day == 15 else f"{v:.2f}" for v in rng.uniform(1, 3, len(desc))]
        lines.append(d.strftime("%Y-%m-%d") + "," + ",".join(vals))
    body = ("\n".join(lines) + "\n").encode()
    seen = []

    def tr(req, timeout):
        seen.append(req.full_url)
        return 200, {}, body
    url = "https://www.federalreserve.gov/datadownload/Output.aspx?synthetic=1&from={from}&to={to}&filetype=csv"
    ing = get("FRB_H15", root=root, fetcher=fetcher(tr), now=NOW, overrides={"package_url": url})
    rows = ing.ingest(dt.date(2019, 12, 31))
    assert "to=12/31/2019" in seen[0]
    assert set(rows["series_id"]) == {"H15_CMT_3M", "H15_CMT_1Y", "H15_CMT_2Y", "H15_CMT_3Y", "H15_CMT_5Y"}
    assert ing.report["resolved_series"]["H15_CMT_2Y"]["id"] == "S2Y"
    assert not rows["obs_date"].dt.day.eq(15).any(), "ND cells are missing values"


def test_refused_api_response_is_not_stored(tmp_path):
    root = make_root(tmp_path)
    world = World(seed=9)
    tr = FakeTransport(world)
    refusal = json.dumps({"status": "REQUEST_NOT_PROCESSED", "message": ["synthetic: daily threshold reached"],
                          "Results": {}}).encode()

    def limited(req, timeout):
        if "publicAPI" in req.full_url:
            tr.requests.append(req.full_url)
            return 200, {}, refusal
        return tr(req, timeout)
    with pytest.raises(C.FetchError):
        get("BLS_CPS_UNEMPLOYMENT", root=root, fetcher=fetcher(limited), now=NOW, overrides=api_mode()).ingest()
    assert not any(r["path"].split("/")[3].startswith("api_") for r in _manifest(root))
    # the next day the same run resumes and succeeds
    rows = get("BLS_CPS_UNEMPLOYMENT", root=root, fetcher=fetcher(tr), now=NOW + pd.Timedelta(hours=1),
               overrides=api_mode()).ingest()
    assert len(rows) > 0 and (rows["obs_date"] < HOLDOUT).all()
    assert tr.bodies and all(int(b["endyear"]) < HOLDOUT.year for b in tr.bodies)     # API queries end before it
