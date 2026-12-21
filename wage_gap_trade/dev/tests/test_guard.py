import builtins
import csv
import datetime as dt
import json
import os

import pytest

from wgtdev import config, loaders, split
from wgtdev.guard import AccessGuard, MixedFileError, ProtectedDateError, write_sidecar

S = split.build_split()


def _csv(path, dates):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "value"])
        for d in dates:
            w.writerow([d, 1.0])


class Spy:
    def __init__(self):
        self.calls = []

    def __call__(self, url):
        self.calls.append(url)
        return b"data"


@pytest.mark.parametrize("start,end", [("2019-03-29", "2019-04-30"), ("2019-03-01", "2019-03-29"),
                                       ("2018-01-01", "2024-02-01"), ("2024-01-01", "2024-01-02"),
                                       ("2022-04-01", "2022-05-01"), ("2012-01-01", "2030-01-01")])
def test_network_request_refused_before_fetch(start, end):
    g, spy = AccessGuard(S), Spy()
    with pytest.raises(ProtectedDateError):
        loaders.fetch_prices(g, "https://example.invalid/prices", start, end, spy)
    assert spy.calls == []


def test_network_request_allowed_in_dev():
    g, spy = AccessGuard(S), Spy()
    assert loaders.fetch_prices(g, "https://example.invalid/p", "2013-01-02", "2019-03-28", spy) == b"data"
    assert spy.calls == ["https://example.invalid/p"]


def test_open_ended_unknown_class_refused():
    g = AccessGuard(S)
    with pytest.raises(ProtectedDateError):
        g.check("2013-01-01", None, "price")
    with pytest.raises(ProtectedDateError):
        g.check("2013-01-01", "2013-02-01", "mystery")


def _no_open_of(monkeypatch, target):
    real = builtins.open
    opened = []

    def guarded(p, *a, **k):
        if os.path.abspath(str(p)) == os.path.abspath(target):
            opened.append(p)
            raise AssertionError("protected file was opened")
        return real(p, *a, **k)
    monkeypatch.setattr(builtins, "open", guarded)
    return opened


def test_protected_file_refused_before_open(tmp_path, monkeypatch):
    p = str(tmp_path / "px_2019.csv")
    _csv(p, ["2019-03-28", "2019-04-01"])
    write_sidecar(p, ["2019-03-28", "2019-04-01"])
    opened = _no_open_of(monkeypatch, p)
    g = AccessGuard(S)
    with pytest.raises(ProtectedDateError):
        loaders.load_prices(g, p, want=("2019-03-01", "2019-03-28"))   # safe request, but the FILE is mixed
    assert opened == []


def test_cache_with_2024_rows_refused_before_open(tmp_path, monkeypatch):
    p = str(tmp_path / "cache.csv")
    _csv(p, ["2023-12-29", "2024-01-02"])
    write_sidecar(p, ["2023-12-29", "2024-01-02"])
    opened = _no_open_of(monkeypatch, p)
    for phase in ("dev", "partition"):
        with pytest.raises(ProtectedDateError):
            AccessGuard(S, phase=phase).cache_read(p, "wage")
    assert opened == []


def test_missing_sidecar_refused(tmp_path, monkeypatch):
    p = str(tmp_path / "nosidecar.csv")
    _csv(p, ["2013-01-02"])
    opened = _no_open_of(monkeypatch, p)
    with pytest.raises(ProtectedDateError):
        AccessGuard(S).read_csv(p, "price", "date")
    assert opened == []


def test_mislabelled_mixed_file_refused_not_filtered(tmp_path):
    p = str(tmp_path / "liar.csv")
    _csv(p, ["2013-01-02", "2019-04-01"])
    write_sidecar(p, ["2013-01-02", "2013-01-03"])       # sidecar lies about the range
    meta = json.load(open(p + ".range.json"))
    g = AccessGuard(S)
    with pytest.raises(MixedFileError):
        g.read_csv(p, "price", "date")
    # and a tampered file (hash mismatch) is refused too
    _csv(p, ["2013-01-02"])
    with pytest.raises(MixedFileError):
        g.read_csv(p, "price", "date")
    assert meta["max_date"] == "2013-01-03"


def test_clean_dev_file_reads(tmp_path):
    p = str(tmp_path / "ok.csv")
    _csv(p, ["2013-01-02", "2019-03-28"])
    write_sidecar(p, ["2013-01-02", "2019-03-28"])
    assert len(AccessGuard(S).read_csv(p, "price", "date")) == 2


def test_partition_phase_refuses_outcomes():
    with pytest.raises(ProtectedDateError):
        AccessGuard(S, phase="partition").check("2013-01-01", "2013-02-01", "price")
    AccessGuard(S, phase="partition").check("2013-01-01", "2023-04-25", "wage")


def test_dev_wage_loader_never_opens_holdout_vintages(monkeypatch):
    real = builtins.open
    opened = []

    def spy(p, *a, **k):
        b = os.path.basename(str(p))
        if b.startswith("wage_M") and b.endswith(".csv"):
            opened.append(b)
        return real(p, *a, **k)
    monkeypatch.setattr(builtins, "open", spy)
    rows, refused = loaders.load_wage_dev(AccessGuard(S))
    assert {r["vintage"] for r in rows} == {f"M{y}" for y in range(2003, 2018)}
    assert {r[0] for r in refused} == {f"wage_M{y}.csv" for y in range(2018, 2023)}
    assert not any(b in opened for b in ("wage_M2018.csv", "wage_M2019.csv", "wage_M2020.csv",
                                         "wage_M2021.csv", "wage_M2022.csv"))
    assert all(dt.date.fromisoformat(r["release_date"]) < dt.date(2019, 3, 29) for r in rows)


def test_partition_files_have_single_release_date():
    for v in range(2011, 2018):
        p = os.path.join(config.WAGE_PARTITION_DIR, f"wage_M{v}.csv")
        m = json.load(open(p + ".range.json"))
        assert m["min_date"] == m["max_date"]
