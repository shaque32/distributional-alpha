"""Director decision 16: mismatches inside a revision window documented in an archived release do not count toward
the parse-error share, stay listed for hand review, and a window whose quote cannot be found fails closed.

Audit wave4_live_ingestion finding 1: the run-time gate does not trust the report's documented_revision flags. It
requires the report's windows to equal those of the current sources.yaml and re-verifies each flag (a current window
holding its period, the documenting page listed in data/MANIFEST.csv for the source, file name exactly the release key,
sha256, quote). Finding 4: the gate also requires full first-print coverage. SYNTHETIC fixtures only; every root is a
pytest temporary directory."""
import copy
import csv
import datetime as dt
import json
import os
import shutil
import stat
import textwrap

import pandas as pd
import pytest
import yaml

from src import run as R
from src.features.pit import PointInTime
from src.ingestion import bls_cps_earnings as E
from src.ingestion import common as C
from src.ingestion.registry import get
from tests.test_pipeline_synthetic import HOLDOUT, FakeTransport, World, fetcher, make_root

D1, MED = E.D1, E.MED
NOW = pd.Timestamp("2026-12-15 12:00")
GATE_CFG = {"preconditions": {"checks": ["decile_history_and_revisions"]}}


def _fpc(n, m, documented, status):
    mism = [{"period": "2000-01-01", "documented_revision": i < documented} for i in range(n - m)]
    return {"status": status, "compared": n, "matched": m, "min_compared": 10, "mismatched": mism,
            "documented_revisions": documented, "hand_review": {"required": n > m}}


def test_status_excludes_documented_mismatches():
    assert E.first_print_status(190, 171, 10) == "parse_suspect"
    assert E.first_print_status(190, 171, 10, documented=19) == "revisions_found_first_prints_archived"
    assert E.first_print_status(190, 171, 10, documented=0) == "parse_suspect"
    assert E.first_print_status(100, 80, 10, documented=5) == "parse_suspect"      # 15 undocumented >= 10 percent
    assert E.first_print_status(100, 90, 10, documented=11) == "unverified"        # more documented than mismatched


def test_gate_recounts_documented_mismatches_and_does_not_trust_a_flag(tmp_path):
    root = make_root(tmp_path)
    bad = _fpc(190, 171, 19, "revisions_found_first_prints_archived")
    bad["documented_revisions"] = 0                                                 # count disagrees with the list
    assert not E.first_print_gate(bad, root=root)[0]
    claim = _fpc(190, 171, 0, "revisions_found_first_prints_archived")              # no documented label: suspect
    assert not E.first_print_gate(claim, root=root)[0]
    # finding 1: flags that carry only a period (the audit's example) no longer pass, even with complete coverage and
    # the current windows repeated in the report
    flags = _fpc(190, 171, 19, "revisions_found_first_prints_archived")
    flags["coverage"] = {"quarters_expected": 95, "quarters_with_parsed_first_print": 95,
                         "series_quarters_expected": 190, "missing": []}
    flags["documented_windows"] = [dict(w, applied=False) for w in E.configured_windows(
        C.source_settings(E.CATALOG_ID)["first_print_check"])]
    ok, why = E.first_print_gate(flags, root=root)
    assert ok is False and "names no documenting page" in why
    for x in flags["mismatched"]:
        x["documented_by"] = "data/raw/BLS_CPS_WEEKLY_EARNINGS_DECILES/archive_wkyeng_04172003/x__wkyeng_04172003.txt"
    ok, why = E.first_print_gate(flags, root=root)
    assert ok is False and "not verified" in why and "MANIFEST" in why


def test_unverifiable_window_fails_closed(tmp_path):
    ing = E.ingestor(root=tmp_path)
    cfg = {"documented_revisions": [{"from": "2000-01-01", "through": "2002-10-01", "release_key": "wkyeng_04172003",
                                     "quote": "All data have been revised back to January 2000."}]}
    with pytest.raises(C.IngestionError):
        ing.documented_windows(cfg)
    ing.raw.save(source=E.CATALOG_ID, logical="archive_wkyeng_04172003", filename="wkyeng_04172003.txt",
                 content=b"Note.  All data have been revised\n back to January 2000.  More.", url="https://x",
                 ingestor="test")
    w = ing.documented_windows(cfg)
    assert len(w) == 1 and w[0]["applied"] and w[0]["page"].endswith("__wkyeng_04172003.txt")
    assert w[0]["page_sha256"] == C.sha256_bytes((tmp_path / w[0]["page"]).read_bytes())
    assert {k: w[0][k] for k in E.WINDOW_FIELDS} == E.configured_windows(cfg)[0]


def test_release_key_matches_the_page_file_name_exactly(tmp_path):
    """Audit finding 2: the key is matched as the whole file name (after the fetch-time prefix), under the logical
    name archive_<key>; a page whose path merely contains the key does not document the window."""
    key = "wkyeng_04172003"
    base = f"data/raw/{E.CATALOG_ID}"
    assert E.page_names_release(f"{base}/archive_{key}/20261216T010919398950Z__{key}.txt", key)
    assert E.page_names_release(f"{base}/archive_{key}/20261216T010919398950Z__{key}.htm", key)
    for bad in (f"{base}/archive_{key}/20261216T010919398950Z__{key}1.txt",
                f"{base}/archive_{key}/20261216T010919398950Z__x{key}.txt",
                f"{base}/archive_{key}/20261216T010919398950Z__{key}.pdf",
                f"{base}/archive_{key}_x/20261216T010919398950Z__{key}.txt",
                f"{base}/release_archive_wkyeng/20261216T010853180662Z__wkyeng.htm"):
        assert not E.page_names_release(bad, key), bad
    assert not E.page_names_release(f"{base}/archive_{key}/20261216T010919398950Z__{key}.txt", "")
    w = {"from": "2000-01-01", "through": "2002-10-01", "release_key": key, "quote": "q"}
    assert E.release_key_problem(w, "wkyeng") is None
    assert E.release_key_problem(dict(w, release_key="wkyeng"), "wkyeng")           # a short key matches nothing
    assert E.release_key_problem(dict(w, release_key="cpi_04172003"), "wkyeng")     # another release
    assert E.release_key_problem(dict(w, release_key="wkyeng_12152002"), "wkyeng")  # dated inside the window
    assert E.release_key_problem(dict(w, quote=""), "wkyeng")
    # a stored page whose name only contains the key is not read as the documenting page
    ing = E.ingestor(root=tmp_path)
    ing.raw.save(source=E.CATALOG_ID, logical=f"archive_{key}", filename=f"{key}_copy.txt",
                 content=b"Note. q", url="https://x", ingestor="test")
    with pytest.raises(C.IngestionError):
        ing.documented_windows({"documented_revisions": [w]})


# ---------------------------------------------------------------------------------------------------------------
# end to end: a synthetic world whose only mismatches lie in the window of the current sources.yaml
# ---------------------------------------------------------------------------------------------------------------
def _window():
    return E.configured_windows(C.source_settings(E.CATALOG_ID)["first_print_check"])[0]


@pytest.fixture(scope="module")
def documented_world(tmp_path_factory):
    """The window, release key and quote are read from the current sources.yaml: the synthetic release of the quarter
    after the window is dated on the release key's date, its archived copy prints the quote (wrapped over lines), and
    every first print inside the window differs from the current value; nothing outside the window does."""
    w = _window()
    key_date = pd.Timestamp(dt.datetime.strptime(w["release_key"].rsplit("_", 1)[1], "%m%d%Y"))
    world = World(seed=31)
    after = pd.Timestamp(w["through"]) + pd.DateOffset(months=3)
    world.release_lag_days["wkyeng"] = int((key_date - C.period_end(after, "Q")).days)
    inside = [p for p in world.series[D1].index if pd.Timestamp(w["from"]) <= p <= pd.Timestamp(w["through"])]
    for p in inside:
        world.first_print_overrides[(D1, p)] = world.series[D1][p] - 2
        world.first_print_overrides[(MED, p)] = world.series[MED][p] + 3
    world.page_notes[key_date] = "NOTE (synthetic):  " + "\n".join(textwrap.wrap(w["quote"], 60))
    root = make_root(tmp_path_factory.mktemp("documented_world"))
    ing = get(E.CATALOG_ID, root=root, fetcher=fetcher(FakeTransport(world)), now=NOW)
    ing.ingest()
    return root, world, ing, w, inside


def _report(root):
    return json.loads((root / R.DECILE_REPORT).read_text())


def _precondition(root, store=None):
    pit = PointInTime(C.read_store(root) if store is None else store)
    return R.preconditions(GATE_CFG, None, None, pit, root)["checks"][R.FIRST_PRINT_CHECK]


def test_documented_revisions_pass_end_to_end(documented_world):
    root, world, ing, w, inside = documented_world
    fpc = _report(root)["first_print_check"]
    n, m = fpc["compared"], fpc["matched"]
    assert fpc["status"] == "revisions_found_first_prints_archived"
    assert E.first_print_status(n, m, fpc["min_compared"]) == "parse_suspect"     # the exemption is needed here
    assert fpc["documented_revisions"] == len(fpc["mismatched"]) == 2 * len(inside)
    (win,) = fpc["documented_windows"]
    assert win["applied"] is True and {k: win[k] for k in E.WINDOW_FIELDS} == w
    assert win["page"].endswith(f"__{w['release_key']}.txt") and win["quote_sha256"] == C.sha256_bytes(
        w["quote"].encode())
    assert all(x["documented_by"] == win["page"] and x["documented_window"]["release_key"] == w["release_key"]
               for x in fpc["mismatched"])
    assert fpc["coverage"]["missing"] == [] and fpc["coverage"]["series_quarters_expected"] == n
    ok, why = E.first_print_gate(fpc, ing.s, root)
    assert ok, why
    chk = _precondition(root)                                          # as src.run applies it (current sources.yaml)
    assert chk["status"] == "pass", chk["gate"]
    assert chk["store_first_print_rows"]["status"] == "pass" and chk["documented_windows_current_sources_yaml"] == [w]


def test_c1_limitation_lists_the_revised_window_quarters(documented_world):
    """Finding 3: the window's quarters enter at their first print from the release date and at the revised value only
    from the ingest time; the quarters after the window whose year-earlier quarter lies in it mix the bases. Listed
    from the store rows and the report, for configs that use a decile-derived column only."""
    root, world, ing, w, inside = documented_world
    store, fpc = C.read_store(root), _report(root)["first_print_check"]
    c1 = yaml.safe_load((R.ROOT / "experiments" / "C1" / "config.yaml").read_text())
    lim = [x for x in R.limitations(R.availability_summary(store, c1), store, c1, fpc)
           if x["kind"] == R.FIRST_PRINT_THEN_REVISED]
    assert [x["series"] for x in lim] == [D1, MED]
    hi = pd.Timestamp(w["through"])
    mixed = [str((hi + pd.DateOffset(months=3 * k)).date()) for k in range(1, 5)]
    for x in lim:
        assert x["quarters"] == [str(p.date()) for p in inside] and x["mixed_basis_quarters"] == mixed
        assert x["columns"] == ["W_1mC", "med_wage_g4"]
        assert x["documented_windows"][0]["release_key"] == w["release_key"]
        assert x["first_print_available_at"][1] < x["revised_value_available_at"][0]      # nothing is backdated
        rows = store[(store["series_id"] == x["series"]) & (store["obs_date"] == inside[0])]
        assert set(rows["available_at_rule"]) == {"archived_first_print", "observed_revision"}
        assert rows.loc[rows["available_at_rule"] == "observed_revision", "available_at"].min() >= NOW
        assert w["quote"] in x["limitation"]
    no_decile = dict(c1, predictors=["x"], baseline=["ur"])
    assert not [x for x in R.limitations({}, store, no_decile, fpc) if x["kind"] == R.FIRST_PRINT_THEN_REVISED]
    assert "decile_revision_window" in c1["interpretations"]


def test_window_edited_away_after_the_report_fails(documented_world, tmp_path, monkeypatch):
    root, world, ing, w, inside = documented_world
    fpc = _report(root)["first_print_check"]
    removed = copy.deepcopy(ing.s)
    removed["first_print_check"]["documented_revisions"] = []
    ok, why = E.first_print_gate(fpc, removed, root)
    assert ok is False and "differ from the current sources.yaml" in why
    narrowed = copy.deepcopy(ing.s)
    narrowed["first_print_check"]["documented_revisions"][0]["through"] = str(
        (pd.Timestamp(w["through"]) - pd.DateOffset(months=3)).date())
    assert E.first_print_gate(fpc, narrowed, root)[0] is False
    # the same through src.run, with sources.yaml edited after the report was written
    y = yaml.safe_load(C.SOURCES_YAML.read_text())
    y[E.CATALOG_ID]["first_print_check"]["documented_revisions"] = []
    edited = tmp_path / "sources.yaml"
    edited.write_text(yaml.safe_dump(y, sort_keys=False))
    monkeypatch.setattr(C, "SOURCES_YAML", edited)
    chk = _precondition(root)
    assert chk["status"] == "unverified" and "differ from the current sources.yaml" in chk["gate"]
    # a report that repeats no windows at all (written before the fix) fails as well
    monkeypatch.undo()
    old = dict(fpc)
    del old["documented_windows"]
    assert E.first_print_gate(old, ing.s, root)[0] is False


def _copy_root(root, dst):
    shutil.copytree(root, dst)
    for dirpath, _, files in os.walk(dst / "data" / "raw"):
        for f in files:
            os.chmod(os.path.join(dirpath, f), stat.S_IRUSR | stat.S_IWUSR)
    return dst


def test_flag_without_a_verifiable_page_fails(documented_world, tmp_path):
    root, world, ing, w, inside = documented_world
    fpc = _report(root)["first_print_check"]
    page = fpc["documented_windows"][0]["page"]

    def gate(f, r=root):
        return E.first_print_gate(f, ing.s, r)
    assert gate(fpc)[0]
    # no stored pages at all under this root
    ok, why = gate(fpc, make_root(tmp_path / "empty"))
    assert ok is False and "MANIFEST" in why
    # the flag names another stored page (an archived release whose path does not name the key exactly)
    other = json.loads(json.dumps(fpc))
    other["mismatched"][0]["documented_by"] = other["mismatched"][0]["archived_page"]
    assert gate(other)[0] is False
    # a flag outside every window of the current sources.yaml
    outside = json.loads(json.dumps(fpc))
    outside["mismatched"][0]["period"] = "2010-01-01"
    ok, why = gate(outside)
    assert ok is False and "no window of the current sources.yaml" in why
    # the page changed after storage: its sha256 no longer matches the MANIFEST
    tampered = _copy_root(root, tmp_path / "tampered")
    (tampered / page).write_bytes((tampered / page).read_bytes() + b" ")
    ok, why = gate(fpc, tampered)
    assert ok is False and "sha256" in why
    # a page without the quote, consistently listed in the MANIFEST
    noquote = _copy_root(root, tmp_path / "noquote")
    body = (noquote / page).read_bytes().replace(b"population", b"populace")
    (noquote / page).write_bytes(body)
    man = noquote / "data" / "MANIFEST.csv"
    with open(man, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        if r["path"] == page:
            r["sha256"], r["bytes"] = C.sha256_bytes(body), str(len(body))
    with open(man, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=C.MANIFEST_COLUMNS)
        wr.writeheader()
        wr.writerows(rows)
    ok, why = gate(fpc, noquote)
    assert ok is False and "quote not found" in why
    # the report's applied window names a page with another sha256
    resha = json.loads(json.dumps(fpc))
    resha["documented_windows"][0]["page_sha256"] = "0" * 64
    assert gate(resha)[0] is False


def test_gate_requires_complete_first_print_coverage(tmp_path):
    """Finding 4: a release whose archived copy could not be fetched leaves its quarter without a first print; the
    report lists it and the gate fails closed, although the counts alone would pass."""
    world = World(seed=32)
    gone = [r for p, r in world.releases("wkyeng") if r.year == 2010][0]
    tr = FakeTransport(world, fail={f"wkyeng_{gone.strftime('%m%d%Y')}": 10 ** 6})
    root = make_root(tmp_path)
    ing = get(E.CATALOG_ID, root=root, fetcher=fetcher(tr), now=NOW)
    ing.ingest()
    fpc = ing.report["first_print_check"]
    assert fpc["status"] == "confirmed_not_revised" and fpc["compared"] >= fpc["min_compared"]
    (miss,) = fpc["coverage"]["missing"]
    assert miss["release_date"] == str(gone.date()) and "no stored archived page" in miss["reason"]
    ok, why = E.first_print_gate(fpc, ing.s, root)
    assert ok is False and "first prints cover" in why
    full = json.loads(json.dumps(fpc))
    full["coverage"]["missing"] = []
    assert E.first_print_gate(full, ing.s, root)[0] is False          # counts still disagree
    del full["coverage"]
    assert E.first_print_gate(full, ing.s, root)[0] is False
    assert all(pd.Timestamp(m["period"]) < HOLDOUT for m in fpc["coverage"]["missing"])
