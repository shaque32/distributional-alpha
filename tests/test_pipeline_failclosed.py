"""Fail-closed date filters and observed publication timestamps (Wave 4 audit fixes: audit/wave4_pipeline.md finding
1 and 11, director decision 1). SYNTHETIC fixtures only (tests/test_pipeline_synthetic.py); no network.

Every malformed-date fixture must stop ingestion with HoldoutFilterError before the affected raw file, its MANIFEST
row or any store row is written."""
import csv
import datetime as dt
import hashlib
import json

import numpy as np
import pandas as pd
import pytest

from src.ingestion import common as C
from src.ingestion import frb_gsw
from src.ingestion import release_calendar as RC
from src.ingestion.bls_labstat import check_api_holdout, parse_api_response
from src.ingestion.registry import get
from tests.test_pipeline_synthetic import (GSW_URL, HOLDOUT, SYNTHETIC_LABEL, FakeTransport, World, api_mode, fetcher,
                                           listing, make_root, tsv)

NOW = pd.Timestamp("2026-12-15 12:00")
LM = "Tue, 08 Dec 2026 15:30:00 GMT"


def _manifest(root):
    p = root / "data" / "MANIFEST.csv"
    if not p.exists():
        return []
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def _gsw_world(tmp_path, seed=5):
    root = make_root(tmp_path)
    world = World(seed=seed)
    world.make_curve(pd.Series(dtype=float))
    return root, world, FakeTransport(world)


def _serve_gsw(tr, edit=None, headers=None):
    """Transport serving the synthetic curve file, optionally edited line by line, with the given headers."""
    def t(req, timeout):
        if req.full_url == GSW_URL:
            tr.requests.append(req.full_url)
            body = tr.world.gsw_csv()
            if edit is not None:
                body = edit(body.decode()).encode()
            return 200, dict(headers or {}), body
        return tr(req, timeout)
    return t


def _lines(text):
    return text.split("\n")


def _reformat_dates(text, pred, fmt):
    out = []
    for ln in _lines(text):
        tok = ln.split(",", 1)[0]
        if len(tok) == 10 and tok[4] == "-" and tok[:2] in ("19", "20") and pred(tok):
            d = pd.Timestamp(tok)
            ln = d.strftime(fmt) + ln[10:]
        out.append(ln)
    return "\n".join(out)


def _first_holdout_line_us_format(text):
    done = {"n": 0}

    def pred(tok):
        if tok >= "2024-01-01" and done["n"] == 0:
            done["n"] = 1
            return True
        return False
    return _reformat_dates(text, pred, "%m/%d/%Y")


def _all_lines_us_format(text):
    return _reformat_dates(text, lambda tok: True, "%m/%d/%Y")


def _invalid_pre_holdout_date(text):
    out, done = [], False
    for ln in _lines(text):
        if not done and ln.startswith("2019-"):
            ln, done = "2019-13-01" + ln[10:], True
        out.append(ln)
    return "\n".join(out)


def _truncated_before_holdout(text):
    return "\n".join(ln for ln in _lines(text) if not ln.startswith(("2024-", "2025-")))


def _data_line_before_header(text):
    out = []
    for ln in _lines(text):
        if ln.startswith("Date,"):
            out.append("2024-02-02,1.0,2.0,3.0")
        out.append(ln)
    return "\n".join(out)


@pytest.mark.parametrize("edit", [_first_holdout_line_us_format, _all_lines_us_format, _invalid_pre_holdout_date,
                                  _truncated_before_holdout, _data_line_before_header],
                         ids=["one_holdout_line_mmddyyyy", "every_line_mmddyyyy", "invalid_pre_holdout_date",
                              "no_holdout_line_while_sealed", "data_like_line_before_header"])
def test_gsw_cut_fails_closed_on_malformed_dates(tmp_path, edit):
    root, world, tr = _gsw_world(tmp_path)
    with pytest.raises(C.HoldoutFilterError):
        get("FRB_GSW_NOMINAL_CURVE", root=root, fetcher=fetcher(_serve_gsw(tr, edit)), now=NOW).ingest()
    assert not (root / "data" / "raw" / "FRB_GSW_NOMINAL_CURVE").exists(), "nothing written to raw storage"
    assert not any(r["series_id"] == "FRB_GSW_NOMINAL_CURVE" for r in _manifest(root)), "no MANIFEST row"
    assert not C.store_path(root).exists(), "no store written"


def test_gsw_stored_file_is_verified_and_records_publication_timestamps(tmp_path):
    root, world, tr = _gsw_world(tmp_path)

    def with_release_line(text):
        return text.replace("Series description lines would be here (synthetic)",
                            "Last updated: December 8, 2026 (synthetic)", 1)
    ing = get("FRB_GSW_NOMINAL_CURVE", root=root, now=NOW,
              fetcher=fetcher(_serve_gsw(tr, with_release_line, {"Last-Modified": LM, "ETag": '"synthetic"'})))
    rows = ing.ingest()
    (man,) = [r for r in _manifest(root) if r["series_id"] == "FRB_GSW_NOMINAL_CURVE"]
    note = json.loads(man["notes"])
    assert note["holdout_lines_dropped"] > 0 and note["data_lines_kept"] > 0
    assert pd.Timestamp(note["last_kept_date"]) < HOLDOUT and note["complete_response"] is False
    assert note["http_last_modified"] == LM and note["http_last_modified_utc"] == "2026-12-08T15:30:00"
    assert note["http_etag"] == '"synthetic"'
    assert note["page_release_dates"][0]["date"] == "2026-12-08"
    assert pd.Timestamp(note["published_at_utc"]) >= pd.Timestamp("2026-12-08 15:30")
    assert note["published_at_basis"] in ("page_release_date", "http_last_modified")
    text = (root / man["path"]).read_text()
    assert SYNTHETIC_LABEL in text
    data = [ln for ln in text.splitlines() if ln[:2] in ("19", "20")]
    assert len(data) == note["data_lines_kept"] and max(pd.to_datetime([d.split(",")[0] for d in data])) < HOLDOUT
    # while sealed, the newest lines are holdout lines: no observed lag is derived and the lag rule stands
    pub = ing.report["publication"]
    assert pub["observed_lag_days"] is None and pub["files"][0]["complete_response"] is False
    assert set(rows["available_at_rule"]) == {"lag:assumed_max_release_lag_days"}
    assert (rows["obs_date"] < HOLDOUT).all()


def test_gsw_parse_refuses_rows_without_iso_dates():
    cols = ["BETA0"]
    ok = b"preamble\nDate,BETA0\n2020-01-02,1.0\n"
    df, _ = frb_gsw.parse_csv(ok, cols)
    assert list(df["Date"]) == [pd.Timestamp("2020-01-02")]
    for bad in (b"preamble\nDate,BETA0\n2020-01-02,1.0\n01/03/2020,1.0\n", b"Date,BETA0\n2020-02-30,1.0\n",
                b"Date,BETA0\n,1.0\n"):
        with pytest.raises(C.HoldoutFilterError):
            frb_gsw.parse_csv(bad, cols)


def test_holdout_cut_lines_verifies_its_result():
    cut = pd.Timestamp("2024-01-01")
    body = b"note line\nDate,X\n2023-12-29,1\n2024-01-02,2\n\n"
    stored, note = C.holdout_cut_lines(body, frb_gsw.line_dates, cut, require_drop=True)
    assert stored == b"note line\nDate,X\n2023-12-29,1\n\n"
    assert note["holdout_lines_dropped"] == 1 and note["data_lines_kept"] == 1 and note["stored_is_byte_prefix"] is False
    assert note["full_response_sha256"] == hashlib.sha256(body).hexdigest()
    assert "2024-01-02" not in json.dumps(note), "nothing about dropped lines beyond their count"
    # nothing to drop: unchanged bytes unless the response must reach the holdout
    early = b"Date,X\n2023-12-29,1\n"
    assert C.holdout_cut_lines(early, frb_gsw.line_dates, cut)[0] == early
    with pytest.raises(C.HoldoutFilterError):
        C.holdout_cut_lines(early, frb_gsw.line_dates, cut, require_drop=True)
    with pytest.raises(C.HoldoutFilterError):                       # no data line at all
        C.holdout_cut_lines(b"Date,X\n", frb_gsw.line_dates, cut)
    with pytest.raises(C.HoldoutFilterError):                       # no header
        C.holdout_cut_lines(b"just text\n", frb_gsw.line_dates, cut)

    calls = {"n": 0}

    def inconsistent(lines):                                        # different answers on re-read
        calls["n"] += 1
        out = frb_gsw.line_dates(lines)
        return out if calls["n"] == 1 else [None] * len(lines)
    with pytest.raises(C.HoldoutFilterError):
        C.holdout_cut_lines(body, inconsistent, cut)


def test_h15_refuses_rows_with_unparseable_dates(tmp_path):
    root = make_root(tmp_path)
    desc = {"S3M": "3-month constant maturity (synthetic)", "S1Y": "1-year constant maturity (synthetic)",
            "S2Y": "2-year constant maturity (synthetic)", "S3Y": "3-year constant maturity (synthetic)",
            "S5Y": "5-year constant maturity (synthetic)"}
    head = ['"Series Description",' + ",".join(f'"{d}"' for d in desc.values()),
            '"Unit:",' + ",".join('"Percent:_Per_Year"' for _ in desc),
            '"Time Period",' + ",".join(f'"{k}"' for k in desc)]
    url = "https://www.federalreserve.gov/datadownload/Output.aspx?synthetic=1&from={from}&to={to}&filetype=csv"
    for bad_date in ("2019/01/15", "Jan 15 2019", ""):
        lines = head + ["2019-01-14," + ",".join(["1.00"] * 5), bad_date + "," + ",".join(["1.00"] * 5)]
        body = ("\n".join(lines) + "\n").encode()
        ing = get("FRB_H15", root=root, fetcher=fetcher(lambda r, t, b=body: (200, {}, b)), now=NOW,
                  overrides={"package_url": url})
        with pytest.raises(C.HoldoutFilterError):
            ing.fetch(dt.date(2019, 12, 31))
        assert not (root / "data" / "raw" / "FRB_H15").exists()
    # a well-formed response records the publication headers
    lines = head + ["2019-01-14," + ",".join(["1.00"] * 5)]
    body = ("\n".join(lines) + "\n").encode()
    ing = get("FRB_H15", root=root, fetcher=fetcher(lambda r, t: (200, {"Last-Modified": LM}, body)), now=NOW,
              overrides={"package_url": url})
    (rf,) = ing.fetch(dt.date(2019, 12, 31))
    assert rf.notes["http_last_modified"] == LM and rf.notes["complete_response"] is False


def _flatfile_world(tmp_path, edit_rows=None):
    root = make_root(tmp_path)
    world = World(seed=12)
    tr = FakeTransport(world)
    sid = world.ids["CPS_UNEMPLOYMENT_RATE_SA"]
    rows = [[sid, d.year, f"M{d.month:02d}", f"{v:.1f}", ""] for d, v in world.series["CPS_UNEMPLOYMENT_RATE_SA"]
            .items()]
    rows += [[sid, y, "M13", "5.0", ""] for y in (2022, 2023, 2024)]        # annual averages
    if edit_rows is not None:
        rows = edit_rows(rows)
    tr.files["ln/ln.data.1.AllData"] = tsv(["series_id", "year", "period", "value", "footnote_codes"], rows)
    tr.files["ln/"] = listing("ln", ["ln.data.1.AllData", "ln.series"])
    bls = dict(C.load_settings()["bls"])
    bls["values_via"] = "flatfile"
    return root, world, tr, {"bls": bls}


def test_bls_flatfile_filter_drops_holdout_periods_and_verifies(tmp_path):
    root, world, tr, ov = _flatfile_world(tmp_path)
    rows = get("BLS_CPS_UNEMPLOYMENT", root=root, fetcher=fetcher(tr), now=NOW, overrides=ov).ingest()
    (man,) = [r for r in _manifest(root) if r["path"].split("/")[3] == "ln_data_1_AllData"]
    note = json.loads(man["notes"])
    assert note["holdout_lines_dropped"] > 0 and pd.Timestamp(note["last_kept_date"]) < HOLDOUT
    body = (root / man["path"]).read_text().splitlines()
    assert body[0].startswith("series_id\tyear\tperiod")
    assert all(int(ln.split("\t")[1]) < HOLDOUT.year for ln in body[1:] if ln.strip())
    assert (rows["obs_date"] < HOLDOUT).all() and len(rows) > 0


@pytest.mark.parametrize("bad", [("2O24", "M01"), ("2023", "M1"), ("2023", "13"), ("", "M05")],
                         ids=["letter_in_year", "short_period", "bare_number_period", "empty_year"])
def test_bls_flatfile_filter_fails_closed_on_malformed_lines(tmp_path, bad):
    def edit(rows):
        r = list(rows[10])
        r[1], r[2] = bad
        return rows[:10] + [r] + rows[11:]
    root, world, tr, ov = _flatfile_world(tmp_path, edit)
    with pytest.raises(C.HoldoutFilterError):
        get("BLS_CPS_UNEMPLOYMENT", root=root, fetcher=fetcher(tr), now=NOW, overrides=ov).ingest()
    assert not any(r["path"].split("/")[3] == "ln_data_1_AllData" for r in _manifest(root))
    assert not C.store_path(root).exists()


def test_bls_api_responses_are_checked_before_storage(tmp_path):
    def resp(points):
        return json.dumps({"status": "REQUEST_SUCCEEDED", "Results": {"series": [
            {"seriesID": "SYNTHX", "data": [{"year": y, "period": p, "value": "1"} for y, p in points]}]}}).encode()
    assert len(check_api_holdout(resp([("2023", "M12"), ("2023", "M13")]), HOLDOUT)) == 2
    with pytest.raises(C.HoldoutFilterError):
        check_api_holdout(resp([("2023", "M12"), ("2024", "M01")]), HOLDOUT)
    for bad in (("2023", "M1"), ("23", "M01"), ("2023", "X01")):
        with pytest.raises(C.HoldoutFilterError):
            parse_api_response(resp([bad]))
    # through the ingestor: a response that holds a holdout period is never stored
    root = make_root(tmp_path)
    world = World(seed=13)
    tr = FakeTransport(world)

    def leaky(req, timeout):
        status, h, body = tr(req, timeout)
        if "publicAPI" in req.full_url:
            js = json.loads(body)
            js["Results"]["series"][0]["data"].insert(0, {"year": "2024", "period": "M01", "value": "1"})
            body = json.dumps(js).encode()
        return status, h, body
    with pytest.raises(C.HoldoutFilterError):
        get("BLS_CPS_UNEMPLOYMENT", root=root, fetcher=fetcher(leaky), now=NOW, overrides=api_mode()).ingest()
    assert not any(r["path"].split("/")[3].startswith("api_") for r in _manifest(root))


def test_other_date_filters_fail_closed():
    with pytest.raises(C.HoldoutFilterError):
        C.drop_holdout_rows(pd.DataFrame({"obs_date": [pd.Timestamp("2020-01-01"), None], "v": [1, 2]}))
    with pytest.raises(C.HoldoutFilterError):
        C.drop_holdout_rows(pd.DataFrame({"obs_date": ["2020-01-01", "not a date"], "v": [1, 2]}))
    kept, n = C.drop_holdout_rows(pd.DataFrame({"obs_date": pd.to_datetime(["2023-12-31", "2024-01-01"])}))
    assert len(kept) == 1 and n == 1
    with pytest.raises(C.HoldoutFilterError):
        RC.parse_archive_index('<li>CPI for March 2001 <a href="/news.release/archives/cpi_13452001.htm">x</a></li>',
                               "cpi", "M")
    assert C.period_end_of_code("2023", "M12") == pd.Timestamp("2023-12-31")
    assert C.period_end_of_code("2023", "M02") == pd.Timestamp("2023-02-28")
    assert C.period_end_of_code("2023", "M13") == pd.Timestamp("2023-12-31")
    assert C.period_end_of_code("2023", "Q02") == pd.Timestamp("2023-06-30")
    assert C.period_end_of_code("2023", "S01") == pd.Timestamp("2023-06-30")
    assert C.period_end_of_code("2023", "A01") == pd.Timestamp("2023-12-31")
    for y, p in (("2023", "M00"), ("2023", "Q6"), ("202", "M01"), ("2023", "")):
        with pytest.raises(ValueError):
            C.period_end_of_code(y, p)


def test_fetcher_keeps_headers_and_publication_info_is_bounded():
    f = C.Fetcher(transport=lambda r, t: (200, {"Last-Modified": LM, "Date": LM}, b"x"),
                  settings={"defaults": {"min_interval_seconds": {"default": 0.0}}}, sleep=lambda s: None)
    r = f.request_full("https://example.invalid/x")
    assert r.body == b"x" and r.headers["Last-Modified"] == LM and f.request("https://example.invalid/x") == b"x"
    info = C.publication_info({"last-modified": LM}, NOW)
    assert info["published_at_utc"] == "2026-12-08T15:30:00" and info["published_at_basis"] == "http_last_modified"
    future = C.publication_info({"Last-Modified": "Fri, 01 Jan 2027 00:00:00 GMT"}, NOW)
    assert future["published_at_utc"] is None and future["publication_timestamps_implausible"]
    none = C.publication_info({}, NOW)
    assert none["published_at_utc"] is None and none["published_at_basis"] == "not shown by the source"
    assert C.publication_info({"Last-Modified": "garbage"}, NOW)["published_at_utc"] is None


def test_observed_publication_lag_replaces_a_shorter_lag_rule():
    obs = pd.DataFrame({"obs_date": pd.to_datetime(["2020-01-02"]), "period_end": pd.to_datetime(["2020-01-02"])})
    a, r = C.Availability("D", assumed_max_lag_days=14, release_time="00:00", observed_lag_days=30).resolve(obs)
    assert r.iloc[0] == "lag:observed_publication_lag" and a.iloc[0] == pd.Timestamp("2020-02-02")
    a, r = C.Availability("D", assumed_max_lag_days=14, release_time="00:00", observed_lag_days=5).resolve(obs)
    assert r.iloc[0] == "lag:assumed_max_release_lag_days" and a.iloc[0] == pd.Timestamp("2020-01-17")
    # the observed lag is taken only from a stored file that is the complete response
    df = pd.DataFrame({"Date": pd.to_datetime(["2025-12-26"])})
    full = C.RawFile("p", "s", 1, "u", "S", NOW, "i", {"published_at_utc": "2026-01-13T15:00:00",
                                                         "complete_response": True}, "l")
    cut = C.RawFile("p", "s", 1, "u", "S", NOW, "i", {"published_at_utc": "2026-01-13T15:00:00",
                                                        "complete_response": False}, "l")
    assert frb_gsw.observed_lag_days(full, df) == 19.0
    assert frb_gsw.observed_lag_days(cut, df) is None


def test_observed_publication_lag_never_stands_in_for_a_missing_lag_rule():
    """Director decision 10 (audit R4): with no release date, catalog lag, calendar lag or labelled assumption the
    resolver refuses, whatever lag one fetch observed."""
    obs = pd.DataFrame({"obs_date": pd.to_datetime(["2020-01-02"]), "period_end": pd.to_datetime(["2020-01-02"])})
    for olag in (0, 30, 365):
        with pytest.raises(C.AvailabilityError):
            C.Availability("D", release_time="00:00", observed_lag_days=olag).resolve(obs)


def test_first_seen_floor_uses_publication_time_when_later_than_the_lag_rule():
    def obs(dates):
        d = pd.to_datetime(dates)
        return pd.DataFrame({"series_id": "X", "obs_date": d, "period_end": d, "value": 1.0, "source_series_id": "x"})
    avail = C.Availability("D", assumed_max_lag_days=14, release_time="00:00")
    t1, t2, p2 = pd.Timestamp("2026-12-01"), pd.Timestamp("2026-12-10"), pd.Timestamp("2026-12-08 15:30")
    v1, v2 = obs(["2010-01-04"]), obs(["2010-01-04", "2010-01-05", "2015-06-01"])
    snaps = [{"observed_from": t1, "published_at": None, "covered_from": None, "covered_until": HOLDOUT},
             {"observed_from": t2, "published_at": p2, "covered_from": None, "covered_until": HOLDOUT}]
    rows = C.build_vintages([(t1, "a", v1), (t2, "b", v2)], avail, "S", "snapshot", snapshots=snaps)
    by = rows.set_index("obs_date")
    assert by.loc["2010-01-04", "available_at_rule"] == "lag:assumed_max_release_lag_days"
    for d in ("2010-01-05", "2015-06-01"):          # absent from a snapshot that covered it: published after t1
        assert by.loc[d, "available_at_rule"] == C.FIRST_SEEN_RULE and by.loc[d, "available_at"] == p2
    # no publication timestamp: the ingest time; outside the earlier snapshot's coverage: lag rule unchanged
    snaps2 = [dict(snaps[0], covered_until=pd.Timestamp("2012-01-01")), dict(snaps[1], published_at=None)]
    by = C.build_vintages([(t1, "a", v1), (t2, "b", v2)], avail, "S", "snapshot", snapshots=snaps2).set_index(
        "obs_date")
    assert by.loc["2010-01-05", "available_at"] == t2 and by.loc["2010-01-05", "available_at_rule"] == C.FIRST_SEEN_RULE
    assert by.loc["2015-06-01", "available_at_rule"] == "lag:assumed_max_release_lag_days"
    # without snapshot metadata the earlier behaviour is unchanged
    plain = C.build_vintages([(t1, "a", v1), (t2, "b", v2)], avail, "S", "snapshot")
    assert set(plain["available_at_rule"]) == {"lag:assumed_max_release_lag_days"}
    # documented (explicit) availability is never moved
    v2e = v2.assign(available_at=pd.Timestamp("2010-02-01"), available_at_rule="archived_first_print")
    ex = C.build_vintages([(t1, "a", v1), (t2, "b", v2e)], avail, "S", "snapshot", snapshots=snaps)
    assert (ex.set_index("obs_date").loc["2010-01-05", "available_at_rule"]) == "archived_first_print"


def test_gsw_backfilled_value_is_available_only_from_its_publication(tmp_path):
    root, world, tr = _gsw_world(tmp_path, seed=14)
    get("FRB_GSW_NOMINAL_CURVE", root=root, fetcher=fetcher(_serve_gsw(tr)), now=NOW).ingest()
    d = world.curve.index[(world.curve.index.year == 1982)][3]
    assert np.isnan(world.curve.loc[d, "BETA3"])
    world.curve.loc[d, "BETA3"] = 0.0                                  # a value the Board adds later
    later = NOW + pd.Timedelta(days=3)
    lm2 = "Wed, 16 Dec 2026 15:00:00 GMT"
    store = get("FRB_GSW_NOMINAL_CURVE", root=root, fetcher=fetcher(_serve_gsw(tr, headers={"Last-Modified": lm2})),
                now=later).ingest()
    row = store[(store["series_id"] == "GSW_BETA3") & (store["obs_date"] == d)]
    assert len(row) == 1 and row["available_at_rule"].iloc[0] == C.FIRST_SEEN_RULE
    assert row["available_at"].iloc[0] == pd.Timestamp("2026-12-16 15:00")
    other = store[(store["series_id"] == "GSW_BETA0") & (store["obs_date"] == d)]
    assert other["available_at_rule"].iloc[0] == "lag:assumed_max_release_lag_days"
