"""End-to-end offline run of scripts/run_pipeline.py on a synthetic cache (no network)."""
import csv
import os

import pytest

from conftest import HDR_TAG, SYN_CIK, fsds_zip, master, num, sub
import run_pipeline
from wgtevents import edgar_index, fsds
from wgtevents.sec_client import SecClient

FIN_CIK = 8888888


def _put(client, url, data):
    p = client.cache_path(url)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(data)


def _hdr(acc, accepted, filed, items=("2.02", "9.01"), cik=SYN_CIK, sic=8051):
    return (HDR_TAG.replace("0009999999-21-000126", acc).replace("20210728161120", accepted)
            .replace("<FILING-DATE>20210728", f"<FILING-DATE>{filed}").replace("<PERIOD>20210728", f"<PERIOD>{filed}")
            .replace("<ITEMS>2.02\n<ITEMS>9.01\n", "".join(f"<ITEMS>{i}\n" for i in items))
            .replace("<CIK>0009999999", f"<CIK>{cik:010d}").replace("<ASSIGNED-SIC>8051", f"<ASSIGNED-SIC>{sic}")).encode()


@pytest.fixture
def cache(tmp_path):
    c = SecClient(str(tmp_path / "cache"), offline=True)
    fn = lambda cik, acc: f"edgar/data/{cik}/{acc}.txt"
    a20, k20, a21, k21, kx = ("0009999999-20-000134", "0009999999-20-000133", "0009999999-21-000125",
                              "0009999999-21-000126", "0009999999-21-000200")
    f20, fk20, f21, fk21 = "0008888888-20-000010", "0008888888-20-000011", "0008888888-21-000010", "0008888888-21-000011"
    idx = {(2020, 3): [(SYN_CIK, "SYNTHETIC NURSING CO", "8-A12B", "2020-07-01", fn(SYN_CIK, "0009999999-20-000100")),
                       (SYN_CIK, "SYNTHETIC NURSING CO", "8-K", "2020-08-05", fn(SYN_CIK, k20)),
                       (SYN_CIK, "SYNTHETIC NURSING CO", "10-Q", "2020-08-05", fn(SYN_CIK, a20)),
                       (FIN_CIK, "SYNTHETIC BANCORP", "8-A12B", "2020-07-01", fn(FIN_CIK, "0008888888-20-000001")),
                       (FIN_CIK, "SYNTHETIC BANCORP", "8-K", "2020-07-20", fn(FIN_CIK, fk20)),
                       (FIN_CIK, "SYNTHETIC BANCORP", "10-Q", "2020-08-01", fn(FIN_CIK, f20))],
           (2021, 3): [(SYN_CIK, "SYNTHETIC NURSING CO", "10-Q", "2021-07-28", fn(SYN_CIK, a21)),
                       (SYN_CIK, "SYNTHETIC NURSING CO", "8-K", "2021-07-28", fn(SYN_CIK, k21)),
                       (SYN_CIK, "SYNTHETIC NURSING CO", "8-K", "2021-09-15", fn(SYN_CIK, kx)),
                       (FIN_CIK, "SYNTHETIC BANCORP", "8-K", "2021-07-20", fn(FIN_CIK, fk21)),
                       (FIN_CIK, "SYNTHETIC BANCORP", "10-Q", "2021-08-01", fn(FIN_CIK, f21))]}
    for y, q in [(2020, 3), (2020, 4), (2021, 1), (2021, 2), (2021, 3)]:
        _put(c, edgar_index.index_url(y, q), master(idx.get((y, q), [])))
    z = {(2020, 3): ([sub(a20, "20200630", "20200805", "2020-08-05 16:03:04.0"),
                      sub(f20, "20200630", "20200801", "2020-08-01 09:00:00.0", cik=FIN_CIK, sic=6022)],
                     [num(a20, "OperatingIncomeLoss", "20200630", 1, 55434000), num(a20, "Revenues", "20200630", 1, 584699000),
                      num(a20, "OperatingIncomeLoss", "20190630", 1, 28739000), num(a20, "Revenues", "20190630", 1, 492916000),
                      num(f20, "OperatingIncomeLoss", "20200630", 1, 5), num(f20, "Revenues", "20200630", 1, 50),
                      num(f20, "OperatingIncomeLoss", "20190630", 1, 4), num(f20, "Revenues", "20190630", 1, 40)]),
         (2021, 3): ([sub(a21, "20210630", "20210728", "2021-07-28 16:05:46.0"),
                      sub(f21, "20210630", "20210801", "2021-08-01 09:00:00.0", cik=FIN_CIK, sic=6022)],
                     [num(a21, "OperatingIncomeLoss", "20210630", 1, 64854000), num(a21, "Revenues", "20210630", 1, 638536000),
                      num(a21, "OperatingIncomeLoss", "20200630", 1, 55434000), num(a21, "Revenues", "20200630", 1, 584699000),
                      num(f21, "OperatingIncomeLoss", "20210630", 1, 6), num(f21, "OperatingIncomeLoss", "20200630", 1, 5),
                      num(f21, "Revenues", "20200630", 1, 50)])}
    for y, q in [(2020, 3), (2020, 4), (2021, 1), (2021, 2), (2021, 3)]:
        _put(c, fsds.fsds_url(y, q), fsds_zip(*z.get((y, q), ([], []))))
    base = lambda cik, acc: f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{acc}.hdr.sgml"
    _put(c, base(SYN_CIK, k20), _hdr(k20, "20200805160100", "20200805"))
    _put(c, base(SYN_CIK, k21), _hdr(k21, "20210728161120", "20210728"))
    _put(c, base(FIN_CIK, fk20), _hdr(fk20, "20200720070000", "20200720", cik=FIN_CIK, sic=6022))
    _put(c, base(FIN_CIK, fk21), _hdr(fk21, "20210720070000", "20210720", cik=FIN_CIK, sic=6022))
    return tmp_path


def test_e2e(cache):
    rc = run_pipeline.main(["--start", "2020Q3", "--end", "2021Q3", "--offline", "--cache", str(cache / "cache"),
                            "--work", str(cache / "work"), "--out", str(cache / "out")])
    assert rc == 0
    ev = list(csv.DictReader(open(cache / "out" / "events.csv")))
    ex = list(csv.DictReader(open(cache / "out" / "exclusion_log.csv")))
    q21 = [e for e in ev if e["period"] == "2021-06-30"]
    assert len(q21) == 1
    e = q21[0]
    assert round(float(e["S"]), 5) == 0.01611
    assert e["usable_et"] == "2021-07-28T16:05:46-04:00" and e["usable_source"] == "periodic filing"
    assert e["reaction_session"] == "2021-07-29" and e["entry_date"] == "2021-07-30"
    assert e["sic_pre_event"] == "8051" and e["sic_source"] == "prior_filing"
    q20 = [e for e in ev if e["period"] == "2020-06-30"]
    assert len(q20) == 1 and q20[0]["usable_source"] == "8-K Item 2.02"
    assert {x["exclusion"] for x in ex if x["cik"] == str(FIN_CIK)} <= {"nonfinancial:financial_sic_6000_6799", "S_missing_value"}
    assert any(x["exclusion"] == "nonfinancial:financial_sic_6000_6799" for x in ex)
    counts = {r["step"]: int(r["count"]) for r in csv.DictReader(open(cache / "out" / "filter_counts.csv"))}
    assert counts["eligible_events"] == 2 and counts["periodic_filings_with_s_record"] == 4
