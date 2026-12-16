"""Pipeline fixes from the first live ingestion (2026-12-16), before any experiment run. SYNTHETIC fixtures only
(tests/test_pipeline_synthetic.py); no network is used.

Covered: archive pages that link older releases only as /news.release/history/ text copies (six-digit dates before
1999), the decile table read from preformatted text, first-print pages chosen from the archive's own links and limited
to the decile series' history, several LABSTAT data files per source (CPI), and the H.15 all-observations package cut
at the holdout before storage. Every date filter here must fail closed."""
import csv
import datetime as dt
import json

import pandas as pd
import pytest

from src.ingestion import bls_cps_earnings as E
from src.ingestion import common as C
from src.ingestion import release_calendar as RC
from src.ingestion.registry import get
from tests.test_pipeline_synthetic import (CPI_ITEMS_R2, DATA_FILES, HOLDOUT, SITE, SYNTHETIC_LABEL, FakeTransport, World, fetcher,
                                           labstat_data, make_root)

NOW = pd.Timestamp("2026-12-15 12:00")
D1, MED = E.D1, E.MED


def _manifest(root):
    p = root / "data" / "MANIFEST.csv"
    if not p.exists():
        return []
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------------------------------------------------------
# release archive pages
# ---------------------------------------------------------------------------------------------------------------
def test_release_calendar_reads_history_copies_and_six_digit_dates():
    html = f"""<!-- {SYNTHETIC_LABEL} --><ul>
    <li>January 2009 Consumer Price Index (<a href="/news.release/archives/cpi_02202009.htm">HTML</a>) """ \
        f"""(<a href="/news.release/archives/cpi_02202009.pdf">PDF</a>)</li>
    <li>April 2002 Consumer Price Index (<a href="/news.release/history/cpi_05152002.txt">TXT</a>)</li>
    <li>December 1996 Consumer Price Index (<a href="/news.release/history/cpi_011497.txt">TXT</a>)</li>
    <li>Other release <a href="/news.release/history/ppi_011497.txt">TXT</a></li>
    </ul>"""
    cal = RC.parse_archive_index(html, "cpi", "M")
    got = dict(zip(cal["period"], cal["release_date"]))
    assert got == {pd.Timestamp("2009-01-01"): pd.Timestamp("2009-02-20"),
                   pd.Timestamp("2002-04-01"): pd.Timestamp("2002-05-15"),
                   pd.Timestamp("1996-12-01"): pd.Timestamp("1997-01-14")}
    pages = dict(zip(cal["period"], cal["pages"]))
    assert pages[pd.Timestamp("2009-01-01")] == ("/news.release/archives/cpi_02202009.htm;"
                                                 "/news.release/archives/cpi_02202009.pdf")
    assert pages[pd.Timestamp("1996-12-01")] == "/news.release/history/cpi_011497.txt"
    # six-digit dates are read as 19YY only; anything else stops the parser (the holdout filter uses these dates)
    for bad in ("cpi_011405.txt", "cpi_131497.txt", "cpi_02302009.htm"):
        folder = "archives" if bad.endswith(".htm") else "history"
        with pytest.raises(C.HoldoutFilterError):
            RC.parse_archive_index(f'<li>March 2005 CPI <a href="/news.release/{folder}/{bad}">x</a></li>', "cpi",
                                   "M")


def test_ce_release_list_is_read_from_the_archive_home_page(tmp_path):
    root = make_root(tmp_path)
    world = World(seed=21)
    tr = FakeTransport(world)
    ing = get("BLS_CE_QUINTILE_SHARES", root=root, fetcher=fetcher(tr), now=NOW)
    rows = ing.ingest()
    assert not any(u.endswith("/cesan.htm") for u in tr.requests), "the retired cesan.htm page is not requested"
    cal = ing.report["release_calendar"]
    years = [p.year for p, r in world.releases("cesan") if r < HOLDOUT]
    assert cal["n_periods"] == len(years) and cal["first_period"] == f"{min(years)}-01-01"
    documented = rows.loc[rows["available_at_rule"] == "release_calendar", "obs_date"].dt.year
    assert set(documented) == set(years)                          # midyear (cesmy) and CPI links are not read
    assert set(rows.loc[rows["obs_date"].dt.year < min(years), "available_at_rule"]) == {
        "lag:max_observed_release_lag"}


def test_ce_midyear_items_listed_under_the_annual_code_are_skipped(tmp_path):
    """Audit wave4_live_ingestion finding 9: release_skip_regex at ingest level. When midyear updates are linked with
    the annual release code, the skip keeps every documented CE date at the annual release; without it the earlier
    midyear release would date its year."""
    root = make_root(tmp_path)
    world = World(seed=23, midyear_code="cesan")
    ing = get("BLS_CE_QUINTILE_SHARES", root=root, fetcher=fetcher(FakeTransport(world)), now=NOW)
    rows = ing.ingest()
    annual = dict(world.releases("cesan"))
    doc = rows[rows["available_at_rule"] == "release_calendar"]
    assert len(doc) and all(a.normalize() == annual[d] for d, a in zip(doc["obs_date"], doc["available_at"]))
    unskipped = get("BLS_CE_QUINTILE_SHARES", root=root, overrides={"release_skip_regex": None}).calendar()
    assert any(unskipped[p] < annual[p] for p in unskipped.index if p.year >= 2012)


# ---------------------------------------------------------------------------------------------------------------
# first prints
# ---------------------------------------------------------------------------------------------------------------
CFG = C.source_settings("BLS_CPS_WEEKLY_EARNINGS_DECILES")["first_print_check"]
TEXT_TABLE = "\n".join([
    f" {SYNTHETIC_LABEL}",
    " Table 4. Quartiles and selected deciles of usual weekly earnings of full-time wage and",
    " salary workers by selected characteristics, first quarter 2001 averages, not seasonally adjusted",
    "                                 Number of            Upper limit of:",
    "        Characteristic             workers    First    First   Second    Third    Ninth",
    "                                              decile quartile quartile quartile   decile",
    "  Total, 16 years and over..........  1,000     $111     $222     $333     $444     $555",
    "    Men.............................  1,000      100      200      300      400      500",
    "",
    " Table 5. Median usual weekly earnings of part-time wage and salary workers (synthetic)",
    "  Total, 16 years and over..........  1,000     $999"])


def test_decile_table_is_read_from_preformatted_text():
    assert E.parse_table5(TEXT_TABLE, CFG) == (111.0, 333.0)                    # plain-text copy, wrapped title
    assert E.parse_table5(f"<html><body><pre>\r\n{TEXT_TABLE}</pre></body></html>", CFG) == (111.0, 333.0)
    # a missing cell, or the table twice, is not read (no guess)
    short = TEXT_TABLE.replace("     $555", "")
    assert E.parse_table5(short, CFG) is None
    assert E.parse_table5(TEXT_TABLE + "\n" + TEXT_TABLE, CFG) is None
    # without the title the decoy tables are never read
    assert E.parse_table5(TEXT_TABLE.replace("Quartiles and selected deciles", "Medians"), CFG) is None


def test_first_print_pages_follow_the_archive_links_and_the_decile_history(tmp_path):
    root = make_root(tmp_path)
    world = World(seed=22)
    start = pd.Timestamp("2000-01-01")
    world.series[D1] = world.series[D1][world.series[D1].index >= start]      # first decile published from 2000
    revised = [pd.Timestamp("2004-07-01"), pd.Timestamp("2009-01-01"), pd.Timestamp("2015-04-01")]
    for p in revised:
        world.first_print_overrides[(D1, p)] = world.series[D1][p] - 4
    tr = FakeTransport(world)
    ing = get("BLS_CPS_WEEKLY_EARNINGS_DECILES", root=root, fetcher=fetcher(tr), now=NOW)
    store = ing.ingest()
    pages = [u[len(SITE):] for u in tr.requests if "/wkyeng_" in u]
    expect = [c for p, r in world.releases("wkyeng") if p >= start and r < HOLDOUT
              for c in world.archived_copies("wkyeng", r) if not c.endswith(".pdf")]
    assert sorted(pages) == sorted(expect)                  # HTML copy, else the text copy; never PDF; from 2000 only
    assert any(x.endswith(".txt") for x in pages) and any(x.endswith(".htm") for x in pages)
    fpc = ing.report["first_print_check"]
    assert fpc["pages_unparsed"] == [] and fpc["pages_parsed"] == len(expect)
    assert fpc["status"] == "revisions_found_first_prints_archived" and len(fpc["mismatched"]) == len(revised)
    assert ing.report["first_print_pages"]["decile_history_start"] == "2000-01-01"
    fp = store[store["available_at_rule"] == "archived_first_print"]
    assert fp.loc[fp["series_id"] == D1, "obs_date"].min() >= start      # archived pages never extend a history
    for p in revised:
        first = fp[(fp["series_id"] == D1) & (fp["obs_date"] == p)]
        assert len(first) == 1 and first["value"].iloc[0] == world.series[D1][p] - 4


# ---------------------------------------------------------------------------------------------------------------
# several LABSTAT data files per source
# ---------------------------------------------------------------------------------------------------------------
def _rows(world, name, value=None):
    return [(world.ids[name], y, per, value or v) for y, per, v in world._periods(name)]


def test_cpi_values_come_from_the_configured_files_and_every_series_must_be_found(tmp_path):
    root = make_root(tmp_path)
    world = World(seed=23)
    tr = FakeTransport(world)
    rows = get("BLS_CPI", root=root, fetcher=fetcher(tr), now=NOW).ingest()
    fetched = {u.rsplit("/", 1)[-1] for u in tr.requests if ".data." in u}
    assert fetched == {k.split("/")[1] for k in DATA_FILES if k.startswith("cu/")}    # never cu.data.0.Current
    assert set(rows["series_id"]) == {n for k, v in DATA_FILES.items() if k.startswith("cu/") for n in v
                                      if n not in CPI_ITEMS_R2}     # Round 2 items belong to BLS_CPI_R2
    # a resolved series absent from every configured file stops the rebuild
    root = make_root(tmp_path / "missing")
    tr = FakeTransport(world)
    tr.files["cu/cu.data.14.USTransportation"] = labstat_data(
        [("SYNTHCU9001", y, per, "1.0") for _, y, per, _ in _rows(world, "CPI_U_NSA_MOTOR_FUEL")])
    with pytest.raises(C.SchemaDriftError):
        get("BLS_CPI", root=root, fetcher=fetcher(tr), now=NOW).ingest()
    assert not C.store_path(root).exists()
    # a series found in two files with different values stops it too
    root = make_root(tmp_path / "conflict")
    tr = FakeTransport(world)
    tr.files["cu/cu.data.11.USFoodBeverage"] = labstat_data(_rows(world, "CPI_U_NSA_FOOD_HOME")
                                                            + _rows(world, "CPI_U_NSA_ALL", value="1.5"))
    with pytest.raises(C.SchemaDriftError):
        get("BLS_CPI", root=root, fetcher=fetcher(tr), now=NOW).ingest()
    assert not C.store_path(root).exists()


# ---------------------------------------------------------------------------------------------------------------
# H.15 all-observations package
# ---------------------------------------------------------------------------------------------------------------
PKG = ("https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&series=synthetic&lastobs=&from=&to="
       "&filetype=csv&label=include&layout=seriescolumn&type=package")
TENORS = {"S3M": "3-month", "S1Y": "1-year", "S2Y": "2-year", "S3Y": "3-year", "S5Y": "5-year", "S10Y": "10-year"}


def _ddp(days, head_extra=None, bad_row=None) -> bytes:
    desc = [f"Market yield on U.S. Treasury securities at {t}  constant maturity, quoted on investment basis "
            f"(synthetic)" for t in TENORS.values()]
    lines = ['"Series Description",' + ",".join(f'"{d}"' for d in desc),
             '"Unit:",' + ",".join('"Percent:_Per_Year"' for _ in TENORS),
             '"Multiplier:",' + ",".join('"1"' for _ in TENORS),
             '"Currency:",' + ",".join('"NA"' for _ in TENORS),
             '"Unique Identifier:",' + ",".join(f'"H15/H15/{k}"' for k in TENORS)]
    if head_extra:
        lines.append(head_extra)
    lines.append('"Time Period",' + ",".join(f'"{k}"' for k in TENORS))
    for i, d in enumerate(days):
        vals = ["ND" if i % 7 == 3 else f"{1 + 0.01 * i:.2f}" for _ in TENORS]
        vals[0] = "" if i == 0 else vals[0]
        lines.append(d.strftime("%Y-%m-%d") + "," + ",".join(vals))
    if bad_row:
        lines.insert(len(lines) - 2, bad_row)
    return ("\r\n".join(lines) + "\r\n").encode()


def test_h15_package_is_cut_at_the_holdout_before_storage(tmp_path):
    root = make_root(tmp_path)
    days = pd.bdate_range("2023-11-01", "2024-01-31")
    body = _ddp(days)
    ing = get("FRB_H15", root=root, fetcher=fetcher(lambda r, t: (200, {}, body)), now=NOW,
              overrides={"package_url": PKG})
    rows = ing.ingest()
    (man,) = [r for r in _manifest(root) if r["series_id"] == "FRB_H15"]
    note = json.loads(man["notes"])
    n_hold = int((days >= HOLDOUT).sum())
    assert note["holdout_lines_dropped"] == n_hold and note["complete_response"] is False
    assert note["full_response_sha256"] == C.sha256_bytes(body) and note["to"] == "2023-12-31"
    stored = (root / man["path"]).read_text().splitlines()
    assert not any(ln.startswith("2024") for ln in stored) and stored[0].startswith('"Series Description"')
    assert (rows["obs_date"] < HOLDOUT).all() and set(rows["series_id"]) == {
        "H15_CMT_3M", "H15_CMT_1Y", "H15_CMT_2Y", "H15_CMT_3Y", "H15_CMT_5Y"}
    assert ing.report["resolved_series"]["H15_CMT_1Y"]["id"] == "S1Y"        # not the 10-year column


@pytest.mark.parametrize("case", ["no_holdout_line", "stray_line_before_header", "bad_date", "slash_date"])
def test_h15_package_cut_fails_closed(tmp_path, case):
    root = make_root(tmp_path)
    days = pd.bdate_range("2023-11-01", "2024-01-31")
    body = {"no_holdout_line": lambda: _ddp(pd.bdate_range("2023-11-01", "2023-12-29")),
            "stray_line_before_header": lambda: _ddp(days, head_extra="2023-01-03,1.00,1.00,1.00,1.00,1.00,1.00"),
            "bad_date": lambda: _ddp(days, bad_row="2023-12-O5,1,1,1,1,1,1"),
            "slash_date": lambda: _ddp(days, bad_row="12/05/2023,1,1,1,1,1,1")}[case]()
    ing = get("FRB_H15", root=root, fetcher=fetcher(lambda r, t: (200, {}, body)), now=NOW,
              overrides={"package_url": PKG})
    with pytest.raises(C.HoldoutFilterError):
        ing.fetch()
    assert not (root / "data" / "raw" / "FRB_H15").exists() and not _manifest(root)


def test_h15_bounded_package_url_still_requests_the_dates(tmp_path):
    root = make_root(tmp_path)
    days = pd.bdate_range("2019-01-01", "2019-03-29")
    seen = []

    def tr(req, timeout):
        seen.append(req.full_url)
        return 200, {}, _ddp(days)
    url = PKG.replace("from=&to=", "from={from}&to={to}")
    (rf,) = get("FRB_H15", root=root, fetcher=fetcher(tr), now=NOW, overrides={"package_url": url}).fetch(
        dt.date(2019, 12, 31))
    assert "to=12/31/2019" in seen[0] and rf.notes["to"] == "2019-12-31"
    with pytest.raises(C.IngestionError):
        get("FRB_H15", root=make_root(tmp_path / "half"), fetcher=fetcher(tr), now=NOW,
            overrides={"package_url": PKG.replace("from=&", "from={from}&")}).fetch()
