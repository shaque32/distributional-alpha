import datetime as dt
import os

import pytest

from conftest import HDR_TAG, HDR_TEXT_2003, INDEX_HTM, SYN_CIK, fsds_zip, master, num, sub
from wgtevents import edgar_index, filters, fsds, headers, listing, seal


def test_master_and_form_idx():
    txt = master([(SYN_CIK, "SYNTHETIC NURSING CO", "8-K", "2021-07-28", "edgar/data/9999999/0009999999-21-000126.txt"),
                  (SYN_CIK, "SYNTHETIC NURSING CO", "10-Q", "2021-07-28", "edgar/data/9999999/0009999999-21-000125.txt"),
                  (SYN_CIK, "SYNTHETIC NURSING CO", "4", "2021-07-29", "edgar/data/9999999/0009999999-21-000127.txt")]).decode("latin-1")
    rows = edgar_index.parse_master(txt)
    assert [r.form for r in rows] == ["8-K", "10-Q"]
    assert rows[0].accession == "0009999999-21-000126"
    assert rows[0].url("hdr").endswith("/9999999/000999999921000126/0009999999-21-000126.hdr.sgml")
    form_txt = ("Form Type   Company Name   CIK   Date Filed  File Name\n" + "-" * 100 + "\n"
                "8-K              SYNTHETIC NURSING CO                                          9999999     2021-07-28  edgar/data/9999999/0009999999-21-000126.txt\n"
                "10-Q             SYNTHETIC  RETAIL CO                                          9999998     2021-08-27  edgar/data/9999998/0009999998-21-000026.txt\n")
    rows = edgar_index.parse_form(form_txt)
    assert len(rows) == 2 and rows[1].cik == 9999998 and rows[1].company == "SYNTHETIC  RETAIL CO"
    bad = master([(1, "X", "8-K", "2024-01-02", "edgar/data/1/0000000001-24-000001.txt")]).decode("latin-1")
    with pytest.raises(seal.SealedError):
        edgar_index.parse_master(bad)


def test_header_tag_format():
    h = headers.parse_header(HDR_TAG)
    assert h["format"] == "tag" and h["items"] == ["2.02", "9.01"]
    assert h["acceptance"].isoformat() == "2021-07-28T16:11:20-04:00"
    assert h["sic"] == 8051 and h["state_inc"] == "DE" and h["ba_state"] == "CA"
    assert headers.is_earnings_release(h["items"], h["filed"]) == "yes"


def test_header_text_format_item12_era():
    h = headers.parse_header(HDR_TEXT_2003)
    assert h["format"] == "text" and h["items"][0] == "12" and h["sic"] == 5331
    assert h["ba_state"] == "MN" and h["filed"] == dt.date(2003, 7, 16)
    assert h["acceptance"].isoformat() == "2003-07-15T17:22:33-04:00"
    assert headers.is_earnings_release(h["items"], h["filed"]) == "yes"
    assert headers.is_earnings_release(["12"], dt.date(2003, 3, 1)) == "unidentifiable_by_item"
    assert headers.is_earnings_release(["7.01", "9.01"], dt.date(2010, 1, 1)) == "no"


def test_index_htm():
    r = headers.parse_index_htm(INDEX_HTM)
    assert r["acceptance"].isoformat() == "2021-08-18T06:49:00-04:00"
    assert r["items"] == ["2.02", "9.01"] and r["sic"] == 5331 and r["state_inc"] == "MN"
    assert r["exhibit_types"] == ["EX-99"]


def _ensign_like_zip(tmp_path):
    a20, a21 = "0009999999-20-000134", "0009999999-21-000125"
    subs = [sub(a20, "20200630", "20200805", "2020-08-05 16:03:04.0"),
            sub(a21, "20210630", "20210728", "2021-07-28 16:05:46.0")]
    nums = [num(a20, "OperatingIncomeLoss", "20200630", 1, 55434000), num(a20, "Revenues", "20200630", 1, 584699000),
            num(a20, "OperatingIncomeLoss", "20190630", 1, 28739000), num(a20, "Revenues", "20190630", 1, 492916000),
            num(a21, "OperatingIncomeLoss", "20210630", 1, 64854000), num(a21, "Revenues", "20210630", 1, 638536000),
            num(a21, "OperatingIncomeLoss", "20200630", 1, 55434000), num(a21, "Revenues", "20200630", 1, 584699000),
            num(a21, "Revenues", "20200630", 1, 1.0, coreg="SUBSIDIARY"),          # ignored: co-registrant
            num(a21, "Revenues", "20200630", 1, 2.0, segments="Segment=X;"),      # ignored: dimensional
            num(a21, "OperatingIncomeLoss", "20200630", 1, 3.0, uom="EUR")]        # ignored: currency
    p = tmp_path / "syn.zip"
    p.write_bytes(fsds_zip(subs, nums))
    return str(p), a20, a21


def test_fsds_s_ensign_arithmetic(tmp_path):
    p, a20, a21 = _ensign_like_zip(tmp_path)
    subs, nums = fsds.load_zip(p)
    assert all("prevrpt" not in s for s in subs.values())
    recs = {r["adsh"]: r for r in fsds.s_records(fsds.facts_by_filing(subs, nums))}
    r = recs[a21]
    assert r["status_comparative"] == "ok" and r["status_original"] == "ok"
    assert r["S_comparative"] == pytest.approx((64854 - 55434) / 584699)
    assert round(r["S_comparative"], 5) == 0.01611
    assert r["S_original"] == pytest.approx(r["S_comparative"]) and r["reclassified"] is False
    assert recs[a20]["S_comparative"] == pytest.approx((55434 - 28739) / 492916)


def test_fsds_q4_derivation_and_exclusions(tmp_path):
    q3_22, k22, q3_21, k21 = ("0009999999-22-000300", "0009999999-23-000020", "0009999999-21-000300", "0009999999-22-000020")
    subs = [sub(q3_21, "20210930", "20211103", "2021-11-03 16:00:00.0", fp="Q3"),
            sub(k21, "20211231", "20220225", "2022-02-25 16:00:00.0", form="10-K", fp="FY"),
            sub(q3_22, "20220930", "20221103", "2022-11-03 16:00:00.0", fp="Q3"),
            sub(k22, "20221231", "20230224", "2023-02-24 16:00:00.0", form="10-K", fp="FY")]
    nums = [num(q3_21, "OperatingIncomeLoss", "20210930", 3, 300), num(q3_21, "Revenues", "20210930", 3, 3000),
            num(k21, "OperatingIncomeLoss", "20211231", 4, 400), num(k21, "Revenues", "20211231", 4, 4100),
            num(q3_22, "OperatingIncomeLoss", "20220930", 3, 330), num(q3_22, "Revenues", "20220930", 3, 3300),
            num(q3_22, "OperatingIncomeLoss", "20210930", 3, 300), num(q3_22, "Revenues", "20210930", 3, 3000),
            num(k22, "OperatingIncomeLoss", "20221231", 4, 480), num(k22, "Revenues", "20221231", 4, 4500),
            num(k22, "OperatingIncomeLoss", "20211231", 4, 400), num(k22, "Revenues", "20211231", 4, 4100)]
    p = tmp_path / "q4.zip"
    p.write_bytes(fsds_zip(subs, nums))
    recs = {r["adsh"]: r for r in fsds.s_records(fsds.facts_by_filing(*fsds.load_zip(str(p))))}
    r = recs[k22]
    assert r["opinc_q"] == 150 and r["opinc_q_method"] == "fy_minus_9m_cross_filing"
    assert r["S_comparative"] == pytest.approx((150 - 100) / 1100)
    assert fsds.compute_s(1, 0, 0) == (None, "nonpositive_prior_revenue")
    assert fsds.compute_s(None, 0, 5) == (None, "missing_value")


def test_fsds_fiscal_year_change_excluded(tmp_path):
    a, b = "0009999999-20-000001", "0009999999-21-000001"
    subs = [sub(a, "20200630", "20200805", "2020-08-05 16:00:00.0", fye="1231"),
            sub(b, "20210630", "20210805", "2021-08-05 16:00:00.0", fye="0930")]
    nums = [num(a, "OperatingIncomeLoss", "20200630", 1, 10), num(a, "Revenues", "20200630", 1, 100),
            num(b, "OperatingIncomeLoss", "20210630", 1, 12), num(b, "OperatingIncomeLoss", "20200630", 1, 10),
            num(b, "Revenues", "20200630", 1, 100)]
    p = tmp_path / "fy.zip"
    p.write_bytes(fsds_zip(subs, nums))
    recs = {r["adsh"]: r for r in fsds.s_records(fsds.facts_by_filing(*fsds.load_zip(str(p))))}
    assert recs[b]["S_comparative"] is None and recs[b]["status_comparative"] == "fiscal_year_end_changed"


def test_filters():
    ok = {"countryinc": "US", "countryba": "US", "sic": 8051, "name": "SYNTHETIC NURSING CO", "form": "10-Q"}
    assert filters.screen(ok)[0]
    assert filters.screen(dict(ok, sic=6022))[1] == "nonfinancial:financial_sic_6000_6799"
    assert filters.screen(dict(ok, sic=6770))[1] == "nonfinancial:financial_sic_6000_6799"
    assert filters.screen(dict(ok, countryinc="KY"))[1] == "domestic:foreign_incorporation"
    assert filters.screen(dict(ok, name="ALPHA ACQUISITION CORP"))[1].startswith("operating:")
    assert filters.screen(dict(ok, countryinc="", state_inc="MN", countryba="", ba_state="MN"))[0]
    assert not filters.screen(dict(ok, sic=None))[0]


def test_listing_status():
    ev = listing.evidence_from_rows([(1, "8-A12B", dt.date(2007, 11, 1)), (1, "25-NSE", dt.date(2015, 3, 2)),
                                     (2, "8-A12G", dt.date(2004, 5, 1)), (3, "8-A12G", dt.date(2010, 5, 1))])
    assert listing.status_on(ev[1], dt.date(2007, 10, 31)) == "unknown"
    assert listing.status_on(ev[1], dt.date(2010, 1, 1)) == "listed"
    assert listing.status_on(ev[1], dt.date(2015, 3, 5)) == "listed"     # 25-NSE effective 10 days later
    assert listing.status_on(ev[1], dt.date(2015, 3, 12)) == "exited"
    assert listing.status_on(ev[2], dt.date(2005, 1, 1)) == "ambiguous"
    assert listing.status_on(ev[3], dt.date(2011, 1, 1)) == "unknown"
    assert listing.status_on([], dt.date(2011, 1, 1), cover_page_12b=True) == "listed"
